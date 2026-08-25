"""
Unit Tests for Cayley Model Checker (Finite Group Counterexample Refuter).
"""
import pytest
from core.ast_engine import ASTEngine
from core.cayley_checker import CayleyModelChecker, build_symmetric_group_s3, build_klein_four_v4

def test_cayley_model_checker_validates_group_axioms():
    checker = CayleyModelChecker()
    x, y, z = ASTEngine.var('x'), ASTEngine.var('y'), ASTEngine.var('z')
    e = ASTEngine.const('e')
    
    # 1. Associativity: (x * y) * z = x * (y * z)
    assoc = ASTEngine.eq(
        ASTEngine.op('*', ASTEngine.op('*', x, y), z),
        ASTEngine.op('*', x, ASTEngine.op('*', y, z))
    )
    assert checker.find_counterexample(assoc) is None

    # 2. Left Identity: e * x = x
    left_id = ASTEngine.eq(ASTEngine.op('*', e, x), x)
    assert checker.find_counterexample(left_id) is None

    # 3. Left Inverse: inv(x) * x = e
    left_inv = ASTEngine.eq(ASTEngine.op('*', ASTEngine.inv(x), x), e)
    assert checker.find_counterexample(left_inv) is None

def test_cayley_model_checker_refutes_false_commutativity():
    checker = CayleyModelChecker()
    a, b = ASTEngine.var('a'), ASTEngine.var('b')
    
    # False claim: a * b = b * a (False in general groups, refuted by S3)
    false_comm = ASTEngine.eq(ASTEngine.op('*', a, b), ASTEngine.op('*', b, a))
    refutation = checker.find_counterexample(false_comm)
    
    assert refutation is not None
    assert refutation["refuted"] is True
    assert "S3" in refutation["group_name"]
    assert refutation["lhs_evaluated"] != refutation["rhs_evaluated"]

def test_cayley_model_checker_refutes_naive_inverse_distributive():
    checker = CayleyModelChecker()
    a, b = ASTEngine.var('a'), ASTEngine.var('b')
    
    # False claim: (a * b)⁻¹ = a⁻¹ * b⁻¹ (False in non-abelian, true inverse is b⁻¹ * a⁻¹)
    naive_inv = ASTEngine.eq(
        ASTEngine.inv(ASTEngine.op('*', a, b)),
        ASTEngine.op('*', ASTEngine.inv(a), ASTEngine.inv(b))
    )
    refutation = checker.find_counterexample(naive_inv)
    assert refutation is not None
    assert refutation["refuted"] is True
