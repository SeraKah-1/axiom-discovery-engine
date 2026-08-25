"""
Unit & Integration Tests for Open-Ended Autonomous Discovery Engine.
"""
import os
import tempfile
import pytest
from core.axiom_generator import ObfuscatedGroupAxiomGenerator
from core.event_store import AppendOnlyEventStore
from discovery.open_ended_engine import OpenEndedDiscoveryEngine

def test_open_ended_discovery_loop():
    with tempfile.TemporaryDirectory() as tmpdir:
        events_path = os.path.join(tmpdir, "events.jsonl")
        journal_path = os.path.join(tmpdir, "journal.jsonl")
        digest_path = os.path.join(tmpdir, "digest.json")

        event_store = AppendOnlyEventStore(events_path)
        axiom_suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=False)

        engine = OpenEndedDiscoveryEngine(
            base_axioms=axiom_suite.axioms,
            event_store=event_store,
            journal_path=journal_path,
            digest_path=digest_path,
            symbol_map=axiom_suite.symbol_map,
            max_iterations=3,
            max_prove_evaluations=100
        )

        digest = engine.run_discovery_loop()

        assert digest["digest_metadata"]["status"] == "COMPLETED"
        assert digest["digest_metadata"]["soundness_rate"] == "100.0%"
        assert os.path.exists(digest_path)
        assert os.path.exists(journal_path)
        assert os.path.exists(events_path)
        # Verify digest file size is strictly < 50 KB
        assert os.path.getsize(digest_path) < 50 * 1024
