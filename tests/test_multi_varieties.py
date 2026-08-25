"""
Unit tests for Multi-Algebraic Domain Generation, Cayley Refutation, and Benchmarks.
"""
import pytest
from core.axiom_generator import ObfuscatedGroupAxiomGenerator
from core.cayley_checker import CayleyModelChecker
from benchmark.ground_truth_suite import GroundTruthSuite

def test_multi_domain_axiom_generation():
    domains = ["group", "robbins", "moufang", "quandle"]
    for dom in domains:
        axiom_set = ObfuscatedGroupAxiomGenerator.generate_domain(dom)
        assert axiom_set.domain == dom
        assert len(axiom_set.axioms) >= 3
        assert len(axiom_set.target_theorems) >= 3

def test_cayley_checker_refutes_multi_domain_traps():
    checker = CayleyModelChecker()

    # 1. Group Fallacy: Universal Commutativity
    group_traps = [t for t in GroundTruthSuite.get_group_benchmarks() if not t.is_true_theorem]
    for trap in group_traps:
        res = checker.check_conjecture(trap.formula)
        assert res is not None
        assert res.get("refuted") is True

    # 2. Quandle Fallacy: Commutative Quandle
    quandle_traps = [t for t in GroundTruthSuite.get_quandle_benchmarks() if not t.is_true_theorem]
    for trap in quandle_traps:
        res = checker.check_conjecture(trap.formula)
        assert res is not None
        assert res.get("refuted") is True
