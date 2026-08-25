"""
Open-Ended Autonomous Discovery Engine.
Orchestrates Knuth-Bendix Critical Pairs, Subsumption Sieving,
Cayley Finite Model Checking, Novelty Ranking, and Adaptive Reinforcement Loop.
"""
import time
from typing import List, Tuple, Dict, Any, Optional
from core.ast_engine import Node, ASTEngine
from core.cayley_checker import CayleyModelChecker
from core.diagnostic_rules import DiagnosticEngine
from core.event_store import AppendOnlyEventStore
from core.critical_pairs import CriticalPairEngine
from core.subsumption import SubsumptionEngine
from core.conjecture_generator import ConjectureGenerator
from discovery.novelty_scorer import NoveltyScorer
from discovery.adaptive_policy import AdaptiveTacticPolicy
from discovery.cognitive_digest import CognitiveDigestExporter, CognitiveJournalWriter
from prover.agent_prover import AutonomousProver

class OpenEndedDiscoveryEngine:
    """Continuous machine learning loop discovering theorems from scratch."""

    def __init__(
        self,
        base_axioms: List[Tuple[str, Node]],
        event_store: AppendOnlyEventStore,
        journal_path: str,
        digest_path: str,
        symbol_map: Optional[Dict[str, str]] = None,
        max_iterations: int = 100,
        max_prove_evaluations: int = 1500
    ):
        self.base_axioms = list(base_axioms)
        self.active_lemmas: List[Tuple[str, Node]] = list(base_axioms)
        self.event_store = event_store
        self.journal_writer = CognitiveJournalWriter(journal_path)
        self.digest_path = digest_path
        self.symbol_map = symbol_map or {'binary_op': '*', 'identity_element': 'e', 'inverse_op': 'inv'}
        self.max_iterations = max_iterations
        self.max_prove_evaluations = max_prove_evaluations

        self.conjecture_gen = ConjectureGenerator(
            op_sym=self.symbol_map.get('binary_op', '*'),
            id_sym=self.symbol_map.get('identity_element', 'e'),
            inv_sym=self.symbol_map.get('inverse_op', 'inv')
        )
        self.policy = AdaptiveTacticPolicy(learning_rate=0.08, failure_penalty=0.15)
        self.cayley = CayleyModelChecker()
        self.diagnostic = DiagnosticEngine(max_term_size=40)
        self.novelty = NoveltyScorer(
            op_sym=self.symbol_map.get("binary_op", "*"),
            id_sym=self.symbol_map.get("identity", "e"),
            inv_sym=self.symbol_map.get("inverse", "inv")
        )

        self.prover = AutonomousProver(
            base_axioms=self.active_lemmas,
            event_store=self.event_store,
            diagnostic_engine=self.diagnostic,
            cayley_checker=self.cayley,
            max_depth=12,
            max_evaluations=max_prove_evaluations
        )

        # Statistics
        self.discovered_theorems: List[Dict[str, Any]] = []
        self.refuted_count = 0
        self.subsumed_count = 0
        self.dead_end_counts: Dict[str, int] = {}

    def run_discovery_loop(
        self,
        exit_check_callback=None
    ) -> Dict[str, Any]:
        """Runs the open-ended autonomous discovery loop."""
        start_time = time.time()
        print(f"🚀 Launching Open-Ended Autonomous Discovery Engine ({self.max_iterations} Iterations)...")
        print(f"   Initial Knowledge Base: {len(self.base_axioms)} Axioms.")

        try:
            for iteration in range(1, self.max_iterations + 1):
                if exit_check_callback and exit_check_callback():
                    print("🛑 Abort requested. Finalizing state...")
                    break

                # 1. Multi-Source Conjecture Generation (Knuth-Bendix + Grammar + Mutation)
                prioritized_rules = self.policy.prioritize_rules(self.active_lemmas)
                raw_pairs = self.conjecture_gen.generate_all_conjectures(
                    active_rules=prioritized_rules,
                    iteration=iteration,
                    max_total=30
                )
                print(f"   Generated {len(raw_pairs)} candidate conjectures across multi-source pool.")

                clean_candidates: List[Tuple[str, Node]] = []
                for pair_name, candidate_eq in raw_pairs:
                    is_sound, reason, cex = SubsumptionEngine.filter_candidate(
                        candidate_eq,
                        self.active_lemmas,
                        self.cayley
                    )
                    if not is_sound:
                        if reason == "REFUTED_BY_COUNTEREXAMPLE":
                            self.refuted_count += 1
                            self.dead_end_counts["ERR_COUNTEREXAMPLE_REFUTED"] = self.dead_end_counts.get("ERR_COUNTEREXAMPLE_REFUTED", 0) + 1
                            self.policy.record_failure("ConjectureGenerator", "ERR_COUNTEREXAMPLE_REFUTED", candidate_eq)
                        else:
                            self.subsumed_count += 1
                            self.dead_end_counts[reason or "SUBSUMED"] = self.dead_end_counts.get(reason or "SUBSUMED", 0) + 1
                    else:
                        clean_candidates.append((pair_name, candidate_eq))

                print(f"   Retained {len(clean_candidates)} non-subsumed sound conjectures.")

                # 2. Attempt Proofs for Filtered Candidates
                for pair_name, conjecture in clean_candidates:
                    if exit_check_callback and exit_check_callback():
                        break

                    thm_id = f"Discovery_Iter{iteration:02d}_{len(self.discovered_theorems)+1:03d}"
                    conj_repr = ASTEngine.to_string(conjecture)
                    print(f"   ▶ Proving: {thm_id} -> {conj_repr}")

                    is_proven, proof_steps, counterexample = self.prover.prove_conjecture(thm_id, conjecture)

                    if is_proven and proof_steps:
                        novelty_info = self.novelty.evaluate_novelty(
                            conjecture=conjecture,
                            proof_depth=len(proof_steps),
                            axioms_used_count=len(self.base_axioms),
                            known_lemmas_count=len(self.active_lemmas)
                        )

                        is_novel = novelty_info.get("is_anomaly", False)
                        badge = "🌟 [POTENTIAL NOVEL THEOREM]" if is_novel else "✅ [PROVEN LEMMA]"
                        print(f"      {badge} Score: {novelty_info['interestingness_score']} (Steps: {len(proof_steps)})")

                        # Register into knowledge base and prover
                        self.active_lemmas.append((thm_id, conjecture))
                        self.prover.known_lemmas.append((thm_id, conjecture))

                        # Reward successful proof rules
                        self.policy.record_success("EquationalProofSearch", len(proof_steps))

                        # Record to discovery ledger
                        record_entry = {
                            "id": thm_id,
                            "name": pair_name,
                            "formula_repr": conj_repr,
                            "formula_sexpr": ASTEngine.to_sexpr(conjecture),
                            "proof_steps": len(proof_steps),
                            "novelty_score": novelty_info["interestingness_score"],
                            "compression_gain": novelty_info["compression_gain"],
                            "is_novel_anomaly": is_novel,
                            "discovered_at_iteration": iteration
                        }
                        self.discovered_theorems.append(record_entry)

                        self.journal_writer.record_discovery(
                            theorem_name=thm_id,
                            conjecture=conjecture,
                            proof_steps=proof_steps,
                            novelty_metrics=novelty_info,
                            iteration=iteration,
                            is_novel_anomaly=is_novel
                        )

                # Decay Tabu memory and emit periodic digest snapshot
                self.policy.decay_tabu_memory()
                self._save_digest_snapshot(status="RUNNING", elapsed=time.time() - start_time, iterations=iteration)
        finally:
            total_elapsed = time.time() - start_time
            final_digest = self._save_digest_snapshot(status="COMPLETED", elapsed=total_elapsed, iterations=self.max_iterations)

        print("\n" + "=" * 75)
        print(f"🏁 OPEN-ENDED DISCOVERY RUN COMPLETE (Elapsed: {total_elapsed:.2f}s)")
        print(f"   🌟 New Theorems Discovered : {len(self.discovered_theorems)}")
        print(f"   🛡️  Counterexamples Refuted : {self.refuted_count}")
        print(f"   🧹 Subsumed/Trivial Pruned : {self.subsumed_count}")
        print(f"   📚 Total Active Lemmas     : {len(self.active_lemmas)}")
        print(f"   📁 Executive Digest        : {self.digest_path}")
        print(f"   📁 Discovery Journal       : {self.journal_writer.filepath}")
        print("=" * 75)

        return final_digest

    def _save_digest_snapshot(self, status: str, elapsed: float, iterations: int) -> Dict[str, Any]:
        """Saves current state snapshot to discovery_digest.json."""
        top_dead_ends = [
            {"error_code": k, "count": v}
            for k, v in sorted(self.dead_end_counts.items(), key=lambda x: x[1], reverse=True)
        ]

        digest = CognitiveDigestExporter.generate_digest(
            status=status,
            elapsed_seconds=elapsed,
            iterations_run=iterations,
            base_axioms=self.base_axioms,
            discovered_theorems=self.discovered_theorems,
            refuted_conjectures_count=self.refuted_count,
            subsumed_count=self.subsumed_count,
            policy_state=self.policy.export_state_dict(),
            top_dead_ends=top_dead_ends,
            symbol_map=self.symbol_map
        )
        CognitiveDigestExporter.save_digest_to_file(digest, self.digest_path)
        return digest
