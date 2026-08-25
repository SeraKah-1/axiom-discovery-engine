"""
Unit Tests for Group Theory Axiom Generation (Standard & Obfuscated).
"""
import pytest
from core.axiom_generator import ObfuscatedGroupAxiomGenerator
from core.ast_engine import ASTEngine

def test_standard_group_axioms_generation():
    suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=False)
    assert suite.name == "Group_Theory_Standard"
    assert suite.symbol_map['binary_op'] == '*'
    assert suite.symbol_map['identity_element'] == 'e'
    assert len(suite.axioms) == 3
    assert len(suite.target_theorems) >= 4

def test_obfuscated_group_axioms_generation():
    suite = ObfuscatedGroupAxiomGenerator.generate(obfuscate=True, seed_idx=0)
    assert "Obfuscated" in suite.name
    assert suite.symbol_map['binary_op'] == '⊙'
    assert suite.symbol_map['identity_element'] == 'ω₀'
    
    # Check that variables in axioms match the obfuscated operator
    assoc_name, assoc_ast = suite.axioms[0]
    assert assoc_name == "Axiom_Associativity"
    assert assoc_ast[1][1] == '⊙'  # operator in LHS of associativity
