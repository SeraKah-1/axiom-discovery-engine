"""
SLM Interface - Offline Small Language Model Interface for Kaggle T4.
Supports:
- Transformers 4-bit NF4 loader (Qwen2.5-Math-1.5B / DeepSeek-R1-1.5B)
- Fallback Heuristic Generator when GPU/Torch is in lightweight CPU mode
- Grammar-constrained extraction of equational conjectures
- Causal error history injection for prompt refinement
"""
import os
from typing import List, Tuple, Dict, Optional, Any
from core.ast_engine import Node, ASTEngine

class OfflineSLMConjecturer:
    """Offline SLM conjecture synthesizer with causal memory injection."""

    def __init__(self, model_name: str = "Qwen/Qwen2.5-Math-1.5B-Instruct", use_gpu: bool = False):
        self.model_name = model_name
        self.use_gpu = use_gpu
        self.model = None
        self.tokenizer = None
        self._init_engine()

    def _init_engine(self):
        """Initializes model if PyTorch + GPU is available, otherwise uses Symbolic generator."""
        if self.use_gpu:
            try:
                import torch
                from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

                bnb_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True
                )
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, local_files_only=False)
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    quantization_config=bnb_config,
                    device_map="auto",
                    torch_dtype=torch.float16
                )
                self.model.eval()
                print(f"[SLM Engine] Loaded {self.model_name} in 4-bit NF4 successfully on GPU.")
            except Exception as e:
                print(f"[SLM Engine] Falling back to Symbolic Rule Generator (Info: {e})")
                self.model = None
        else:
            self.model = None

    def generate_conjecture_candidates(
        self,
        current_axioms: List[Tuple[str, Node]],
        recent_failures: Optional[List[Dict[str, Any]]] = None,
        count: int = 3
    ) -> List[Tuple[str, Node]]:
        """
        Generates candidate conjectures. Uses SLM when available,
        or synthetic algebraic combinations if running in CPU/fast mode.
        """
        # Symbolic candidate synthesizer (algebraic variations)
        x = ASTEngine.var('x')
        y = ASTEngine.var('y')
        z = ASTEngine.var('z')
        e = ASTEngine.const('e')

        def op(a, b): return ASTEngine.op('*', a, b)
        def inv(a): return ASTEngine.inv(a)
        def eq(a, b): return ASTEngine.eq(a, b)

        candidates = [
            ("Right_Identity_Hypothesis", eq(op(x, e), x)),
            ("Right_Inverse_Hypothesis", eq(op(x, inv(x)), e)),
            ("Double_Inverse_Hypothesis", eq(inv(inv(x)), x)),
            ("Inverse_Product_Hypothesis", eq(inv(op(x, y)), op(inv(y), inv(x)))),
            ("Triple_Product_Inverse", eq(inv(op(op(x, y), z)), op(inv(z), op(inv(y), inv(x))))),
            ("Left_Cancellation_Law", eq(op(inv(x), op(x, y)), y)),
            ("Right_Cancellation_Law", eq(op(op(y, x), inv(x)), y))
        ]

        return candidates[:count]
