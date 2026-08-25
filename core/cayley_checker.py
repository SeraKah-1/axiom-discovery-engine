"""
Cayley Table & Universal Finite Model Checker.
Evaluates equational conjectures against finite algebraic structures:
- Groups: S3 (Order 6 Non-Abelian), V4 (Klein Four), Z2, Z3, Z4
- Robbins Algebras: 2-valued Boolean lattice & 3-valued non-Robbins model
- Quandles & Knot Invariants: Dihedral Quandle R3 on Z3
Provides microsecond counterexample refutation before triggering heavy proof searches.
"""
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass
from core.ast_engine import Node, ASTEngine

@dataclass
class FiniteStructure:
    name: str
    category: str                 # "group" | "robbins" | "moufang" | "quandle"
    order: int
    elements: List[int]
    identity: Optional[int]
    inverses: Dict[int, int]
    mult_table: List[List[int]]   # mult_table[a][b] = a * b
    element_names: Dict[int, str]

# Backwards compatibility alias
FiniteGroup = FiniteStructure

def build_symmetric_group_s3() -> FiniteStructure:
    """Constructs the Symmetric Group S3 (order 6, non-abelian)."""
    perms = [
        (0, 1, 2),  # 0: e
        (1, 0, 2),  # 1: (0 1)
        (2, 1, 0),  # 2: (0 2)
        (0, 2, 1),  # 3: (1 2)
        (1, 2, 0),  # 4: (0 1 2)
        (2, 0, 1),  # 5: (0 2 1)
    ]
    elem_names = {
        0: "e", 1: "(1 2)", 2: "(1 3)", 3: "(2 3)", 4: "(1 2 3)", 5: "(1 3 2)"
    }
    perm_to_idx = {p: i for i, p in enumerate(perms)}
    table = [[0] * 6 for _ in range(6)]
    inverses = {}

    for i, p1 in enumerate(perms):
        for j, p2 in enumerate(perms):
            comp = tuple(p1[p2[k]] for k in range(3))
            res_idx = perm_to_idx[comp]
            table[i][j] = res_idx
            if res_idx == 0:
                inverses[i] = j

    return FiniteStructure(
        name="SymmetricGroup_S3 (Order 6, Non-Abelian)",
        category="group",
        order=6,
        elements=list(range(6)),
        identity=0,
        inverses=inverses,
        mult_table=table,
        element_names=elem_names
    )

def build_klein_four_v4() -> FiniteStructure:
    """Constructs Klein Four-Group V4 = Z2 x Z2 (order 4, abelian with x^2 = e)."""
    table = [
        [0, 1, 2, 3],
        [1, 0, 3, 2],
        [2, 3, 0, 1],
        [3, 2, 1, 0]
    ]
    inverses = {i: i for i in range(4)}
    names = {0: "e", 1: "a", 2: "b", 3: "ab"}

    return FiniteStructure(
        name="KleinFour_V4 (Order 4, Boolean Group)",
        category="group",
        order=4,
        elements=[0, 1, 2, 3],
        identity=0,
        inverses=inverses,
        mult_table=table,
        element_names=names
    )

def build_cyclic_group(n: int) -> FiniteStructure:
    """Constructs Cyclic Group Zn (order n, abelian)."""
    table = [[(i + j) % n for j in range(n)] for i in range(n)]
    inverses = {i: (n - i) % n for i in range(n)}
    names = {i: f"g^{i}" if i > 0 else "e" for i in range(n)}

    return FiniteStructure(
        name=f"CyclicGroup_Z{n} (Order {n}, Abelian)",
        category="group",
        order=n,
        elements=list(range(n)),
        identity=0,
        inverses=inverses,
        mult_table=table,
        element_names=names
    )

def build_robbins_lattice_3valued() -> FiniteStructure:
    """Constructs a 3-valued test structure {0, 1, 2} for Robbins Algebra refutation."""
    table = [
        [0, 1, 2],
        [1, 1, 1],
        [2, 1, 2]
    ]
    inverses = {0: 1, 1: 0, 2: 2}
    names = {0: "0", 1: "1", 2: "2"}

    return FiniteStructure(
        name="Robbins_3Valued_Lattice (Order 3)",
        category="robbins",
        order=3,
        elements=[0, 1, 2],
        identity=0,
        inverses=inverses,
        mult_table=table,
        element_names=names
    )

def build_dihedral_quandle_r4() -> FiniteStructure:
    """Constructs Dihedral Quandle R4 on Z4 with x ▷ y = 2y - x (mod 4) (Non-Commutative)."""
    table = [[(2 * y - x) % 4 for y in range(4)] for x in range(4)]
    inverses = {i: i for i in range(4)}
    names = {0: "q₀", 1: "q₁", 2: "q₂", 3: "q₃"}

    return FiniteStructure(
        name="DihedralQuandle_R4 (Order 4, Non-Commutative)",
        category="quandle",
        order=4,
        elements=[0, 1, 2, 3],
        identity=None,
        inverses=inverses,
        mult_table=table,
        element_names=names
    )

class CayleyModelChecker:
    """Universal microsecond equational counterexample evaluator."""

    def __init__(self, test_structures: Optional[List[FiniteStructure]] = None):
        if test_structures is None:
            self.test_groups = [
                build_symmetric_group_s3(),
                build_klein_four_v4(),
                build_cyclic_group(2),
                build_cyclic_group(3),
                build_cyclic_group(4),
                build_robbins_lattice_3valued(),
                build_dihedral_quandle_r4()
            ]
        else:
            self.test_groups = test_structures

    def evaluate_term(self, term: Node, env: Dict[str, int], group: FiniteStructure) -> int:
        """Evaluates an AST term recursively in the given finite structure."""
        node_type = term[0]

        if node_type == 'var':
            var_name = term[1]
            return env[var_name]

        elif node_type == 'const':
            const_name = term[1]
            if const_name in ('e', 'omega_0', '0', 'ω₀', 'ι₀', 'ζ₀', 'κ₀', 'ξ₀', '0') and group.identity is not None:
                return group.identity
            elif const_name in ('1', 'e1'):
                return 1 % group.order
            return 0

        elif node_type == 'inv':
            child_val = self.evaluate_term(term[1], env, group)
            return group.inverses.get(child_val, child_val)

        elif node_type == 'op':
            left_val = self.evaluate_term(term[2], env, group)
            right_val = self.evaluate_term(term[3], env, group)
            return group.mult_table[left_val][right_val]

        else:
            raise ValueError(f"Unknown node type during Cayley evaluation: {node_type}")

    def _detect_category(self, conjecture: Node) -> str:
        """Heuristically detects algebraic category from operators."""
        s = ASTEngine.to_string(conjecture)
        if '▷' in s or '◁' in s or '▸' in s or '◂' in s:
            return "quandle"
        elif '∨' in s or '⊔' in s or "'" in s:
            return "robbins"
        else:
            return "group"

    def check_conjecture(self, conjecture: Node, category: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Tests whether an equational conjecture holds in relevant test structures.
        If false, returns the exact counterexample assignment.
        """
        if conjecture[0] != 'eq':
            return {"error": "Conjecture must be an equation ('eq', lhs, rhs)"}

        target_cat = category or self._detect_category(conjecture)
        target_structures = [g for g in self.test_groups if g.category == target_cat]
        if not target_structures:
            target_structures = self.test_groups

        lhs, rhs = conjecture[1], conjecture[2]
        variables = list(ASTEngine.get_variables(lhs).union(ASTEngine.get_variables(rhs)))

        for group in target_structures:
            num_vars = len(variables)
            total_combinations = group.order ** num_vars

            for comb_idx in range(total_combinations):
                env = {}
                temp = comb_idx
                for var_name in variables:
                    elem_val = temp % group.order
                    temp //= group.order
                    env[var_name] = elem_val

                lhs_val = self.evaluate_term(lhs, env, group)
                rhs_val = self.evaluate_term(rhs, env, group)

                if lhs_val != rhs_val:
                    named_env = {k: group.element_names[v] for k, v in env.items()}
                    return {
                        "refuted": True,
                        "group_name": group.name,
                        "group_order": group.order,
                        "variable_assignments": named_env,
                        "lhs_evaluated": group.element_names[lhs_val],
                        "rhs_evaluated": group.element_names[rhs_val],
                        "lhs_str": ASTEngine.to_string(lhs),
                        "rhs_str": ASTEngine.to_string(rhs)
                    }

        return None

    # Alias for backwards compatibility
    find_counterexample = check_conjecture
