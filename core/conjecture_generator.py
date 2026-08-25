"""
Multi-Source Mathematical Conjecture Generator.
Combines:
1. Knuth-Bendix Critical Pair Superposition (Equational rule overlaps)
2. Grammar-Based AST Synthesizer (Structural identities, inversions, identity variants)
3. Evolutionary AST Mutator & Crossover (Algebraic term mutation with depth bounds)
"""
import random
from typing import List, Tuple, Dict, Set, Optional
from core.ast_engine import Node, ASTEngine
from core.critical_pairs import CriticalPairEngine

class ConjectureGenerator:
    """Generates rich, diverse, and non-trivial algebraic conjectures."""

    def __init__(self, op_sym: str = '*', id_sym: str = 'e', inv_sym: str = 'inv'):
        self.op_sym = op_sym
        self.id_sym = id_sym
        self.inv_sym = inv_sym
        self.seen_conjectures: Set[str] = set()

    def generate_all_conjectures(
        self,
        active_rules: List[Tuple[str, Node]],
        iteration: int,
        max_total: int = 40
    ) -> List[Tuple[str, Node]]:
        """Synthesizes conjectures from multiple generative strategies."""
        candidates: List[Tuple[str, Node]] = []

        # 1. Knuth-Bendix Critical Pairs (Superposition)
        cp_pairs = CriticalPairEngine.generate_critical_pairs(active_rules, max_pairs=15)
        for name, eq_node in cp_pairs:
            repr_str = ASTEngine.to_string(eq_node)
            if repr_str not in self.seen_conjectures:
                self.seen_conjectures.add(repr_str)
                candidates.append((name, eq_node))

        # 2. Grammar-Based Structural Identity Templates
        grammar_pairs = self._generate_grammar_templates(iteration)
        for name, eq_node in grammar_pairs:
            repr_str = ASTEngine.to_string(eq_node)
            if repr_str not in self.seen_conjectures:
                self.seen_conjectures.add(repr_str)
                candidates.append((name, eq_node))

        # 3. Evolutionary Mutation on Active Theorem Shapes
        mutation_pairs = self._generate_mutations(active_rules, count=15)
        for name, eq_node in mutation_pairs:
            repr_str = ASTEngine.to_string(eq_node)
            if repr_str not in self.seen_conjectures:
                self.seen_conjectures.add(repr_str)
                candidates.append((name, eq_node))

        return candidates[:max_total]

    def _generate_grammar_templates(self, iteration: int) -> List[Tuple[str, Node]]:
        """Systematically generates fundamental group-theoretic candidate structures."""
        x, y, z = ASTEngine.var('x'), ASTEngine.var('y'), ASTEngine.var('z')
        e = ASTEngine.const(self.id_sym)
        def op(a, b): return ASTEngine.op(self.op_sym, a, b)
        def inv(a): return ASTEngine.inv(a)
        def eq(a, b): return ASTEngine.eq(a, b)

        templates = [
            # Identity Candidates
            ("Grammar_Right_Identity", eq(op(x, e), x)),
            ("Grammar_Identity_Self_Inv", eq(inv(e), e)),
            ("Grammar_Identity_Right_Mult", eq(op(x, op(e, y)), op(x, y))),
            ("Grammar_Identity_Left_Mult", eq(op(op(x, e), y), op(x, y))),

            # Inverse & Involution Candidates
            ("Grammar_Right_Inverse", eq(op(x, inv(x)), e)),
            ("Grammar_Double_Inverse", eq(inv(inv(x)), x)),
            ("Grammar_Shoes_and_Socks", eq(inv(op(x, y)), op(inv(y), inv(x)))),
            ("Grammar_Triple_Involution", eq(inv(inv(inv(x))), inv(x))),

            # Cancellation & Associative Inverses
            ("Grammar_Right_Cancellation", eq(op(op(y, x), inv(x)), y)),
            ("Grammar_Left_Cancellation", eq(op(inv(x), op(x, y)), y)),
            ("Grammar_Middle_Cancellation", eq(op(op(x, inv(y)), op(y, z)), op(x, z))),
            ("Grammar_Inverse_Product_Right", eq(op(op(x, y), inv(y)), x)),
            ("Grammar_Inverse_Product_Left", eq(op(inv(x), op(x, y)), y)),

            # Conjugation & Complex Interaction
            ("Grammar_Self_Conjugate_Identity", eq(op(op(x, e), inv(x)), e)),
            ("Grammar_Triple_Product_Inverse", eq(inv(op(op(x, y), z)), op(inv(z), op(inv(y), inv(x))))),
            ("Grammar_Associative_Inverse_Chain", eq(op(x, op(y, op(inv(y), z))), op(x, z)))
        ]
        return templates

    def _generate_mutations(self, rules: List[Tuple[str, Node]], count: int = 15) -> List[Tuple[str, Node]]:
        """Generates mutant equational candidates by perturbing AST terms."""
        mutants = []
        vars_pool = [('var', 'x'), ('var', 'y'), ('var', 'z')]
        const_e = ('const', self.id_sym)

        for i in range(count):
            # Select random base rule
            if not rules:
                break
            _, base_rule = random.choice(rules)
            if base_rule[0] != 'eq':
                continue

            lhs, rhs = base_rule[1], base_rule[2]
            mutated_lhs = self._mutate_term(lhs, vars_pool, const_e, depth=0)
            mutated_rhs = self._mutate_term(rhs, vars_pool, const_e, depth=0)

            if mutated_lhs != mutated_rhs:
                eq_node = ('eq', mutated_lhs, mutated_rhs)
                canon = CriticalPairEngine.canonicalize_vars(eq_node)
                mutants.append((f"Mutant_Gen_{i+1:02d}", canon))

        return mutants

    def _mutate_term(self, node: Node, vars_pool: List[Node], const_node: Node, depth: int) -> Node:
        """Applies single-point syntactic mutation to AST node."""
        if depth > 4 or random.random() < 0.25:
            # Leaf substitution
            return random.choice(vars_pool + [const_node])

        node_type = node[0]
        if node_type in ('var', 'const'):
            if random.random() < 0.4:
                return ('inv', node)
            return random.choice(vars_pool + [const_node])

        elif node_type == 'inv':
            if random.random() < 0.3:
                return node[1]  # Strip inverse
            return ('inv', self._mutate_term(node[1], vars_pool, const_node, depth + 1))

        elif node_type == 'op':
            op_sym, left, right = node[1], node[2], node[3]
            r = random.random()
            if r < 0.3:
                # Swap arguments
                return ('op', op_sym, right, left)
            elif r < 0.6:
                return ('op', op_sym, self._mutate_term(left, vars_pool, const_node, depth + 1), right)
            else:
                return ('op', op_sym, left, self._mutate_term(right, vars_pool, const_node, depth + 1))

        return node
