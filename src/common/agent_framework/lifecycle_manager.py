"""
Agent Lifecycle Manager for Claude Agent Framework

This module implements comprehensive **lifecycle management** for the **Claude Agent Framework**,
handling agent initialization, execution, and termination processes. The **lifecycle management**
system ensures proper resource allocation, state transitions, and graceful shutdown procedures
for robotic agents operating in the Isaac Sim environment.

The **lifecycle management** follows **Q-Level** academic standards with emphasis on reliability,
resource management, and proper state transitions for **VSLAM** and manipulation agents.
"""

import asyncio
import threading
import time
import signal
import sys
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable, Union
from enum import Enum
from dataclasses import dataclass, field
from contextlib import contextmanager
import weakref

from .base_agent import BaseAgent, AgentState
from ..utils.logger import Logger


class LifecycleEvent(Enum):
    """Enumeration of lifecycle events for agents"""
    INITIALIZATION_STARTED = "initialization_started"
    INITIALIZATION_COMPLETED = "initialization_completed"
    INITIALIZATION_FAILED = "initialization_failed"
    START_STARTED = "start_started"
    START_COMPLETED = "start_completed"
    START_FAILED = "start_failed"
    PAUSE_STARTED = "pause_started"
    PAUSE_COMPLETED = "pause_completed"
    RESUME_STARTED = "resume_started"
    RESUME_COMPLETED = "resume_completed"
    STOP_STARTED = "stop_started"
    STOP_COMPLETED = "stop_completed"
    STOP_FAILED = "stop_failed"
    TERMINATION_STARTED = "termination_started"
    TERMINATION_COMPLETED = "termination_completed"
    ERROR_OCCURRED = "error_occurred"
    STATE_CHANGED = "state_changed"


@dataclass
class LifecycleState:
    """Data class representing the lifecycle state of an agent"""
    agent_id: str
    current_state: AgentState
    previous_state: Optional[AgentState] = None
    start_time: Optional[datetime] = None
    last_transition_time: Optional[datetime] = None
    error_count: int = 0
    lifecycle_events: List[Dict[str, Any]] = field(default_factory=list)
    resources_allocated: Dict[str, Any] = field(default_factory=dict)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)


class AgentLifecycleManager:
    """
    Centralized manager for handling agent lifecycle operations in the Claude Agent Framework.

    This class provides comprehensive **lifecycle management** capabilities for managing
    the complete lifecycle of robotic agents, including initialization, execution,
    state transitions, and termination procedures. The **lifecycle management** system
    ensures proper resource allocation and deallocation, handles state transitions,
    and provides monitoring capabilities for agent operations.
    """

    def __init__(self):
        """Initialize the lifecycle manager"""
        self._agents: Dict[str, weakref.ref] = {}
        self._agent_states: Dict[str, LifecycleState] = {}
        self._event_handlers: Dict[LifecycleEvent, List[Callable]] = {
            event: [] for event in LifecycleEvent
        }
        self._logger = Logger("AgentLifecycleManager")
        self._monitoring_thread = None
        self._monitoring_active = False
        self._stop_event = threading.Event()

        # Set up signal handlers for graceful shutdown
        self._setup_signal_handlers()

    def _setup_signal_handlers(self):
        """Set up signal handlers for graceful shutdown of all agents"""
        def signal_handler(signum, frame):
            self._logger.info(f"Received signal {signum}, initiating graceful shutdown of all agents...")
            self.shutdown_all_agents()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    def register_agent(self, agent: BaseAgent) -> bool:
        """
        Register an agent with the lifecycle manager.

        Args:
            agent: The agent to register

        Returns:
            bool: True if registration successful, False otherwise
        """
        agent_id = agent.config.name  # Using name as ID for consistency

        if agent_id in self._agents:
            self._logger.warning(f"Agent {agent_id} already registered")
            return False

        # Create lifecycle state for the agent
        lifecycle_state = LifecycleState(
            agent_id=agent_id,
            current_state=agent.state,
            start_time=datetime.now(),
            last_transition_time=datetime.now()
        )

        # Store weak reference to avoid circular references
        self._agents[agent_id] = weakref.ref(agent)
        self._agent_states[agent_id] = lifecycle_state

        self._logger.info(f"Agent {agent_id} registered with lifecycle manager")

        # Register event handler for state changes
        self._add_state_change_handler(agent_id)

        return True

    def _add_state_change_handler(self, agent_id: str):
        """Add a state change handler to track agent state transitions"""
        def state_change_handler(old_state: AgentState, new_state: AgentState):
            self._handle_state_change(agent_id, old_state, new_state)

        # In a real implementation, we would connect this to the agent's state change events
        # For now, we'll track changes manually through lifecycle operations

    def _handle_state_change(self, agent_id: str, old_state: AgentState, new_state: AgentState):
        """Handle state change events for an agent"""
        if agent_id in self._agent_states:
            state_info = self._agent_states[agent_id]
            state_info.previous_state = old_state
            state_info.current_state = new_state
            state_info.last_transition_time = datetime.now()

            # Record the state change event
            event_data = {
                'event': LifecycleEvent.STATE_CHANGED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'old_state': old_state,
                'new_state': new_state
            }
            state_info.lifecycle_events.append(event_data)

            # Trigger event handlers
            self._trigger_event_handlers(LifecycleEvent.STATE_CHANGED, event_data)

    def initialize_agent(self, agent_id: str) -> bool:
        """
        Initialize a registered agent.

        Args:
            agent_id: ID of the agent to initialize

        Returns:
            bool: True if initialization successful, False otherwise
        """
        agent = self._get_agent(agent_id)
        if not agent:
            self._logger.error(f"Agent {agent_id} not found for initialization")
            return False

        event_data = {
            'event': LifecycleEvent.INITIALIZATION_STARTED,
            'timestamp': datetime.now(),
            'agent_id': agent_id
        }
        self._trigger_event_handlers(LifecycleEvent.INITIALIZATION_STARTED, event_data)

        try:
            success = agent.initialize()
            if success:
                event_data = {
                    'event': LifecycleEvent.INITIALIZATION_COMPLETED,
                    'timestamp': datetime.now(),
                    'agent_id': agent_id
                }
                self._trigger_event_handlers(LifecycleEvent.INITIALIZATION_COMPLETED, event_data)
                self._logger.info(f"Agent {agent_id} initialized successfully")
            else:
                event_data = {
                    'event': LifecycleEvent.INITIALIZATION_FAILED,
                    'timestamp': datetime.now(),
                    'agent_id': agent_id
                }
                self._trigger_event_handlers(LifecycleEvent.INITIALIZATION_FAILED, event_data)
                self._logger.error(f"Agent {agent_id} initialization failed")

            return success
        except Exception as e:
            event_data = {
                'event': LifecycleEvent.INITIALIZATION_FAILED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'error': str(e)
            }
            self._trigger_event_handlers(LifecycleEvent.INITIALIZATION_FAILED, event_data)
            self._logger.error(f"Agent {agent_id} initialization failed with error: {e}")
            return False

    def start_agent(self, agent_id: str) -> bool:
        """
        Start a registered agent.

        Args:
            agent_id: ID of the agent to start

        Returns:
            bool: True if start successful, False otherwise
        """
        agent = self._get_agent(agent_id)
        if not agent:
            self._logger.error(f"Agent {agent_id} not found for start")
            return False

        event_data = {
            'event': LifecycleEvent.START_STARTED,
            'timestamp': datetime.now(),
            'agent_id': agent_id
        }
        self._trigger_event_handlers(LifecycleEvent.START_STARTED, event_data)

        try:
            success = agent.start()
            if success:
                event_data = {
                    'event': LifecycleEvent.START_COMPLETED,
                    'timestamp': datetime.now(),
                    'agent_id': agent_id
                }
                self._trigger_event_handlers(LifecycleEvent.START_COMPLETED, event_data)
                self._logger.info(f"Agent {agent_id} started successfully")
            else:
                event_data = {
                    'event': LifecycleEvent.START_FAILED,
                    'timestamp': datetime.now(),
                    'agent_id': agent_id
                }
                self._trigger_event_handlers(LifecycleEvent.START_FAILED, event_data)
                self._logger.error(f"Agent {agent_id} start failed")

            return success
        except Exception as e:
            event_data = {
                'event': LifecycleEvent.START_FAILED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'error': str(e)
            }
            self._trigger_event_handlers(LifecycleEvent.START_FAILED, event_data)
            self._logger.error(f"Agent {agent_id} start failed with error: {e}")
            return False

    def pause_agent(self, agent_id: str) -> bool:
        """
        Pause a running agent.

        Args:
            agent_id: ID of the agent to pause

        Returns:
            bool: True if pause successful, False otherwise
        """
        agent = self._get_agent(agent_id)
        if not agent:
            self._logger.error(f"Agent {agent_id} not found for pause")
            return False

        try:
            agent.pause()
            event_data = {
                'event': LifecycleEvent.PAUSE_COMPLETED,
                'timestamp': datetime.now(),
                'agent_id': agent_id
            }
            self._trigger_event_handlers(LifecycleEvent.PAUSE_COMPLETED, event_data)
            self._logger.info(f"Agent {agent_id} paused successfully")
            return True
        except Exception as e:
            event_data = {
                'event': LifecycleEvent.ERROR_OCCURRED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'error': str(e)
            }
            self._trigger_event_handlers(LifecycleEvent.ERROR_OCCURRED, event_data)
            self._logger.error(f"Agent {agent_id} pause failed with error: {e}")
            return False

    def resume_agent(self, agent_id: str) -> bool:
        """
        Resume a paused agent.

        Args:
            agent_id: ID of the agent to resume

        Returns:
            bool: True if resume successful, False otherwise
        """
        agent = self._get_agent(agent_id)
        if not agent:
            self._logger.error(f"Agent {agent_id} not found for resume")
            return False

        try:
            agent.resume()
            event_data = {
                'event': LifecycleEvent.RESUME_COMPLETED,
                'timestamp': datetime.now(),
                'agent_id': agent_id
            }
            self._trigger_event_handlers(LifecycleEvent.RESUME_COMPLETED, event_data)
            self._logger.info(f"Agent {agent_id} resumed successfully")
            return True
        except Exception as e:
            event_data = {
                'event': LifecycleEvent.ERROR_OCCURRED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'error': str(e)
            }
            self._trigger_event_handlers(LifecycleEvent.ERROR_OCCURRED, event_data)
            self._logger.error(f"Agent {agent_id} resume failed with error: {e}")
            return False

    def stop_agent(self, agent_id: str) -> bool:
        """
        Stop a running agent.

        Args:
            agent_id: ID of the agent to stop

        Returns:
            bool: True if stop successful, False otherwise
        """
        agent = self._get_agent(agent_id)
        if not agent:
            self._logger.error(f"Agent {agent_id} not found for stop")
            return False

        event_data = {
            'event': LifecycleEvent.STOP_STARTED,
            'timestamp': datetime.now(),
            'agent_id': agent_id
        }
        self._trigger_event_handlers(LifecycleEvent.STOP_STARTED, event_data)

        try:
            agent.stop()
            event_data = {
                'event': LifecycleEvent.STOP_COMPLETED,
                'timestamp': datetime.now(),
                'agent_id': agent_id
            }
            self._trigger_event_handlers(LifecycleEvent.STOP_COMPLETED, event_data)
            self._logger.info(f"Agent {agent_id} stopped successfully")
            return True
        except Exception as e:
            event_data = {
                'event': LifecycleEvent.STOP_FAILED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'error': str(e)
            }
            self._trigger_event_handlers(LifecycleEvent.STOP_FAILED, event_data)
            self._logger.error(f"Agent {agent_id} stop failed with error: {e}")
            return False

    def terminate_agent(self, agent_id: str) -> bool:
        """
        Terminate a registered agent and remove it from management.

        Args:
            agent_id: ID of the agent to terminate

        Returns:
            bool: True if termination successful, False otherwise
        """
        agent = self._get_agent(agent_id)
        if not agent:
            self._logger.error(f"Agent {agent_id} not found for termination")
            return False

        event_data = {
            'event': LifecycleEvent.TERMINATION_STARTED,
            'timestamp': datetime.now(),
            'agent_id': agent_id
        }
        self._trigger_event_handlers(LifecycleEvent.TERMINATION_STARTED, event_data)

        try:
            agent.terminate()

            # Remove from management
            if agent_id in self._agents:
                del self._agents[agent_id]
            if agent_id in self._agent_states:
                del self._agent_states[agent_id]

            event_data = {
                'event': LifecycleEvent.TERMINATION_COMPLETED,
                'timestamp': datetime.now(),
                'agent_id': agent_id
            }
            self._trigger_event_handlers(LifecycleEvent.TERMINATION_COMPLETED, event_data)
            self._logger.info(f"Agent {agent_id} terminated successfully")
            return True
        except Exception as e:
            event_data = {
                'event': LifecycleEvent.ERROR_OCCURRED,
                'timestamp': datetime.now(),
                'agent_id': agent_id,
                'error': str(e)
            }
            self._trigger_event_handlers(LifecycleEvent.ERROR_OCCURRED, event_data)
            self._logger.error(f"Agent {agent_id} termination failed with error: {e}")
            return False

    def _get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get a reference to an agent by ID"""
        if agent_id in self._agents:
            agent_ref = self._agents[agent_id]
            agent = agent_ref()
            if agent is not None:
                return agent
            else:
                # Agent has been garbage collected, remove from registry
                self._logger.warning(f"Agent {agent_id} has been garbage collected")
                self._agents.pop(agent_id, None)
                self._agent_states.pop(agent_id, None)
        return None

    def get_agent_state(self, agent_id: str) -> Optional[LifecycleState]:
        """
        Get the lifecycle state of an agent.

        Args:
            agent_id: ID of the agent

        Returns:
            LifecycleState if found, None otherwise
        """
        return self._agent_states.get(agent_id)

    def get_all_agent_states(self) -> Dict[str, LifecycleState]:
        """
        Get lifecycle states of all managed agents.

        Returns:
            Dictionary mapping agent IDs to their lifecycle states
        """
        # Clean up any garbage collected agents
        active_agents = {}
        for agent_id, agent_ref in self._agents.items():
            if agent_ref() is not None:
                active_agents[agent_id] = self._agent_states[agent_id]
            else:
                # Remove from registry if agent was garbage collected
                self._agents.pop(agent_id, None)
                self._agent_states.pop(agent_id, None)

        return active_agents

    def add_event_handler(self, event: LifecycleEvent, handler: Callable):
        """
        Add an event handler for lifecycle events.

        Args:
            event: The lifecycle event to handle
            handler: The function to call when the event occurs
        """
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)

    def remove_event_handler(self, event: LifecycleEvent, handler: Callable):
        """
        Remove an event handler for a lifecycle event.

        Args:
            event: The lifecycle event
            handler: The function to remove
        """
        if event in self._event_handlers:
            try:
                self._event_handlers[event].remove(handler)
            except ValueError:
                pass  # Handler not found

    def _trigger_event_handlers(self, event: LifecycleEvent, event_data: Dict[str, Any]):
        """Trigger all event handlers for a specific event"""
        if event in self._event_handlers:
            for handler in self._event_handlers[event]:
                try:
                    handler(event_data)
                except Exception as e:
                    self._logger.error(f"Error in event handler for {event}: {e}")

    def start_monitoring(self, interval: float = 5.0):
        """
        Start the monitoring thread to periodically check agent health.

        Args:
            interval: Interval in seconds between health checks
        """
        if self._monitoring_active:
            self._logger.warning("Monitoring already active")
            return

        self._monitoring_active = True
        self._stop_event.clear()

        def monitoring_loop():
            while self._monitoring_active and not self._stop_event.is_set():
                try:
                    self._perform_health_check()
                    time.sleep(interval)
                except Exception as e:
                    self._logger.error(f"Error in monitoring loop: {e}")

        self._monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self._monitoring_thread.start()
        self._logger.info(f"Agent monitoring started with {interval}s interval")

    def stop_monitoring(self):
        """Stop the monitoring thread."""
        self._monitoring_active = False
        self._stop_event.set()
        if self._monitoring_thread and self._monitoring_thread.is_alive():
            self._monitoring_thread.join(timeout=2.0)
        self._logger.info("Agent monitoring stopped")

    def _perform_health_check(self):
        """Perform a health check on all managed agents."""
        for agent_id in list(self._agents.keys()):  # Use list to avoid modification during iteration
            agent = self._get_agent(agent_id)
            if agent is None:
                continue

            # Check if agent is still responsive
            current_state = agent.get_state()
            lifecycle_state = self._agent_states.get(agent_id)

            if lifecycle_state:
                # Update performance metrics
                metrics = agent.get_performance_metrics()
                lifecycle_state.performance_metrics.update(metrics)

                # Log if state has changed unexpectedly
                if lifecycle_state.current_state != current_state:
                    self._logger.warning(
                        f"Agent {agent_id} state mismatch: "
                        f"reported {current_state}, expected {lifecycle_state.current_state}"
                    )

    def shutdown_all_agents(self):
        """Gracefully shutdown all managed agents."""
        self._logger.info("Initiating graceful shutdown of all agents...")

        # Stop monitoring first
        self.stop_monitoring()

        # Stop all agents
        agent_ids = list(self._agents.keys())
        for agent_id in agent_ids:
            self._logger.info(f"Terminating agent {agent_id}...")
            try:
                self.terminate_agent(agent_id)
            except Exception as e:
                self._logger.error(f"Error terminating agent {agent_id}: {e}")

        self._logger.info("All agents terminated successfully")

    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get a performance summary of all managed agents.

        Returns:
            Dictionary containing performance metrics for all agents
        """
        summary = {
            'timestamp': datetime.now(),
            'total_agents': len(self._agents),
            'agent_summaries': {}
        }

        for agent_id, agent_ref in self._agents.items():
            agent = agent_ref()
            if agent is not None:
                try:
                    metrics = agent.get_performance_metrics()
                    summary['agent_summaries'][agent_id] = metrics
                except Exception as e:
                    self._logger.error(f"Error getting metrics for agent {agent_id}: {e}")
                    summary['agent_summaries'][agent_id] = {'error': str(e)}

        return summary

    @contextmanager
    def managed_agent(self, agent: BaseAgent):
        """
        Context manager for managing an agent's lifecycle.

        Args:
            agent: The agent to manage

        Yields:
            The managed agent
        """
        if not self.register_agent(agent):
            raise RuntimeError(f"Failed to register agent {agent.config.name}")

        try:
            if not self.initialize_agent(agent.config.name):
                raise RuntimeError(f"Failed to initialize agent {agent.config.name}")

            if not self.start_agent(agent.config.name):
                raise RuntimeError(f"Failed to start agent {agent.config.name}")

            yield agent

        finally:
            try:
                agent_id = agent.config.name
                self.stop_agent(agent_id)
                self.terminate_agent(agent_id)
            except Exception as e:
                self._logger.error(f"Error during agent cleanup: {e}")

    def __enter__(self):
        """Context manager entry."""
        self.start_monitoring()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.shutdown_all_agents()


# Example usage and testing
if __name__ == "__main__":
    # Example of how to use the AgentLifecycleManager
    from .base_agent import BaseAgent
    import asyncio

    class ExampleVSLAMAgent(BaseAgent):
        async def run(self):
            """Example VSLAM agent implementation"""
            self.logger.info("Example VSLAM agent is running...")
            for i in range(10):
                if not self.is_running():
                    break
                self.logger.info(f"VSLAM agent iteration {i+1}")
                await asyncio.sleep(1)  # Simulate work with async sleep
            self.logger.info("Example VSLAM agent finished")

    # Create and manage an example agent
    print("Creating and managing example agent...")

    # Create lifecycle manager
    lifecycle_manager = AgentLifecycleManager()

    # Create an example agent
    config = {
        'name': 'ExampleVSLAMAgent',
        'description': 'Example VSLAM agent for lifecycle testing',
        'skills': ['vslam_navigation', 'pose_estimation']
    }

    agent = ExampleVSLAMAgent(config=config)

    # Use the managed_agent context manager
    with lifecycle_manager.managed_agent(agent) as managed_agent:
        print(f"Managed agent: {managed_agent}")
        time.sleep(5)  # Let it run for 5 seconds

    print("Agent lifecycle completed successfully")

    # Get performance summary
    summary = lifecycle_manager.get_performance_summary()
    print(f"Performance summary: {summary}")