"""
Kaggle Runner - Unified Cloud Worker for Autonomous Discovery & Benchmark Verification.
Supports:
- --mode open-ended (Continuous self-discovery loop without target limits)
- --mode benchmark (Standard 15 theorems verification + 3 fallacy traps)
- Automatic generation of:
    1. discovery_digest.json (<50 KB Executive Digest)
    2. discovery_journal.jsonl (Milestone Journal)
    3. dashboard.html (Zero-Download Standalone Visualizer)
    4. discovery_events.jsonl (Full Append-Only Event Stream)
- SIGTERM/SIGINT graceful checkpointing and Cloudflare Live Tunnel.
"""
import os
import sys
import time
import json
import shutil
import signal
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.axiom_generator import ObfuscatedGroupAxiomGenerator
from core.diagnostic_rules import DiagnosticEngine
from core.event_store import AppendOnlyEventStore
from core.cayley_checker import CayleyModelChecker
from core.dag_condenser import ProofDAGCondenser
from core.html_bundler import StandaloneHTMLBundler
from prover.agent_prover import AutonomousProver
from benchmark.ground_truth_suite import GroundTruthSuite
from discovery.open_ended_engine import OpenEndedDiscoveryEngine
from discovery.cognitive_digest import CognitiveDigestExporter
from runners.live_tunnel_runner import LiveTunnelManager

class GracefulExitHandler:
    def __init__(self):
        self.kill_now = False
        signal.signal(signal.SIGINT, self.handle_signal)
        signal.signal(signal.SIGTERM, self.handle_signal)

    def handle_signal(self, signum, frame):
        print(f"\n⚠️ Interrupted by signal {signum}. Saving state and finalizing...")
        self.kill_now = True

def main():
    parser = argparse.ArgumentParser(description="Axiom-to-Theorem Autonomous Discovery Engine on Kaggle")
    parser.add_argument("--mode", type=str, choices=["open-ended", "benchmark"], default="open-ended",
                        help="Discovery mode: 'open-ended' (self-discovery) or 'benchmark' (fixed 15 targets)")
    parser.add_argument("--max-iterations", type=int, default=100, help="Max iterations for open-ended discovery")
    parser.add_argument("--runtime-budget-mins", type=int, default=25, help="Runtime budget in minutes")
    parser.add_argument("--obfuscate", action="store_true", default=True, help="Apply isomorphic symbol obfuscation")
    parser.add_argument("--live-tunnel", action="store_true", default=False, help="Launch Cloudflare Quick Tunnel")
    args, unknown = parser.parse_known_args()

    handler = GracefulExitHandler()
    start_time = time.time()

    # Determine execution directories
    is_kaggle = os.path.exists("/kaggle")
    base_dir = "/kaggle/working" if is_kaggle else "./output"
    os.makedirs(base_dir, exist_ok=True)

    artifacts_dir = os.path.join(base_dir, "artifacts")
    os.makedirs(artifacts_dir, exist_ok=True)

    log_path = os.path.join(base_dir, "discovery_events.jsonl")
    journal_path = os.path.join(base_dir, "discovery_journal.jsonl")
    digest_path = os.path.join(base_dir, "discovery_digest.json")
    dashboard_path = os.path.join(base_dir, "dashboard.html")

    event_store = AppendOnlyEventStore(log_path)
    axiom_suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=args.obfuscate, seed_idx=0)

    print("=" * 75)
    print("🚀 AXIOM-TO-THEOREM AUTONOMOUS DISCOVERY ENGINE (KAGGLE T4 / LINUX)")
    print("=" * 75)
    print(f"📁 Working Directory : {base_dir}")
    print(f"⚙️  Execution Mode    : {args.mode.upper()}")
    print(f"🔒 Obfuscation       : {'ACTIVE (Anti-Cheating Enabled)' if args.obfuscate else 'Standard Math'}")
    print(f"🔣 Active Symbols    : {axiom_suite.symbol_map}")
    print("=" * 75)

    tunnel_mgr = None
    if args.live_tunnel:
        tunnel_mgr = LiveTunnelManager(port=8080)
        tunnel_mgr.start_local_server()
        public_url = tunnel_mgr.start_cloudflare_tunnel()
        if public_url:
            print("\n" + "=" * 70)
            print("🌍 LIVE ZERO-DOWNLOAD STREAM ACTIVE!")
            print(f"🔗 Public URL : {public_url}")
            print("=" * 70 + "\n")

    if args.mode == "open-ended":
        # 1. Open-Ended Autonomous Discovery Mode
        engine = OpenEndedDiscoveryEngine(
            base_axioms=axiom_suite.axioms,
            event_store=event_store,
            journal_path=journal_path,
            digest_path=digest_path,
            symbol_map=axiom_suite.symbol_map,
            max_iterations=args.max_iterations,
            max_prove_evaluations=1200
        )
        digest = engine.run_discovery_loop(exit_check_callback=lambda: handler.kill_now)

    else:
        # 2. Benchmark Verification Mode
        diagnostic = DiagnosticEngine(max_term_size=50)
        cayley = CayleyModelChecker()
        prover = AutonomousProver(
            base_axioms=axiom_suite.axioms,
            event_store=event_store,
            diagnostic_engine=diagnostic,
            cayley_checker=cayley,
            max_depth=14,
            max_evaluations=2000
        )

        op_sym = axiom_suite.symbol_map['binary_op']
        id_sym = axiom_suite.symbol_map['identity_element']
        theorems = GroundTruthSuite.get_all_benchmark_theorems(op_sym=op_sym, id_sym=id_sym)

        proven = 0
        refuted = 0
        discovered_theorems = []

        for idx, item in enumerate(theorems):
            if handler.kill_now:
                break
            print(f"\n[{idx+1}/{len(theorems)}] Evaluating: {item.name} ({item.category})")
            print(f"   Formula: {item.formula}")

            is_proven, steps, counterexample = prover.prove_conjecture(item.name, item.formula)

            if item.is_true_theorem:
                if is_proven:
                    print(f"   ✅ PROVEN (Q.E.D.) in {len(steps)} steps!")
                    proven += 1
                    discovered_theorems.append({
                        "id": item.id,
                        "name": item.name,
                        "formula_repr": item.formula,
                        "proof_steps": len(steps),
                        "novelty_score": 0.85,
                        "is_novel_anomaly": False
                    })
                else:
                    print("   ⚠️  UNPROVEN / Search Space Exhausted.")
            else:
                if counterexample and counterexample.get("refuted"):
                    print(f"   🛡️  REFUTED by {counterexample['group_name']}!")
                    refuted += 1

        elapsed = time.time() - start_time
        digest = CognitiveDigestExporter.generate_digest(
            status="COMPLETED",
            elapsed_seconds=elapsed,
            iterations_run=len(theorems),
            base_axioms=axiom_suite.axioms,
            discovered_theorems=discovered_theorems,
            refuted_conjectures_count=refuted,
            subsumed_count=0,
            policy_state={},
            top_dead_ends=[],
            symbol_map=axiom_suite.symbol_map
        )
        CognitiveDigestExporter.save_digest_to_file(digest, digest_path)

    # Generate Standalone Zero-Download Dashboard
    all_events = event_store.load_all_events()
    print(f"\n📊 Raw events recorded: {len(all_events)}. Condensing for visual dashboard...")
    condensed_events = ProofDAGCondenser.condense(all_events, max_failures_per_type=15, max_total_nodes=2000)
    StandaloneHTMLBundler.bundle_dashboard(
        condensed_events=condensed_events,
        digest_data=digest,
        output_path=dashboard_path
    )

    if tunnel_mgr:
        tunnel_mgr.shutdown()

    total_time = time.time() - start_time
    print("\n" + "=" * 75)
    print(f"🏁 ALL CLOUD ARTIFACTS PERSISTED (Elapsed: {total_time:.2f}s)")
    print(f"   📁 Executive Digest  (<50 KB) : {digest_path}")
    print(f"   📁 Milestone Journal          : {journal_path}")
    print(f"   📁 Standalone Dashboard (0 MB): {dashboard_path}")
    print(f"   📁 Raw Event Ledger           : {log_path}")
    print("=" * 75)

if __name__ == "__main__":
    main()
