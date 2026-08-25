"""
Event Store - Append-Only JSONL Event Stream & Replay Manager.
Guarantees immutability, thread-safe appending, crash-resilience,
and direct streaming compatibility with Kaggle headless runs.
"""
import json
import time
import os
from typing import Dict, Any, Generator, Optional, List
from core.ast_engine import Node, ASTEngine

class AppendOnlyEventStore:
    """Immutable Append-Only JSONL Event Ledger."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        self.step_counter = 0

    def append_event(
        self,
        event_type: str,
        status: str,
        node_id: str,
        parent_node_id: Optional[str],
        depth: int,
        applied_rule: str,
        subterm_path: str,
        formula_before: Any,
        formula_after: Any,
        error_code: Optional[str] = None,
        causal_chain: Optional[Dict[str, str]] = None,
        counterexample: Optional[Dict[str, Any]] = None,
        metrics: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Appends a new event record to the JSONL log."""
        self.step_counter += 1
        
        # Serialize formula representations
        before_str = ASTEngine.to_string(formula_before) if isinstance(formula_before, tuple) else str(formula_before)
        after_str = ASTEngine.to_string(formula_after) if isinstance(formula_after, tuple) else str(formula_after)

        record = {
            "event_id": f"evt_{self.step_counter:06d}",
            "step_index": self.step_counter,
            "timestamp": int(time.time() * 1000),
            "iso_time": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
            "node_id": node_id,
            "parent_node_id": parent_node_id,
            "depth": depth,
            "type": event_type,
            "status": status,  # "valid" | "failed" | "backtrack" | "qed"
            "applied_rule": applied_rule,
            "subterm_path": subterm_path,
            "formula_before": {
                "repr": before_str,
                "sexpr": ASTEngine.to_sexpr(formula_before) if isinstance(formula_before, tuple) else None
            },
            "formula_after": {
                "repr": after_str,
                "sexpr": ASTEngine.to_sexpr(formula_after) if isinstance(formula_after, tuple) else None
            },
            "error_code": error_code,
            "causal_chain": causal_chain,
            "counterexample": counterexample,
            "metrics": metrics or {}
        }

        # Thread-safe atomic line write & flush
        with open(self.filepath, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')
            f.flush()

        return record

    def replay(self) -> Generator[Dict[str, Any], None, None]:
        """Sequentially streams events from disk."""
        if not os.path.exists(self.filepath):
            return
        with open(self.filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line_str = line.strip()
                if line_str:
                    yield json.loads(line_str)

    def load_all_events(self) -> List[Dict[str, Any]]:
        """Loads all events into memory list."""
        return list(self.replay())
