"""
Deduction Tactics - First-Order Equational Transformation Tactics.
Provides modular tactic combinators:
- RewriteAtSubterm (Forward/Backward)
- Symmetry (Swap LHS <-> RHS)
- Transitivity (Chain two equations)
- Congruence (Wrap with unary/binary operator)
"""
from typing import List, Tuple, Optional, Dict
from core.ast_engine import Node, ASTEngine

class EquationalTactics:
    """Core algebraic transformation tactics."""

    @staticmethod
    def apply_rewrite(
        target_term: Node,
        subterm_path: List[int],
        rule: Node,
        direction: str = "FORWARD"
    ) -> Optional[Tuple[Node, Dict[str, Node]]]:
        """
        Attempts to rewrite target_term at subterm_path using rule ('eq', lhs, rhs).
        Returns (new_term, subst_map) if successful, None if pattern unification fails.
        """
        if rule[0] != 'eq':
            return None

        pattern = rule[1] if direction == "FORWARD" else rule[2]
        replacement = rule[2] if direction == "FORWARD" else rule[1]

        subterm = ASTEngine.get_subterm_at_path(target_term, subterm_path)
        if subterm is None:
            return None

        subst = ASTEngine.unify(pattern, subterm)
        if subst is None:
            return None

        new_subterm = ASTEngine.substitute(replacement, subst)
        new_term = ASTEngine.replace_subterm_at_path(target_term, subterm_path, new_subterm)
        return (new_term, subst)

    @staticmethod
    def symmetry(equation: Node) -> Optional[Node]:
        """Applies symmetry: A = B -> B = A."""
        if equation[0] == 'eq':
            return ('eq', equation[2], equation[1])
        return None

    @staticmethod
    def enumerate_all_possible_rewrites(
        current_term: Node,
        available_rules: List[Tuple[str, Node]],
        bidirectional: bool = True
    ) -> List[Tuple[Node, str, List[int], str]]:
        """
        Generates all valid immediate one-step rewrites from current_term.
        Returns list of tuples: (next_term, rule_name, subterm_path, direction)
        """
        candidates = []
        all_paths = ASTEngine.get_all_subterm_paths(current_term)

        directions = ["FORWARD", "BACKWARD"] if bidirectional else ["FORWARD"]

        for rule_name, rule_node in available_rules:
            if rule_node[0] != 'eq':
                continue
            for path, subnode in all_paths:
                for direction in directions:
                    result = EquationalTactics.apply_rewrite(current_term, path, rule_node, direction)
                    if result is not None:
                        new_term, _ = result
                        if new_term != current_term:
                            candidates.append((new_term, rule_name, path, direction))

        return candidates
