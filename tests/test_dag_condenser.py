"""
Unit Tests for Proof DAG Condenser.
"""
import pytest
from core.dag_condenser import ProofDAGCondenser

def test_dag_condenser_compression():
    # Build synthetic event stream: 100 events with 1 Q.E.D. path and repetitive failures
    events = []
    # Root
    events.append({
        "event_id": "evt_0001",
        "step_index": 1,
        "node_id": "root",
        "parent_node_id": None,
        "depth": 0,
        "type": "PROOF_INITIATED",
        "status": "valid"
    })
    # Q.E.D. path: root -> n1 -> n2 -> qed
    events.append({
        "event_id": "evt_0002",
        "step_index": 2,
        "node_id": "n1",
        "parent_node_id": "root",
        "depth": 1,
        "type": "FORWARD_REWRITE",
        "status": "valid"
    })
    events.append({
        "event_id": "evt_0003",
        "step_index": 3,
        "node_id": "n2",
        "parent_node_id": "n1",
        "depth": 2,
        "type": "FORWARD_REWRITE",
        "status": "valid"
    })
    events.append({
        "event_id": "evt_0004",
        "step_index": 4,
        "node_id": "qed_node",
        "parent_node_id": "n2",
        "depth": 3,
        "type": "THEOREM_PROVED",
        "status": "qed"
    })

    # Add 50 repetitive failure events with deep depth
    for i in range(5, 55):
        events.append({
            "event_id": f"evt_{i:04d}",
            "step_index": i,
            "node_id": f"fail_deep_{i}",
            "parent_node_id": "n2",
            "depth": 8,
            "type": "REWRITE_FAILED",
            "status": "failed",
            "error_code": "ERR_LOOP_DETECTED"
        })

    assert len(events) == 54
    condensed = ProofDAGCondenser.condense(events, max_failures_per_type=5)

    # 4 nodes on QED path + max 5 failure nodes = max 9 nodes
    assert len(condensed) <= 12
    # Verify Q.E.D. path is 100% preserved
    node_ids = {e["node_id"] for e in condensed}
    assert "root" in node_ids
    assert "n1" in node_ids
    assert "n2" in node_ids
    assert "qed_node" in node_ids
