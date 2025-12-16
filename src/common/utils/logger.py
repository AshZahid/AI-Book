"""
Advanced Logging and Monitoring Utilities for Isaac Sim VSLAM Agents.

This module provides comprehensive logging and monitoring capabilities for
agents operating in the Isaac Sim environment. It includes structured logging,
performance monitoring, and system health tracking with academic rigor.

**Academic Focus**: This implementation follows Q-Level standards with emphasis
on structured logging, performance metrics collection, and system health
monitoring for robotics applications.
"""

import logging
import sys
import os
import time
import json
import threading
from datetime import datetime
from typing import Dict, Any, Optional, Callable, List
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
import psutil
import GPUtil
from functools import wraps


class LogLevel(Enum):
    """
    Enumeration for log levels with academic nomenclature.
    """
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
    PERFORMANCE = "PERFORMANCE"
    SYSTEM_HEALTH = "SYSTEM_HEALTH"


class LogFormat(Enum):
    """
    Enumeration for log output formats.
    """
    CONSOLE = "console"
    JSON = "json"
    STRUCTURED = "structured"


@dataclass
class LogEntry:
    """
    Data class for structured log entries.
    """
    timestamp: datetime
    level: LogLevel
    module: str
    function: str
    message: str
    agent_id: Optional[str] = None
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    performance_data: Optional[Dict[str, Any]] = None


class PerformanceMetrics:
    """
    Class for collecting and managing performance metrics.
    """

    def __init__(self):
        self._start_times: Dict[str, float] = {}
        self._metrics: Dict[str, List[float]] = {}
        self._lock = threading.Lock()

    def start_timer(self, operation_name: str) -> None:
        """
        Start timing an operation.

        Args:
            operation_name: Name of the operation to time
        """
        with self._lock:
            self._start_times[operation_name] = time.time()

    def end_timer(self, operation_name: str) -> float:
        """
        End timing an operation and record the duration.

        Args:
            operation_name: Name of the operation that was timed

        Returns:
            Duration in seconds
        """
        with self._lock:
            if operation_name in self._start_times:
                duration = time.time() - self._start_times[operation_name]
                del self._start_times[operation_name]

                if operation_name not in self._metrics:
                    self._metrics[operation_name] = []
                self._metrics[operation_name].append(duration)

                return duration
            else:
                raise ValueError(f"Timer '{operation_name}' was not started")

    def get_average_duration(self, operation_name: str) -> Optional[float]:
        """
        Get the average duration for an operation.

        Args:
            operation_name: Name of the operation

        Returns:
            Average duration or None if no data exists
        """
        with self._lock:
            if operation_name in self._metrics and self._metrics[operation_name]:
                return sum(self._metrics[operation_name]) / len(self._metrics[operation_name])
            return None

    def get_metrics_summary(self) -> Dict[str, Dict[str, float]]:
        """
        Get a summary of all collected metrics.

        Returns:
            Dictionary with operation names and their statistics
        """
        with self._lock:
            summary = {}
            for operation, durations in self._metrics.items():
                if durations:
                    summary[operation] = {
                        'count': len(durations),
                        'average': sum(durations) / len(durations),
                        'min': min(durations),
                        'max': max(durations),
                        'total': sum(durations)
                    }
            return summary

    def reset_metrics(self) -> None:
        """
        Reset all collected metrics.
        """
        with self._lock:
            self._metrics.clear()
            self._start_times.clear()


class SystemMonitor:
    """
    Class for monitoring system resources and health.
    """

    def __init__(self):
        self._performance_metrics = PerformanceMetrics()
        self._system_data: Dict[str, Any] = {}
        self._monitoring_active = False
        self._monitoring_thread: Optional[threading.Thread] = None

    def get_system_info(self) -> Dict[str, Any]:
        """
        Get current system information.

        Returns:
            Dictionary containing system information
        """
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()

        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available = memory.available
        memory_total = memory.total

        # Disk usage
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        disk_free = disk.free

        # GPU usage (if available)
        gpu_info = []
        gpus = GPUtil.getGPUs()
        for gpu in gpus:
            gpu_info.append({
                'id': gpu.id,
                'name': gpu.name,
                'load': gpu.load * 100,
                'memory_used': gpu.memoryUsed,
                'memory_total': gpu.memoryTotal,
                'memory_util': gpu.memoryUtil * 100,
                'temperature': gpu.temperature
            })

        return {
            'timestamp': datetime.now().isoformat(),
            'cpu': {
                'percent': cpu_percent,
                'count': cpu_count
            },
            'memory': {
                'percent': memory_percent,
                'available': memory_available,
                'total': memory_total
            },
            'disk': {
                'percent': disk_percent,
                'free': disk_free
            },
            'gpu': gpu_info
        }

    def start_monitoring(self, interval: float = 5.0) -> None:
        """
        Start continuous system monitoring.

        Args:
            interval: Interval between monitoring checks in seconds
        """
        if self._monitoring_active:
            return

        self._monitoring_active = True

        def monitoring_loop():
            while self._monitoring_active:
                self._system_data = self.get_system_info()
                time.sleep(interval)

        self._monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self._monitoring_thread.start()

    def stop_monitoring(self) -> None:
        """
        Stop system monitoring.
        """
        self._monitoring_active = False
        if self._monitoring_thread:
            self._monitoring_thread.join(timeout=1.0)

    def get_current_system_data(self) -> Dict[str, Any]:
        """
        Get the most recent system data.

        Returns:
            Dictionary with the most recent system information
        """
        return self._system_data.copy()

    @property
    def performance_metrics(self) -> PerformanceMetrics:
        """
        Get the performance metrics collector.

        Returns:
            PerformanceMetrics instance
        """
        return self._performance_metrics


class AdvancedLogger:
    """
    Advanced logging system for Isaac Sim VSLAM agents with performance monitoring.

    This class provides structured logging capabilities with support for
    performance metrics, system monitoring, and academic-quality logging
    standards.

    **Academic Focus**: The implementation emphasizes structured logging,
    performance tracking, and system health monitoring for robotics research.
    """

    def __init__(
        self,
        name: str,
        log_format: LogFormat = LogFormat.CONSOLE,
        log_level: LogLevel = LogLevel.INFO,
        log_file: Optional[str] = None,
        max_file_size: int = 10 * 1024 * 1024,  # 10MB
        enable_performance_monitoring: bool = True,
        enable_system_monitoring: bool = True
    ):
        """
        Initialize the advanced logger.

        Args:
            name: Name of the logger
            log_format: Format for log output
            log_level: Minimum level to log
            log_file: Optional file to write logs to
            max_file_size: Maximum size of log files before rotation
            enable_performance_monitoring: Whether to enable performance metrics
            enable_system_monitoring: Whether to enable system monitoring
        """
        self._name = name
        self._log_format = log_format
        self._log_level = log_level
        self._log_file = log_file
        self._max_file_size = max_file_size
        self._logger = logging.getLogger(name)
        self._logger.setLevel(getattr(logging, log_level.value))

        # Initialize formatters
        self._formatters = {
            LogFormat.CONSOLE: logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
            LogFormat.JSON: logging.Formatter('%(message)s'),
            LogFormat.STRUCTURED: logging.Formatter('%(asctime)s | %(name)s | %(levelname)s | %(message)s')
        }

        # Set up handlers
        self._setup_handlers()

        # Initialize monitoring components
        self._system_monitor = SystemMonitor() if enable_system_monitoring else None
        self._performance_metrics = PerformanceMetrics() if enable_performance_monitoring else None

        # Thread safety
        self._lock = threading.Lock()

    def _setup_handlers(self) -> None:
        """Set up logging handlers based on configuration."""
        # Clear existing handlers
        self._logger.handlers.clear()

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, self._log_level.value))
        console_handler.setFormatter(self._formatters[self._log_format])
        self._logger.addHandler(console_handler)

        # File handler if specified
        if self._log_file:
            from logging.handlers import RotatingFileHandler
            file_handler = RotatingFileHandler(
                self._log_file,
                maxBytes=self._max_file_size,
                backupCount=5
            )
            file_handler.setLevel(getattr(logging, self._log_level.value))
            file_handler.setFormatter(self._formatters[self._log_format])
            self._logger.addHandler(file_handler)

    def _format_log_entry(self, entry: LogEntry) -> str:
        """
        Format a log entry according to the configured format.

        Args:
            entry: Log entry to format

        Returns:
            Formatted log string
        """
        if self._log_format == LogFormat.JSON:
            log_dict = {
                'timestamp': entry.timestamp.isoformat(),
                'level': entry.level.value,
                'module': entry.module,
                'function': entry.function,
                'message': entry.message,
                'agent_id': entry.agent_id,
                'session_id': entry.session_id,
                'metadata': entry.metadata or {},
                'performance_data': entry.performance_data or {}
            }
            return json.dumps(log_dict)
        else:
            # Default structured format
            timestamp = entry.timestamp.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]  # ms precision
            formatted = f"[{timestamp}] {entry.level.value} | {self._name} | {entry.module}.{entry.function}"
            if entry.agent_id:
                formatted += f" | Agent: {entry.agent_id}"
            if entry.session_id:
                formatted += f" | Session: {entry.session_id}"
            formatted += f" | {entry.message}"

            if entry.metadata:
                formatted += f" | Metadata: {entry.metadata}"
            if entry.performance_data:
                formatted += f" | Perf: {entry.performance_data}"

            return formatted

    def _log(self, level: LogLevel, message: str, module: str = "", function: str = "",
             agent_id: Optional[str] = None, session_id: Optional[str] = None,
             metadata: Optional[Dict[str, Any]] = None,
             performance_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Internal method to create and log an entry.

        Args:
            level: Log level
            message: Log message
            module: Module name
            function: Function name
            agent_id: Optional agent identifier
            session_id: Optional session identifier
            metadata: Optional metadata dictionary
            performance_data: Optional performance data
        """
        if LogLevel[level.value] < LogLevel[self._log_level.value]:
            return

        entry = LogEntry(
            timestamp=datetime.now(),
            level=level,
            module=module or "unknown",
            function=function or "unknown",
            message=message,
            agent_id=agent_id,
            session_id=session_id,
            metadata=metadata,
            performance_data=performance_data
        )

        formatted_entry = self._format_log_entry(entry)
        log_level = getattr(logging, level.value)

        with self._lock:
            self._logger.log(log_level, formatted_entry)

    def debug(self, message: str, module: str = "", function: str = "",
              agent_id: Optional[str] = None, session_id: Optional[str] = None,
              metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log a debug message."""
        self._log(LogLevel.DEBUG, message, module, function, agent_id, session_id, metadata)

    def info(self, message: str, module: str = "", function: str = "",
             agent_id: Optional[str] = None, session_id: Optional[str] = None,
             metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log an info message."""
        self._log(LogLevel.INFO, message, module, function, agent_id, session_id, metadata)

    def warning(self, message: str, module: str = "", function: str = "",
                agent_id: Optional[str] = None, session_id: Optional[str] = None,
                metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log a warning message."""
        self._log(LogLevel.WARNING, message, module, function, agent_id, session_id, metadata)

    def error(self, message: str, module: str = "", function: str = "",
              agent_id: Optional[str] = None, session_id: Optional[str] = None,
              metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log an error message."""
        self._log(LogLevel.ERROR, message, module, function, agent_id, session_id, metadata)

    def critical(self, message: str, module: str = "", function: str = "",
                 agent_id: Optional[str] = None, session_id: Optional[str] = None,
                 metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log a critical message."""
        self._log(LogLevel.CRITICAL, message, module, function, agent_id, session_id, metadata)

    def performance(self, message: str, module: str = "", function: str = "",
                    agent_id: Optional[str] = None, session_id: Optional[str] = None,
                    performance_data: Optional[Dict[str, Any]] = None) -> None:
        """Log a performance-related message."""
        self._log(LogLevel.PERFORMANCE, message, module, function, agent_id, session_id, None, performance_data)

    def system_health(self, message: str, module: str = "", function: str = "",
                      agent_id: Optional[str] = None, session_id: Optional[str] = None,
                      metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log a system health message."""
        self._log(LogLevel.SYSTEM_HEALTH, message, module, function, agent_id, session_id, metadata)

    def time_function(self, func: Callable) -> Callable:
        """
        Decorator to time function execution and log performance.

        Args:
            func: Function to time

        Returns:
            Decorated function
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            if self._performance_metrics:
                operation_name = f"{func.__module__}.{func.__name__}"
                self._performance_metrics.start_timer(operation_name)

                try:
                    result = func(*args, **kwargs)
                    duration = self._performance_metrics.end_timer(operation_name)

                    self.performance(
                        f"Function {operation_name} executed",
                        module=func.__module__,
                        function=func.__name__,
                        performance_data={'duration_seconds': duration}
                    )

                    return result
                except Exception as e:
                    duration = self._performance_metrics.end_timer(operation_name)
                    self.error(
                        f"Function {operation_name} failed: {str(e)}",
                        module=func.__module__,
                        function=func.__name__,
                        performance_data={'duration_seconds': duration}
                    )
                    raise
            else:
                return func(*args, **kwargs)

        return wrapper

    def start_performance_timer(self, operation_name: str) -> None:
        """
        Start timing a specific operation.

        Args:
            operation_name: Name of the operation to time
        """
        if self._performance_metrics:
            self._performance_metrics.start_timer(operation_name)

    def end_performance_timer(self, operation_name: str) -> float:
        """
        End timing an operation and log the result.

        Args:
            operation_name: Name of the operation to end timing for

        Returns:
            Duration in seconds
        """
        if self._performance_metrics:
            duration = self._performance_metrics.end_timer(operation_name)
            self.performance(
                f"Operation {operation_name} completed",
                performance_data={'duration_seconds': duration}
            )
            return duration
        return 0.0

    def get_performance_summary(self) -> Dict[str, Dict[str, float]]:
        """
        Get a summary of collected performance metrics.

        Returns:
            Dictionary with performance metrics summary
        """
        if self._performance_metrics:
            return self._performance_metrics.get_metrics_summary()
        return {}

    def reset_performance_metrics(self) -> None:
        """Reset all collected performance metrics."""
        if self._performance_metrics:
            self._performance_metrics.reset_metrics()

    def get_system_info(self) -> Dict[str, Any]:
        """
        Get current system information.

        Returns:
            Dictionary with system information
        """
        if self._system_monitor:
            return self._system_monitor.get_system_info()
        return {}

    def start_system_monitoring(self, interval: float = 5.0) -> None:
        """
        Start continuous system monitoring.

        Args:
            interval: Interval between monitoring checks in seconds
        """
        if self._system_monitor:
            self._system_monitor.start_monitoring(interval)

    def stop_system_monitoring(self) -> None:
        """Stop system monitoring."""
        if self._system_monitor:
            self._system_monitor.stop_monitoring()

    def get_current_system_data(self) -> Dict[str, Any]:
        """
        Get the most recent system data.

        Returns:
            Dictionary with the most recent system information
        """
        if self._system_monitor:
            return self._system_monitor.get_current_system_data()
        return {}


# Global logger registry
_logger_registry: Dict[str, AdvancedLogger] = {}


def get_logger(
    name: str,
    log_format: LogFormat = LogFormat.CONSOLE,
    log_level: LogLevel = LogLevel.INFO,
    log_file: Optional[str] = None,
    max_file_size: int = 10 * 1024 * 1024,
    enable_performance_monitoring: bool = True,
    enable_system_monitoring: bool = True
) -> AdvancedLogger:
    """
    Get or create an advanced logger instance.

    Args:
        name: Name of the logger
        log_format: Format for log output
        log_level: Minimum level to log
        log_file: Optional file to write logs to
        max_file_size: Maximum size of log files before rotation
        enable_performance_monitoring: Whether to enable performance metrics
        enable_system_monitoring: Whether to enable system monitoring

    Returns:
        AdvancedLogger instance
    """
    if name not in _logger_registry:
        _logger_registry[name] = AdvancedLogger(
            name,
            log_format,
            log_level,
            log_file,
            max_file_size,
            enable_performance_monitoring,
            enable_system_monitoring
        )

    return _logger_registry[name]


def setup_root_logger(
    log_level: LogLevel = LogLevel.INFO,
    log_file: Optional[str] = None
) -> AdvancedLogger:
    """
    Set up the root logger for the application.

    Args:
        log_level: Minimum level to log
        log_file: Optional file to write logs to

    Returns:
        AdvancedLogger instance for the root logger
    """
    return get_logger("root", log_level=log_level, log_file=log_file)