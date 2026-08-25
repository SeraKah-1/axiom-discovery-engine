"""
Unit Tests for Diagnostic Rules Engine & Causal Explanations.
"""
import pytest
from core.ast_engine import ASTEngine
from core.diagnostic_rules import DiagnosticEngine, DiagnosticCode

def test_diagnostic_engine_validates_sound_rewrite():
    engine = DiagnosticEngine()
    x = ASTEngine.var('x')
    e = ASTEngine.const('e')
    
    # Rule: e * x = x
    rule = ASTEngine.eq(ASTEngine.op('*', e, x), x)
    
    # Current: e * a
    a = ASTEngine.var('a')
    current = ASTEngine.op('*', e, a)
    proposed = a
    
    res = engine.validate_step(current, proposed, rule, subterm_path=[])
    assert res.is_valid is True
    assert res.code == DiagnosticCode.STEP_VALID
    assert res.causal_chain is not None

def test_diagnostic_engine_catches_invalid_substitution():
    engine = DiagnosticEngine()
    x = ASTEngine.var('x')
    
    # Rule: x * inv(x) = e
    rule = ASTEngine.eq(ASTEngine.op('*', x, ASTEngine.inv(x)), ASTEngine.const('e'))
    
    # Current: a * inv(b) (a != b)
    a, b = ASTEngine.var('a'), ASTEngine.var('b')
    current = ASTEngine.op('*', a, ASTEngine.inv(b))
    proposed = ASTEngine.const('e')
    
    res = engine.validate_step(current, proposed, rule, subterm_path=[])
    assert res.is_valid is False
    assert res.code == DiagnosticCode.ERR_INVALID_SUBSTITUTION
    assert "gagal diunifikasi" in res.causal_chain.claim or "unifikasi" in res.causal_chain.claim

def test_diagnostic_engine_catches_vacuous_tautology():
    engine = DiagnosticEngine()
    x = ASTEngine.var('x')
    rule = ASTEngine.eq(x, x)
    
    a = ASTEngine.var('a')
    res = engine.validate_step(a, a, rule, subterm_path=[])
    assert res.is_valid is False
    assert res.code == DiagnosticCode.ERR_VACUOUS_TAUTOLOGY

def test_diagnostic_engine_catches_loop_cycles():
    engine = DiagnosticEngine()
    x = ASTEngine.var('x')
    e = ASTEngine.const('e')
    rule = ASTEngine.eq(x, ASTEngine.op('*', e, x))
    
    a = ASTEngine.var('a')
    ea = ASTEngine.op('*', e, a)
    
    # Simulate trajectory that already visited 'e * a'
    history = [ASTEngine.to_string(ea)]
    res = engine.validate_step(a, ea, rule, subterm_path=[], proof_trajectory=history)
    assert res.is_valid is False
    assert res.code == DiagnosticCode.ERR_LOOP_DETECTED
