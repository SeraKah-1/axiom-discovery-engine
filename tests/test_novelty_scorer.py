"""
Unit Tests for Theorem Novelty & Interestingness Scorer.
"""
import pytest
from core.ast_engine import Node, ASTEngine
from discovery.novelty_scorer import NoveltyScorer

def test_novelty_scoring():
    scorer = NoveltyScorer(op_sym='*', id_sym='e', inv_sym='inv')
    x, y = ('var', 'x'), ('var', 'y')
    e = ('const', 'e')
    def op(a, b): return ('op', '*', a, b)
    def inv(a): return ('inv', a)

    # Right identity lemma
    conjecture = ('eq', op(x, e), x)
    metrics = scorer.evaluate_novelty(
        conjecture=conjecture,
        proof_depth=3,
        axioms_used_count=3,
        known_lemmas_count=4
    )

    assert "interestingness_score" in metrics
    assert metrics["interestingness_score"] > 0.0
    assert "compression_gain" in metrics
    assert "rewrite_power" in metrics

def test_kolmogorov_compression_gain():
    scorer = NoveltyScorer()
    x = ('var', 'x')
    e = ('const', 'e')
    conjecture = ('eq', ('op', '*', x, e), x)
    gain = scorer.compute_kolmogorov_compression_gain([], conjecture)
    assert 0.0 <= gain <= 1.0
