"""
Prover Package.
"""
from prover.tactics import EquationalTactics
from prover.agent_prover import AutonomousProver
from prover.slm_interface import OfflineSLMConjecturer

__all__ = [
    "EquationalTactics",
    "AutonomousProver",
    "OfflineSLMConjecturer"
]
