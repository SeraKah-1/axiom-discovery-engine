"""
Adaptive Reinforcement Policy & Dynamic Failure Memory.
Adjusts rule selection priorities based on success rewards and failure penalties.
"""
import math
from typing import Dict, List, Tuple, Optional, Set, Any
from core.ast_engine import Node, ASTEngine

class AdaptiveTacticPolicy:
    """Manages search heuristic priorities and penalizes repetitive dead-ends."""

    def __init__(self, learning_rate: float = 0.08, failure_penalty: float = 0.15):
        self.lr = learning_rate
        self.penalty = failure_penalty
        self.rule_weights: Dict[str, float] = {}
        self.success_count: Dict[str, int] = {}
        self.failure_history: Dict[str, int] = {}
        self.tabu_fingerprints: Dict[str, int] = {}  # S-expression hash -> remaining TTL

    def get_rule_weight(self, rule_name: str) -> float:
        """Returns positive weight for a rule."""
        return self.rule_weights.get(rule_name, 1.0)

    def record_success(self, rule_name: str, proof_steps: int):
        """Reinforces rules that contributed to a Q.E.D. proof."""
        current = self.get_rule_weight(rule_name)
        reward = self.lr * (1.0 / math.sqrt(max(1, proof_steps)))
        self.rule_weights[rule_name] = max(0.05, current + reward)
        self.success_count[rule_name] = self.success_count.get(rule_name, 0) + 1

    def record_failure(self, rule_name: str, error_code: str, term: Optional[Node] = None):
        """Penalizes rules that triggered dead-ends, loops, or term explosions."""
        current = self.get_rule_weight(rule_name)
        decay = self.penalty
        if error_code in ("ERR_LOOP_DETECTED", "ERR_CIRCULAR_REASONING"):
            decay *= 1.8
        elif error_code == "ERR_TERM_SIZE_EXPLOSION":
            decay *= 1.3
        elif error_code == "ERR_COUNTEREXAMPLE_REFUTED":
            decay *= 2.0

        self.rule_weights[rule_name] = max(0.02, current - decay)
        self.failure_history[rule_name] = self.failure_history.get(rule_name, 0) + 1

        if term is not None:
            fingerprint = ASTEngine.to_sexpr(term)
            self.tabu_fingerprints[fingerprint] = 300  # 300 evaluation TTL

    def is_tabu(self, term: Node) -> bool:
        """Checks if term structure is currently blacklisted in tabu memory."""
        fingerprint = ASTEngine.to_sexpr(term)
        return fingerprint in self.tabu_fingerprints

    def decay_tabu_memory(self):
        """Gradually decays TTL of tabu fingerprints across discovery iterations."""
        expired = []
        for fp in list(self.tabu_fingerprints.keys()):
            self.tabu_fingerprints[fp] -= 1
            if self.tabu_fingerprints[fp] <= 0:
                expired.append(fp)
        for fp in expired:
            del self.tabu_fingerprints[fp]

    def get_policy_entropy(self) -> float:
        """Calculates Shannon Entropy H(X) of rule weight distribution."""
        weights = list(self.rule_weights.values())
        if not weights:
            return 0.0
        total = sum(weights)
        if total <= 0:
            return 0.0
        probs = [w / total for w in weights if w > 0]
        entropy = -sum(p * math.log2(p) for p in probs)
        return round(entropy, 3)

    def prioritize_rules(self, rules: List[Tuple[str, Node]]) -> List[Tuple[str, Node]]:
        """Sorts rules descending by active learned policy weight."""
        return sorted(rules, key=lambda r: self.get_rule_weight(r[0]), reverse=True)

    def export_state_dict(self) -> Dict[str, Any]:
        """Returns clean serializable summary of policy state."""
        return {
            "policy_entropy_bits": self.get_policy_entropy(),
            "active_tabu_count": len(self.tabu_fingerprints),
            "top_rewarded_rules": sorted(
                [{"rule": k, "weight": round(v, 3), "successes": self.success_count.get(k, 0)}
                 for k, v in self.rule_weights.items() if v > 1.0],
                key=lambda x: x["weight"],
                reverse=True
            )[:5],
            "top_penalized_rules": sorted(
                [{"rule": k, "weight": round(v, 3), "failures": self.failure_history.get(k, 0)}
                 for k, v in self.rule_weights.items() if v < 1.0],
                key=lambda x: x["weight"]
            )[:5]
        }
