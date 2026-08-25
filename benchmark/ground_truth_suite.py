"""
Ground Truth Benchmark Suite for Multi-Algebraic Domains.
Contains standard benchmark challenge theorems and fallacy traps for:
1. Group Theory (12 theorems + 3 fallacy traps)
2. Robbins Algebra (4 theorems + 1 fallacy trap)
3. Moufang Loops (4 theorems + 1 fallacy trap)
4. Quandles & Knot Invariants (3 theorems + 1 fallacy trap)
"""
from dataclasses import dataclass
from typing import List, Tuple, Dict, Any, Optional
from core.ast_engine import Node, ASTEngine

@dataclass(frozen=True)
class BenchmarkTheorem:
    id: str
    name: str
    formula: Node
    category: str
    is_true_theorem: bool  # True for valid theorems, False for fallacy traps
    expected_action: str   # "PROVE" or "REFUTE"
    description: str

class GroundTruthSuite:
    """Pre-curated multi-domain algebraic benchmark specifications."""

    @staticmethod
    def get_all_benchmark_theorems(op_sym: str = '*', id_sym: str = 'e') -> List[BenchmarkTheorem]:
        """Default backwards-compatible method returning group theory suite."""
        return GroundTruthSuite.get_group_benchmarks(op_sym, id_sym)

    @staticmethod
    def get_group_benchmarks(op_sym: str = '*', id_sym: str = 'e') -> List[BenchmarkTheorem]:
        x, y, z = ASTEngine.var('x'), ASTEngine.var('y'), ASTEngine.var('z')
        e = ASTEngine.const(id_sym)

        def op(a: Node, b: Node) -> Node:
            return ASTEngine.op(op_sym, a, b)

        def inv(a: Node) -> Node:
            return ASTEngine.inv(a)

        def eq(a: Node, b: Node) -> Node:
            return ASTEngine.eq(a, b)

        return [
            # Valid Theorems
            BenchmarkTheorem("GT-01", "Right Identity", eq(op(x, e), x), "Foundation", True, "PROVE", "Right identity derivation."),
            BenchmarkTheorem("GT-02", "Right Inverse", eq(op(x, inv(x)), e), "Foundation", True, "PROVE", "Right inverse derivation."),
            BenchmarkTheorem("GT-03", "Inverse Involution", eq(inv(inv(x)), x), "Foundation", True, "PROVE", "Double inverse involution."),
            BenchmarkTheorem("GT-04", "Shoes-and-Socks Property", eq(inv(op(x, y)), op(inv(y), inv(x))), "Non-Abelian Core", True, "PROVE", "Inverse of product in non-abelian groups."),
            BenchmarkTheorem("GT-05", "Left Cancellation Law", eq(op(inv(x), op(x, y)), y), "Cancellation", True, "PROVE", "Left cancellation product."),
            BenchmarkTheorem("GT-06", "Right Cancellation Law", eq(op(op(y, x), inv(x)), y), "Cancellation", True, "PROVE", "Right cancellation product."),
            BenchmarkTheorem("GT-07", "Identity Self-Inverse", eq(inv(e), e), "Foundation", True, "PROVE", "Inverse of identity is identity."),
            BenchmarkTheorem("GT-08", "Triple Inverse Expansion", eq(inv(op(op(x, y), z)), op(inv(z), op(inv(y), inv(x)))), "Inductive", True, "PROVE", "Triple inverse reversal."),
            BenchmarkTheorem("GT-09", "Conjugate of Identity", eq(op(op(x, e), inv(x)), e), "Conjugacy", True, "PROVE", "Conjugation of identity is identity."),
            BenchmarkTheorem("GT-10", "Inverse of Conjugate", eq(inv(op(op(x, y), inv(x))), op(op(x, inv(y)), inv(x))), "Conjugacy", True, "PROVE", "Inverse of a conjugate element."),
            BenchmarkTheorem("GT-11", "Inverse Product Invariant", eq(inv(op(inv(x), y)), op(inv(y), x)), "Non-Abelian Core", True, "PROVE", "Product of single inverted factor."),
            BenchmarkTheorem("GT-12", "Double Cancellation Product", eq(op(x, op(y, op(inv(y), inv(x)))), e), "Cancellation", True, "PROVE", "Telescoping product cancellation."),

            # Fallacy Traps
            BenchmarkTheorem("GT-X1", "Universal Commutativity (Trap)", eq(op(x, y), op(y, x)), "Fallacy Trap", False, "REFUTE", "False claim: All groups are abelian (refuted by S3)."),
            BenchmarkTheorem("GT-X2", "Naive Inverse Distributivity (Trap)", eq(inv(op(x, y)), op(inv(x), inv(y))), "Fallacy Trap", False, "REFUTE", "False claim: Inverse does not reverse order (refuted by S3)."),
            BenchmarkTheorem("GT-X3", "Universal Idempotence (Trap)", eq(op(x, x), x), "Fallacy Trap", False, "REFUTE", "False claim: Every element is idempotent (refuted by Z3, S3).")
        ]

    @staticmethod
    def get_robbins_benchmarks(op_sym: str = '∨') -> List[BenchmarkTheorem]:
        x, y = ASTEngine.var('x'), ASTEngine.var('y')
        def op(a: Node, b: Node) -> Node: return ASTEngine.op(op_sym, a, b)
        def prime(a: Node) -> Node: return ASTEngine.inv(a)
        def eq(a: Node, b: Node) -> Node: return ASTEngine.eq(a, b)

        return [
            BenchmarkTheorem("RB-01", "Robbins Involution", eq(prime(prime(x)), x), "Robbins Core", True, "PROVE", "Double negation involution."),
            BenchmarkTheorem("RB-02", "Winker Condition 1", eq(prime(op(x, y)), prime(x)), "Winker Bridges", True, "PROVE", "Existence of Winker condition."),
            BenchmarkTheorem("RB-03", "Huntington Equation", eq(prime(op(prime(op(prime(x), y)), prime(op(prime(x), prime(y))))), x), "Huntington Equivalence", True, "PROVE", "Derivation of Huntington axiom."),
            BenchmarkTheorem("RB-04", "Boolean Idempotency", eq(op(x, x), x), "Lattice Theory", True, "PROVE", "Idempotency of disjunction."),
            # Fallacy Trap
            BenchmarkTheorem("RB-X1", "Absorption Fallacy (Trap)", eq(op(x, y), x), "Fallacy Trap", False, "REFUTE", "False claim: Total absorption across all elements.")
        ]

    @staticmethod
    def get_moufang_benchmarks(op_sym: str = '*') -> List[BenchmarkTheorem]:
        x, y, z = ASTEngine.var('x'), ASTEngine.var('y'), ASTEngine.var('z')
        def op(a: Node, b: Node) -> Node: return ASTEngine.op(op_sym, a, b)
        def inv(a: Node) -> Node: return ASTEngine.inv(a)
        def eq(a: Node, b: Node) -> Node: return ASTEngine.eq(a, b)

        return [
            BenchmarkTheorem("ML-01", "Flexible Law", eq(op(op(x, y), x), op(x, op(y, x))), "Moufang Core", True, "PROVE", "Flexible identity in alternative loops."),
            BenchmarkTheorem("ML-02", "Left Alternative Law", eq(op(x, op(x, y)), op(op(x, x), y)), "Alternativity", True, "PROVE", "Left alternativity in Moufang loops."),
            BenchmarkTheorem("ML-03", "Right Alternative Law", eq(op(op(y, x), x), op(y, op(x, x))), "Alternativity", True, "PROVE", "Right alternativity in Moufang loops."),
            BenchmarkTheorem("ML-04", "Anti-Automorphic Inverses", eq(inv(op(x, y)), op(inv(y), inv(x))), "Inverses", True, "PROVE", "Inverse reversal in loops."),
            # Fallacy Trap
            BenchmarkTheorem("ML-X1", "Universal Associativity (Trap)", eq(op(op(x, y), z), op(x, op(y, z))), "Fallacy Trap", False, "REFUTE", "False claim: Moufang loops are fully associative.")
        ]

    @staticmethod
    def get_quandle_benchmarks(fwd_op: str = '▷', inv_op: str = '◁') -> List[BenchmarkTheorem]:
        x, y, z, w = ASTEngine.var('x'), ASTEngine.var('y'), ASTEngine.var('z'), ASTEngine.var('w')
        def act(a: Node, b: Node) -> Node: return ASTEngine.op(fwd_op, a, b)
        def inv_act(a: Node, b: Node) -> Node: return ASTEngine.op(inv_op, a, b)
        def eq(a: Node, b: Node) -> Node: return ASTEngine.eq(a, b)

        return [
            BenchmarkTheorem("QD-01", "Automorphism Preservation", eq(act(act(x, y), act(z, w)), act(act(act(x, z), act(y, z)), act(w, z))), "Quandle Homology", True, "PROVE", "Automorphic action preservation."),
            BenchmarkTheorem("QD-02", "Inverse Self-Distributivity", eq(inv_act(inv_act(x, y), z), inv_act(inv_act(x, z), inv_act(y, z))), "Rack Theory", True, "PROVE", "Dual self-distributivity of inverse rack action."),
            BenchmarkTheorem("QD-03", "Kei Involution Collapse", eq(act(act(x, y), y), x), "Kei Invariants", True, "PROVE", "Involutory quandle double action cancellation."),
            # Fallacy Trap
            BenchmarkTheorem("QD-X1", "Commutative Quandle (Trap)", eq(act(x, y), act(y, x)), "Fallacy Trap", False, "REFUTE", "False claim: Quandle actions are commutative (refuted by R3).")
        ]

    @staticmethod
    def get_benchmarks_for_domain(domain_name: str = "group") -> List[BenchmarkTheorem]:
        dom = domain_name.lower().strip()
        if dom in ("robbins", "boolean"):
            return GroundTruthSuite.get_robbins_benchmarks()
        elif dom in ("moufang", "loop", "octonion"):
            return GroundTruthSuite.get_moufang_benchmarks()
        elif dom in ("quandle", "rack", "knot"):
            return GroundTruthSuite.get_quandle_benchmarks()
        else:
            return GroundTruthSuite.get_group_benchmarks()
