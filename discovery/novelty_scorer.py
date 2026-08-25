"""
Theorem Novelty & Interestingness Scorer.
Computes Kolmogorov Compression Gain, Axiom Support Diversity, and Rewrite Power.
"""
import zlib
import math
from typing import List, Tuple, Dict, Optional, Any
from core.ast_engine import Node, ASTEngine

class NoveltyScorer:
    """Evaluates the mathematical depth and non-triviality of proven theorems."""

    def __init__(self, op_sym: str = '*', id_sym: str = 'e', inv_sym: str = 'inv'):
        self.op_sym = op_sym
        self.id_sym = id_sym
        self.inv_sym = inv_sym
        self.test_corpus = self._build_benchmark_corpus()

    def _build_benchmark_corpus(self) -> List[Node]:
        """Constructs diverse algebraic term corpus for rewrite potential evaluation."""
        x, y, z = ('var', 'x'), ('var', 'y'), ('var', 'z')
        e = ('const', self.id_sym)
        def op(a, b): return ('op', self.op_sym, a, b)
        def inv(a): return ('inv', a)

        return [
            op(x, op(inv(x), y)),
            op(op(x, y), inv(y)),
            inv(op(x, op(y, z))),
            op(inv(inv(x)), e),
            op(op(x, e), inv(x)),
            op(op(x, y), op(inv(y), inv(x))),
            op(e, op(x, e))
        ]

    def compute_kolmogorov_compression_gain(
        self,
        corpus_before: List[Node],
        candidate_conjecture: Node
    ) -> float:
        """
        Estimates Kolmogorov complexity reduction using zlib compression ratio.
        Higher compression gain indicates greater structural regularity.
        """
        raw_text_before = "".join(ASTEngine.to_string(n) for n in corpus_before)
        raw_text_after = raw_text_before + ASTEngine.to_string(candidate_conjecture)

        compressed_before = len(zlib.compress(raw_text_before.encode('utf-8')))
        compressed_after = len(zlib.compress(raw_text_after.encode('utf-8')))

        delta_length = len(ASTEngine.to_string(candidate_conjecture))
        if delta_length == 0:
            return 0.0

        marginal_cost = compressed_after - compressed_before
        gain = max(0.0, 1.0 - (marginal_cost / float(delta_length)))
        return min(1.0, gain)

    def compute_rewrite_power(self, conjecture: Node) -> float:
        """Measures how many terms in the test corpus can be reduced by this equation."""
        if conjecture[0] != 'eq':
            return 0.0
        lhs, rhs = conjecture[1], conjecture[2]
        lhs_size = ASTEngine.get_size(lhs)
        rhs_size = ASTEngine.get_size(rhs)

        reduction_bias = max(0.5, (lhs_size - rhs_size) + 1.0)
        matches = 0

        for term in self.test_corpus:
            all_paths = ASTEngine.get_all_subterm_paths(term)
            for _, subterm in all_paths:
                if ASTEngine.unify(lhs, subterm) is not None:
                    matches += 1
                if ASTEngine.unify(rhs, subterm) is not None:
                    matches += 0.5

        return float(matches * reduction_bias)

    def evaluate_novelty(
        self,
        conjecture: Node,
        proof_depth: int,
        axioms_used_count: int,
        known_lemmas_count: int,
        known_corpus: Optional[List[Node]] = None
    ) -> Dict[str, Any]:
        """
        Unified Novelty & Interestingness Metric:
        I(C) = w1 * RewritePower + w2 * CompressionGain + w3 * ProofDepth / log(Size)
        """
        if conjecture[0] != 'eq':
            return {"interestingness_score": 0.0, "is_anomaly": False}

        ast_size = ASTEngine.get_size(conjecture)
        rewrite_pwr = self.compute_rewrite_power(conjecture)
        corpus = known_corpus or self.test_corpus
        compression_gain = self.compute_kolmogorov_compression_gain(corpus, conjecture)

        # Depth reward / Size penalty
        structural_depth = proof_depth / (math.log2(ast_size + 1.0) + 0.1)
        axiom_diversity = axioms_used_count / max(1.0, float(known_lemmas_count))

        interestingness = (
            (0.40 * min(3.0, rewrite_pwr)) +
            (0.30 * compression_gain) +
            (0.20 * min(2.0, structural_depth)) +
            (0.10 * axiom_diversity)
        )

        is_anomaly = interestingness > 0.85 and ast_size >= 4 and proof_depth >= 3

        return {
            "interestingness_score": round(interestingness, 3),
            "rewrite_power": round(rewrite_pwr, 2),
            "compression_gain": round(compression_gain, 3),
            "structural_depth_ratio": round(structural_depth, 2),
            "ast_size": ast_size,
            "is_anomaly": is_anomaly
        }
