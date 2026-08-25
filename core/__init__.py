"""
Core Mathematical Discovery Package.
"""
from core.ast_engine import ASTEngine, Node
from core.axiom_generator import ObfuscatedGroupAxiomGenerator, AxiomSet
from core.cayley_checker import CayleyModelChecker, build_symmetric_group_s3
from core.diagnostic_rules import DiagnosticEngine, DiagnosticCode, DiagnosticResult, CausalExplanation
from core.event_store import AppendOnlyEventStore

__all__ = [
    "ASTEngine",
    "Node",
    "ObfuscatedGroupAxiomGenerator",
    "AxiomSet",
    "CayleyModelChecker",
    "build_symmetric_group_s3",
    "DiagnosticEngine",
    "DiagnosticCode",
    "DiagnosticResult",
    "CausalExplanation",
    "AppendOnlyEventStore"
]
