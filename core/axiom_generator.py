"""
Axiom Generator - Multi-Algebraic Domain Engine.
Generates baseline axioms, symbol maps, and challenge target theorems for:
1. Group Theory (Standard & Obfuscated)
2. Robbins Algebra & Huntington-Robbins Equation
3. Moufang Loops & Non-Associative Octonion Structures
4. Quandles & Knot Invariant Reidemeister Topologies
"""
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from core.ast_engine import Node, ASTEngine

@dataclass(frozen=True)
class AxiomSet:
    name: str
    domain: str                               # "group" | "robbins" | "moufang" | "quandle"
    symbol_map: Dict[str, str]
    axioms: List[Tuple[str, Node]]            # (axiom_name, axiom_node)
    target_theorems: List[Tuple[str, Node]]   # (theorem_name, goal_ast)

class ObfuscatedGroupAxiomGenerator:
    """Generates axiomatic systems across multiple algebraic varieties."""

    @staticmethod
    def generate(obfuscate: bool = False, seed_idx: int = 0) -> AxiomSet:
        """Default backwards-compatible entrypoint generating Group Theory."""
        return ObfuscatedGroupAxiomGenerator.generate_group(obfuscate, seed_idx)

    @staticmethod
    def generate_group(obfuscate: bool = False, seed_idx: int = 0) -> AxiomSet:
        """Generates standard or obfuscated Group Theory axioms."""
        if not obfuscate:
            op_sym = '*'
            id_sym = 'e'
            inv_name = 'inv'
        else:
            op_symbols = ['⊙', '⊗', '#', '⊛', '◇']
            id_symbols = ['ω₀', 'ι₀', 'ζ₀', 'κ₀', 'ξ₀']
            op_sym = op_symbols[seed_idx % len(op_symbols)]
            id_sym = id_symbols[seed_idx % len(id_symbols)]
            inv_name = f"ρ_{seed_idx}" if seed_idx > 0 else "ρ"

        x = ASTEngine.var('x')
        y = ASTEngine.var('y')
        z = ASTEngine.var('z')
        e = ASTEngine.const(id_sym)

        def op(a: Node, b: Node) -> Node:
            return ASTEngine.op(op_sym, a, b)

        def inv(a: Node) -> Node:
            return ASTEngine.inv(a)

        def eq(a: Node, b: Node) -> Node:
            return ASTEngine.eq(a, b)

        # Minimal 3-Axiom Basis for Groups
        ax_assoc = ("Axiom_Associativity", eq(op(op(x, y), z), op(x, op(y, z))))
        ax_left_id = ("Axiom_Left_Identity", eq(op(e, x), x))
        ax_left_inv = ("Axiom_Left_Inverse", eq(op(inv(x), x), e))

        targets = [
            ("Right_Identity", eq(op(x, e), x)),
            ("Right_Inverse", eq(op(x, inv(x)), e)),
            ("Inverse_Involution", eq(inv(inv(x)), x)),
            ("Shoes_and_Socks_Inverse", eq(inv(op(x, y)), op(inv(y), inv(x)))),
            ("Identity_Self_Inverse", eq(inv(e), e)),
            ("Left_Cancellation", eq(op(inv(x), op(x, y)), y)),
            ("Right_Cancellation", eq(op(op(y, x), inv(x)), y)),
            ("Triple_Inverse", eq(inv(op(op(x, y), z)), op(inv(z), op(inv(y), inv(x)))))
        ]

        name = f"Group_Theory_{'Obfuscated_' + str(seed_idx) if obfuscate else 'Standard'}"
        return AxiomSet(
            name=name,
            domain="group",
            symbol_map={
                'binary_op': op_sym,
                'identity_element': id_sym,
                'inverse_op': inv_name
            },
            axioms=[ax_assoc, ax_left_id, ax_left_inv],
            target_theorems=targets
        )

    @staticmethod
    def generate_robbins(obfuscate: bool = False, seed_idx: int = 0) -> AxiomSet:
        """Generates Robbins Algebra & Huntington-Robbins equational basis."""
        op_sym = '∨' if not obfuscate else '⊔'
        prime_sym = "'" if not obfuscate else '¬'

        x = ASTEngine.var('x')
        y = ASTEngine.var('y')
        z = ASTEngine.var('z')

        def op(a: Node, b: Node) -> Node:
            return ASTEngine.op(op_sym, a, b)

        def prime(a: Node) -> Node:
            return ASTEngine.inv(a)

        def eq(a: Node, b: Node) -> Node:
            return ASTEngine.eq(a, b)

        # 1. Commutativity: x ∨ y = y ∨ x
        ax_comm = ("Axiom_Commutativity", eq(op(x, y), op(y, x)))
        # 2. Associativity: (x ∨ y) ∨ z = x ∨ (y ∨ z)
        ax_assoc = ("Axiom_Associativity", eq(op(op(x, y), z), op(x, op(y, z))))
        # 3. Robbins Equation: (((x ∨ y)' ∨ (x ∨ y')')') = x
        ax_robbins = ("Axiom_Robbins_Equation", eq(prime(op(prime(op(x, y)), prime(op(x, prime(y))))), x))

        targets = [
            ("Robbins_Double_Negation_Involution", eq(prime(prime(x)), x)),
            ("Winker_Condition_1", eq(prime(op(x, y)), prime(x))),
            ("Huntington_Equation", eq(prime(op(prime(op(prime(x), y)), prime(op(prime(x), prime(y))))), x)),
            ("Boolean_Idempotency", eq(op(x, x), x))
        ]

        return AxiomSet(
            name="Robbins_Algebra",
            domain="robbins",
            symbol_map={'binary_op': op_sym, 'inverse_op': prime_sym, 'identity_element': '0'},
            axioms=[ax_comm, ax_assoc, ax_robbins],
            target_theorems=targets
        )

    @staticmethod
    def generate_moufang(obfuscate: bool = False, seed_idx: int = 0) -> AxiomSet:
        """Generates Moufang Loop & Non-Associative Octonion axioms."""
        op_sym = '*' if not obfuscate else '⊙'
        id_sym = 'e' if not obfuscate else 'ω₀'

        x = ASTEngine.var('x')
        y = ASTEngine.var('y')
        z = ASTEngine.var('z')
        e = ASTEngine.const(id_sym)

        def op(a: Node, b: Node) -> Node:
            return ASTEngine.op(op_sym, a, b)

        def inv(a: Node) -> Node:
            return ASTEngine.inv(a)

        def eq(a: Node, b: Node) -> Node:
            return ASTEngine.eq(a, b)

        # 1. Identity
        ax_id = ("Axiom_Identity", eq(op(e, x), x))
        # 2. Left Inverse Property: x⁻¹ * (x * y) = y
        ax_left_inv = ("Axiom_Left_Inverse_Property", eq(op(inv(x), op(x, y)), y))
        # 3. Middle Moufang Identity M1: (x * y) * (z * x) = (x * (y * z)) * x
        ax_moufang = ("Axiom_Middle_Moufang", eq(op(op(x, y), op(z, x)), op(op(x, op(y, z)), x)))

        targets = [
            ("Flexible_Law", eq(op(op(x, y), x), op(x, op(y, x)))),
            ("Left_Alternative", eq(op(x, op(x, y)), op(op(x, x), y))),
            ("Right_Alternative", eq(op(op(y, x), x), op(y, op(x, x)))),
            ("Anti_Automorphic_Inverse", eq(inv(op(x, y)), op(inv(y), inv(x))))
        ]

        return AxiomSet(
            name="Moufang_Loop",
            domain="moufang",
            symbol_map={'binary_op': op_sym, 'identity_element': id_sym, 'inverse_op': 'inv'},
            axioms=[ax_id, ax_left_inv, ax_moufang],
            target_theorems=targets
        )

    @staticmethod
    def generate_quandle(obfuscate: bool = False, seed_idx: int = 0) -> AxiomSet:
        """Generates Quandle & Knot Invariant axioms (Reidemeister I, II, III)."""
        fwd_op = '▷' if not obfuscate else '▸'
        inv_op = '◁' if not obfuscate else '◂'

        x = ASTEngine.var('x')
        y = ASTEngine.var('y')
        z = ASTEngine.var('z')
        w = ASTEngine.var('w')

        def act(a: Node, b: Node) -> Node:
            return ASTEngine.op(fwd_op, a, b)

        def inv_act(a: Node, b: Node) -> Node:
            return ASTEngine.op(inv_op, a, b)

        def eq(a: Node, b: Node) -> Node:
            return ASTEngine.eq(a, b)

        # 1. Reidemeister I (Idempotency): x ▷ x = x
        ax_r1 = ("Axiom_Reidemeister_I_Idempotency", eq(act(x, x), x))
        # 2. Reidemeister II (Right Invertibility): (x ▷ y) ◁ y = x
        ax_r2 = ("Axiom_Reidemeister_II_Invertibility", eq(inv_act(act(x, y), y), x))
        # 3. Reidemeister III (Right Self-Distributivity): (x ▷ y) ▷ z = (x ▷ z) ▷ (y ▷ z)
        ax_r3 = ("Axiom_Reidemeister_III_Self_Distributivity", eq(act(act(x, y), z), act(act(x, z), act(y, z))))

        targets = [
            ("Automorphism_Preservation", eq(act(act(x, y), act(z, w)), act(act(act(x, z), act(y, z)), act(w, z)))),
            ("Inverse_Self_Distributivity", eq(inv_act(inv_act(x, y), z), inv_act(inv_act(x, z), inv_act(y, z)))),
            ("Kei_Involution_Collapse", eq(act(act(x, y), y), x))
        ]

        return AxiomSet(
            name="Quandle_Knot_Theory",
            domain="quandle",
            symbol_map={'binary_op': fwd_op, 'inverse_op': inv_op, 'identity_element': '0'},
            axioms=[ax_r1, ax_r2, ax_r3],
            target_theorems=targets
        )

    @staticmethod
    def generate_domain(domain_name: str = "group", obfuscate: bool = False, seed_idx: int = 0) -> AxiomSet:
        """Universal router for generating any algebraic variety by name."""
        dom = domain_name.lower().strip()
        if dom in ("robbins", "boolean"):
            return ObfuscatedGroupAxiomGenerator.generate_robbins(obfuscate, seed_idx)
        elif dom in ("moufang", "loop", "octonion"):
            return ObfuscatedGroupAxiomGenerator.generate_moufang(obfuscate, seed_idx)
        elif dom in ("quandle", "rack", "knot"):
            return ObfuscatedGroupAxiomGenerator.generate_quandle(obfuscate, seed_idx)
        else:
            return ObfuscatedGroupAxiomGenerator.generate_group(obfuscate, seed_idx)
