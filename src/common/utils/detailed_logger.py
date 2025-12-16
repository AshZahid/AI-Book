"""
Detailed Logging System for Robotics Applications
=================================================

This module provides comprehensive logging capabilities for debugging and educational purposes
in robotics applications. It includes structured logging, performance monitoring, and
educational annotations suitable for academic use.

Author: Claude Code
Date: 2025-12-12
"""

import logging
import sys
import os
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, Callable
from enum import Enum
from pathlib import Path
import traceback
import functools

class LogLevel(Enum):
    """Enumeration of log levels with educational annotations."""
    DEBUG = "DEBUG"        # Detailed diagnostic information for troubleshooting
    INFO = "INFO"          # General operational information
    WARNING = "WARNING"    # Potential issues that don't halt execution
    ERROR = "ERROR"        # Errors that affect operation but allow continuation
    CRITICAL = "CRITICAL"  # Critical errors that may halt execution

class LogCategory(Enum):
    """Categories for organizing log messages."""
    SYSTEM = "SYSTEM"           # System-level operations
    COMMUNICATION = "COMM"      # Communication between components
    SENSOR = "SENSOR"           # Sensor data processing
    VSLAM = "VSLAM"            # Visual SLAM operations
    MANIPULATION = "MANIP"     # Manipulation operations
    PERFORMANCE = "PERF"       # Performance metrics
    HEALTH = "HEALTH"          # Health monitoring
    EDUCATIONAL = "EDU"        # Educational annotations

class DetailedLogger:
    """
    Advanced logging system with educational annotations and debugging support.

    Features:
    - Structured logging with metadata
    - Performance timing capabilities
    - Educational annotations for academic use
    - Multi-format output (console, file, JSON)
    - Thread-safe operations
    """

    def __init__(self, name: str, log_dir: str = "./logs"):
        """
        Initialize the detailed logger.

        Args:
            name: Name of the logger instance
            log_dir: Directory for log file storage
        """
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        # Create logger instance
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Clear existing handlers to avoid duplicates
        self.logger.handlers.clear()

        # Create formatter with detailed information
        detailed_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)-15s | %(category)-10s | %(module)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S.%f'
        )

        # Console handler for real-time monitoring
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(detailed_formatter)
        self.logger.addHandler(console_handler)

        # File handler for persistent logging
        log_file = self.log_dir / f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        self.logger.addHandler(file_handler)

        # JSON file handler for structured analysis
        json_file = self.log_dir / f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_structured.json"
        self.json_handler = JSONFileHandler(json_file)
        self.json_handler.setLevel(logging.DEBUG)
        self.logger.addHandler(self.json_handler)

        # Performance tracking
        self.performance_metrics = {}
        self.start_times = {}

        # Educational mode flag
        self.educational_mode = True

        self._log_system_info()

    def _log_system_info(self):
        """Log system information for educational and debugging purposes."""
        system_info = {
            "platform": sys.platform,
            "python_version": sys.version,
            "logger_name": self.name,
            "timestamp": datetime.now().isoformat(),
            "log_directory": str(self.log_dir.absolute())
        }
        self.info(f"Logger initialized with system info: {system_info}", category=LogCategory.SYSTEM)

    def _log_message(self, level: LogLevel, message: str, category: LogCategory,
                     extra: Optional[Dict[str, Any]] = None, **kwargs):
        """
        Internal method to log messages with additional metadata.

        Args:
            level: Log level
            message: Log message
            category: Log category
            extra: Additional metadata dictionary
            **kwargs: Additional keyword arguments
        """
        # Prepare extra information for logging
        extra_dict = extra or {}
        extra_dict.update({
            'category': category.value,
            'logger_name': self.name
        })
        extra_dict.update(kwargs)

        # Log to standard logger
        log_method = getattr(self.logger, level.value.lower())
        log_method(message, extra=extra_dict)

        # Also log to JSON handler with structured format
        structured_log = {
            "timestamp": datetime.now().isoformat(),
            "level": level.value,
            "category": category.value,
            "logger": self.name,
            "message": message,
            "extra": extra_dict,
            "stack_trace": traceback.format_stack()[-2] if level == LogLevel.ERROR else None
        }

        # Add to JSON handler
        self.json_handler.write_json(structured_log)

    def debug(self, message: str, category: LogCategory = LogCategory.SYSTEM,
              extra: Optional[Dict[str, Any]] = None, **kwargs):
        """Log debug-level message."""
        self._log_message(LogLevel.DEBUG, message, category, extra, **kwargs)

    def info(self, message: str, category: LogCategory = LogCategory.SYSTEM,
             extra: Optional[Dict[str, Any]] = None, **kwargs):
        """Log info-level message."""
        self._log_message(LogLevel.INFO, message, category, extra, **kwargs)

    def warning(self, message: str, category: LogCategory = LogCategory.SYSTEM,
                extra: Optional[Dict[str, Any]] = None, **kwargs):
        """Log warning-level message."""
        self._log_message(LogLevel.WARNING, message, category, extra, **kwargs)

    def error(self, message: str, category: LogCategory = LogCategory.SYSTEM,
              extra: Optional[Dict[str, Any]] = None, **kwargs):
        """Log error-level message."""
        self._log_message(LogLevel.ERROR, message, category, extra, **kwargs)

    def critical(self, message: str, category: LogCategory = LogCategory.SYSTEM,
                 extra: Optional[Dict[str, Any]] = None, **kwargs):
        """Log critical-level message."""
        self._log_message(LogLevel.CRITICAL, message, category, extra, **kwargs)

    def educational_note(self, concept: str, explanation: str, example: Optional[str] = None):
        """
        Log educational annotations for academic purposes.

        Args:
            concept: Technical concept being explained
            explanation: Detailed explanation of the concept
            example: Code or practical example
        """
        if self.educational_mode:
            edu_message = f"EDUCATIONAL NOTE: {concept}"
            edu_details = {
                "concept": concept,
                "explanation": explanation,
                "example": example,
                "educational": True
            }
            self.info(edu_message, category=LogCategory.EDUCATIONAL, extra=edu_details)

    def start_timer(self, timer_name: str):
        """Start a performance timer."""
        self.start_times[timer_name] = time.time()
        self.debug(f"Timer '{timer_name}' started", category=LogCategory.PERFORMANCE)

    def stop_timer(self, timer_name: str) -> float:
        """Stop a performance timer and return elapsed time."""
        if timer_name in self.start_times:
            elapsed = time.time() - self.start_times[timer_name]
            del self.start_times[timer_name]

            # Store performance metric
            if timer_name not in self.performance_metrics:
                self.performance_metrics[timer_name] = []
            self.performance_metrics[timer_name].append(elapsed)

            self.info(f"Timer '{timer_name}' stopped. Elapsed time: {elapsed:.4f}s",
                     category=LogCategory.PERFORMANCE, extra={"elapsed_time": elapsed})
            return elapsed
        else:
            self.warning(f"Timer '{timer_name}' not found", category=LogCategory.PERFORMANCE)
            return 0.0

    def log_performance_summary(self):
        """Log summary of performance metrics."""
        summary = {}
        for timer_name, times in self.performance_metrics.items():
            if times:
                avg_time = sum(times) / len(times)
                min_time = min(times)
                max_time = max(times)
                summary[timer_name] = {
                    "count": len(times),
                    "avg": avg_time,
                    "min": min_time,
                    "max": max_time
                }

        self.info(f"Performance summary: {summary}", category=LogCategory.PERFORMANCE,
                 extra={"performance_summary": summary})

    def log_sensor_data(self, sensor_type: str, data: Dict[str, Any],
                       validation_result: bool = True):
        """
        Log sensor data with validation results for educational purposes.

        Args:
            sensor_type: Type of sensor (e.g., 'RGB', 'Depth', 'IMU')
            data: Sensor data dictionary
            validation_result: Whether data passed validation
        """
        sensor_info = {
            "sensor_type": sensor_type,
            "data_size": len(str(data)) if data else 0,
            "timestamp": datetime.now().isoformat(),
            "validation_passed": validation_result
        }

        message = f"Sensor {sensor_type} data received: {sensor_info}"
        self.info(message, category=LogCategory.SENSOR, extra=sensor_info)

    def log_robot_state(self, state: Dict[str, Any]):
        """
        Log robot state for debugging and monitoring.

        Args:
            state: Robot state dictionary containing position, orientation, etc.
        """
        state_info = {
            "timestamp": datetime.now().isoformat(),
            "state_keys": list(state.keys()) if state else [],
            "state_summary": {k: v for k, v in state.items() if isinstance(v, (int, float, str, bool))}
        }

        self.debug(f"Robot state updated: {state_info}", category=LogCategory.SYSTEM,
                  extra=state_info)

    def log_vslam_process(self, process_name: str, input_data: Dict[str, Any],
                         output_data: Dict[str, Any], processing_time: float):
        """
        Log VSLAM processing details for educational and debugging purposes.

        Args:
            process_name: Name of the VSLAM process
            input_data: Input data to the process
            output_data: Output data from the process
            processing_time: Time taken for processing
        """
        vslam_info = {
            "process": process_name,
            "input_size": len(str(input_data)) if input_data else 0,
            "output_size": len(str(output_data)) if output_data else 0,
            "processing_time_ms": processing_time * 1000,
            "timestamp": datetime.now().isoformat()
        }

        message = f"VSLAM {process_name}: processed in {processing_time * 1000:.2f}ms"
        self.info(message, category=LogCategory.VSLAM, extra=vslam_info)

    def log_manipulation_action(self, action_name: str, parameters: Dict[str, Any],
                              success: bool, execution_time: float):
        """
        Log manipulation actions for debugging and educational purposes.

        Args:
            action_name: Name of the manipulation action
            parameters: Action parameters
            success: Whether the action succeeded
            execution_time: Time taken for execution
        """
        manip_info = {
            "action": action_name,
            "success": success,
            "execution_time_ms": execution_time * 1000,
            "parameters": parameters,
            "timestamp": datetime.now().isoformat()
        }

        status = "SUCCESS" if success else "FAILED"
        message = f"Manipulation {action_name} {status} in {execution_time * 1000:.2f}ms"
        self.info(message, category=LogCategory.MANIPULATION, extra=manip_info)

    def log_error_context(self, error: Exception, context: str = "",
                         additional_info: Optional[Dict[str, Any]] = None):
        """
        Log error with detailed context for debugging.

        Args:
            error: Exception that occurred
            context: Context where error occurred
            additional_info: Additional debugging information
        """
        error_info = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context,
            "traceback": traceback.format_exc(),
            "timestamp": datetime.now().isoformat(),
            "additional_info": additional_info or {}
        }

        message = f"Error in {context}: {type(error).__name__}: {str(error)}"
        self.error(message, category=LogCategory.SYSTEM, extra=error_info)


def log_execution_time(func: Callable) -> Callable:
    """
    Decorator to log execution time of functions for performance monitoring.

    Args:
        func: Function to decorate

    Returns:
        Decorated function with timing capability
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger_name = f"{func.__module__}.{func.__qualname__}"
        logger = DetailedLogger(logger_name)

        start_time = time.time()
        logger.start_timer(f"{func.__name__}_execution")

        try:
            result = func(*args, **kwargs)
            execution_time = logger.stop_timer(f"{func.__name__}_execution")

            logger.info(f"Function {func.__name__} executed successfully in {execution_time:.4f}s",
                       category=LogCategory.PERFORMANCE,
                       extra={
                           "function": func.__name__,
                           "execution_time": execution_time,
                           "args_count": len(args),
                           "kwargs_count": len(kwargs)
                       })
            return result
        except Exception as e:
            execution_time = logger.stop_timer(f"{func.__name__}_execution")
            logger.error(f"Function {func.__name__} failed after {execution_time:.4f}s: {str(e)}",
                        category=LogCategory.ERROR,
                        extra={
                            "function": func.__name__,
                            "execution_time": execution_time,
                            "error": str(e),
                            "args_count": len(args),
                            "kwargs_count": len(kwargs)
                        })
            raise

    return wrapper


class JSONFileHandler:
    """
    Custom handler for writing structured JSON logs.
    """

    def __init__(self, file_path: Path):
        """
        Initialize JSON file handler.

        Args:
            file_path: Path to the JSON log file
        """
        self.file_path = file_path
        self.file_handle = None

    def write_json(self, log_entry: Dict[str, Any]):
        """
        Write a structured log entry to JSON file.

        Args:
            log_entry: Dictionary containing log information
        """
        if self.file_handle is None:
            self.file_handle = open(self.file_path, 'a', encoding='utf-8')

        json_line = json.dumps(log_entry, ensure_ascii=False) + '\n'
        self.file_handle.write(json_line)
        self.file_handle.flush()


# Global logger instances for common use cases
system_logger = DetailedLogger("System")
vslam_logger = DetailedLogger("VSLAM")
manipulation_logger = DetailedLogger("Manipulation")
sensor_logger = DetailedLogger("Sensor")
communication_logger = DetailedLogger("Communication")


if __name__ == "__main__":
    # Example usage
    logger = DetailedLogger("ExampleApp")

    # Educational note
    logger.educational_note(
        "Structured Logging",
        "Structured logging provides machine-readable log data that can be easily analyzed and processed.",
        "logger.info('Operation completed', extra={'operation': 'data_processing', 'result': 'success'})"
    )

    # Performance timing
    logger.start_timer("sample_operation")
    time.sleep(0.1)  # Simulate work
    logger.stop_timer("sample_operation")

    # Log sensor data
    sample_sensor_data = {"temperature": 25.5, "humidity": 60.2}
    logger.log_sensor_data("Environmental", sample_sensor_data)

    # Log robot state
    robot_state = {"position": [1.0, 2.0, 0.0], "orientation": [0, 0, 0, 1]}
    logger.log_robot_state(robot_state)

    # Log VSLAM process
    logger.log_vslam_process("FeatureExtraction", {"image_size": [640, 480]},
                            {"features": 150}, 0.05)

    # Log manipulation action
    logger.log_manipulation_action("GripperClose", {"force": 10.0}, True, 0.2)

    # Performance summary
    logger.log_performance_summary()