"""
Monitoring and Performance Tracking for Claude Agent Framework

This module implements comprehensive logging and monitoring capabilities for the
**Claude Agent Framework**. The monitoring system provides real-time performance
tracking, resource utilization monitoring, and diagnostic capabilities essential
for **VSLAM** and manipulation agents operating in the Isaac Sim environment.

The monitoring system follows **Q-Level** academic standards with emphasis on
comprehensive logging, performance metrics collection, and resource utilization
tracking for robotic applications.
"""

import time
import threading
import psutil
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import json
import os
from pathlib import Path
import asyncio
from collections import deque, defaultdict

from .logger import Logger


class MetricType(Enum):
    """Enumeration of metric types for monitoring"""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class LogLevel(Enum):
    """Enumeration of log levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class PerformanceMetric:
    """Data class for performance metrics"""
    name: str
    value: float
    unit: str
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)
    metric_type: MetricType = MetricType.GAUGE


@dataclass
class ResourceUsage:
    """Data class for resource usage metrics"""
    cpu_percent: float
    memory_percent: float
    memory_mb: float
    disk_io: Dict[str, float]  # read/write bytes per second
    network_io: Dict[str, float]  # sent/received bytes per second
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AgentStatus:
    """Data class for agent status information"""
    agent_id: str
    state: str
    uptime: float  # seconds
    cpu_usage: float
    memory_usage: float
    active_skills: List[str]
    performance_metrics: Dict[str, float]
    error_count: int
    warning_count: int
    timestamp: datetime = field(default_factory=datetime.now)


class MetricsCollector:
    """
    Centralized metrics collector for the Claude Agent Framework.

    This class collects and aggregates performance metrics from various agents
    and system components, providing a unified view of system performance and
    resource utilization for the **Claude Agent Framework**.
    """

    def __init__(self, max_history: int = 1000):
        """
        Initialize the metrics collector.

        Args:
            max_history: Maximum number of historical metrics to retain
        """
        self._metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_history))
        self._system_metrics: deque = deque(maxlen=max_history)
        self._logger = Logger("MetricsCollector")
        self._collection_thread = None
        self._collection_active = False
        self._stop_event = threading.Event()
        self._max_history = max_history

        self._logger.info(f"Metrics collector initialized with max history: {max_history}")

    def start_collection(self, interval: float = 1.0):
        """
        Start the metrics collection thread.

        Args:
            interval: Collection interval in seconds
        """
        if self._collection_active:
            self._logger.warning("Metrics collection already active")
            return

        self._collection_active = True
        self._stop_event.clear()

        def collection_loop():
            while self._collection_active and not self._stop_event.is_set():
                try:
                    # Collect system metrics
                    self._collect_system_metrics()

                    # Wait for the specified interval
                    time.sleep(interval)
                except Exception as e:
                    self._logger.error(f"Error in metrics collection loop: {e}")

        self._collection_thread = threading.Thread(target=collection_loop, daemon=True)
        self._collection_thread.start()
        self._logger.info(f"Metrics collection started with {interval}s interval")

    def stop_collection(self):
        """Stop the metrics collection thread."""
        self._collection_active = False
        self._stop_event.set()
        if self._collection_thread and self._collection_thread.is_alive():
            self._collection_thread.join(timeout=2.0)
        self._logger.info("Metrics collection stopped")

    def _collect_system_metrics(self):
        """Collect system-level metrics."""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=None)

            # Memory usage
            memory = psutil.virtual_memory()
            memory_mb = memory.used / (1024 * 1024)

            # Disk I/O
            disk_io = psutil.disk_io_counters()
            disk_read_bytes = disk_io.read_bytes if disk_io else 0
            disk_write_bytes = disk_io.write_bytes if disk_io else 0

            # Network I/O
            net_io = psutil.net_io_counters()
            net_sent = net_io.bytes_sent if net_io else 0
            net_recv = net_io.bytes_recv if net_io else 0

            # Create resource usage object
            resource_usage = ResourceUsage(
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                memory_mb=memory_mb,
                disk_io={
                    'read_bytes_per_sec': disk_read_bytes,
                    'write_bytes_per_sec': disk_write_bytes
                },
                network_io={
                    'sent_bytes_per_sec': net_sent,
                    'received_bytes_per_sec': net_recv
                }
            )

            # Store system metrics
            self._system_metrics.append(resource_usage)

        except Exception as e:
            self._logger.error(f"Error collecting system metrics: {e}")

    def record_metric(self, metric: PerformanceMetric):
        """
        Record a performance metric.

        Args:
            metric: PerformanceMetric object to record
        """
        self._metrics[metric.name].append(metric)

    def get_metric_history(self, metric_name: str) -> List[PerformanceMetric]:
        """
        Get historical values for a specific metric.

        Args:
            metric_name: Name of the metric

        Returns:
            List of historical metric values
        """
        return list(self._metrics[metric_name])

    def get_latest_metric(self, metric_name: str) -> Optional[PerformanceMetric]:
        """
        Get the latest value for a specific metric.

        Args:
            metric_name: Name of the metric

        Returns:
            Latest metric value or None if not found
        """
        if self._metrics[metric_name]:
            return self._metrics[metric_name][-1]
        return None

    def get_system_metrics(self) -> List[ResourceUsage]:
        """
        Get system-level metrics history.

        Returns:
            List of system resource usage metrics
        """
        return list(self._system_metrics)

    def get_latest_system_metrics(self) -> Optional[ResourceUsage]:
        """
        Get the latest system-level metrics.

        Returns:
            Latest system resource usage metrics or None if not found
        """
        if self._system_metrics:
            return self._system_metrics[-1]
        return None

    def calculate_average(self, metric_name: str) -> Optional[float]:
        """
        Calculate the average value for a metric.

        Args:
            metric_name: Name of the metric

        Returns:
            Average value or None if no data available
        """
        metrics = self._metrics[metric_name]
        if not metrics:
            return None

        total = sum(m.value for m in metrics)
        return total / len(metrics)

    def get_metrics_summary(self) -> Dict[str, Dict[str, float]]:
        """
        Get a summary of all collected metrics.

        Returns:
            Dictionary containing metric summaries
        """
        summary = {}
        for metric_name, metric_list in self._metrics.items():
            if metric_list:
                values = [m.value for m in metric_list]
                summary[metric_name] = {
                    'count': len(values),
                    'average': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values),
                    'latest': values[-1]
                }
        return summary

    def export_metrics(self, output_file: str):
        """
        Export collected metrics to a file.

        Args:
            output_file: Output file path
        """
        try:
            export_data = {
                'timestamp': datetime.now().isoformat(),
                'metrics': {
                    name: [m.__dict__ for m in list(metric_deque)]
                    for name, metric_deque in self._metrics.items()
                },
                'system_metrics': [m.__dict__ for m in list(self._system_metrics)]
            }

            with open(output_file, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)

            self._logger.info(f"Metrics exported to {output_file}")
        except Exception as e:
            self._logger.error(f"Error exporting metrics to {output_file}: {e}")


class AgentMonitor:
    """
    Monitoring system for individual agents in the Claude Agent Framework.

    This class provides agent-specific monitoring capabilities, including
    performance tracking, resource utilization, and diagnostic information
    for individual agents operating in the Isaac Sim environment.
    """

    def __init__(self, agent_id: str):
        """
        Initialize the agent monitor.

        Args:
            agent_id: Unique identifier for the agent being monitored
        """
        self._agent_id = agent_id
        self._logger = Logger(f"AgentMonitor_{agent_id}")
        self._metrics_collector = MetricsCollector()
        self._status_history: deque = deque(maxlen=100)
        self._performance_data: Dict[str, Any] = {}
        self._start_time = time.time()
        self._error_count = 0
        self._warning_count = 0
        self._active_skills: List[str] = []

        self._logger.info(f"Agent monitor initialized for agent: {agent_id}")

    def start_monitoring(self):
        """Start monitoring for this agent."""
        self._metrics_collector.start_collection()
        self._logger.info(f"Monitoring started for agent: {self._agent_id}")

    def stop_monitoring(self):
        """Stop monitoring for this agent."""
        self._metrics_collector.stop_collection()
        self._logger.info(f"Monitoring stopped for agent: {self._agent_id}")

    def record_performance_metric(self, name: str, value: float, unit: str = "", tags: Optional[Dict[str, str]] = None):
        """
        Record a performance metric for this agent.

        Args:
            name: Metric name
            value: Metric value
            unit: Metric unit
            tags: Optional tags for the metric
        """
        metric = PerformanceMetric(
            name=name,
            value=value,
            unit=unit,
            tags=tags or {}
        )
        self._metrics_collector.record_metric(metric)

        # Store in performance data for quick access
        self._performance_data[name] = value

    def update_agent_status(self, state: str, active_skills: List[str] = None):
        """
        Update the agent status information.

        Args:
            state: Current agent state
            active_skills: List of currently active skills
        """
        if active_skills:
            self._active_skills = active_skills

        # Calculate resource usage
        process = psutil.Process()
        cpu_usage = process.cpu_percent()
        memory_info = process.memory_info()
        memory_usage = memory_info.rss / (1024 * 1024)  # Convert to MB

        status = AgentStatus(
            agent_id=self._agent_id,
            state=state,
            uptime=time.time() - self._start_time,
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            active_skills=self._active_skills.copy(),
            performance_metrics=self._performance_data.copy(),
            error_count=self._error_count,
            warning_count=self._warning_count
        )

        self._status_history.append(status)

    def log_error(self, message: str, exception: Exception = None):
        """
        Log an error and increment the error counter.

        Args:
            message: Error message
            exception: Optional exception object
        """
        self._error_count += 1
        if exception:
            self._logger.error(f"{message}: {str(exception)}")
        else:
            self._logger.error(message)

    def log_warning(self, message: str):
        """
        Log a warning and increment the warning counter.

        Args:
            message: Warning message
        """
        self._warning_count += 1
        self._logger.warning(message)

    def get_current_status(self) -> AgentStatus:
        """
        Get the current status of the agent.

        Returns:
            Current agent status
        """
        if self._status_history:
            return self._status_history[-1]

        # Return default status if no history
        return AgentStatus(
            agent_id=self._agent_id,
            state="unknown",
            uptime=0.0,
            cpu_usage=0.0,
            memory_usage=0.0,
            active_skills=[],
            performance_metrics={},
            error_count=self._error_count,
            warning_count=self._warning_count
        )

    def get_status_history(self) -> List[AgentStatus]:
        """
        Get the status history for this agent.

        Returns:
            List of historical agent statuses
        """
        return list(self._status_history)

    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get a performance summary for this agent.

        Returns:
            Dictionary containing performance summary
        """
        summary = {
            'agent_id': self._agent_id,
            'uptime': time.time() - self._start_time,
            'error_count': self._error_count,
            'warning_count': self._warning_count,
            'active_skills_count': len(self._active_skills),
            'performance_metrics': self._performance_data.copy(),
            'metrics_summary': self._metrics_collector.get_metrics_summary()
        }

        # Add latest system metrics
        latest_sys_metrics = self._metrics_collector.get_latest_system_metrics()
        if latest_sys_metrics:
            summary['system_metrics'] = latest_sys_metrics.__dict__

        return summary

    def export_agent_data(self, output_dir: str):
        """
        Export agent monitoring data to files.

        Args:
            output_dir: Output directory for exported data
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Export status history
        status_file = output_path / f"{self._agent_id}_status_history.json"
        status_data = [s.__dict__ for s in self._status_history]
        with open(status_file, 'w') as f:
            json.dump(status_data, f, indent=2, default=str)

        # Export performance metrics
        metrics_file = output_path / f"{self._agent_id}_metrics.json"
        self._metrics_collector.export_metrics(metrics_file)

        self._logger.info(f"Agent data exported to {output_dir}")


class SystemMonitor:
    """
    Comprehensive system monitoring for the Claude Agent Framework.

    This class provides system-wide monitoring capabilities, tracking the health
    and performance of all agents in the **Claude Agent Framework** and the
    underlying system resources.
    """

    def __init__(self):
        """Initialize the system monitor."""
        self._agent_monitors: Dict[str, AgentMonitor] = {}
        self._system_metrics = MetricsCollector()
        self._logger = Logger("SystemMonitor")
        self._monitoring_active = False
        self._monitoring_thread = None
        self._stop_event = threading.Event()

        self._logger.info("System monitor initialized")

    def register_agent_monitor(self, agent_monitor: AgentMonitor):
        """
        Register an agent monitor with the system monitor.

        Args:
            agent_monitor: AgentMonitor instance to register
        """
        agent_id = agent_monitor._agent_id  # Using internal attribute
        self._agent_monitors[agent_id] = agent_monitor
        self._logger.info(f"Agent monitor registered for agent: {agent_id}")

    def unregister_agent_monitor(self, agent_id: str):
        """
        Unregister an agent monitor from the system monitor.

        Args:
            agent_id: ID of the agent monitor to unregister
        """
        if agent_id in self._agent_monitors:
            del self._agent_monitors[agent_id]
            self._logger.info(f"Agent monitor unregistered for agent: {agent_id}")

    def start_system_monitoring(self, interval: float = 5.0):
        """
        Start system-wide monitoring.

        Args:
            interval: Monitoring interval in seconds
        """
        if self._monitoring_active:
            self._logger.warning("System monitoring already active")
            return

        self._monitoring_active = True
        self._stop_event.clear()
        self._system_metrics.start_collection(1.0)  # System metrics every 1 second

        def monitoring_loop():
            while self._monitoring_active and not self._stop_event.is_set():
                try:
                    # Perform system health checks
                    self._perform_system_health_check()

                    # Wait for the specified interval
                    time.sleep(interval)
                except Exception as e:
                    self._logger.error(f"Error in system monitoring loop: {e}")

        self._monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self._monitoring_thread.start()
        self._logger.info(f"System monitoring started with {interval}s interval")

    def stop_system_monitoring(self):
        """Stop system-wide monitoring."""
        self._monitoring_active = False
        self._stop_event.set()
        self._system_metrics.stop_collection()

        if self._monitoring_thread and self._monitoring_thread.is_alive():
            self._monitoring_thread.join(timeout=2.0)

        self._logger.info("System monitoring stopped")

    def _perform_system_health_check(self):
        """Perform a system health check."""
        # Check system resources
        cpu_percent = psutil.cpu_percent()
        memory = psutil.virtual_memory()

        self._logger.debug(f"System health - CPU: {cpu_percent}%, Memory: {memory.percent}%")

        # Check individual agent health
        for agent_id, monitor in self._agent_monitors.items():
            try:
                status = monitor.get_current_status()
                if status.memory_usage > 1000:  # Alert if using more than 1GB
                    self._logger.warning(f"High memory usage for agent {agent_id}: {status.memory_usage:.2f}MB")
            except Exception as e:
                self._logger.error(f"Error checking health for agent {agent_id}: {e}")

    def get_system_summary(self) -> Dict[str, Any]:
        """
        Get a comprehensive system summary.

        Returns:
            Dictionary containing system summary information
        """
        summary = {
            'timestamp': datetime.now(),
            'active_agents': len(self._agent_monitors),
            'system_metrics': self._system_metrics.get_metrics_summary(),
            'agent_summaries': {}
        }

        for agent_id, monitor in self._agent_monitors.items():
            try:
                agent_summary = monitor.get_performance_summary()
                summary['agent_summaries'][agent_id] = agent_summary
            except Exception as e:
                self._logger.error(f"Error getting summary for agent {agent_id}: {e}")
                summary['agent_summaries'][agent_id] = {'error': str(e)}

        return summary

    def export_system_data(self, output_dir: str):
        """
        Export all system monitoring data.

        Args:
            output_dir: Output directory for exported data
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Export system summary
        summary_file = output_path / "system_summary.json"
        summary = self.get_system_summary()
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)

        # Export individual agent data
        agents_dir = output_path / "agents"
        for agent_id, monitor in self._agent_monitors.items():
            try:
                agent_output_dir = agents_dir / agent_id
                monitor.export_agent_data(str(agent_output_dir))
            except Exception as e:
                self._logger.error(f"Error exporting data for agent {agent_id}: {e}")

        # Export system metrics
        metrics_file = output_path / "system_metrics.json"
        self._system_metrics.export_metrics(metrics_file)

        self._logger.info(f"System data exported to {output_dir}")


# Example usage and testing
if __name__ == "__main__":
    # Example of how to use the monitoring system
    print("Testing Monitoring System...")

    # Create system monitor
    system_monitor = SystemMonitor()

    # Create agent monitors
    agent_monitor1 = AgentMonitor("VSLAM_Agent_001")
    agent_monitor2 = AgentMonitor("Manipulation_Agent_002")

    # Register agent monitors with system monitor
    system_monitor.register_agent_monitor(agent_monitor1)
    system_monitor.register_agent_monitor(agent_monitor2)

    # Start monitoring
    system_monitor.start_system_monitoring(interval=2.0)

    # Simulate some agent activity
    for i in range(5):
        # Update agent statuses
        agent_monitor1.update_agent_status("RUNNING", ["vslam_processing", "pose_estimation"])
        agent_monitor2.update_agent_status("RUNNING", ["grasp_planning", "motion_control"])

        # Record some performance metrics
        agent_monitor1.record_performance_metric("processing_rate", 29.5 + (i * 0.1), "Hz")
        agent_monitor1.record_performance_metric("tracking_confidence", 0.92 + (i * 0.01))
        agent_monitor2.record_performance_metric("execution_success_rate", 0.95 + (i * 0.005))

        # Simulate occasional errors/warnings
        if i == 2:
            agent_monitor1.log_error("Simulation error in tracking")
            agent_monitor2.log_warning("High resource usage detected")

        print(f"Monitoring iteration {i+1} completed")
        time.sleep(1)

    # Get system summary
    summary = system_monitor.get_system_summary()
    print(f"System summary for {summary['active_agents']} agents")

    # Export data
    system_monitor.export_system_data("./monitoring_output")

    # Stop monitoring
    system_monitor.stop_system_monitoring()

    print("Monitoring system test completed successfully")