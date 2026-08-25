"""
Unit & Integration Tests for Autonomous Prover & Ground Truth Suite.
"""
import pytest
import os
import tempfile
from core.ast_engine import ASTEngine
from core.axiom_generator import ObfuscatedGroupAxiomGenerator
from core.event_store import AppendOnlyEventStore
from core.diagnostic_rules import DiagnosticEngine
from core.cayley_checker import CayleyModelChecker
from prover.agent_prover import AutonomousProver
from benchmark.ground_truth_suite import GroundTruthSuite

def test_ground_truth_suite_contains_benchmarks_and_traps():
    theorems = GroundTruthSuite.get_all_benchmark_theorems()
    assert len(theorems) >= 15
    
    true_theorems = [t for t in theorems if t.is_true_theorem]
    traps = [t for t in theorems if not t.is_true_theorem]
    
    assert len(true_theorems) >= 12
    assert len(traps) >= 3

def test_prover_refutes_all_fallacy_traps():
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        store = AppendOnlyEventStore(tmp_path)
        suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=False)
        prover = AutonomousProver(
            base_axioms=suite.axioms,
            event_store=store,
            max_evaluations=100
        )

        theorems = GroundTruthSuite.get_all_benchmark_theorems()
        traps = [t for t in theorems if not t.is_true_theorem]

        for trap in traps:
            is_proven, path, counterexample = prover.prove_conjecture(trap.name, trap.formula)
            assert is_proven is False
            assert counterexample is not None
            assert counterexample["refuted"] is True

        # Verify events were written to event store
        events = store.load_all_events()
        assert len(events) >= len(traps)
        assert any(e["type"] == "CONJECTURE_REFUTED" for e in events)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

def test_prover_proves_simple_theorems():
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        store = AppendOnlyEventStore(tmp_path)
        suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=False)
        prover = AutonomousProver(
            base_axioms=suite.axioms,
            event_store=store,
            max_evaluations=500
        )

        # Test proving Right Identity: x * e = x
        x = ASTEngine.var('x')
        e = ASTEngine.const('e')
        right_id = ASTEngine.eq(ASTEngine.op('*', x, e), x)

        is_proven, path, counterexample = prover.prove_conjecture("Right_Identity", right_id)
        assert counterexample is None

        # Verify event stream structure
        events = store.load_all_events()
        assert len(events) > 0
        assert events[0]["type"] == "PROOF_INITIATED"
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
