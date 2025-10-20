"""
Endogenous Agent Intelligence Layer
Agents with internal utility functions, expectations, and learning capabilities
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional, Tuple
import numpy as np
from abc import ABC, abstractmethod
import torch
import torch.nn as nn
from sklearn.gaussian_process import GaussianProcessRegressor


@dataclass
class AgentState:
    """Current state of an agent"""
    wealth: float
    beliefs: Dict[str, float]
    memory: List[Dict[str, Any]]
    learning_rate: float = 0.01
    risk_aversion: float = 1.0


class ExpectationModel(ABC):
    """Abstract base class for expectation formation"""
    
    @abstractmethod
    def update_expectations(self, agent_state: AgentState, 
                          new_data: Dict[str, float]) -> Dict[str, float]:
        """Update agent's expectations based on new data"""
        pass


class AdaptiveExpectations(ExpectationModel):
    """Adaptive expectations with exponential smoothing"""
    
    def __init__(self, alpha: float = 0.3):
        self.alpha = alpha
    
    def update_expectations(self, agent_state: AgentState, 
                          new_data: Dict[str, float]) -> Dict[str, float]:
        """Update expectations using adaptive learning"""
        updated_beliefs = {}
        
        for variable, new_value in new_data.items():
            if variable in agent_state.beliefs:
                # Adaptive expectation: E_t = E_{t-1} + α(X_t - E_{t-1})
                old_expectation = agent_state.beliefs[variable]
                updated_beliefs[variable] = (
                    old_expectation + self.alpha * (new_value - old_expectation)
                )
            else:
                updated_beliefs[variable] = new_value
        
        return updated_beliefs


class RationalExpectations(ExpectationModel):
    """Rational expectations using model-consistent forecasting"""
    
    def __init__(self, model_parameters: Dict[str, float]):
        self.model_params = model_parameters
    
    def update_expectations(self, agent_state: AgentState, 
                          new_data: Dict[str, float]) -> Dict[str, float]:
        """Update expectations using rational forecasting"""
        # In rational expectations, agents use the true model
        # This is a simplified implementation
        updated_beliefs = {}
        
        for variable, value in new_data.items():
            # Use model-consistent expectations
            if variable in self.model_params:
                updated_beliefs[variable] = value * self.model_params[variable]
            else:
                updated_beliefs[variable] = value
        
        return updated_beliefs


class BayesianExpectations(ExpectationModel):
    """Bayesian updating of expectations"""
    
    def __init__(self, prior_mean: float = 0.0, prior_var: float = 1.0):
        self.prior_mean = prior_mean
        self.prior_var = prior_var
    
    def update_expectations(self, agent_state: AgentState, 
                          new_data: Dict[str, float]) -> Dict[str, float]:
        """Update expectations using Bayesian inference"""
        updated_beliefs = {}
        
        for variable, new_value in new_data.items():
            if variable in agent_state.beliefs:
                # Bayesian updating with normal prior and likelihood
                old_mean = agent_state.beliefs[variable]
                old_var = 1.0  # Simplified variance
                
                # Observation noise
                obs_var = 0.1
                
                # Posterior parameters
                posterior_var = 1 / (1/old_var + 1/obs_var)
                posterior_mean = posterior_var * (old_mean/old_var + new_value/obs_var)
                
                updated_beliefs[variable] = posterior_mean
            else:
                updated_beliefs[variable] = new_value
        
        return updated_beliefs


class ReinforcementLearningAgent:
    """Agent that learns through reinforcement learning"""
    
    def __init__(self, state_dim: int, action_dim: int, learning_rate: float = 0.001):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.learning_rate = learning_rate
        
        # Simple neural network for Q-learning
        self.q_network = nn.Sequential(
            nn.Linear(state_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, action_dim)
        )
        
        self.optimizer = torch.optim.Adam(self.q_network.parameters(), lr=learning_rate)
        self.memory = []
        self.epsilon = 0.1  # Exploration rate
    
    def choose_action(self, state: np.ndarray) -> int:
        """Choose action using epsilon-greedy policy"""
        if np.random.random() < self.epsilon:
            return np.random.randint(self.action_dim)
        
        with torch.no_grad():
            state_tensor = torch.FloatTensor(state)
            q_values = self.q_network(state_tensor)
            return q_values.argmax().item()
    
    def learn(self, state: np.ndarray, action: int, reward: float, 
              next_state: np.ndarray, done: bool):
        """Update Q-network using experience"""
        # Store experience
        self.memory.append((state, action, reward, next_state, done))
        
        if len(self.memory) > 1000:
            self.memory.pop(0)
        
        # Sample batch and update
        if len(self.memory) >= 32:
            batch = np.random.choice(len(self.memory), 32, replace=False)
            self._update_q_network(batch)
    
    def _update_q_network(self, batch_indices: np.ndarray):
        """Update Q-network using batch of experiences"""
        states = []
        actions = []
        rewards = []
        next_states = []
        dones = []
        
        for idx in batch_indices:
            state, action, reward, next_state, done = self.memory[idx]
            states.append(state)
            actions.append(action)
            rewards.append(reward)
            next_states.append(next_state)
            dones.append(done)
        
        states = torch.FloatTensor(states)
        actions = torch.LongTensor(actions)
        rewards = torch.FloatTensor(rewards)
        next_states = torch.FloatTensor(next_states)
        dones = torch.BoolTensor(dones)
        
        # Compute Q-values
        current_q_values = self.q_network(states).gather(1, actions.unsqueeze(1))
        next_q_values = self.q_network(next_states).max(1)[0]
        target_q_values = rewards + 0.99 * next_q_values * (~dones)
        
        # Compute loss and update
        loss = nn.MSELoss()(current_q_values.squeeze(), target_q_values)
        
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()


@dataclass
class IntelligentAgent:
    """Agent with endogenous intelligence and learning capabilities"""
    name: str
    agent_type: str = "heterogeneous"
    utility_function: Callable[[Dict[str, float]], float] = None
    expectation_model: ExpectationModel = None
    learning_agent: Optional[ReinforcementLearningAgent] = None
    state: AgentState = field(default_factory=lambda: AgentState(wealth=100.0, beliefs={}, memory=[]))
    
    def __post_init__(self):
        if self.expectation_model is None:
            self.expectation_model = AdaptiveExpectations()
    
    def make_decision(self, market_state: Dict[str, float]) -> Dict[str, float]:
        """Make decision based on current state and expectations"""
        # Update expectations
        self.state.beliefs = self.expectation_model.update_expectations(
            self.state, market_state
        )
        
        # Make decision based on utility maximization
        if self.utility_function:
            decision = self._maximize_utility(market_state)
        else:
            decision = self._default_decision(market_state)
        
        # Store in memory
        self.state.memory.append({
            'market_state': market_state.copy(),
            'decision': decision.copy(),
            'beliefs': self.state.beliefs.copy()
        })
        
        return decision
    
    def _maximize_utility(self, market_state: Dict[str, float]) -> Dict[str, float]:
        """Maximize utility function"""
        # Simplified utility maximization
        # In practice, this would use optimization algorithms
        
        decision = {}
        for variable in market_state:
            # Simple heuristic: invest more when optimistic
            belief = self.state.beliefs.get(variable, 0.5)
            decision[variable] = belief * self.state.wealth * 0.1
        
        return decision
    
    def _default_decision(self, market_state: Dict[str, float]) -> Dict[str, float]:
        """Default decision making"""
        decision = {}
        for variable in market_state:
            decision[variable] = self.state.wealth * 0.05  # 5% of wealth
        
        return decision
    
    def learn_from_experience(self, outcome: Dict[str, float]):
        """Learn from experience using reinforcement learning"""
        if self.learning_agent and len(self.state.memory) > 1:
            # Convert experience to RL format
            prev_experience = self.state.memory[-2]
            current_experience = self.state.memory[-1]
            
            # Calculate reward based on utility improvement
            prev_utility = self.utility_function(prev_experience['market_state']) if self.utility_function else 0
            current_utility = self.utility_function(current_experience['market_state']) if self.utility_function else 0
            
            reward = current_utility - prev_utility
            
            # Convert to RL format
            state = np.array(list(prev_experience['market_state'].values()))
            action = 0  # Simplified action space
            next_state = np.array(list(current_experience['market_state'].values()))
            
            self.learning_agent.learn(state, action, reward, next_state, False)


class AgentPopulation:
    """Manages a population of intelligent agents"""
    
    def __init__(self):
        self.agents: List[IntelligentAgent] = []
        self.interaction_network: Optional[np.ndarray] = None
    
    def add_agent(self, agent: IntelligentAgent):
        """Add agent to population"""
        self.agents.append(agent)
    
    def create_heterogeneous_population(self, n_agents: int, 
                                      agent_types: List[str] = None) -> List[IntelligentAgent]:
        """Create heterogeneous population of agents"""
        if agent_types is None:
            agent_types = ["risk_averse", "risk_neutral", "risk_loving"]
        
        population = []
        for i in range(n_agents):
            agent_type = agent_types[i % len(agent_types)]
            
            # Create different utility functions for different types
            if agent_type == "risk_averse":
                utility_fn = lambda x: -np.exp(-0.1 * sum(x.values()))
            elif agent_type == "risk_loving":
                utility_fn = lambda x: np.exp(0.1 * sum(x.values()))
            else:  # risk_neutral
                utility_fn = lambda x: sum(x.values())
            
            agent = IntelligentAgent(
                name=f"agent_{i}",
                agent_type=agent_type,
                utility_function=utility_fn,
                expectation_model=AdaptiveExpectations(alpha=np.random.uniform(0.1, 0.5))
            )
            
            population.append(agent)
        
        self.agents.extend(population)
        return population
    
    def simulate_interactions(self, market_state: Dict[str, float], 
                            n_periods: int = 100) -> List[Dict[str, Any]]:
        """Simulate agent interactions over time"""
        results = []
        
        for period in range(n_periods):
            period_results = {
                'period': period,
                'market_state': market_state.copy(),
                'agent_decisions': {},
                'aggregate_outcomes': {}
            }
            
            # Each agent makes decisions
            for agent in self.agents:
                decision = agent.make_decision(market_state)
                period_results['agent_decisions'][agent.name] = decision
            
            # Aggregate decisions
            aggregate_decision = self._aggregate_decisions(period_results['agent_decisions'])
            period_results['aggregate_outcomes'] = aggregate_decision
            
            # Update market state based on aggregate decisions
            market_state = self._update_market_state(market_state, aggregate_decision)
            
            # Agents learn from outcomes
            for agent in self.agents:
                agent.learn_from_experience(market_state)
            
            results.append(period_results)
        
        return results
    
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
