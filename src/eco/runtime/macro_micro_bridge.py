"""
Macro-Micro Bridge Engine
Combines micro-level agent behaviors with macro-level aggregates
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional, Tuple
import numpy as np
import pandas as pd
from .agent_intelligence import IntelligentAgent, AgentPopulation
from .stochastic_engine import DynamicSystem


@dataclass
class MicroAgent:
    """Individual micro agent"""
    agent_id: str
    agent_type: str
    characteristics: Dict[str, float]
    behavior_function: Callable[[Dict[str, float]], Dict[str, float]]
    state: Dict[str, float] = field(default_factory=dict)


@dataclass
class MacroSector:
    """Macro-level sector"""
    sector_name: str
    aggregate_variables: Dict[str, float]
    aggregation_function: Callable[[List[Dict[str, float]]], Dict[str, float]]
    micro_agents: List[MicroAgent] = field(default_factory=list)


@dataclass
class BridgeConfiguration:
    """Configuration for macro-micro bridge"""
    aggregation_method: str = "mean"  # "mean", "sum", "weighted", "network"
    disaggregation_method: str = "proportional"  # "proportional", "random", "network"
    network_topology: Optional[str] = None
    time_horizon: int = 100
    update_frequency: int = 1


class MacroMicroBridge:
    """Bridge between macro and micro levels"""
    
    def __init__(self, config: BridgeConfiguration):
        self.config = config
        self.macro_sectors: Dict[str, MacroSector] = {}
        self.micro_agents: List[MicroAgent] = []
        self.bridge_history: List[Dict[str, Any]] = []
    
    def add_macro_sector(self, sector: MacroSector):
        """Add macro sector to bridge"""
        self.macro_sectors[sector.sector_name] = sector
    
    def add_micro_agents(self, agents: List[MicroAgent]):
        """Add micro agents to bridge"""
        self.micro_agents.extend(agents)
        
        # Assign agents to sectors
        for agent in agents:
            sector_name = self._determine_agent_sector(agent)
            if sector_name in self.macro_sectors:
                self.macro_sectors[sector_name].micro_agents.append(agent)
    
    def _determine_agent_sector(self, agent: MicroAgent) -> str:
        """Determine which sector an agent belongs to"""
        # Simplified sector assignment based on agent type
        sector_mapping = {
            "household": "consumption",
            "firm": "production",
            "bank": "financial",
            "government": "public"
        }
        return sector_mapping.get(agent.agent_type, "general")
    
    def aggregate_micro_to_macro(self, micro_data: List[Dict[str, float]], 
                               sector_name: str) -> Dict[str, float]:
        """Aggregate micro-level data to macro level"""
        
        if sector_name not in self.macro_sectors:
            raise ValueError(f"Sector '{sector_name}' not found")
        
        sector = self.macro_sectors[sector_name]
        
        if self.config.aggregation_method == "mean":
            return self._aggregate_mean(micro_data)
        elif self.config.aggregation_method == "sum":
            return self._aggregate_sum(micro_data)
        elif self.config.aggregation_method == "weighted":
            return self._aggregate_weighted(micro_data, sector)
        elif self.config.aggregation_method == "network":
            return self._aggregate_network(micro_data, sector)
        else:
            raise ValueError(f"Unknown aggregation method: {self.config.aggregation_method}")
    
    def _aggregate_mean(self, micro_data: List[Dict[str, float]]) -> Dict[str, float]:
        """Aggregate using mean"""
        if not micro_data:
            return {}
        
        aggregate = {}
        all_vars = set()
        for data in micro_data:
            all_vars.update(data.keys())
        
        for var in all_vars:
            values = [data.get(var, 0) for data in micro_data]
            aggregate[var] = np.mean(values)
        
        return aggregate
    
    def _aggregate_sum(self, micro_data: List[Dict[str, float]]) -> Dict[str, float]:
        """Aggregate using sum"""
        if not micro_data:
            return {}
        
        aggregate = {}
        all_vars = set()
        for data in micro_data:
            all_vars.update(data.keys())
        
        for var in all_vars:
            values = [data.get(var, 0) for data in micro_data]
            aggregate[var] = np.sum(values)
        
        return aggregate
    
    def _aggregate_weighted(self, micro_data: List[Dict[str, float]], 
                          sector: MacroSector) -> Dict[str, float]:
        """Aggregate using weighted average"""
        if not micro_data:
            return {}
        
        aggregate = {}
        all_vars = set()
        for data in micro_data:
            all_vars.update(data.keys())
        
        # Use agent characteristics as weights
        weights = [agent.characteristics.get('weight', 1.0) for agent in sector.micro_agents]
        total_weight = sum(weights)
        
        for var in all_vars:
            weighted_sum = sum(data.get(var, 0) * weight for data, weight in zip(micro_data, weights))
            aggregate[var] = weighted_sum / total_weight if total_weight > 0 else 0
        
        return aggregate
    
    def _aggregate_network(self, micro_data: List[Dict[str, float]], 
                         sector: MacroSector) -> Dict[str, float]:
        """Aggregate using network effects"""
        # Simplified network aggregation
        # In practice, this would use actual network topology
        
        base_aggregate = self._aggregate_mean(micro_data)
        
        # Apply network effects (simplified)
        network_multiplier = 1.0 + 0.1 * len(sector.micro_agents) / 100  # Simple scaling
        
        for var in base_aggregate:
            base_aggregate[var] *= network_multiplier
        
        return base_aggregate
    
    def disaggregate_macro_to_micro(self, macro_shock: Dict[str, float], 
                                  sector_name: str) -> List[Dict[str, float]]:
        """Disaggregate macro-level shocks to micro level"""
        
        if sector_name not in self.macro_sectors:
            raise ValueError(f"Sector '{sector_name}' not found")
        
        sector = self.macro_sectors[sector_name]
        
        if self.config.disaggregation_method == "proportional":
            return self._disaggregate_proportional(macro_shock, sector)
        elif self.config.disaggregation_method == "random":
            return self._disaggregate_random(macro_shock, sector)
        elif self.config.disaggregation_method == "network":
            return self._disaggregate_network(macro_shock, sector)
        else:
            raise ValueError(f"Unknown disaggregation method: {self.config.disaggregation_method}")
    
    def _disaggregate_proportional(self, macro_shock: Dict[str, float], 
                                 sector: MacroSector) -> List[Dict[str, float]]:
        """Disaggregate proportionally"""
        n_agents = len(sector.micro_agents)
        if n_agents == 0:
            return []
        
        micro_shocks = []
        for agent in sector.micro_agents:
            agent_shock = {}
            for var, shock_value in macro_shock.items():
                # Proportional disaggregation
                agent_shock[var] = shock_value / n_agents
            micro_shocks.append(agent_shock)
        
        return micro_shocks
    
    def _disaggregate_random(self, macro_shock: Dict[str, float], 
                           sector: MacroSector) -> List[Dict[str, float]]:
        """Disaggregate randomly"""
        n_agents = len(sector.micro_agents)
        if n_agents == 0:
            return []
        
        micro_shocks = []
        for agent in sector.micro_agents:
            agent_shock = {}
            for var, shock_value in macro_shock.items():
                # Random disaggregation (sums to original)
                random_weights = np.random.dirichlet(np.ones(n_agents))
                agent_idx = sector.micro_agents.index(agent)
                agent_shock[var] = shock_value * random_weights[agent_idx]
            micro_shocks.append(agent_shock)
        
        return micro_shocks
    
    def _disaggregate_network(self, macro_shock: Dict[str, float], 
                            sector: MacroSector) -> List[Dict[str, float]]:
        """Disaggregate using network structure"""
        # Simplified network disaggregation
        # In practice, this would use actual network topology
        
        base_disaggregation = self._disaggregate_proportional(macro_shock, sector)
        
        # Apply network effects (simplified)
        for i, agent_shock in enumerate(base_disaggregation):
            network_factor = 1.0 + 0.05 * np.random.normal(0, 1)  # Random network effect
            for var in agent_shock:
                agent_shock[var] *= network_factor
        
        return base_disaggregation
    
    def simulate_macro_micro_dynamics(self, initial_macro_state: Dict[str, float], 
                                    n_periods: int = 100) -> Dict[str, List]:
        """Simulate macro-micro dynamics over time"""
        
        results = {
            'period': [],
            'macro_state': [],
            'micro_states': [],
            'aggregation_errors': [],
            'bridge_metrics': []
        }
        
        current_macro_state = initial_macro_state.copy()
        
        for period in range(n_periods):
            period_results = {
                'period': period,
                'macro_state': current_macro_state.copy(),
                'micro_states': {},
                'aggregation_errors': {},
                'bridge_metrics': {}
            }
            
            # Micro-level simulation
            micro_states = {}
            for sector_name, sector in self.macro_sectors.items():
                sector_micro_states = []
                
                for agent in sector.micro_agents:
                    # Agent makes decision based on macro state
                    agent_decision = agent.behavior_function(current_macro_state)
                    
                    # Update agent state
                    agent.state.update(agent_decision)
                    sector_micro_states.append(agent.state.copy())
                
                micro_states[sector_name] = sector_micro_states
            
            period_results['micro_states'] = micro_states
            
            # Aggregate micro to macro
            new_macro_state = {}
            aggregation_errors = {}
            
            for sector_name, sector in self.macro_sectors.items():
                sector_micro_states = micro_states[sector_name]
                
                # Aggregate micro states
                aggregated = self.aggregate_micro_to_macro(sector_micro_states, sector_name)
                
                # Calculate aggregation error
                if sector_name in current_macro_state:
                    error = {}
                    for var in aggregated:
                        if var in current_macro_state:
                            error[var] = abs(aggregated[var] - current_macro_state[var])
                    aggregation_errors[sector_name] = error
                
                # Update macro state
                new_macro_state.update(aggregated)
            
            period_results['aggregation_errors'] = aggregation_errors
            
            # Calculate bridge metrics
            bridge_metrics = self._calculate_bridge_metrics(current_macro_state, new_macro_state)
            period_results['bridge_metrics'] = bridge_metrics
            
            # Update macro state
            current_macro_state = new_macro_state
            
            # Store results
            results['period'].append(period)
            results['macro_state'].append(current_macro_state.copy())
            results['micro_states'].append(micro_states)
            results['aggregation_errors'].append(aggregation_errors)
            results['bridge_metrics'].append(bridge_metrics)
        
        return results
    
    def _calculate_bridge_metrics(self, old_macro: Dict[str, float], 
                                new_macro: Dict[str, float]) -> Dict[str, float]:
        """Calculate metrics for macro-micro bridge"""
        
        metrics = {}
        
        # Volatility
        if old_macro and new_macro:
            volatility = {}
            for var in old_macro:
                if var in new_macro:
                    volatility[var] = abs(new_macro[var] - old_macro[var])
            metrics['volatility'] = volatility
        
        # Persistence
        metrics['persistence'] = 0.8  # Placeholder
        
        # Network effects
        metrics['network_effects'] = 0.1  # Placeholder
        
        return metrics
    
    def run_policy_experiment(self, policy_shock: Dict[str, float], 
                            n_periods: int = 100) -> Dict[str, Any]:
        """Run policy experiment with macro-micro bridge"""
        
        # Initial state
        initial_macro_state = {}
        for sector in self.macro_sectors.values():
            initial_macro_state.update(sector.aggregate_variables)
        
        # Apply policy shock
        shocked_macro_state = initial_macro_state.copy()
        for var, shock_value in policy_shock.items():
            if var in shocked_macro_state:
                shocked_macro_state[var] += shock_value
        
        # Simulate dynamics
        simulation_results = self.simulate_macro_micro_dynamics(
            shocked_macro_state, n_periods
        )
        
        # Calculate policy effects
        policy_effects = self._calculate_policy_effects(
            initial_macro_state, simulation_results
        )
        
        return {
            'initial_state': initial_macro_state,
            'policy_shock': policy_shock,
            'simulation_results': simulation_results,
            'policy_effects': policy_effects
        }
    
    def _calculate_policy_effects(self, initial_state: Dict[str, float], 
                               simulation_results: Dict[str, List]) -> Dict[str, Any]:
        """Calculate policy effects"""
        
        effects = {}
        
        # Short-run effects (first period)
        if simulation_results['macro_state']:
            short_run_state = simulation_results['macro_state'][0]
            short_run_effects = {}
            for var in initial_state:
                if var in short_run_state:
                    short_run_effects[var] = short_run_state[var] - initial_state[var]
            effects['short_run'] = short_run_effects
        
        # Long-run effects (last period)
        if simulation_results['macro_state']:
            long_run_state = simulation_results['macro_state'][-1]
            long_run_effects = {}
            for var in initial_state:
                if var in long_run_state:
                    long_run_effects[var] = long_run_state[var] - initial_state[var]
            effects['long_run'] = long_run_effects
        
        # Cumulative effects
        cumulative_effects = {}
        for var in initial_state:
            cumulative_effects[var] = sum(
                state.get(var, 0) - initial_state[var] 
                for state in simulation_results['macro_state']
            )
        effects['cumulative'] = cumulative_effects
        
        return effects
