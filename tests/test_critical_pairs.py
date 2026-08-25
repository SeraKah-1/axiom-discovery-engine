"""
Unit Tests for Knuth-Bendix Critical Pair Superposition Engine.
"""
import pytest
from core.ast_engine import Node, ASTEngine
from core.critical_pairs import CriticalPairEngine

def test_variable_renaming():
    x, y = ('var', 'x'), ('var', 'y')
    term = ('op', '*', x, ('op', '*', y, ('const', 'e')))
    renamed = CriticalPairEngine.rename_vars(term, "r1")
    assert renamed == ('op', '*', ('var', 'x_r1'), ('op', '*', ('var', 'y_r1'), ('const', 'e')))

def test_canonicalize_vars():
    eq = ('eq', ('op', '*', ('var', 'foo'), ('var', 'bar')), ('var', 'foo'))
    canon = CriticalPairEngine.canonicalize_vars(eq)
    assert canon == ('eq', ('op', '*', ('var', 'x'), ('var', 'y')), ('var', 'x'))

def test_mgu_computation():
    x, y = ('var', 'x'), ('var', 'y')
    e = ('const', 'e')
    # Unify x with e
    mgu1 = CriticalPairEngine.compute_mgu(x, e)
    assert mgu1 == {'x': e}

    # Occurs-check failure: x unifies with *(x, y) should fail
    mgu2 = CriticalPairEngine.compute_mgu(x, ('op', '*', x, y))
    assert mgu2 is None

def test_critical_pair_generation():
    x, y, z = ('var', 'x'), ('var', 'y'), ('var', 'z')
    e = ('const', 'e')
    def op(a, b): return ('op', '*', a, b)
    def inv(a): return ('inv', a)

    # Rule 1: Assoc ((x * y) * z) -> (x * (y * z))
    rule1 = ('Assoc', ('eq', op(op(x, y), z), op(x, op(y, z))))
    # Rule 2: Left_Inv (inv(x) * x) -> e
    rule2 = ('Left_Inv', ('eq', op(inv(x), x), e))
    # Rule 3: Left_Id (e * x) -> x
    rule3 = ('Left_Id', ('eq', op(e, x), x))

    rules = [rule1, rule2, rule3]
    pairs = CriticalPairEngine.generate_critical_pairs(rules, max_pairs=10)
    assert len(pairs) > 0
    # Every candidate must be an equation
    for name, cand in pairs:
        assert cand[0] == 'eq'
