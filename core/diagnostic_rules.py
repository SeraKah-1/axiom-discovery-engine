"""
Diagnostic Rules - Deterministic Error Taxonomy & Causal Explanation Engine.
Categorizes algebraic violations, generates First-Principles Causal Explanations,
and prevents invalid deduction loops without depending on external LLM prompts.
"""
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from core.ast_engine import Node, ASTEngine

class DiagnosticCode(str, Enum):
    # SUCCESS / PROGRESS CODES
    STEP_VALID = "STEP_VALID"
    THEOREM_PROVED = "THEOREM_PROVED"
    NEW_LEMMA_DISCOVERED = "NEW_LEMMA_DISCOVERED"

    # SYNTACTIC & STRUCTURAL ERRORS
    ERR_MALFORMED_AST = "ERR_MALFORMED_AST"
    ERR_UNBOUND_VARIABLE = "ERR_UNBOUND_VARIABLE"
    ERR_ARITY_MISMATCH = "ERR_ARITY_MISMATCH"

    # EQUATIONAL LOGIC & UNIFICATION VIOLATIONS
    ERR_INVALID_SUBSTITUTION = "ERR_INVALID_SUBSTITUTION"
    ERR_UNIFICATION_FAILED = "ERR_UNIFICATION_FAILED"
    ERR_NON_EQUIVALENT_STEP = "ERR_NON_EQUIVALENT_STEP"
    ERR_COUNTEREXAMPLE_REFUTED = "ERR_COUNTEREXAMPLE_REFUTED"

    # GRAPH TOPOLOGY & LOOP TRAPS
    ERR_CIRCULAR_REASONING = "ERR_CIRCULAR_REASONING"
    ERR_LOOP_DETECTED = "ERR_LOOP_DETECTED"
    ERR_VACUOUS_TAUTOLOGY = "ERR_VACUOUS_TAUTOLOGY"
    ERR_TERM_SIZE_EXPLOSION = "ERR_TERM_SIZE_EXPLOSION"
    ERR_MAX_DEPTH_EXCEEDED = "ERR_MAX_DEPTH_EXCEEDED"

@dataclass
class CausalExplanation:
    claim: str
    precondition: str
    violation_mechanism: str
    consequence: str

    def to_dict(self) -> Dict[str, str]:
        return {
            "claim": self.claim,
            "precondition": self.precondition,
            "violation_mechanism": self.violation_mechanism,
            "consequence": self.consequence
        }

@dataclass
class DiagnosticResult:
    is_valid: bool
    code: DiagnosticCode
    message: str
    causal_chain: Optional[CausalExplanation] = None
    counterexample: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

class DiagnosticEngine:
    """Deterministic validation and error diagnosis for term rewriting."""

    def __init__(self, max_term_size: int = 45, max_depth: int = 15):
        self.max_term_size = max_term_size
        self.max_depth = max_depth

    def validate_step(
        self,
        current_term: Node,
        proposed_term: Node,
        rule: Node,
        subterm_path: List[int],
        direction: str = "FORWARD",  # FORWARD (lhs -> rhs) or BACKWARD (rhs -> lhs)
        proof_trajectory: Optional[List[str]] = None
    ) -> DiagnosticResult:
        """
        Deterministically verifies if transforming current_term at subterm_path
        into proposed_term using rule is mathematically sound.
        """
        if proof_trajectory is None:
            proof_trajectory = []

        # 1. Check Term Size Explosion
        term_size = ASTEngine.get_size(proposed_term)
        if term_size > self.max_term_size:
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_TERM_SIZE_EXPLOSION,
                message=f"Proposed term size ({term_size}) exceeds safety limit ({self.max_term_size}).",
                causal_chain=CausalExplanation(
                    claim=f"Transformasi menghasilkan ekspresi dengan ukuran {term_size} simpul AST.",
                    precondition=f"Batas ukuran simpul aman adalah {self.max_term_size}.",
                    violation_mechanism="Ekspansi berulang tanpa reduksi memicu ledakan kombinatorial memori.",
                    consequence="Cabang dipangkas (pruned) untuk mencegah out-of-memory."
                ),
                metadata={"size": term_size, "limit": self.max_term_size}
            )

        # 2. Check Vacuous Tautology (t -> t)
        if current_term == proposed_term:
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_VACUOUS_TAUTOLOGY,
                message="Step results in the exact same term (identity transition).",
                causal_chain=CausalExplanation(
                    claim="Transformasi tidak mengubah bentuk ekspresi (t → t).",
                    precondition="Langkah pembuktian harus memajukan penyederhanaan atau ekspansi target.",
                    violation_mechanism="Aplikasi aturan menghasilkan bentuk identik tanpa modifikasi AST.",
                    consequence="Langkah dibuang karena bersifat redundan / tautologi mandul."
                )
            )

        # 3. Check Cycle / Loop Traps
        proposed_str = ASTEngine.to_string(proposed_term)
        if proposed_str in proof_trajectory:
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_LOOP_DETECTED,
                message="Proposed term was already visited in the active proof branch.",
                causal_chain=CausalExplanation(
                    claim=f"Term '{proposed_str}' telah dikunjungi sebelumnya pada trajektori ini.",
                    precondition="Setiap langkah pembuktian harus mengeksplorasi state baru.",
                    violation_mechanism="Terjadi loop bolak-balik antara dua representasi ekuivalen.",
                    consequence="Cabang dihentikan untuk mencegah siklus rekursif tak berujung."
                ),
                metadata={"term": proposed_str}
            )

        # 4. Check Valid Rule Format ('eq', lhs, rhs)
        if rule[0] != 'eq':
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_MALFORMED_AST,
                message="Axiom rule must be an equation ('eq', lhs, rhs).",
                causal_chain=CausalExplanation(
                    claim="Format aturan aksioma tidak valid.",
                    precondition="Aturan penulisan ulang harus berupa persamaan ('eq', sisi_kiri, sisi_kanan).",
                    violation_mechanism=f"Aturan memiliki struktur '{rule[0]}'.",
                    consequence="Engine menolak aturan yang tidak terdefinisi."
                )
            )

        pattern = rule[1] if direction == "FORWARD" else rule[2]
        replacement = rule[2] if direction == "FORWARD" else rule[1]

        target_subterm = ASTEngine.get_subterm_at_path(current_term, subterm_path)
        if target_subterm is None:
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_MALFORMED_AST,
                message=f"Subterm path {subterm_path} does not exist in current term.",
                causal_chain=CausalExplanation(
                    claim=f"Jalur subterm {subterm_path} tidak ditemukan pada AST.",
                    precondition="Koordinat navigasi Dewey decimal harus mengarah ke simpul nyata.",
                    violation_mechanism="Indeks melampaui kedalaman atau aritas pohon.",
                    consequence="Langkah ditolak sebagai akses memori ilegal."
                )
            )

        # 5. First-Order Unification Check
        subst = ASTEngine.unify(pattern, target_subterm)
        if subst is None:
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_INVALID_SUBSTITUTION,
                message="Pattern of the rule does not unify with the targeted subterm.",
                causal_chain=CausalExplanation(
                    claim=f"Pola aturan '{ASTEngine.to_string(pattern)}' gagal diunifikasi dengan subterm '{ASTEngine.to_string(target_subterm)}'.",
                    precondition="Simpul operator dan variabel pola harus cocok secara isomorfik dengan subterm target.",
                    violation_mechanism="Terjadi konflik pengikatan variabel atau ketidakcocokan tipe operator pada sub-cabang AST.",
                    consequence="Langkah penulisan ulang ditolak karena tidak ekuivalen secara logika."
                ),
                metadata={
                    "pattern": ASTEngine.to_string(pattern),
                    "subterm": ASTEngine.to_string(target_subterm)
                }
            )

        # 6. Verify Expected Rewritten Result
        expected_subterm = ASTEngine.substitute(replacement, subst)
        actual_rewritten = ASTEngine.replace_subterm_at_path(current_term, subterm_path, expected_subterm)

        if actual_rewritten != proposed_term:
            return DiagnosticResult(
                is_valid=False,
                code=DiagnosticCode.ERR_NON_EQUIVALENT_STEP,
                message="Proposed term does not match the formal result of rule substitution.",
                causal_chain=CausalExplanation(
                    claim="Bentuk klaim term yang diusulkan berbeda dari hasil kalkulasi deduktif formal.",
                    precondition="Substitusi aturan harus deterministik dan identik dengan hasil engine.",
                    violation_mechanism=f"Diharapkan '{ASTEngine.to_string(actual_rewritten)}', namun agen mengklaim '{proposed_str}'.",
                    consequence="Klaim ditolak karena mengandung lompatan logika atau halusinasi."
                ),
                metadata={
                    "expected": ASTEngine.to_string(actual_rewritten),
                    "actual": proposed_str
                }
            )

        # 7. Valid Step Confirmed
        return DiagnosticResult(
            is_valid=True,
            code=DiagnosticCode.STEP_VALID,
            message="Step verified mathematically sound under first-order equational logic.",
            causal_chain=CausalExplanation(
                claim=f"Substitusi aturan '{ASTEngine.to_string(rule)}' pada subterm [{'.'.join(map(str, subterm_path))}] berhasil diverifikasi.",
                precondition="Unifikasi pola dan substitusi variabel valid 100%.",
                violation_mechanism="Tidak ada pelanggaran.",
                consequence="State baru sah secara matematika dan dicatat ke graf pembuktian."
            ),
            metadata={"rewritten_term": proposed_str}
        )
