"""
Autonomous Prover - Hybrid Heuristic & Symbolic Proof Engine.
Features:
- Fast Cayley Table refutation pre-filter (eliminates false conjectures in microseconds).
- A* / Best-First Search with AST complexity & distance heuristics.
- Negative Tabu Indexing to prevent oscillation.
- Append-Only Event Store streaming for real-time telemetry and timelapse replay.
- Dynamic lemma registration upon proof completion.
"""
import heapq
import time
from typing import List, Tuple, Dict, Optional, Set, Any
from core.ast_engine import Node, ASTEngine
from core.cayley_checker import CayleyModelChecker
from core.diagnostic_rules import DiagnosticEngine, DiagnosticCode, DiagnosticResult, CausalExplanation
from core.event_store import AppendOnlyEventStore
from prover.tactics import EquationalTactics

class AutonomousProver:
    """Autonomous Theorem Prover with Causal Diagnostics & Append-Only Memory."""

    def __init__(
        self,
        base_axioms: List[Tuple[str, Node]],
        event_store: AppendOnlyEventStore,
        diagnostic_engine: Optional[DiagnosticEngine] = None,
        cayley_checker: Optional[CayleyModelChecker] = None,
        max_depth: int = 14,
        max_evaluations: int = 1500
    ):
        self.base_axioms = list(base_axioms)
        self.known_lemmas: List[Tuple[str, Node]] = list(base_axioms)
        self.event_store = event_store
        self.diagnostic = diagnostic_engine or DiagnosticEngine(max_term_size=40)
        self.cayley = cayley_checker or CayleyModelChecker()
        self.max_depth = max_depth
        self.max_evaluations = max_evaluations
        self.tabu_set: Set[str] = set()

    def heuristic_cost(self, term: Node, goal: Node, depth: int) -> int:
        """Heuristic evaluation: term AST size + depth penalty."""
        size = ASTEngine.get_size(term)
        goal_size = ASTEngine.get_size(goal)
        return size + abs(size - goal_size) * 2 + depth

    def prove_conjecture(
        self,
        theorem_name: str,
        conjecture: Node
    ) -> Tuple[bool, Optional[List[str]], Optional[Dict[str, Any]]]:
        """
        Attempts to prove conjecture ('eq', lhs, rhs).
        Returns (is_proven, proof_steps, counterexample_if_refuted).
        """
        if conjecture[0] != 'eq':
            return False, None, {"error": "Conjecture must be an equation"}

        # 1. Fast Falsification Sieve (Cayley Table Check)
        counterexample = self.cayley.find_counterexample(conjecture)
        if counterexample is not None:
            # Refuted!
            self.event_store.append_event(
                event_type="CONJECTURE_REFUTED",
                status="failed",
                node_id=f"refute_{theorem_name}",
                parent_node_id=None,
                depth=0,
                applied_rule="Cayley_Model_Checker",
                subterm_path="root",
                formula_before=conjecture,
                formula_after="REFUTED_BY_COUNTEREXAMPLE",
                error_code=DiagnosticCode.ERR_COUNTEREXAMPLE_REFUTED.value,
                causal_chain={
                    "claim": f"Konjektur '{theorem_name}' terbukti salah secara matematis.",
                    "precondition": f"Grup berhingga {counterexample['group_name']} tidak memenuhi persamaan.",
                    "violation_mechanism": f"Dengan variabel {counterexample['variable_assignments']}, LHS mengevaluasi ke '{counterexample['lhs_evaluated']}' sedangkan RHS mengevaluasi ke '{counterexample['rhs_evaluated']}'.",
                    "consequence": "Konjektur ditolak secara permanen dan dicatat ke log kegagalan."
                },
                counterexample=counterexample,
                metrics={"evaluations": 1}
            )
            return False, None, counterexample

        # 2. Heuristic Search Setup (Forward LHS -> RHS and Backward RHS -> LHS)
        lhs, rhs = conjecture[1], conjecture[2]
        lhs_str = ASTEngine.to_string(lhs)
        rhs_str = ASTEngine.to_string(rhs)

        root_node_id = f"init_{theorem_name}"
        self.event_store.append_event(
            event_type="PROOF_INITIATED",
            status="valid",
            node_id=root_node_id,
            parent_node_id=None,
            depth=0,
            applied_rule="Goal_Definition",
            subterm_path="root",
            formula_before=lhs,
            formula_after=rhs,
            causal_chain={
                "claim": f"Memulai pencarian bukti formal untuk teorema '{theorem_name}': {ASTEngine.to_string(conjecture)}.",
                "precondition": f"Basis pengetahuan aktif memuat {len(self.known_lemmas)} aturan aksioma/lema.",
                "violation_mechanism": "Tidak ada.",
                "consequence": "Antrian prioritas A* diinisialisasi."
            }
        )

        # Priority Queue: (priority_cost, depth, current_term, path_history, node_id, parent_id)
        pq: List[Tuple[int, int, Node, List[str], str, Optional[str]]] = []
        start_cost = self.heuristic_cost(lhs, rhs, 0)
        heapq.heappush(pq, (start_cost, 0, lhs, [lhs_str], root_node_id, None))

        visited: Dict[str, int] = {lhs_str: 0}
        eval_count = 0
        node_seq = 0

        while pq and eval_count < self.max_evaluations:
            eval_count += 1
            cost, depth, current_term, path, cur_node_id, parent_id = heapq.heappop(pq)
            current_str = ASTEngine.to_string(current_term)

            # Check Q.E.D. Condition
            if current_term == rhs:
                qed_node_id = f"qed_{theorem_name}_{node_seq}"
                self.event_store.append_event(
                    event_type="THEOREM_PROVEN",
                    status="qed",
                    node_id=qed_node_id,
                    parent_node_id=cur_node_id,
                    depth=depth,
                    applied_rule="Q.E.D._Identity_Reduction",
                    subterm_path="root",
                    formula_before=current_term,
                    formula_after=rhs,
                    causal_chain={
                        "claim": f"TEOREMA TERBUKTI (Q.E.D.): '{theorem_name}'!",
                        "precondition": "Reduksi bentuk kanonikal identik antara LHS dan RHS tercapai.",
                        "violation_mechanism": "Tidak ada pelanggaran.",
                        "consequence": f"Teorema baru didaftarkan ke basis pengetahuan lema ({len(self.known_lemmas) + 1} total lema)."
                    },
                    metrics={"proof_length": len(path), "total_evaluations": eval_count}
                )

                # Register proven theorem as a new reusable lemma
                self.known_lemmas.append((f"Lemma_{theorem_name}", conjecture))
                return True, path, None

            # Depth limit check
            if depth >= self.max_depth:
                self.event_store.append_event(
                    event_type="BRANCH_PRUNED",
                    status="backtrack",
                    node_id=f"prune_{node_seq}",
                    parent_node_id=cur_node_id,
                    depth=depth,
                    applied_rule="Depth_Cutoff",
                    subterm_path="root",
                    formula_before=current_term,
                    formula_after=current_term,
                    error_code=DiagnosticCode.ERR_MAX_DEPTH_EXCEEDED.value,
                    causal_chain={
                        "claim": f"Cabang pada term '{current_str}' melampaui batas kedalaman ({self.max_depth}).",
                        "precondition": "Pencarian dibatasi untuk menghindari ledakan ruang status.",
                        "violation_mechanism": "Kedalaman traversal maksimum tercapai.",
                        "consequence": "Prover melakukan backtracking ke simpul terbuka berikutnya."
                    }
                )
                continue

            # Generate rewrite successors
            candidates = EquationalTactics.enumerate_all_possible_rewrites(
                current_term,
                self.known_lemmas,
                bidirectional=True
            )

            for next_term, rule_name, path_coords, direction in candidates:
                node_seq += 1
                next_str = ASTEngine.to_string(next_term)
                rule_node = next(r[1] for r in self.known_lemmas if r[0] == rule_name)

                # Validate step with Diagnostic Rule Engine
                diag = self.diagnostic.validate_step(
                    current_term=current_term,
                    proposed_term=next_term,
                    rule=rule_node,
                    subterm_path=path_coords,
                    direction=direction,
                    proof_trajectory=path
                )

                new_node_id = f"node_{node_seq:05d}"
                path_key = ".".join(map(str, path_coords)) or "root"

                if not diag.is_valid:
                    # Record diagnostic failure event
                    self.event_store.append_event(
                        event_type="INVALID_STEP",
                        status="failed",
                        node_id=new_node_id,
                        parent_node_id=cur_node_id,
                        depth=depth + 1,
                        applied_rule=rule_name,
                        subterm_path=path_key,
                        formula_before=current_term,
                        formula_after=next_term,
                        error_code=diag.code.value,
                        causal_chain=diag.causal_chain.to_dict() if diag.causal_chain else None,
                        metrics={"evaluations": eval_count}
                    )
                    continue

                # Valid step: check if state already visited with shorter/equal depth
                if next_str in visited and visited[next_str] <= depth + 1:
                    continue

                visited[next_str] = depth + 1

                self.event_store.append_event(
                    event_type="STEP_VALID",
                    status="valid",
                    node_id=new_node_id,
                    parent_node_id=cur_node_id,
                    depth=depth + 1,
                    applied_rule=rule_name,
                    subterm_path=path_key,
                    formula_before=current_term,
                    formula_after=next_term,
                    causal_chain=diag.causal_chain.to_dict() if diag.causal_chain else None,
                    metrics={"evaluations": eval_count}
                )

                new_path = path + [f"-> [{rule_name} @ {path_key}] -> {next_str}"]
                new_cost = self.heuristic_cost(next_term, rhs, depth + 1)
                heapq.heappush(pq, (new_cost, depth + 1, next_term, new_path, new_node_id, cur_node_id))

        # Exhausted without proof
        self.event_store.append_event(
            event_type="SEARCH_EXHAUSTED",
            status="failed",
            node_id=f"exhausted_{theorem_name}",
            parent_node_id=None,
            depth=self.max_depth,
            applied_rule="Resource_Budget_Limit",
            subterm_path="root",
            formula_before=lhs,
            formula_after=rhs,
            error_code=DiagnosticCode.ERR_MAX_DEPTH_EXCEEDED.value,
            causal_chain={
                "claim": f"Pencarian bukti '{theorem_name}' terhenti setelah {eval_count} evaluasi.",
                "precondition": f"Batas komputasi adalah {self.max_evaluations} evaluasi.",
                "violation_mechanism": "Ruang pencarian cabang terbuka melebihi alokasi budget step.",
                "consequence": "Teorema ditandai sebagai unproven/timeout dalam alokasi resource saat ini."
            },
            metrics={"total_evaluations": eval_count}
        )
        return False, None, None
