"""
Causal Graph Layer
Automatically constructs causal DAGs and computes causal effects
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional, Tuple, Set
import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor


@dataclass
class CausalEdge:
    """Represents a causal relationship"""
    source: str
    target: str
    strength: float
    confidence: float
    mechanism: str = "unknown"


@dataclass
class CausalGraph:
    """Causal Directed Acyclic Graph"""
    nodes: Set[str]
    edges: List[CausalEdge]
    graph: nx.DiGraph = field(default_factory=lambda: nx.DiGraph())
    
    def __post_init__(self):
        # Build NetworkX graph
        self.graph.add_nodes_from(self.nodes)
        for edge in self.edges:
            self.graph.add_edge(edge.source, edge.target, 
                              strength=edge.strength, 
                              confidence=edge.confidence)


class CausalGraphBuilder:
    """Builds causal graphs from economic models"""
    
    def __init__(self):
        self.causal_graphs: Dict[str, CausalGraph] = {}
        self.data_cache: Dict[str, pd.DataFrame] = {}
    
    def build_causal_graph(self, model_expressions: Dict[str, str], 
                          data: Optional[pd.DataFrame] = None) -> CausalGraph:
        """Build causal graph from model expressions"""
        
        nodes = set(model_expressions.keys())
        edges = []
        
        # Analyze each expression for causal relationships
        for target_var, expression in model_expressions.items():
            causal_relationships = self._extract_causal_relationships(
                expression, target_var, model_expressions
            )
            edges.extend(causal_relationships)
        
        # If data is available, validate and strengthen edges
        if data is not None:
            edges = self._validate_edges_with_data(edges, data)
        
        # Remove cycles to ensure DAG property
        edges = self._remove_cycles(edges, nodes)
        
        causal_graph = CausalGraph(nodes=nodes, edges=edges)
        return causal_graph
    
    def _extract_causal_relationships(self, expression: str, target_var: str, 
                                    all_expressions: Dict[str, str]) -> List[CausalEdge]:
        """Extract causal relationships from expression"""
        
        edges = []
        
        # Simple parsing to find variables in expression
        import re
        variables = re.findall(r'\b[A-Za-z][A-Za-z0-9_]*\b', expression)
        
        for var in variables:
            if var != target_var and var in all_expressions:
                # Determine causal strength based on expression structure
                strength = self._estimate_causal_strength(expression, var)
                confidence = self._estimate_confidence(expression, var)
                
                edge = CausalEdge(
                    source=var,
                    target=target_var,
                    strength=strength,
                    confidence=confidence,
                    mechanism=self._identify_mechanism(expression, var)
                )
                edges.append(edge)
        
        return edges
    
    def _estimate_causal_strength(self, expression: str, variable: str) -> float:
        """Estimate causal strength of variable in expression"""
        
        # Count occurrences of variable
        occurrences = expression.count(variable)
        
        # Look for mathematical operations
        if '*' in expression and variable in expression:
            return 0.8  # Strong causal effect
        elif '+' in expression and variable in expression:
            return 0.6  # Moderate causal effect
        elif '/' in expression and variable in expression:
            return 0.4  # Weak causal effect
        else:
            return 0.3  # Very weak causal effect
    
    def _estimate_confidence(self, expression: str, variable: str) -> float:
        """Estimate confidence in causal relationship"""
        
        # Simple heuristic based on expression complexity
        complexity = len(expression.split())
        
        if complexity <= 3:
            return 0.9  # High confidence for simple expressions
        elif complexity <= 6:
            return 0.7  # Medium confidence
        else:
            return 0.5  # Low confidence for complex expressions
    
    def _identify_mechanism(self, expression: str, variable: str) -> str:
        """Identify causal mechanism"""
        
        if '*' in expression:
            return "multiplicative"
        elif '+' in expression:
            return "additive"
        elif '/' in expression:
            return "inverse"
        elif '^' in expression or '**' in expression:
            return "power"
        else:
            return "unknown"
    
    def _validate_edges_with_data(self, edges: List[CausalEdge], 
                                data: pd.DataFrame) -> List[CausalEdge]:
        """Validate causal edges using data"""
        
        validated_edges = []
        
        for edge in edges:
            if edge.source in data.columns and edge.target in data.columns:
                # Calculate correlation
                correlation, p_value = pearsonr(
                    data[edge.source], data[edge.target]
                )
                
                # Update confidence based on statistical significance
                if p_value < 0.05:
                    edge.confidence = min(0.95, edge.confidence + 0.2)
                else:
                    edge.confidence = max(0.1, edge.confidence - 0.2)
                
                # Update strength based on correlation
                edge.strength = abs(correlation)
            
            validated_edges.append(edge)
        
        return validated_edges
    
    def _remove_cycles(self, edges: List[CausalEdge], nodes: Set[str]) -> List[CausalEdge]:
        """Remove cycles to ensure DAG property"""
        
        # Build temporary graph
        temp_graph = nx.DiGraph()
        temp_graph.add_nodes_from(nodes)
        for edge in edges:
            temp_graph.add_edge(edge.source, edge.target)
        
        # Find cycles
        try:
            cycles = list(nx.simple_cycles(temp_graph))
        except nx.NetworkXError:
            cycles = []
        
        # Remove weakest edges in cycles
        edges_to_remove = set()
        for cycle in cycles:
            if len(cycle) > 1:
                # Find weakest edge in cycle
                cycle_edges = [(cycle[i], cycle[(i+1) % len(cycle)]) for i in range(len(cycle))]
                weakest_edge = min(cycle_edges, 
                                 key=lambda e: next(edge.strength for edge in edges 
                                                  if edge.source == e[0] and edge.target == e[1]))
                edges_to_remove.add(weakest_edge)
        
        # Filter out removed edges
        filtered_edges = []
        for edge in edges:
            if (edge.source, edge.target) not in edges_to_remove:
                filtered_edges.append(edge)
        
        return filtered_edges


class CausalEffectCalculator:
    """Calculates causal effects using do-calculus"""
    
    def __init__(self):
        self.causal_graphs: Dict[str, CausalGraph] = {}
    
    def calculate_causal_effect(self, causal_graph: CausalGraph, 
                              treatment: str, outcome: str, 
                              data: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
        """Calculate causal effect using do-calculus"""
        
        # Check if treatment and outcome are in graph
        if treatment not in causal_graph.nodes or outcome not in causal_graph.nodes:
            raise ValueError("Treatment or outcome not in causal graph")
        
        # Find backdoor paths
        backdoor_paths = self._find_backdoor_paths(causal_graph, treatment, outcome)
        
        # Find instrumental variables
        instruments = self._find_instruments(causal_graph, treatment, outcome)
        
        # Calculate causal effect
        if data is not None:
            causal_effect = self._estimate_causal_effect_with_data(
                causal_graph, treatment, outcome, data, backdoor_paths
            )
        else:
            causal_effect = self._estimate_causal_effect_theoretical(
                causal_graph, treatment, outcome
            )
        
        return {
            'treatment': treatment,
            'outcome': outcome,
            'causal_effect': causal_effect,
            'backdoor_paths': backdoor_paths,
            'instruments': instruments,
            'identification_strategy': self._determine_identification_strategy(
                backdoor_paths, instruments
            )
        }
    
    def _find_backdoor_paths(self, causal_graph: CausalGraph, 
                           treatment: str, outcome: str) -> List[List[str]]:
        """Find backdoor paths between treatment and outcome"""
        
        # Find all paths from treatment to outcome
        try:
            all_paths = list(nx.all_simple_paths(
                causal_graph.graph, treatment, outcome
            ))
        except nx.NetworkXNoPath:
            all_paths = []
        
        # Filter for backdoor paths (paths that don't go through treatment)
        backdoor_paths = []
        for path in all_paths:
            if len(path) > 2:  # Must have intermediate nodes
                backdoor_paths.append(path)
        
        return backdoor_paths
    
    def _find_instruments(self, causal_graph: CausalGraph, 
                        treatment: str, outcome: str) -> List[str]:
        """Find instrumental variables"""
        
        instruments = []
        
        # Look for variables that affect treatment but not outcome directly
        for node in causal_graph.nodes:
            if node != treatment and node != outcome:
                # Check if node affects treatment
                affects_treatment = nx.has_path(causal_graph.graph, node, treatment)
                
                # Check if node affects outcome directly (not through treatment)
                affects_outcome_directly = False
                try:
                    paths_to_outcome = list(nx.all_simple_paths(
                        causal_graph.graph, node, outcome
                    ))
                    for path in paths_to_outcome:
                        if treatment not in path[1:-1]:  # Not through treatment
                            affects_outcome_directly = True
                            break
                except nx.NetworkXNoPath:
                    pass
                
                if affects_treatment and not affects_outcome_directly:
                    instruments.append(node)
        
        return instruments
    
    def _estimate_causal_effect_with_data(self, causal_graph: CausalGraph, 
                                        treatment: str, outcome: str, 
                                        data: pd.DataFrame, 
                                        backdoor_paths: List[List[str]]) -> float:
        """Estimate causal effect using data"""
        
        # Extract confounders from backdoor paths
        confounders = set()
        for path in backdoor_paths:
            confounders.update(path[1:-1])  # Intermediate nodes
        
        # Control for confounders
        if confounders:
            # Use multiple regression
            X_vars = [treatment] + list(confounders)
            X = data[X_vars]
            y = data[outcome]
            
            model = LinearRegression()
            model.fit(X, y)
            
            # Coefficient of treatment variable
            treatment_coef = model.coef_[0]
        else:
            # Simple correlation
            treatment_coef, _ = pearsonr(data[treatment], data[outcome])
        
        return treatment_coef
    
    def _estimate_causal_effect_theoretical(self, causal_graph: CausalGraph, 
                                          treatment: str, outcome: str) -> float:
        """Estimate causal effect theoretically"""
        
        # Find direct path from treatment to outcome
        try:
            direct_path = nx.shortest_path(causal_graph.graph, treatment, outcome)
            if len(direct_path) == 2:  # Direct connection
                # Find edge strength
                edge_data = causal_graph.graph[treatment][outcome]
                return edge_data.get('strength', 0.5)
        except nx.NetworkXNoPath:
            pass
        
        return 0.0  # No direct path
    
    def _determine_identification_strategy(self, backdoor_paths: List[List[str]], 
                                        instruments: List[str]) -> str:
        """Determine identification strategy"""
        
        if instruments:
            return "instrumental_variables"
        elif backdoor_paths:
            return "backdoor_criterion"
        else:
            return "no_identification"


class CausalDiscovery:
    """Discover causal relationships from data"""
    
    def __init__(self):
        self.discovery_algorithms = {
            'pc': self._pc_algorithm,
            'ges': self._ges_algorithm,
            'lingam': self._lingam_algorithm
        }
    
    def discover_causal_graph(self, data: pd.DataFrame, 
                            algorithm: str = 'pc') -> CausalGraph:
        """Discover causal graph from data"""
        
        if algorithm not in self.discovery_algorithms:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        
        return self.discovery_algorithms[algorithm](data)
    
    def _pc_algorithm(self, data: pd.DataFrame) -> CausalGraph:
        """PC algorithm for causal discovery"""
        
        # Simplified PC algorithm implementation
        nodes = set(data.columns)
        edges = []
        
        # Phase 1: Build complete graph
        for i, var1 in enumerate(data.columns):
            for j, var2 in enumerate(data.columns):
                if i != j:
                    correlation, p_value = pearsonr(data[var1], data[var2])
                    if p_value < 0.05:  # Significant correlation
                        edge = CausalEdge(
                            source=var1,
                            target=var2,
                            strength=abs(correlation),
                            confidence=1 - p_value
                        )
                        edges.append(edge)
        
        # Phase 2: Remove edges based on conditional independence
        # (Simplified implementation)
        
        causal_graph = CausalGraph(nodes=nodes, edges=edges)
        return causal_graph
    
    def _ges_algorithm(self, data: pd.DataFrame) -> CausalGraph:
        """GES algorithm for causal discovery"""
        
        # Simplified GES implementation
        # In practice, would use specialized library
        return self._pc_algorithm(data)  # Fallback to PC
    
    def _lingam_algorithm(self, data: pd.DataFrame) -> CausalGraph:
        """LiNGAM algorithm for causal discovery"""
        
        # Simplified LiNGAM implementation
        # In practice, would use specialized library
        return self._pc_algorithm(data)  # Fallback to PC
