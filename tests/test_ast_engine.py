"""
Unit Tests for AST Engine (Parsing, Unification, Substitution, Formatting).
"""
import pytest
from core.ast_engine import ASTEngine, Node

def test_ast_construction_and_formatting():
    # Build (x * y) * z
    x, y, z = ASTEngine.var('x'), ASTEngine.var('y'), ASTEngine.var('z')
    xy = ASTEngine.op('*', x, y)
    xyz = ASTEngine.op('*', xy, z)
    
    assert ASTEngine.to_string(xyz, unicode_symbols=False) == "(x * y) * z"
    assert ASTEngine.to_sexpr(xyz) == "(* (* x y) z)"

def test_sexpr_parsing_roundtrip():
    sexpr_str = "(= (* e x) x)"
    ast = ASTEngine.parse_sexpr(sexpr_str)
    assert ast[0] == 'eq'
    assert ast[1] == ('op', '*', ('const', 'e'), ('var', 'x'))
    assert ast[2] == ('var', 'x')
    assert ASTEngine.to_sexpr(ast) == sexpr_str

def test_first_order_unification():
    # Pattern: x * inv(x)
    x = ASTEngine.var('x')
    pattern = ASTEngine.op('*', x, ASTEngine.inv(x))
    
    # Target: (a * b) * inv(a * b)
    a, b = ASTEngine.var('a'), ASTEngine.var('b')
    ab = ASTEngine.op('*', a, b)
    target = ASTEngine.op('*', ab, ASTEngine.inv(ab))
    
    subst = ASTEngine.unify(pattern, target)
    assert subst is not None
    assert subst['x'] == ab

def test_unification_failure_on_inconsistent_binding():
    # Pattern: x * x
    x = ASTEngine.var('x')
    pattern = ASTEngine.op('*', x, x)
    
    # Target: a * b (different variables for x)
    a, b = ASTEngine.var('a'), ASTEngine.var('b')
    target = ASTEngine.op('*', a, b)
    
    subst = ASTEngine.unify(pattern, target)
    assert subst is None  # Should fail because x cannot bind to both 'a' and 'b'

def test_subterm_navigation_and_replacement():
    # Root: (a * b) * (c * d)
    a, b, c, d = ASTEngine.var('a'), ASTEngine.var('b'), ASTEngine.var('c'), ASTEngine.var('d')
    ab = ASTEngine.op('*', a, b)
    cd = ASTEngine.op('*', c, d)
    root = ASTEngine.op('*', ab, cd)
    
    # Subterm at [0] is ab, at [1] is cd, at [1, 0] is c
    subterm_c = ASTEngine.get_subterm_at_path(root, [1, 0])
    assert subterm_c == c
    
    # Replace 'c' with 'e'
    e = ASTEngine.const('e')
    new_root = ASTEngine.replace_subterm_at_path(root, [1, 0], e)
    expected = ASTEngine.op('*', ab, ASTEngine.op('*', e, d))
    assert new_root == expected
