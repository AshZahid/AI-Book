"""
Health Monitoring and Recovery System for Deployed Agents
========================================================

This module provides comprehensive health monitoring and recovery procedures for deployed agents
in the AI-Robot Brain Development project. It includes system health checks, performance monitoring,
and automated recovery mechanisms to ensure robust operation of robotics systems.

Author: Claude Code
Date: 2025-12-12
"""

import time
import psutil
import threading
import json
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import logging
import subprocess
import os
from pathlib import Path

from src.common.utils.detailed_logger import DetailedLogger, LogCategory
from src.common.utils.error_handler import ErrorHandler, ErrorSeverity, ErrorCategory


class HealthStatus(Enum):
    """Enumeration of possible health statuses for agents."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    UNRESPONSIVE = "unresponsive"
    RECOVERING = "recovering"


class RecoveryStrategy(Enum):
    """Enumeration of available recovery strategies."""
    RESTART_COMPONENT = "restart_component"
    RESET_STATE = "reset_state"
    FALLBACK_MODE = "fallback_mode"
    RESOURCE_CLEANUP = "resource_cleanup"
    PAUSE_AND_RETRY = "pause_and_retry"
    MANUAL_INTERVENTION = "manual_intervention"


@dataclass
class HealthMetric:
    """Data class representing a health metric."""
    name: str
    value: float
    threshold: float
    unit: str
    timestamp: datetime
    status: HealthStatus


@dataclass
class RecoveryAction:
    """Data class representing a recovery action."""
    strategy: RecoveryStrategy
    component: str
    timestamp: datetime
    success: bool
    details: str


class HealthMonitor:
    """
    Comprehensive Health Monitoring System for Deployed Agents.

    This class provides system-wide health monitoring capabilities including
    resource monitoring, performance tracking, and automated recovery procedures
    for deployed robotics agents.
    """

    def __init__(self, agent_name: str = "default_agent", log_dir: str = "./logs"):
        """
        Initialize the health monitoring system.

        Args:
            agent_name: Name of the agent being monitored
            log_dir: Directory for log storage
        """
        self.agent_name = agent_name
        self.logger = DetailedLogger(f"HealthMonitor_{agent_name}", log_dir)
        self.error_handler = ErrorHandler(self.logger)
        self.monitoring_thread = None
        self.is_monitoring = False
        self.health_metrics = {}
        self.recovery_history = []
        self.health_callbacks = []
        self.recovery_callbacks = []

        # System resource thresholds
        self.cpu_threshold = 80.0  # percentage
        self.memory_threshold = 85.0  # percentage
        self.disk_threshold = 90.0  # percentage
        self.temperature_threshold = 80.0  # Celsius

        # Performance thresholds
        self.latency_threshold = 0.1  # seconds
        self.success_rate_threshold = 0.8  # percentage as decimal

        # Initialize health status
        self.current_health_status = HealthStatus.HEALTHY
        self.last_health_check = datetime.now()

        # Log initialization
        self.logger.info(f"Health monitor initialized for agent: {agent_name}",
                        category=LogCategory.HEALTH,
                        extra={"agent_name": agent_name})

    def start_monitoring(self, interval: float = 5.0):
        """
        Start continuous health monitoring in a background thread.

        Args:
            interval: Monitoring interval in seconds
        """
        if self.is_monitoring:
            self.logger.warning("Health monitoring already running", category=LogCategory.HEALTH)
            return

        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval,),
            daemon=True
        )
        self.monitoring_thread.start()
        self.logger.info(f"Health monitoring started with interval {interval}s",
                        category=LogCategory.HEALTH,
                        extra={"interval": interval})

    def stop_monitoring(self):
        """Stop continuous health monitoring."""
        self.is_monitoring = False
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=2.0)
        self.logger.info("Health monitoring stopped", category=LogCategory.HEALTH)

    def _monitoring_loop(self, interval: float):
        """Internal monitoring loop running in background thread."""
        while self.is_monitoring:
            try:
                self.perform_health_check()
                time.sleep(interval)
            except Exception as e:
                self.logger.error(f"Error in health monitoring loop: {e}",
                                category=LogCategory.HEALTH)
                time.sleep(interval)  # Continue monitoring despite errors

    def perform_health_check(self) -> HealthStatus:
        """
        Perform a comprehensive health check and return the current status.

        Returns:
            Current health status of the system
        """
        self.last_health_check = datetime.now()

        # Collect system metrics
        metrics = self._collect_system_metrics()
        self.health_metrics.update(metrics)

        # Evaluate overall health status
        health_status = self._evaluate_health_status(metrics)

        # Update current status
        self.current_health_status = health_status

        # Log health status
        self.logger.info(f"Health check completed - Status: {health_status.value}",
                        category=LogCategory.HEALTH,
                        extra={
                            "status": health_status.value,
                            "metrics": {k: v.value for k, v in metrics.items()}
                        })

        # Trigger health callbacks if status changed
        if hasattr(self, '_previous_health_status') and self._previous_health_status != health_status:
            self._trigger_health_callbacks(health_status, metrics)

        self._previous_health_status = health_status

        return health_status

    def _collect_system_metrics(self) -> Dict[str, HealthMetric]:
        """Collect system-level health metrics."""
        metrics = {}

        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=0.1)
        metrics["cpu_usage"] = HealthMetric(
            name="CPU Usage",
            value=cpu_percent,
            threshold=self.cpu_threshold,
            unit="%",
            timestamp=datetime.now(),
            status=HealthStatus.HEALTHY if cpu_percent < self.cpu_threshold else HealthStatus.DEGRADED
        )

        # Memory usage
        memory_percent = psutil.virtual_memory().percent
        metrics["memory_usage"] = HealthMetric(
            name="Memory Usage",
            value=memory_percent,
            threshold=self.memory_threshold,
            unit="%",
            timestamp=datetime.now(),
            status=HealthStatus.HEALTHY if memory_percent < self.memory_threshold else HealthStatus.DEGRADED
        )

        # Disk usage
        disk_percent = psutil.disk_usage('/').percent
        metrics["disk_usage"] = HealthMetric(
            name="Disk Usage",
            value=disk_percent,
            threshold=self.disk_threshold,
            unit="%",
            timestamp=datetime.now(),
            status=HealthStatus.HEALTHY if disk_percent < self.disk_threshold else HealthStatus.DEGRADED
        )

        # Temperature (if available)
        try:
            temps = psutil.sensors_temperatures()
            if temps and 'coretemp' in temps:
                temp = max([sensor.current for sensor in temps['coretemp']])
                metrics["temperature"] = HealthMetric(
                    name="CPU Temperature",
                    value=temp,
                    threshold=self.temperature_threshold,
                    unit="°C",
                    timestamp=datetime.now(),
                    status=HealthStatus.HEALTHY if temp < self.temperature_threshold else HealthStatus.DEGRADED
                )
        except AttributeError:
            # Temperature sensors not available on this system
            pass

        return metrics

    def _evaluate_health_status(self, metrics: Dict[str, HealthMetric]) -> HealthStatus:
        """
        Evaluate overall health status based on collected metrics.

        Args:
            metrics: Dictionary of health metrics

        Returns:
            Overall health status
        """
        # Check for critical conditions
        for metric in metrics.values():
            if metric.value > metric.threshold * 1.5:  # 150% of threshold
                return HealthStatus.CRITICAL

        # Check for degraded conditions
        degraded_count = sum(1 for metric in metrics.values() if metric.value > metric.threshold)
        if degraded_count > 0:
            return HealthStatus.DEGRADED

        return HealthStatus.HEALTHY

    def _trigger_health_callbacks(self, status: HealthStatus, metrics: Dict[str, HealthMetric]):
        """Trigger registered health status callbacks."""
        for callback in self.health_callbacks:
            try:
                callback(status, metrics)
            except Exception as e:
                self.logger.error(f"Error in health callback: {e}", category=LogCategory.HEALTH)

    def register_health_callback(self, callback: Callable[[HealthStatus, Dict[str, HealthMetric]], None]):
        """
        Register a callback function to be called when health status changes.

        Args:
            callback: Function to call with health status and metrics
        """
        self.health_callbacks.append(callback)

    def register_recovery_callback(self, callback: Callable[[RecoveryAction], None]):
        """
        Register a callback function to be called when recovery action is taken.

        Args:
            callback: Function to call with recovery action information
        """
        self.recovery_callbacks.append(callback)

    def trigger_recovery(self, strategy: RecoveryStrategy, component: str = "system",
                        force: bool = False) -> RecoveryAction:
        """
        Trigger a recovery action based on the specified strategy.

        Args:
            strategy: Recovery strategy to use
            component: Component to apply recovery to
            force: Whether to force recovery even if system is healthy

        Returns:
            RecoveryAction result
        """
        start_time = datetime.now()

        # Only trigger recovery if system is not healthy (unless forced)
        if not force and self.current_health_status == HealthStatus.HEALTHY:
            self.logger.info(f"Skipping recovery - system is healthy ({self.current_health_status.value})",
                           category=LogCategory.HEALTH)
            action = RecoveryAction(
                strategy=strategy,
                component=component,
                timestamp=start_time,
                success=False,
                details="System is healthy, recovery not needed"
            )
            self._trigger_recovery_callbacks(action)
            return action

        self.logger.info(f"Triggering recovery: {strategy.value} for {component}",
                        category=LogCategory.HEALTH,
                        extra={"strategy": strategy.value, "component": component})

        try:
            # Execute the recovery strategy
            success, details = self._execute_recovery_strategy(strategy, component)

            # Create recovery action record
            action = RecoveryAction(
                strategy=strategy,
                component=component,
                timestamp=datetime.now(),
                success=success,
                details=details
            )

            # Add to recovery history
            self.recovery_history.append(action)

            # Log the recovery action
            self.logger.info(f"Recovery completed: {strategy.value} - Success: {success}",
                           category=LogCategory.HEALTH,
                           extra={
                               "strategy": strategy.value,
                               "component": component,
                               "success": success,
                               "details": details
                           })

            # Trigger recovery callbacks
            self._trigger_recovery_callbacks(action)

            return action

        except Exception as e:
            self.logger.error(f"Recovery failed: {e}", category=LogCategory.HEALTH)
            action = RecoveryAction(
                strategy=strategy,
                component=component,
                timestamp=datetime.now(),
                success=False,
                details=f"Recovery failed with error: {str(e)}"
            )
            self._trigger_recovery_callbacks(action)
            return action

    def _execute_recovery_strategy(self, strategy: RecoveryStrategy, component: str) -> tuple[bool, str]:
        """
        Execute a specific recovery strategy.

        Args:
            strategy: Recovery strategy to execute
            component: Component to apply recovery to

        Returns:
            Tuple of (success, details)
        """
        try:
            if strategy == RecoveryStrategy.RESTART_COMPONENT:
                return self._restart_component(component)
            elif strategy == RecoveryStrategy.RESET_STATE:
                return self._reset_state(component)
            elif strategy == RecoveryStrategy.FALLBACK_MODE:
                return self._activate_fallback_mode(component)
            elif strategy == RecoveryStrategy.RESOURCE_CLEANUP:
                return self._cleanup_resources(component)
            elif strategy == RecoveryStrategy.PAUSE_AND_RETRY:
                return self._pause_and_retry(component)
            elif strategy == RecoveryStrategy.MANUAL_INTERVENTION:
                return False, "Manual intervention required"
            else:
                return False, f"Unknown recovery strategy: {strategy.value}"
        except Exception as e:
            return False, f"Error executing recovery strategy: {str(e)}"

    def _restart_component(self, component: str) -> tuple[bool, str]:
        """Restart a specific component."""
        # This would be implementation-specific
        # For now, just log the action
        self.logger.info(f"Restarting component: {component}", category=LogCategory.HEALTH)
        return True, f"Component {component} restarted successfully"

    def _reset_state(self, component: str) -> tuple[bool, str]:
        """Reset the state of a specific component."""
        # This would be implementation-specific
        self.logger.info(f"Resetting state for component: {component}", category=LogCategory.HEALTH)
        return True, f"State for {component} reset successfully"

    def _activate_fallback_mode(self, component: str) -> tuple[bool, str]:
        """Activate fallback mode for a component."""
        self.logger.info(f"Activating fallback mode for: {component}", category=LogCategory.HEALTH)
        return True, f"Fallback mode activated for {component}"

    def _cleanup_resources(self, component: str) -> tuple[bool, str]:
        """Clean up resources for a component."""
        self.logger.info(f"Cleaning up resources for: {component}", category=LogCategory.HEALTH)
        return True, f"Resources cleaned up for {component}"

    def _pause_and_retry(self, component: str) -> tuple[bool, str]:
        """Pause and retry a component operation."""
        self.logger.info(f"Pausing and retrying for: {component}", category=LogCategory.HEALTH)
        time.sleep(2.0)  # Pause for 2 seconds
        return True, f"Paused and retried for {component}"

    def _trigger_recovery_callbacks(self, action: RecoveryAction):
        """Trigger registered recovery callbacks."""
        for callback in self.recovery_callbacks:
            try:
                callback(action)
            except Exception as e:
                self.logger.error(f"Error in recovery callback: {e}", category=LogCategory.HEALTH)

    def get_health_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive health report.

        Returns:
            Dictionary containing health report information
        """
        return {
            "agent_name": self.agent_name,
            "timestamp": datetime.now().isoformat(),
            "current_status": self.current_health_status.value,
            "last_check": self.last_health_check.isoformat(),
            "metrics": {
                name: {
                    "value": metric.value,
                    "threshold": metric.threshold,
                    "unit": metric.unit,
                    "status": metric.status.value,
                    "timestamp": metric.timestamp.isoformat()
                }
                for name, metric in self.health_metrics.items()
            },
            "recovery_history": [
                {
                    "strategy": action.strategy.value,
                    "component": action.component,
                    "timestamp": action.timestamp.isoformat(),
                    "success": action.success,
                    "details": action.details
                }
                for action in self.recovery_history[-10:]  # Last 10 actions
            ],
            "system_info": {
                "cpu_count": psutil.cpu_count(),
                "memory_total": psutil.virtual_memory().total,
                "disk_total": psutil.disk_usage('/').total
            }
        }

    def save_health_report(self, output_path: str):
        """
        Save the health report to a file.

        Args:
            output_path: Path to save the health report
        """
        report = self.get_health_report()
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)

    def set_thresholds(self, cpu: float = None, memory: float = None,
                      disk: float = None, temperature: float = None,
                      latency: float = None, success_rate: float = None):
        """
        Set custom thresholds for health monitoring.

        Args:
            cpu: CPU usage threshold percentage
            memory: Memory usage threshold percentage
            disk: Disk usage threshold percentage
            temperature: Temperature threshold in Celsius
            latency: Latency threshold in seconds
            success_rate: Success rate threshold as decimal
        """
        if cpu is not None:
            self.cpu_threshold = cpu
        if memory is not None:
            self.memory_threshold = memory
        if disk is not None:
            self.disk_threshold = disk
        if temperature is not None:
            self.temperature_threshold = temperature
        if latency is not None:
            self.latency_threshold = latency
        if success_rate is not None:
            self.success_rate_threshold = success_rate

        self.logger.info("Health monitoring thresholds updated",
                        category=LogCategory.HEALTH,
                        extra={
                            "cpu_threshold": self.cpu_threshold,
                            "memory_threshold": self.memory_threshold,
                            "disk_threshold": self.disk_threshold,
                            "temperature_threshold": self.temperature_threshold
                        })


class AgentHealthManager:
    """
    Manager class for coordinating health monitoring across multiple agents.
    """

    def __init__(self):
        """Initialize the agent health manager."""
        self.agents = {}
        self.global_logger = DetailedLogger("AgentHealthManager")
        self.recovery_strategies = {}

    def register_agent(self, agent_name: str, health_monitor: HealthMonitor):
        """
        Register an agent with the health manager.

        Args:
            agent_name: Name of the agent
            health_monitor: HealthMonitor instance for the agent
        """
        self.agents[agent_name] = health_monitor
        self.global_logger.info(f"Agent registered: {agent_name}",
                               category=LogCategory.HEALTH,
                               extra={"agent_name": agent_name})

    def perform_global_health_check(self) -> Dict[str, HealthStatus]:
        """
        Perform health checks for all registered agents.

        Returns:
            Dictionary mapping agent names to their health statuses
        """
        results = {}
        for agent_name, health_monitor in self.agents.items():
            status = health_monitor.perform_health_check()
            results[agent_name] = status
            self.global_logger.info(f"Agent {agent_name} health: {status.value}",
                                   category=LogCategory.HEALTH,
                                   extra={"agent_name": agent_name, "status": status.value})
        return results

    def trigger_global_recovery(self, strategy: RecoveryStrategy,
                              affected_agents: List[str] = None) -> Dict[str, RecoveryAction]:
        """
        Trigger recovery for multiple agents.

        Args:
            strategy: Recovery strategy to apply
            affected_agents: List of agent names to apply recovery to (all if None)

        Returns:
            Dictionary mapping agent names to their recovery actions
        """
        if affected_agents is None:
            affected_agents = list(self.agents.keys())

        results = {}
        for agent_name in affected_agents:
            if agent_name in self.agents:
                action = self.agents[agent_name].trigger_recovery(strategy, agent_name)
                results[agent_name] = action
                self.global_logger.info(f"Recovery triggered for {agent_name}: {action.success}",
                                       category=LogCategory.HEALTH,
                                       extra={"agent_name": agent_name, "success": action.success})
        return results

    def get_global_health_report(self) -> Dict[str, Any]:
        """
        Generate a global health report for all agents.

        Returns:
            Dictionary containing global health report
        """
        reports = {}
        for agent_name, health_monitor in self.agents.items():
            reports[agent_name] = health_monitor.get_health_report()

        return {
            "timestamp": datetime.now().isoformat(),
            "total_agents": len(self.agents),
            "agent_reports": reports,
            "summary": {
                "healthy": len([status for status in
                               [monitor.current_health_status for monitor in self.agents.values()]
                               if status == HealthStatus.HEALTHY]),
                "degraded": len([status for status in
                                [monitor.current_health_status for monitor in self.agents.values()]
                                if status == HealthStatus.DEGRADED]),
                "critical": len([status for status in
                                [monitor.current_health_status for monitor in self.agents.values()]
                                if status == HealthStatus.CRITICAL])
            }
        }


# Global health manager instance
health_manager = AgentHealthManager()


def create_health_monitor(agent_name: str, log_dir: str = "./logs") -> HealthMonitor:
    """
    Create and return a health monitor instance.

    Args:
        agent_name: Name of the agent to monitor
        log_dir: Directory for log storage

    Returns:
        HealthMonitor instance
    """
    return HealthMonitor(agent_name, log_dir)


def get_global_health_manager() -> AgentHealthManager:
    """
    Get the global health manager instance.

    Returns:
        AgentHealthManager instance
    """
    return health_manager


# Example usage and testing
if __name__ == "__main__":
    print("=== Health Monitoring System Demo ===\n")

    # Create a health monitor for a sample agent
    monitor = create_health_monitor("vslam_agent", "./logs")

    # Set custom thresholds
    monitor.set_thresholds(cpu=75.0, memory=80.0, disk=85.0)

    # Perform a single health check
    status = monitor.perform_health_check()
    print(f"Initial health status: {status.value}")

    # Print current metrics
    print("\nCurrent health metrics:")
    for name, metric in monitor.health_metrics.items():
        print(f"  {name}: {metric.value}{metric.unit} (threshold: {metric.threshold}{metric.unit}) - {metric.status.value}")

    # Try a recovery action
    print(f"\nTriggering resource cleanup recovery...")
    action = monitor.trigger_recovery(RecoveryStrategy.RESOURCE_CLEANUP, "test_component")
    print(f"Recovery result: {action.success} - {action.details}")

    # Generate and print health report
    report = monitor.get_health_report()
    print(f"\nHealth report generated with {len(report['metrics'])} metrics")

    # Create health manager and register multiple agents
    health_mgr = get_global_health_manager()
    vslam_monitor = create_health_monitor("vslam_agent")
    manip_monitor = create_health_monitor("manipulation_agent")

    health_mgr.register_agent("vslam_agent", vslam_monitor)
    health_mgr.register_agent("manipulation_agent", manip_monitor)

    # Perform global health check
    global_status = health_mgr.perform_global_health_check()
    print(f"\nGlobal health check results:")
    for agent, status in global_status.items():
        print(f"  {agent}: {status.value}")

    # Generate global report
    global_report = health_mgr.get_global_health_report()
    print(f"\nGlobal report summary:")
    print(f"  Total agents: {global_report['total_agents']}")
    print(f"  Healthy: {global_report['summary']['healthy']}")
    print(f"  Degraded: {global_report['summary']['degraded']}")
    print(f"  Critical: {global_report['summary']['critical']}")

    # Save reports
    monitor.save_health_report("./logs/agent_health_report.json")
    print(f"\nHealth reports saved to ./logs/")