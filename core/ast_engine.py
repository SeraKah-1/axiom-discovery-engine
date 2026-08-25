"""
AST Engine - Pure Python Abstract Syntax Tree Representation,
Parser, Formatter, First-Order Unification, and Term Rewriting Engine.
"""
from typing import Union, Tuple, Dict, Optional, List, Set, Any
import re

# Recursive AST Node Type Definition (Immutable Tuples)
Node = Union[
    Tuple[str, str],                       # ('var', name) | ('const', name)
    Tuple[str, 'Node'],                    # ('inv', node)
    Tuple[str, str, 'Node', 'Node'],       # ('op', symbol, left, right)
    Tuple[str, 'Node', 'Node']             # ('eq', left, right)
]

class ASTEngine:
    """Core utilities for AST manipulation, parsing, unification, and formatting."""

    @staticmethod
    def var(name: str) -> Node:
        return ('var', name)

    @staticmethod
    def const(name: str) -> Node:
        return ('const', name)

    @staticmethod
    def inv(child: Node) -> Node:
        return ('inv', child)

    @staticmethod
    def op(sym: str, left: Node, right: Node) -> Node:
        return ('op', sym, left, right)

    @staticmethod
    def eq(left: Node, right: Node) -> Node:
        return ('eq', left, right)

    @staticmethod
    def to_string(node: Node, unicode_symbols: bool = True) -> str:
        """Serializes AST node to clean mathematical string representation."""
        if not isinstance(node, tuple) or len(node) == 0:
            return str(node)

        node_type = node[0]
        if node_type == 'var':
            return node[1]
        elif node_type == 'const':
            return node[1]
        elif node_type == 'inv':
            child_str = ASTEngine.to_string(node[1], unicode_symbols)
            if node[1][0] in ('op', 'eq'):
                return f"({child_str})⁻¹" if unicode_symbols else f"inv({child_str})"
            return f"{child_str}⁻¹" if unicode_symbols else f"inv({child_str})"
        elif node_type == 'op':
            op_sym, left, right = node[1], node[2], node[3]
            left_str = ASTEngine.to_string(left, unicode_symbols)
            right_str = ASTEngine.to_string(right, unicode_symbols)
            # Add parenthesis when nesting
            if left[0] == 'op':
                left_str = f"({left_str})"
            if right[0] == 'op':
                right_str = f"({right_str})"
            sym_display = " · " if op_sym == '*' and unicode_symbols else f" {op_sym} "
            return f"{left_str}{sym_display}{right_str}"
        elif node_type == 'eq':
            left_str = ASTEngine.to_string(node[1], unicode_symbols)
            right_str = ASTEngine.to_string(node[2], unicode_symbols)
            return f"{left_str} = {right_str}"
        return str(node)

    @staticmethod
    def to_sexpr(node: Node) -> str:
        """Serializes AST node to unambiguous Lisp-style S-expression."""
        node_type = node[0]
        if node_type in ('var', 'const'):
            return node[1]
        elif node_type == 'inv':
            return f"(inv {ASTEngine.to_sexpr(node[1])})"
        elif node_type == 'op':
            return f"({node[1]} {ASTEngine.to_sexpr(node[2])} {ASTEngine.to_sexpr(node[3])})"
        elif node_type == 'eq':
            return f"(= {ASTEngine.to_sexpr(node[1])} {ASTEngine.to_sexpr(node[2])})"
        return str(node)

    @staticmethod
    def parse_sexpr(expr_str: str, var_names: Optional[Set[str]] = None, const_names: Optional[Set[str]] = None) -> Node:
        """Parses an S-Expression string into an AST Node."""
        if var_names is None:
            var_names = {'x', 'y', 'z', 'w', 'a', 'b', 'c', 'd', 'u', 'v', 'v1', 'v2', 'v3'}
        if const_names is None:
            const_names = {'e', 'omega', 'omega_0', 'c0', '0', '1', 'iota', 'zeta'}

        clean_str = expr_str.replace('(', ' ( ').replace(')', ' ) ')
        tokens = [t.strip() for t in clean_str.split() if t.strip()]

        def _parse(tok_list: List[str]) -> Node:
            if not tok_list:
                raise ValueError("Unexpected end of tokens in S-expression")
            token = tok_list.pop(0)
            if token == '(':
                if not tok_list:
                    raise ValueError("Unexpected end of tokens after '('")
                op_name = tok_list.pop(0)
                if op_name == '=':
                    left = _parse(tok_list)
                    right = _parse(tok_list)
                    close_tok = tok_list.pop(0)
                    if close_tok != ')':
                        raise ValueError(f"Expected ')', got '{close_tok}'")
                    return ('eq', left, right)
                elif op_name in ('inv', 'rho', 'tau'):
                    child = _parse(tok_list)
                    close_tok = tok_list.pop(0)
                    if close_tok != ')':
                        raise ValueError(f"Expected ')', got '{close_tok}'")
                    return ('inv', child)
                else:
                    left = _parse(tok_list)
                    right = _parse(tok_list)
                    close_tok = tok_list.pop(0)
                    if close_tok != ')':
                        raise ValueError(f"Expected ')', got '{close_tok}'")
                    return ('op', op_name, left, right)
            elif token == ')':
                raise ValueError("Unexpected ')' token in expression")
            else:
                if token in const_names:
                    return ('const', token)
                elif token in var_names or re.match(r'^[a-z_][a-z0-9_]*$', token):
                    return ('var', token)
                return ('const', token)

        result = _parse(tokens)
        if tokens:
            raise ValueError(f"Extra tokens remaining after parse: {tokens}")
        return result

    @staticmethod
    def occurs_in(var_name: str, node: Node) -> bool:
        """Occurs check to prevent infinite cyclic substitution (e.g. x = f(x))."""
        return var_name in ASTEngine.get_variables(node)

    @staticmethod
    def get_variables(node: Node) -> Set[str]:
        """Returns all free variable names in the AST."""
        node_type = node[0]
        if node_type == 'var':
            return {node[1]}
        elif node_type == 'const':
            return set()
        elif node_type == 'inv':
            return ASTEngine.get_variables(node[1])
        elif node_type == 'op':
            return ASTEngine.get_variables(node[2]).union(ASTEngine.get_variables(node[3]))
        elif node_type == 'eq':
            return ASTEngine.get_variables(node[1]).union(ASTEngine.get_variables(node[2]))
        return set()

    @staticmethod
    def get_size(node: Node) -> int:
        """Returns total AST node count."""
        node_type = node[0]
        if node_type in ('var', 'const'):
            return 1
        elif node_type == 'inv':
            return 1 + ASTEngine.get_size(node[1])
        elif node_type in ('op', 'eq'):
            return 1 + ASTEngine.get_size(node[1]) + ASTEngine.get_size(node[2]) if node_type == 'eq' else 1 + ASTEngine.get_size(node[2]) + ASTEngine.get_size(node[3])
        return 1

    @staticmethod
    def get_depth(node: Node) -> int:
        """Returns AST maximum tree depth."""
        node_type = node[0]
        if node_type in ('var', 'const'):
            return 1
        elif node_type == 'inv':
            return 1 + ASTEngine.get_depth(node[1])
        elif node_type == 'op':
            return 1 + max(ASTEngine.get_depth(node[2]), ASTEngine.get_depth(node[3]))
        elif node_type == 'eq':
            return 1 + max(ASTEngine.get_depth(node[1]), ASTEngine.get_depth(node[2]))
        return 1

    @staticmethod
    def substitute(node: Node, subst_map: Dict[str, Node]) -> Node:
        """Substitutes variables with subterms based on mapping."""
        node_type = node[0]
        if node_type == 'var':
            return subst_map.get(node[1], node)
        elif node_type == 'const':
            return node
        elif node_type == 'inv':
            return ('inv', ASTEngine.substitute(node[1], subst_map))
        elif node_type == 'op':
            return ('op', node[1], ASTEngine.substitute(node[2], subst_map), ASTEngine.substitute(node[3], subst_map))
        elif node_type == 'eq':
            return ('eq', ASTEngine.substitute(node[1], subst_map), ASTEngine.substitute(node[2], subst_map))
        return node

    @staticmethod
    def unify(pattern: Node, target: Node, subst_map: Optional[Dict[str, Node]] = None) -> Optional[Dict[str, Node]]:
        """
        Deterministic First-Order Syntactic Pattern Unification.
        Matches 'pattern' against 'target' and produces the substitution map.
        """
        if subst_map is None:
            subst_map = {}

        if pattern[0] == 'var':
            var_name = pattern[1]
            if var_name in subst_map:
                return subst_map if subst_map[var_name] == target else None
            new_subst = subst_map.copy()
            new_subst[var_name] = target
            return new_subst

        if pattern[0] != target[0]:
            return None

        if pattern[0] == 'const':
            return subst_map if pattern[1] == target[1] else None

        if pattern[0] == 'inv':
            return ASTEngine.unify(pattern[1], target[1], subst_map)

        if pattern[0] == 'op':
            if pattern[1] != target[1]:  # operator symbol clash
                return None
            subst = ASTEngine.unify(pattern[2], target[2], subst_map)
            if subst is None:
                return None
            return ASTEngine.unify(pattern[3], target[3], subst)

        if pattern[0] == 'eq':
            subst = ASTEngine.unify(pattern[1], target[1], subst_map)
            if subst is None:
                return None
            return ASTEngine.unify(pattern[2], target[2], subst)

        return None

    @staticmethod
    def get_all_subterm_paths(node: Node, current_path: Optional[List[int]] = None) -> List[Tuple[List[int], Node]]:
        """Returns all subterm paths with Dewey decimal indexing [0, 1, ...]."""
        if current_path is None:
            current_path = []

        results = [(current_path, node)]
        node_type = node[0]

        if node_type == 'inv':
            results.extend(ASTEngine.get_all_subterm_paths(node[1], current_path + [0]))
        elif node_type == 'op':
            results.extend(ASTEngine.get_all_subterm_paths(node[2], current_path + [0]))
            results.extend(ASTEngine.get_all_subterm_paths(node[3], current_path + [1]))
        elif node_type == 'eq':
            results.extend(ASTEngine.get_all_subterm_paths(node[1], current_path + [0]))
            results.extend(ASTEngine.get_all_subterm_paths(node[2], current_path + [1]))

        return results

    @staticmethod
    def get_subterm_at_path(node: Node, path: List[int]) -> Optional[Node]:
        """Navigates to a subterm at a specific path index."""
        current = node
        for idx in path:
            node_type = current[0]
            if node_type == 'inv' and idx == 0:
                current = current[1]
            elif node_type == 'op':
                if idx == 0:
                    current = current[2]
                elif idx == 1:
                    current = current[3]
                else:
                    return None
            elif node_type == 'eq':
                if idx == 0:
                    current = current[1]
                elif idx == 1:
                    current = current[2]
                else:
                    return None
            else:
                return None
        return current

    @staticmethod
    def replace_subterm_at_path(node: Node, path: List[int], replacement: Node) -> Node:
        """Replaces a subterm at the specified path with a new node."""
        if not path:
            return replacement

        idx = path[0]
        rest_path = path[1:]
        node_type = node[0]

        if node_type == 'inv' and idx == 0:
            return ('inv', ASTEngine.replace_subterm_at_path(node[1], rest_path, replacement))
        elif node_type == 'op':
            if idx == 0:
                new_left = ASTEngine.replace_subterm_at_path(node[2], rest_path, replacement)
                return ('op', node[1], new_left, node[3])
            elif idx == 1:
                new_right = ASTEngine.replace_subterm_at_path(node[3], rest_path, replacement)
                return ('op', node[1], node[2], new_right)
        elif node_type == 'eq':
            if idx == 0:
                new_left = ASTEngine.replace_subterm_at_path(node[1], rest_path, replacement)
                return ('eq', new_left, node[2])
            elif idx == 1:
                new_right = ASTEngine.replace_subterm_at_path(node[2], rest_path, replacement)
                return ('eq', node[1], new_right)

        return node
