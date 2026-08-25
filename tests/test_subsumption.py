"""
Unit Tests for Subsumption & Triviality Sieve Engine.
"""
import pytest
from core.ast_engine import Node, ASTEngine
from core.cayley_checker import CayleyModelChecker
from core.subsumption import SubsumptionEngine

def test_reflexive_tautology_detection():
    x = ('var', 'x')
    eq_tautology = ('eq', x, x)
    assert SubsumptionEngine.is_syntactic_tautology(eq_tautology) is True

    y = ('var', 'y')
    eq_valid = ('eq', x, y)
    assert SubsumptionEngine.is_syntactic_tautology(eq_valid) is False

def test_subsumption_matching():
    x, y, z = ('var', 'x'), ('var', 'y'), ('var', 'z')
    e = ('const', 'e')
    def op(a, b): return ('op', '*', a, b)

    # General: x * e = x
    general_eq = ('eq', op(x, e), x)
    # Specific: (y * z) * e = (y * z)
    specific_eq = ('eq', op(op(y, z), e), op(y, z))

    assert SubsumptionEngine.subsumes(general_eq, specific_eq) is True
    assert SubsumptionEngine.subsumes(specific_eq, general_eq) is False

def test_four_layer_filter():
    checker = CayleyModelChecker()
    x, y = ('var', 'x'), ('var', 'y')
    e = ('const', 'e')
    def op(a, b): return ('op', '*', a, b)

    known = [("Left_Id", ('eq', op(e, x), x))]

    # 1. Reflexive tautology should be rejected
    ok1, reason1, _ = SubsumptionEngine.filter_candidate(('eq', x, x), known, checker)
    assert ok1 is False
    assert reason1 == "VACUOUS_TAUTOLOGY"

    # 2. Non-abelian fallacy trap (x * y = y * x) must be refuted by S3
    ok2, reason2, cex = SubsumptionEngine.filter_candidate(('eq', op(x, y), op(y, x)), known, checker)
    assert ok2 is False
    assert reason2 == "REFUTED_BY_COUNTEREXAMPLE"
    assert cex is not None
    assert cex["group_name"].startswith("SymmetricGroup_S3")
