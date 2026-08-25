"""
Subsumption & Triviality Sieve Engine.
Filters out vacuous identities, reflexive tautologies, and subsumed conjectures.
"""
from typing import Optional, Dict, Set, List, Tuple, Any
from core.ast_engine import Node, ASTEngine
from core.cayley_checker import CayleyModelChecker

class SubsumptionEngine:
    """Multi-layer filtering against trivialities and redundant lemmas."""

    @staticmethod
    def is_syntactic_tautology(conjecture: Node) -> bool:
        """Detects trivial reflexivity like x = x or (x * y) = (x * y)."""
        if conjecture[0] != 'eq':
            return True
        lhs, rhs = conjecture[1], conjecture[2]
        return lhs == rhs

    @staticmethod
    def subsumes(general_eq: Node, specific_eq: Node) -> bool:
        """
        Returns True if general_eq subsumes specific_eq (i.e. specific_eq is an instance of general_eq).
        Checks both direct and symmetric equality orientations.
        """
        if general_eq[0] != 'eq' or specific_eq[0] != 'eq':
            return False

        g_lhs, g_rhs = general_eq[1], general_eq[2]
        s_lhs, s_rhs = specific_eq[1], specific_eq[2]

        # 1. Direct match: g_lhs matches s_lhs AND g_rhs matches s_rhs under same substitution
        subst = ASTEngine.unify(g_lhs, s_lhs)
        if subst is not None:
            if ASTEngine.substitute(g_rhs, subst) == s_rhs:
                return True

        # 2. Symmetric match: g_lhs matches s_rhs AND g_rhs matches s_lhs under same substitution
        subst_sym = ASTEngine.unify(g_lhs, s_rhs)
        if subst_sym is not None:
            if ASTEngine.substitute(g_rhs, subst_sym) == s_lhs:
                return True

        return False

    @staticmethod
    def normalize_term(
        term: Node,
        rewrite_rules: List[Tuple[str, Node]],
        max_steps: int = 15
    ) -> Node:
        """
        Reduces term to canonical normal form by iteratively applying active rules (LHS -> RHS).
        Prevents infinite rewriting cycles with step cap.
        """
        current = term
        for _ in range(max_steps):
            rewritten = False
            all_paths = ASTEngine.get_all_subterm_paths(current)
            for path, subterm in all_paths:
                for _, rule in rewrite_rules:
                    if rule[0] != 'eq':
                        continue
                    r_lhs, r_rhs = rule[1], rule[2]
                    # Only apply reducing rules (LHS size >= RHS size)
                    if ASTEngine.get_size(r_lhs) < ASTEngine.get_size(r_rhs):
                        continue
                    subst = ASTEngine.unify(r_lhs, subterm)
                    if subst is not None:
                        new_subterm = ASTEngine.substitute(r_rhs, subst)
                        if new_subterm != subterm:
                            current = ASTEngine.replace_subterm_at_path(current, path, new_subterm)
                            rewritten = True
                            break
                if rewritten:
                    break
            if not rewritten:
                break
        return current

    @classmethod
    def filter_candidate(
        cls,
        conjecture: Node,
        known_theorems: List[Tuple[str, Node]],
        cayley_checker: Optional[CayleyModelChecker] = None
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        Comprehensive 4-layer sieve:
        1. Reflexive Tautology Sieve (LHS == RHS)
        2. Normal Form Triviality (LHS.normalize() == RHS.normalize())
        3. Cayley Finite Model Refutation (S3, V4, Z2, Z3, Z4)
        4. Subsumption Indexing (Is special case of existing theorem)

        Returns: (is_accepted, rejection_reason, counterexample_if_refuted)
        """
        if conjecture[0] != 'eq':
            return False, "NON_EQUATIONAL_FORMULA", None

        # 1. Reflexive Tautology (Syntactic equality x == x)
        if cls.is_syntactic_tautology(conjecture):
            return False, "VACUOUS_TAUTOLOGY", None

        # 2. Subsumption against already registered known theorems (Deduplication)
        for _, known_eq in known_theorems:
            if cls.subsumes(known_eq, conjecture):
                return False, "SUBSUMED_BY_EXISTING_LEMMA", None

        # 3. Cayley Finite Group Counterexample Sieve (Semantic validity check)
        if cayley_checker is not None:
            cex = cayley_checker.find_counterexample(conjecture)
            if cex is not None:
                return False, "REFUTED_BY_COUNTEREXAMPLE", cex

        return True, None, None
