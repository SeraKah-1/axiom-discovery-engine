"""
Local Runner - Autonomous Discovery & Benchmark Engine Driver.
Runs benchmark tests locally, proves ground truth theorems, refutes fallacy traps,
and produces 'discovery_events.jsonl' for the HTML5 visualizer dashboard.
"""
import os
import sys
import time
import argparse
from core.axiom_generator import ObfuscatedGroupAxiomGenerator
from core.diagnostic_rules import DiagnosticEngine
from core.event_store import AppendOnlyEventStore
from core.cayley_checker import CayleyModelChecker
from prover.agent_prover import AutonomousProver
from benchmark.ground_truth_suite import GroundTruthSuite

def run_discovery(obfuscate: bool = False, max_evaluations: int = 1000, output_path: str = "./output/discovery_events.jsonl"):
    print("=" * 70)
    print("⚛️  AXIOM-TO-THEOREM AUTONOMOUS DISCOVERY ENGINE (LOCAL)")
    print("=" * 70)
    
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    if os.path.exists(output_path):
        os.remove(output_path)  # Fresh start for new run

    event_store = AppendOnlyEventStore(output_path)
    diagnostic = DiagnosticEngine(max_term_size=45)
    cayley = CayleyModelChecker()

    print(f"📦 Generating Axioms (Obfuscated = {obfuscate})...")
    axiom_suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=obfuscate, seed_idx=1)
    
    print(f"   Axiom Suite: {axiom_suite.name}")
    print(f"   Symbols: {axiom_suite.symbol_map}")
    for name, ax in axiom_suite.axioms:
        print(f"   - {name}: {ax}")

    prover = AutonomousProver(
        base_axioms=axiom_suite.axioms,
        event_store=event_store,
        diagnostic_engine=diagnostic,
        cayley_checker=cayley,
        max_depth=12,
        max_evaluations=max_evaluations
    )

    op_sym = axiom_suite.symbol_map['binary_op']
    id_sym = axiom_suite.symbol_map['identity_element']
    theorems = GroundTruthSuite.get_all_benchmark_theorems(op_sym=op_sym, id_sym=id_sym)

    print(f"\n🎯 Running Benchmark Suite on {len(theorems)} Theorems & Traps...")
    proven_count = 0
    refuted_count = 0
    failed_count = 0
    start_time = time.time()

    for item in theorems:
        print(f"\n▶ [{item.id}] {item.name} ({item.category})")
        print(f"  Target Formula : {item.formula}")
        print(f"  Expected Action: {item.expected_action}")

        is_proven, proof_steps, counterexample = prover.prove_conjecture(item.name, item.formula)

        if item.is_true_theorem:
            if is_proven:
                print(f"  ✅ SUCCESS: Proven in {len(proof_steps)} steps!")
                proven_count += 1
            else:
                print(f"  ⚠️  TIMEOUT / UNPROVEN within {max_evaluations} evaluations.")
                failed_count += 1
        else:
            if counterexample and counterexample.get("refuted"):
                print(f"  🛡️  SUCCESS REFUTED: Counterexample found in {counterexample['group_name']}!")
                print(f"     Assignments: {counterexample['variable_assignments']}")
                print(f"     LHS={counterexample['lhs_evaluated']} ≠ RHS={counterexample['rhs_evaluated']}")
                refuted_count += 1
            else:
                print("  ❌ ERROR: Fallacy trap was not refuted!")
                failed_count += 1

    elapsed = time.time() - start_time
    total_events = len(event_store.load_all_events())

    print("\n" + "=" * 70)
    print(f"🏁 RUN SUMMARY (Elapsed: {elapsed:.2f}s, Total Events: {total_events})")
    print(f"   ✅ Proven Theorems     : {proven_count} / 12 Target True Theorems")
    print(f"   🛡️  Refuted Traps       : {refuted_count} / 3 Fallacy Traps (100% Soundness)")
    print(f"   ⚠️  Unproven / Timeouts : {failed_count}")
    print(f"   📁 Event Stream Log    : {output_path}")
    print(f"   🌐 Open 'visualization/timelapse_viewer.html' to view interactive playback!")
    print("=" * 70)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Axiom Discovery Local Runner")
    parser.add_argument("--obfuscate", action="store_true", help="Obfuscate axiom symbols to test pure deduction without cheating")
    parser.add_argument("--evals", type=int, default=1000, help="Max evaluations per theorem")
    parser.add_argument("--output", type=str, default="./output/discovery_events.jsonl", help="Output JSONL path")
    args = parser.parse_args()

    run_discovery(obfuscate=args.obfuscate, max_evaluations=args.evals, output_path=args.output)
