"""
Knuth-Bendix Critical Pair Superposition Engine.
Synthesizes deterministic, mathematically sound candidate lemmas
from the structural overlaps of active rewrite rules without human prompting.
"""
from typing import List, Tuple, Dict, Optional, Set
from core.ast_engine import Node, ASTEngine

class CriticalPairEngine:
    """Computes Most General Unifiers (MGU) and generates Critical Pairs."""

    @staticmethod
    def rename_vars(node: Node, suffix: str) -> Node:
        """Renames all variables in node with a distinct suffix to prevent namespace collision."""
        node_type = node[0]
        if node_type == 'var':
            return ('var', f"{node[1]}_{suffix}")
        elif node_type == 'const':
            return node
        elif node_type == 'inv':
            return ('inv', CriticalPairEngine.rename_vars(node[1], suffix))
        elif node_type == 'op':
            return (
                'op',
                node[1],
                CriticalPairEngine.rename_vars(node[2], suffix),
                CriticalPairEngine.rename_vars(node[3], suffix)
            )
        elif node_type == 'eq':
            return (
                'eq',
                CriticalPairEngine.rename_vars(node[1], suffix),
                CriticalPairEngine.rename_vars(node[2], suffix)
            )
        return node

    @staticmethod
    def canonicalize_vars(node: Node) -> Node:
        """Standardizes variable names back to x, y, z, w, u, v in order of appearance."""
        var_map: Dict[str, str] = {}
        standard_names = ['x', 'y', 'z', 'w', 'u', 'v', 'a', 'b', 'c', 'd']

        def _traverse(n: Node) -> Node:
            n_type = n[0]
            if n_type == 'var':
                orig_name = n[1]
                if orig_name not in var_map:
                    idx = len(var_map)
                    var_map[orig_name] = standard_names[idx] if idx < len(standard_names) else f"v{idx}"
                return ('var', var_map[orig_name])
            elif n_type == 'const':
                return n
            elif n_type == 'inv':
                return ('inv', _traverse(n[1]))
            elif n_type == 'op':
                return ('op', n[1], _traverse(n[2]), _traverse(n[3]))
            elif n_type == 'eq':
                return ('eq', _traverse(n[1]), _traverse(n[2]))
            return n

        return _traverse(node)

    @classmethod
    def compute_mgu(
        cls,
        t1: Node,
        t2: Node,
        subst: Optional[Dict[str, Node]] = None
    ) -> Optional[Dict[str, Node]]:
        """
        Calculates Most General Unifier (Robinson Algorithm with occurs-check).
        Handles variable-to-variable and variable-to-term bindings symmetrically.
        """
        if subst is None:
            subst = {}

        # Resolve bound variables in substitution map
        while t1[0] == 'var' and t1[1] in subst:
            t1 = subst[t1[1]]
        while t2[0] == 'var' and t2[1] in subst:
            t2 = subst[t2[1]]

        if t1 == t2:
            return subst

        if t1[0] == 'var':
            if ASTEngine.occurs_in(t1[1], t2):
                return None
            new_subst = subst.copy()
            new_subst[t1[1]] = t2
            return new_subst

        if t2[0] == 'var':
            if ASTEngine.occurs_in(t2[1], t1):
                return None
            new_subst = subst.copy()
            new_subst[t2[1]] = t1
            return new_subst

        if t1[0] != t2[0]:
            return None

        if t1[0] == 'const':
            return subst if t1[1] == t2[1] else None
        elif t1[0] == 'inv':
            return cls.compute_mgu(t1[1], t2[1], subst)
        elif t1[0] == 'op':
            if t1[1] != t2[1]:  # Operator symbol mismatch
                return None
            s1 = cls.compute_mgu(t1[2], t2[2], subst)
            if s1 is None:
                return None
            return cls.compute_mgu(t1[3], t2[3], s1)
        elif t1[0] == 'eq':
            s1 = cls.compute_mgu(t1[1], t2[1], subst)
            if s1 is None:
                return None
            return cls.compute_mgu(t1[2], t2[2], s1)

        return None

    @classmethod
    def generate_critical_pairs(
        cls,
        rules: List[Tuple[str, Node]],
        max_pairs: int = 50
    ) -> List[Tuple[str, Node]]:
        """
        Synthesizes Critical Pairs between all pairs of active rewrite rules (lhs -> rhs).
        Returns list of (conjecture_name, ('eq', u, v)).
        """
        candidates: List[Tuple[str, Node]] = []
        seen_representations: Set[str] = set()

        for i, (name1, rule1) in enumerate(rules):
            if rule1[0] != 'eq':
                continue
            r1_lhs = cls.rename_vars(rule1[1], f"r1_{i}")
            r1_rhs = cls.rename_vars(rule1[2], f"r1_{i}")

            for j, (name2, rule2) in enumerate(rules):
                if rule2[0] != 'eq':
                    continue
                r2_lhs = cls.rename_vars(rule2[1], f"r2_{j}")
                r2_rhs = cls.rename_vars(rule2[2], f"r2_{j}")

                # Find non-variable subterms in r1_lhs for superposition
                all_paths = ASTEngine.get_all_subterm_paths(r1_lhs)
                for path, subterm in all_paths:
                    if subterm[0] == 'var':
                        continue  # Superposition on bare variable positions is invalid

                    mgu = cls.compute_mgu(subterm, r2_lhs)
                    if mgu is not None:
                        # Apply MGU to both branches
                        t1 = ASTEngine.substitute(r1_lhs, mgu)
                        t1_replaced = ASTEngine.replace_subterm_at_path(
                            t1, path, ASTEngine.substitute(r2_rhs, mgu)
                        )
                        t2_reduced = ASTEngine.substitute(r1_rhs, mgu)

                        if t1_replaced != t2_reduced:
                            raw_conjecture = ('eq', t1_replaced, t2_reduced)
                            canonical_conjecture = cls.canonicalize_vars(raw_conjecture)
                            repr_str = ASTEngine.to_string(canonical_conjecture)

                            if repr_str not in seen_representations:
                                seen_representations.add(repr_str)
                                pair_name = f"CP_{name1}_X_{name2}_{path}"
                                candidates.append((pair_name, canonical_conjecture))

                                if len(candidates) >= max_pairs:
                                    return candidates

        return candidates
