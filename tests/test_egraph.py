"""
Unit tests for E-Graph and Equality Saturation Engine (core/egraph.py).
"""
import pytest
from core.egraph import EGraph, EClass
from core.ast_engine import ASTEngine

def test_egraph_add_terms_and_equivalence():
    egraph = EGraph()
    t1 = ASTEngine.op('*', ASTEngine.var('x'), ASTEngine.const('e'))
    t2 = ASTEngine.var('x')

    id1 = egraph.add_term(t1)
    id2 = egraph.add_term(t2)

    assert not egraph.are_equivalent(t1, t2)

    # Union the two classes
    egraph.union(id1, id2)
    egraph.rebuild()

    assert egraph.are_equivalent(t1, t2)

def test_egraph_congruence_closure():
    # If a == b, then f(a) == f(b)
    egraph = EGraph()
    a = ASTEngine.var('a')
    b = ASTEngine.var('b')
    fa = ASTEngine.inv(a)
    fb = ASTEngine.inv(b)

    id_a = egraph.add_term(a)
    id_b = egraph.add_term(b)
    id_fa = egraph.add_term(fa)
    id_fb = egraph.add_term(fb)

    assert not egraph.are_equivalent(fa, fb)

    # Union a and b
    egraph.union(id_a, id_b)
    egraph.rebuild()

    # Invariant: fa and fb must now be in the same E-Class
    assert egraph.are_equivalent(fa, fb)

def test_egraph_canonical_extraction():
    egraph = EGraph()
    complex_term = ASTEngine.op('*', ASTEngine.op('*', ASTEngine.var('x'), ASTEngine.const('e')), ASTEngine.const('e'))
    simple_term = ASTEngine.var('x')

    id_comp = egraph.add_term(complex_term)
    id_simp = egraph.add_term(simple_term)

    egraph.union(id_comp, id_simp)
    egraph.rebuild()

    extracted = egraph.extract_canonical(id_comp)
    assert extracted == ('var', 'x')
