"""
Dynamic Stochastic Simulation Engine
Native support for DSGE and ABM with unified syntax
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional, Tuple, Union
import numpy as np
import pandas as pd
from scipy.stats import norm, uniform
from scipy.optimize import minimize
import networkx as nx
from .agent_intelligence import IntelligentAgent, AgentPopulation


@dataclass
class Shock:
    """Represents an economic shock"""
    name: str
    shock_type: str  # "monetary", "fiscal", "exogenous", "supply", "demand"
    magnitude: float
    persistence: float = 0.0
    distribution: str = "normal"  # "normal", "uniform", "exponential"
    parameters: Dict[str, float] = field(default_factory=dict)


@dataclass
class DynamicSystem:
    """Represents a dynamic economic system"""
    variables: Dict[str, float]
    equations: Dict[str, Callable]
    constraints: List[Callable] = field(default_factory=list)
    shocks: List[Shock] = field(default_factory=list)
    time_horizon: int = 100


class DSGESolver:
    """Dynamic Stochastic General Equilibrium solver"""
    
    def __init__(self):
        self.steady_state_cache: Dict[str, Dict[str, float]] = {}
        self.perturbation_order: int = 2
    
    def solve_steady_state(self, system: DynamicSystem) -> Dict[str, float]:
        """Find steady state of the DSGE system"""
        
        def steady_state_equations(vars_array):
            """System of equations for steady state"""
            equations = []
            var_names = list(system.variables.keys())
            
            for i, var_name in enumerate(var_names):
                var_dict = dict(zip(var_names, vars_array))
                # Evaluate equation at steady state (no time subscripts)
                equation_value = system.equations[var_name](var_dict)
                equations.append(equation_value)
            
            return equations
        
        # Initial guess
        initial_guess = list(system.variables.values())
        
        try:
            solution = minimize(
                lambda x: sum(eq**2 for eq in steady_state_equations(x)),
                initial_guess,
                method='BFGS'
            )
            
            if solution.success:
                steady_state = dict(zip(system.variables.keys(), solution.x))
                self.steady_state_cache[str(system)] = steady_state
                return steady_state
            else:
                raise ValueError("Steady state solution failed")
                
        except Exception as e:
            raise ValueError(f"Error solving steady state: {e}")
    
    def linearize_system(self, system: DynamicSystem, 
                        steady_state: Dict[str, float]) -> Tuple[np.ndarray, np.ndarray]:
        """Linearize the system around steady state"""
        
        var_names = list(system.variables.keys())
        n_vars = len(var_names)
        
        # Jacobian matrices (simplified numerical differentiation)
        A = np.zeros((n_vars, n_vars))  # Current period
        B = np.zeros((n_vars, n_vars))  # Next period
        
        eps = 1e-6
        
        for i, var_name in enumerate(var_names):
            for j, other_var in enumerate(var_names):
                # Current period derivative
                var_dict_plus = steady_state.copy()
                var_dict_plus[other_var] += eps
                var_dict_minus = steady_state.copy()
                var_dict_minus[other_var] -= eps
                
                derivative = (system.equations[var_name](var_dict_plus) - 
                            system.equations[var_name](var_dict_minus)) / (2 * eps)
                A[i, j] = derivative
        
        return A, B
    
    def solve_dsge(self, system: DynamicSystem, 
                  method: str = "perturbation") -> Dict[str, Any]:
        """Solve DSGE system using specified method"""
        
        if method == "perturbation":
            return self._solve_perturbation(system)
        elif method == "value_function":
            return self._solve_value_function(system)
        else:
            raise ValueError(f"Unknown DSGE solution method: {method}")
    
    def _solve_perturbation(self, system: DynamicSystem) -> Dict[str, Any]:
        """Solve using perturbation methods"""
        
        # Find steady state
        steady_state = self.solve_steady_state(system)
        
        # Linearize system
        A, B = self.linearize_system(system, steady_state)
        
        # Solve linear system (simplified)
        try:
            # For linear systems: A * x_t + B * x_{t+1} = 0
            # This is a simplified implementation
            eigenvalues, eigenvectors = np.linalg.eig(np.linalg.inv(B) @ A)
            
            # Select stable eigenvalues
            stable_mask = np.abs(eigenvalues) < 1
            stable_eigenvalues = eigenvalues[stable_mask]
            stable_eigenvectors = eigenvectors[:, stable_mask]
            
            return {
                'steady_state': steady_state,
                'eigenvalues': eigenvalues,
                'stable_eigenvalues': stable_eigenvalues,
                'stable_eigenvectors': stable_eigenvectors,
                'method': 'perturbation',
                'success': True
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'method': 'perturbation',
                'success': False
            }
    
    def _solve_value_function(self, system: DynamicSystem) -> Dict[str, Any]:
        """Solve using value function iteration"""
        # Placeholder for value function iteration
        return {
            'method': 'value_function',
            'success': False,
            'error': 'Value function iteration not yet implemented'
        }
    
    def simulate_dsge(self, system: DynamicSystem, 
                     solution: Dict[str, Any], 
                     n_periods: int = 1000,
                     n_simulations: int = 1000) -> Dict[str, np.ndarray]:
        """Simulate DSGE system with Monte Carlo"""
        
        if not solution['success']:
            raise ValueError("Cannot simulate with failed solution")
        
        steady_state = solution['steady_state']
        var_names = list(system.variables.keys())
        n_vars = len(var_names)
        
        # Initialize results
        results = {var: np.zeros((n_simulations, n_periods)) for var in var_names}
        
        for sim in range(n_simulations):
            # Initialize at steady state
            current_state = np.array([steady_state[var] for var in var_names])
            
            for t in range(n_periods):
                # Store current state
                for i, var in enumerate(var_names):
                    results[var][sim, t] = current_state[i]
                
                # Apply shocks
                shock_effects = np.zeros(n_vars)
                for shock in system.shocks:
                    shock_value = self._generate_shock_value(shock)
                    # Apply shock effect (simplified)
                    shock_effects += shock_value * np.random.normal(0, 0.01, n_vars)
                
                # Update state (simplified linear dynamics)
                if 'stable_eigenvectors' in solution:
                    # Use stable dynamics
                    next_state = current_state + shock_effects
                else:
                    # Random walk (fallback)
                    next_state = current_state + np.random.normal(0, 0.01, n_vars)
                
                current_state = next_state
        
        return results
    
    def _generate_shock_value(self, shock: Shock) -> float:
        """Generate shock value based on distribution"""
        if shock.distribution == "normal":
            return np.random.normal(0, shock.magnitude)
        elif shock.distribution == "uniform":
            return np.random.uniform(-shock.magnitude, shock.magnitude)
        elif shock.distribution == "exponential":
            return np.random.exponential(shock.magnitude)
        else:
            return np.random.normal(0, shock.magnitude)


class ABMSimulator:
    """Agent-Based Model simulator"""
    
    def __init__(self):
        self.agent_population: Optional[AgentPopulation] = None
        self.network_topology: Optional[nx.Graph] = None
    
    def create_agent_network(self, n_agents: int, 
                           network_type: str = "random") -> nx.Graph:
        """Create network topology for agent interactions"""
        
        if network_type == "random":
            graph = nx.erdos_renyi_graph(n_agents, 0.1)
        elif network_type == "scale_free":
            graph = nx.barabasi_albert_graph(n_agents, 3)
        elif network_type == "small_world":
            graph = nx.watts_strogatz_graph(n_agents, 6, 0.1)
        elif network_type == "complete":
            graph = nx.complete_graph(n_agents)
        else:
            raise ValueError(f"Unknown network type: {network_type}")
        
        self.network_topology = graph
        return graph
    
    def simulate_abm(self, agent_population: AgentPopulation,
                    n_periods: int = 1000,
                    network_effects: bool = True) -> Dict[str, List]:
        """Simulate Agent-Based Model"""
        
        self.agent_population = agent_population
        results = {
            'period': [],
            'agent_states': [],
            'aggregate_variables': [],
            'network_metrics': []
        }
        
        # Initialize market state
        market_state = {'price': 1.0, 'quantity': 100.0, 'wealth': 1000.0}
        
        for period in range(n_periods):
            period_results = {
                'period': period,
                'agent_decisions': {},
                'agent_states': {},
                'market_state': market_state.copy()
            }
            
            # Each agent makes decisions
            for agent in agent_population.agents:
                # Apply network effects if enabled
                if network_effects and self.network_topology:
                    neighbor_influence = self._get_neighbor_influence(agent)
                    market_state.update(neighbor_influence)
                
                decision = agent.make_decision(market_state)
                period_results['agent_decisions'][agent.name] = decision
                period_results['agent_states'][agent.name] = {
                    'wealth': agent.state.wealth,
                    'beliefs': agent.state.beliefs.copy()
                }
            
            # Aggregate decisions and update market
            aggregate_decision = self._aggregate_decisions(period_results['agent_decisions'])
            market_state = self._update_market_state(market_state, aggregate_decision)
            
            # Agents learn from experience
            for agent in agent_population.agents:
                agent.learn_from_experience(market_state)
            
            # Store results
            results['period'].append(period)
            results['agent_states'].append(period_results['agent_states'])
            results['aggregate_variables'].append(market_state.copy())
            
            # Calculate network metrics
            if self.network_topology:
                network_metrics = self._calculate_network_metrics()
                results['network_metrics'].append(network_metrics)
        
        return results
    
    def _get_neighbor_influence(self, agent: IntelligentAgent) -> Dict[str, float]:
        """Get influence from neighboring agents"""
        if not self.network_topology:
            return {}
        
        agent_id = int(agent.name.split('_')[1])  # Extract agent ID
        neighbors = list(self.network_topology.neighbors(agent_id))
        
        influence = {}
        for neighbor_id in neighbors:
            neighbor_agent = self.agent_population.agents[neighbor_id]
            # Simple influence mechanism
            for var, value in neighbor_agent.state.beliefs.items():
                if var not in influence:
                    influence[var] = 0
                influence[var] += value * 0.1  # 10% influence
        
        return influence
    
    def _aggregate_decisions(self, decisions: Dict[str, Dict[str, float]]) -> Dict[str, float]:
        """Aggregate individual agent decisions"""
        aggregate = {}
        
        for agent_name, decision in decisions.items():
            for variable, value in decision.items():
                if variable not in aggregate:
                    aggregate[variable] = 0
                aggregate[variable] += value
        
        return aggregate
    
    def _update_market_state(self, current_state: Dict[str, float], 
                           aggregate_decision: Dict[str, float]) -> Dict[str, float]:
        """Update market state based on aggregate decisions"""
        new_state = current_state.copy()
        
        for variable, change in aggregate_decision.items():
            if variable in new_state:
                new_state[variable] += change * 0.01  # Small impact factor
        
        return new_state
    
    def _calculate_network_metrics(self) -> Dict[str, float]:
        """Calculate network-level metrics"""
        if not self.network_topology:
            return {}
        
        return {
            'clustering_coefficient': nx.average_clustering(self.network_topology),
            'average_path_length': nx.average_shortest_path_length(self.network_topology),
            'density': nx.density(self.network_topology),
            'assortativity': nx.degree_assortativity_coefficient(self.network_topology)
        }


class UnifiedSimulationEngine:
    """Unified engine for both DSGE and ABM simulation"""
    
    def __init__(self):
        self.dsge_solver = DSGESolver()
        self.abm_simulator = ABMSimulator()
    
    def simulate_model(self, model_type: str, 
                      system: DynamicSystem = None,
                      agent_population: AgentPopulation = None,
                      n_periods: int = 1000,
                      n_simulations: int = 1000) -> Dict[str, Any]:
        """Simulate model using unified interface"""
        
        if model_type == "DSGE":
            if system is None:
                raise ValueError("DSGE simulation requires DynamicSystem")
            
            # Solve DSGE
            solution = self.dsge_solver.solve_dsge(system)
            
            # Simulate
            simulation_results = self.dsge_solver.simulate_dsge(
                system, solution, n_periods, n_simulations
            )
            
            return {
                'model_type': 'DSGE',
                'solution': solution,
                'simulation_results': simulation_results,
                'success': solution['success']
            }
        
        elif model_type == "ABM":
            if agent_population is None:
                raise ValueError("ABM simulation requires AgentPopulation")
            
            # Simulate ABM
            simulation_results = self.abm_simulator.simulate_abm(
                agent_population, n_periods
            )
            
            return {
                'model_type': 'ABM',
                'simulation_results': simulation_results,
                'success': True
            }
        
        elif model_type == "Hybrid":
            # Combine DSGE and ABM
            if system is None or agent_population is None:
                raise ValueError("Hybrid simulation requires both DynamicSystem and AgentPopulation")
            
            # Run both simulations
            dsge_results = self.simulate_model("DSGE", system, n_periods=n_periods)
            abm_results = self.simulate_model("ABM", agent_population, n_periods=n_periods)
            
            # Combine results
            return {
                'model_type': 'Hybrid',
                'dsge_results': dsge_results,
                'abm_results': abm_results,
                'success': dsge_results['success'] and abm_results['success']
            }
        
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    def inject_shocks(self, system: DynamicSystem, 
                     shock_list: List[Shock]) -> DynamicSystem:
        """Inject shocks into the system"""
        system.shocks.extend(shock_list)
        return system
    
    def run_counterfactual(self, base_system: DynamicSystem,
                          counterfactual_changes: Dict[str, float]) -> Dict[str, Any]:
        """Run counterfactual analysis"""
        
        # Create counterfactual system
        counterfactual_system = DynamicSystem(
            variables={**base_system.variables, **counterfactual_changes},
            equations=base_system.equations,
            constraints=base_system.constraints,
            shocks=base_system.shocks,
            time_horizon=base_system.time_horizon
        )
        
        # Solve both systems
        base_solution = self.dsge_solver.solve_dsge(base_system)
        counterfactual_solution = self.dsge_solver.solve_dsge(counterfactual_system)
        
        # Compare results
        comparison = {}
        for var in base_system.variables:
            if var in base_solution['steady_state'] and var in counterfactual_solution['steady_state']:
                comparison[var] = {
                    'base': base_solution['steady_state'][var],
                    'counterfactual': counterfactual_solution['steady_state'][var],
                    'difference': (counterfactual_solution['steady_state'][var] - 
                                 base_solution['steady_state'][var])
                }
        
        return {
            'base_solution': base_solution,
            'counterfactual_solution': counterfactual_solution,
            'comparison': comparison,
            'success': base_solution['success'] and counterfactual_solution['success']
        }
