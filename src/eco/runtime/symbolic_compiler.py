"""
Economic Symbolic Compiler
Recognizes economics-specific relationships and simplifies expressions
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Callable, Any, Optional, Tuple
import sympy as sp
from sympy import symbols, diff, simplify, expand, factor, solve
import numpy as np


@dataclass
class EconomicConcept:
    """Represents an economic concept with its mathematical properties"""
    name: str
    concept_type: str  # "elasticity", "marginal_cost", "utility", "production_function"
    mathematical_form: str
    properties: Dict[str, Any]
    constraints: List[str]


class EconomicSymbolicCompiler:
    """Compiler that understands economic relationships"""
    
    def __init__(self):
        self.economic_concepts: Dict[str, EconomicConcept] = {}
        self.symbol_mappings: Dict[str, sp.Symbol] = {}
        self._initialize_economic_concepts()
    
    def _initialize_economic_concepts(self):
        """Initialize common economic concepts"""
        
        # Production functions
        self.economic_concepts['cobb_douglas'] = EconomicConcept(
            name="Cobb-Douglas Production Function",
            concept_type="production_function",
            mathematical_form="Y = A * K^alpha * L^(1-alpha)",
            properties={
                "returns_to_scale": "constant",
                "elasticity_substitution": 1,
                "marginal_products": ["MPK = alpha * Y/K", "MPL = (1-alpha) * Y/L"]
            },
            constraints=["alpha > 0", "alpha < 1", "A > 0"]
        )
        
        # Utility functions
        self.economic_concepts['cobb_douglas_utility'] = EconomicConcept(
            name="Cobb-Douglas Utility",
            concept_type="utility",
            mathematical_form="U = C1^alpha * C2^(1-alpha)",
            properties={
                "marginal_utilities": ["MU1 = alpha * U/C1", "MU2 = (1-alpha) * U/C2"],
                "mrs": "MRS = (alpha/(1-alpha)) * (C2/C1)"
            },
            constraints=["alpha > 0", "alpha < 1"]
        )
        
        # Elasticity concepts
        self.economic_concepts['price_elasticity'] = EconomicConcept(
            name="Price Elasticity of Demand",
            concept_type="elasticity",
            mathematical_form="epsilon = (dQ/dP) * (P/Q)",
            properties={
                "interpretation": "percentage change in quantity per percentage change in price",
                "range": "epsilon < 0 for normal goods"
            },
            constraints=["Q > 0", "P > 0"]
        )
        
        # Marginal concepts
        self.economic_concepts['marginal_cost'] = EconomicConcept(
            name="Marginal Cost",
            concept_type="marginal_cost",
            mathematical_form="MC = dTC/dQ",
            properties={
                "relationship": "MC = dVC/dQ for variable costs",
                "shapes": ["U-shaped", "constant", "increasing"]
            },
            constraints=["Q > 0"]
        )
    
    def parse_economic_expression(self, expression: str) -> sp.Expr:
        """Parse economic expression and identify concepts"""
        
        # Create symbols for variables
        variables = self._extract_variables(expression)
        for var in variables:
            if var not in self.symbol_mappings:
                self.symbol_mappings[var] = symbols(var)
        
        # Parse expression
        try:
            expr = sp.sympify(expression)
            return expr
        except Exception as e:
            raise ValueError(f"Error parsing expression '{expression}': {e}")
    
    def _extract_variables(self, expression: str) -> List[str]:
        """Extract variables from expression"""
        import re
        # Simple variable extraction (could be enhanced)
        variables = re.findall(r'\b[A-Za-z][A-Za-z0-9_]*\b', expression)
        return list(set(variables))
    
    def identify_economic_concepts(self, expression: sp.Expr) -> List[str]:
        """Identify economic concepts in expression"""
        identified_concepts = []
        
        expr_str = str(expression)
        
        # Check for production functions
        if self._is_cobb_douglas_production(expression):
            identified_concepts.append('cobb_douglas')
        
        # Check for utility functions
        if self._is_cobb_douglas_utility(expression):
            identified_concepts.append('cobb_douglas_utility')
        
        # Check for elasticity patterns
        if self._is_elasticity_expression(expression):
            identified_concepts.append('price_elasticity')
        
        # Check for marginal concepts
        if self._is_marginal_expression(expression):
            identified_concepts.append('marginal_cost')
        
        return identified_concepts
    
    def _is_cobb_douglas_production(self, expression: sp.Expr) -> bool:
        """Check if expression is Cobb-Douglas production function"""
        expr_str = str(expression)
        # Look for patterns like A * K^alpha * L^(1-alpha)
        return ('**' in expr_str or '^' in expr_str) and ('*' in expr_str)
    
    def _is_cobb_douglas_utility(self, expression: sp.Expr) -> bool:
        """Check if expression is Cobb-Douglas utility function"""
        expr_str = str(expression)
        return ('**' in expr_str or '^' in expr_str) and ('*' in expr_str)
    
    def _is_elasticity_expression(self, expression: sp.Expr) -> bool:
        """Check if expression represents elasticity"""
        expr_str = str(expression)
        return 'd' in expr_str and '/' in expr_str  # Derivative divided by variable
    
    def _is_marginal_expression(self, expression: sp.Expr) -> bool:
        """Check if expression represents marginal concept"""
        expr_str = str(expression)
        return 'd' in expr_str  # Contains derivative
    
    def simplify_economic_expression(self, expression: sp.Expr, 
                                   context: str = "general") -> sp.Expr:
        """Simplify expression with economic meaning"""
        
        # Identify economic concepts
        concepts = self.identify_economic_concepts(expression)
        
        if not concepts:
            # Standard algebraic simplification
            return simplify(expression)
        
        # Economic-specific simplifications
        simplified = expression
        
        for concept_name in concepts:
            concept = self.economic_concepts[concept_name]
            
            if concept_name == 'cobb_douglas':
                simplified = self._simplify_cobb_douglas(simplified)
            elif concept_name == 'price_elasticity':
                simplified = self._simplify_elasticity(simplified)
            elif concept_name == 'marginal_cost':
                simplified = self._simplify_marginal(simplified)
        
        return simplified
    
    def _simplify_cobb_douglas(self, expression: sp.Expr) -> sp.Expr:
        """Simplify Cobb-Douglas expressions"""
        # Apply Cobb-Douglas specific simplifications
        # e.g., combine like terms, factor out common terms
        
        # Expand first
        expanded = expand(expression)
        
        # Factor
        factored = factor(expanded)
        
        return factored
    
    def _simplify_elasticity(self, expression: sp.Expr) -> sp.Expr:
        """Simplify elasticity expressions"""
        # Elasticity-specific simplifications
        return simplify(expression)
    
    def _simplify_marginal(self, expression: sp.Expr) -> sp.Expr:
        """Simplify marginal expressions"""
        # Marginal-specific simplifications
        return simplify(expression)
    
    def compute_economic_derivatives(self, expression: sp.Expr, 
                                   variable: str) -> Dict[str, sp.Expr]:
        """Compute economic derivatives"""
        
        if variable not in self.symbol_mappings:
            raise ValueError(f"Variable '{variable}' not found")
        
        var_symbol = self.symbol_mappings[variable]
        
        # First derivative (marginal)
        marginal = diff(expression, var_symbol)
        
        # Second derivative (curvature)
        second_derivative = diff(expression, var_symbol, 2)
        
        # Elasticity
        elasticity = (marginal * var_symbol) / expression
        
        return {
            'marginal': marginal,
            'second_derivative': second_derivative,
            'elasticity': elasticity
        }
    
    def solve_economic_equilibrium(self, equations: List[sp.Expr], 
                                 variables: List[str]) -> Dict[str, sp.Expr]:
        """Solve economic equilibrium conditions"""
        
        # Convert variable names to symbols
        var_symbols = [self.symbol_mappings.get(var, symbols(var)) for var in variables]
        
        try:
            solutions = solve(equations, var_symbols, dict=True)
            
            if solutions:
                return solutions[0]  # Return first solution
            else:
                return {}
                
        except Exception as e:
            raise ValueError(f"Error solving equilibrium: {e}")
    
    def analyze_economic_properties(self, expression: sp.Expr) -> Dict[str, Any]:
        """Analyze economic properties of expression"""
        
        properties = {}
        
        # Identify concepts
        concepts = self.identify_economic_concepts(expression)
        properties['concepts'] = concepts
        
        # Compute derivatives for each variable
        variables = list(expression.free_symbols)
        derivatives = {}
        
        for var in variables:
            var_name = str(var)
            derivatives[var_name] = self.compute_economic_derivatives(expression, var_name)
        
        properties['derivatives'] = derivatives
        
        # Check economic constraints
        constraints_satisfied = self._check_economic_constraints(expression, concepts)
        properties['constraints_satisfied'] = constraints_satisfied
        
        # Economic interpretation
        interpretation = self._generate_economic_interpretation(expression, concepts)
        properties['interpretation'] = interpretation
        
        return properties
    
    def _check_economic_constraints(self, expression: sp.Expr, 
                                  concepts: List[str]) -> Dict[str, bool]:
        """Check if economic constraints are satisfied"""
        
        constraints = {}
        
        for concept_name in concepts:
            concept = self.economic_concepts[concept_name]
            
            for constraint in concept.constraints:
                # Simplified constraint checking
                constraints[f"{concept_name}_{constraint}"] = True  # Placeholder
        
        return constraints
    
    def _generate_economic_interpretation(self, expression: sp.Expr, 
                                       concepts: List[str]) -> str:
        """Generate economic interpretation of expression"""
        
        if not concepts:
            return "Standard mathematical expression"
        
        interpretations = []
        
        for concept_name in concepts:
            concept = self.economic_concepts[concept_name]
            
            if concept_name == 'cobb_douglas':
                interpretations.append("Cobb-Douglas production function with constant returns to scale")
            elif concept_name == 'price_elasticity':
                interpretations.append("Price elasticity of demand")
            elif concept_name == 'marginal_cost':
                interpretations.append("Marginal cost function")
        
        return "; ".join(interpretations)
    
    def compile_economic_model(self, model_expressions: Dict[str, str]) -> Dict[str, Any]:
        """Compile entire economic model"""
        
        compiled_model = {
            'expressions': {},
            'concepts': {},
            'properties': {},
            'equilibrium': {}
        }
        
        # Parse and analyze each expression
        for var_name, expr_str in model_expressions.items():
            try:
                # Parse expression
                expression = self.parse_economic_expression(expr_str)
                compiled_model['expressions'][var_name] = expression
                
                # Identify concepts
                concepts = self.identify_economic_concepts(expression)
                compiled_model['concepts'][var_name] = concepts
                
                # Analyze properties
                properties = self.analyze_economic_properties(expression)
                compiled_model['properties'][var_name] = properties
                
            except Exception as e:
                compiled_model['expressions'][var_name] = f"Error: {e}"
        
        return compiled_model
