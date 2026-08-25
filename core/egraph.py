"""
E-Graph & Equality Saturation Engine (egg-style) for Automated Theorem Proving.
Compresses exponential equational search spaces into compact equivalence classes (e-classes),
enabling non-destructive term rewriting and instant shortest-proof certificate extraction.
"""
from typing import Dict, List, Set, Tuple, Optional, Any, Union
from core.ast_engine import Node, ASTEngine

class EClass:
    """Represents an Equivalence Class containing congruent E-Nodes."""
    def __init__(self, eclass_id: int):
        self.id = eclass_id
        self.nodes: Set[Tuple[str, ...]] = set()
        self.parents: List[Tuple[Tuple[str, ...], int]] = []  # (enode, parent_eclass_id)
        self.best_cost: float = float('inf')
        self.best_node: Optional[Tuple[str, ...]] = None

class EGraph:
    """
    Equivalence Graph Data Structure for Equational Theorem Proving.
    Maintains congruence closure over AST mathematical expressions.
    """

    def __init__(self):
        self.union_find: Dict[int, int] = {}
        self.classes: Dict[int, EClass] = {}
        self.memo: Dict[Tuple[str, ...], int] = {}  # enode -> canonical eclass_id
        self.next_id: int = 0

    def find(self, eclass_id: int) -> int:
        """Finds canonical root of an e-class with path compression."""
        path = []
        curr = eclass_id
        while curr in self.union_find and self.union_find[curr] != curr:
            path.append(curr)
            curr = self.union_find[curr]
        for p in path:
            self.union_find[p] = curr
        return curr

    def _canonicalize_enode(self, enode: Tuple[str, ...]) -> Tuple[str, ...]:
        """Replaces child e-class IDs in an e-node with their canonical roots."""
        op_type = enode[0]
        if op_type in ('var', 'const'):
            return enode
        elif op_type == 'inv':
            return ('inv', self.find(enode[1]))
        elif op_type in ('op', 'eq'):
            return (enode[0], enode[1], self.find(enode[2]), self.find(enode[3]))
        return enode

    def add_term(self, node: Node) -> int:
        """Recursively inserts an AST term into the E-Graph and returns its E-Class ID."""
        node_type = node[0]
        if node_type in ('var', 'const'):
            enode = (node_type, node[1])
        elif node_type == 'inv':
            child_id = self.add_term(node[1])
            enode = ('inv', child_id)
        elif node_type == 'op':
            left_id = self.add_term(node[2])
            right_id = self.add_term(node[3])
            enode = ('op', node[1], left_id, right_id)
        elif node_type == 'eq':
            left_id = self.add_term(node[1])
            right_id = self.add_term(node[2])
            enode = ('eq', '=', left_id, right_id)
        else:
            raise ValueError(f"Unknown AST node type: {node_type}")

        canon_enode = self._canonicalize_enode(enode)
        if canon_enode in self.memo:
            return self.find(self.memo[canon_enode])

        cid = self.next_id
        self.next_id += 1
        self.union_find[cid] = cid

        eclass = EClass(cid)
        eclass.nodes.add(canon_enode)
        self.classes[cid] = eclass
        self.memo[canon_enode] = cid

        if canon_enode[0] == 'inv':
            self.classes[canon_enode[1]].parents.append((canon_enode, cid))
        elif canon_enode[0] in ('op', 'eq'):
            self.classes[canon_enode[2]].parents.append((canon_enode, cid))
            self.classes[canon_enode[3]].parents.append((canon_enode, cid))

        return cid

    def union(self, id1: int, id2: int) -> int:
        """Merges two E-Classes into a single equivalence class."""
        root1 = self.find(id1)
        root2 = self.find(id2)
        if root1 == root2:
            return root1

        self.union_find[root2] = root1
        eclass1 = self.classes[root1]
        eclass2 = self.classes[root2]

        eclass1.nodes.update(eclass2.nodes)
        eclass1.parents.extend(eclass2.parents)
        return root1

    def rebuild(self):
        """Restores congruence closure invariant across all e-classes."""
        while True:
            merged_any = False
            new_memo = {}
            for enode, cid in list(self.memo.items()):
                canon = self._canonicalize_enode(enode)
                canon_cid = self.find(cid)
                if canon in new_memo:
                    existing_cid = new_memo[canon]
                    if self.find(existing_cid) != canon_cid:
                        self.union(existing_cid, canon_cid)
                        merged_any = True
                else:
                    new_memo[canon] = canon_cid
            self.memo = new_memo
            if not merged_any:
                break

    def are_equivalent(self, term1: Node, term2: Node) -> bool:
        """Checks if two mathematical expressions belong to the same E-Class."""
        id1 = self.add_term(term1)
        id2 = self.add_term(term2)
        return self.find(id1) == self.find(id2)

    def extract_canonical(self, eclass_id: int) -> Node:
        """Extracts the simplest AST term from an E-Class using Dynamic Programming (Fixed-Point)."""
        costs: Dict[int, Tuple[float, Tuple[str, ...]]] = {}

        # 1. Fixed-point iteration to compute minimal DAG cost per E-Class
        changed = True
        while changed:
            changed = False
            for cid, eclass in list(self.classes.items()):
                canon_cid = self.find(cid)
                for enode in eclass.nodes:
                    op_type = enode[0]
                    if op_type in ('var', 'const'):
                        node_cost = 1.0
                        if canon_cid not in costs or node_cost < costs[canon_cid][0]:
                            costs[canon_cid] = (node_cost, enode)
                            changed = True
                    elif op_type == 'inv':
                        child_c = self.find(enode[1])
                        if child_c in costs:
                            node_cost = 1.0 + costs[child_c][0]
                            if canon_cid not in costs or node_cost < costs[canon_cid][0]:
                                costs[canon_cid] = (node_cost, enode)
                                changed = True
                    elif op_type in ('op', 'eq'):
                        left_c = self.find(enode[2])
                        right_c = self.find(enode[3])
                        if left_c in costs and right_c in costs:
                            node_cost = 1.0 + costs[left_c][0] + costs[right_c][0]
                            if canon_cid not in costs or node_cost < costs[canon_cid][0]:
                                costs[canon_cid] = (node_cost, enode)
                                changed = True

        # 2. Reconstruct AST recursively from DP table
        def build_ast(cid: int) -> Node:
            canon = self.find(cid)
            if canon not in costs:
                return ('const', 'e')
            _, best_enode = costs[canon]
            op_type = best_enode[0]
            if op_type in ('var', 'const'):
                return (op_type, best_enode[1])
            elif op_type == 'inv':
                return ('inv', build_ast(best_enode[1]))
            elif op_type == 'op':
                return ('op', best_enode[1], build_ast(best_enode[2]), build_ast(best_enode[3]))
            elif op_type == 'eq':
                return ('eq', build_ast(best_enode[2]), build_ast(best_enode[3]))
            return ('const', 'e')

        return build_ast(eclass_id)
