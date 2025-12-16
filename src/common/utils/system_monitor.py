"""
System-wide Performance Monitoring and Profiling Tools

This module implements comprehensive performance monitoring and profiling tools
for the entire AI-Robot Brain system. It monitors CPU, GPU, memory, network,
and application-specific metrics to ensure optimal performance across all
components including ROS 2, Isaac Sim, VSLAM, and manipulation agents.

**Performance Monitoring** is critical for maintaining **real-time** operation
of robotic systems, ensuring that all components meet their timing requirements
and resource constraints.
"""

import time
import threading
import json
import csv
import psutil
import GPUtil
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import statistics
import cProfile
import pstats
from io import StringIO
import asyncio
from collections import deque, defaultdict


@dataclass
class SystemMetrics:
    """Data class to store system-level performance metrics."""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    disk_percent: float
    network_bytes_sent: int
    network_bytes_recv: int
    gpu_percent: Optional[float] = None
    gpu_memory_percent: Optional[float] = None
    gpu_memory_used_mb: Optional[float] = None
    gpu_memory_total_mb: Optional[float] = None
    temperature: Optional[float] = None


@dataclass
class ApplicationMetrics:
    """Data class to store application-specific performance metrics."""
    timestamp: float
    component: str
    operation: str
    duration: float  # in seconds
    cpu_time: float  # in seconds
    memory_before: float  # in MB
    memory_after: float  # in MB
    success: bool
    details: Dict[str, Any] = None


class SystemMonitor:
    """
    System-wide Performance Monitoring System.

    This class monitors system resources including CPU, memory, disk, network,
    and GPU usage to ensure the entire system operates within acceptable limits.
    """

    def __init__(self,
                 metrics_buffer_size: int = 1000,
                 log_file_path: str = "system_performance_log.csv",
                 report_interval: float = 1.0):
        """
        Initialize the system monitor.

        Args:
            metrics_buffer_size: Size of the metrics buffer for statistical analysis
            log_file_path: Path to the CSV file for logging system metrics
            report_interval: Interval in seconds for generating performance reports
        """
        self.metrics_buffer = deque(maxlen=metrics_buffer_size)
        self.log_file_path = Path(log_file_path)
        self.report_interval = report_interval
        self.is_monitoring = False
        self.monitoring_thread = None
        self.lock = threading.Lock()
        self.initial_network_io = psutil.net_io_counters()

        # Initialize log file with headers
        self._initialize_log_file()

        # Performance thresholds
        self.thresholds = {
            'cpu_percent': 85.0,      # 85% CPU usage
            'memory_percent': 80.0,   # 80% memory usage
            'gpu_percent': 90.0,      # 90% GPU usage
            'temperature': 80.0       # 80°C temperature
        }

        print(f"System Monitor initialized")
        print(f"Log file: {self.log_file_path}")
        print(f"Metrics buffer size: {metrics_buffer_size}")
        print(f"Report interval: {report_interval}s")

    def _initialize_log_file(self):
        """Initialize the CSV log file with headers."""
        if not self.log_file_path.exists():
            with open(self.log_file_path, 'w', newline='') as csvfile:
                fieldnames = [
                    'timestamp', 'cpu_percent', 'memory_percent', 'memory_used_mb',
                    'memory_total_mb', 'disk_percent', 'network_bytes_sent',
                    'network_bytes_recv', 'gpu_percent', 'gpu_memory_percent',
                    'gpu_memory_used_mb', 'gpu_memory_total_mb', 'temperature'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

    def record_system_metrics(self) -> SystemMetrics:
        """
        Record current system metrics.

        Returns:
            SystemMetrics object with current system values
        """
        # Get CPU usage
        cpu_percent = psutil.cpu_percent(interval=0.1)

        # Get memory usage
        memory = psutil.virtual_memory()
        memory_used_mb = memory.used / (1024 * 1024)
        memory_total_mb = memory.total / (1024 * 1024)

        # Get disk usage
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100

        # Get network I/O
        current_network_io = psutil.net_io_counters()
        network_bytes_sent = current_network_io.bytes_sent - self.initial_network_io.bytes_sent
        network_bytes_recv = current_network_io.bytes_recv - self.initial_network_io.bytes_recv

        # Get GPU usage if available
        gpu_percent = None
        gpu_memory_percent = None
        gpu_memory_used_mb = None
        gpu_memory_total_mb = None
        temperature = None

        gpus = GPUtil.getGPUs()
        if gpus:
            gpu = gpus[0]  # Use first GPU
            gpu_percent = gpu.load * 100
            gpu_memory_percent = gpu.memoryUtil * 100
            gpu_memory_used_mb = gpu.memoryUsed
            gpu_memory_total_mb = gpu.memoryTotal

        # Get system temperature if available
        temps = psutil.sensors_temperatures()
        if temps and 'coretemp' in temps:
            temperature = max([temp.current for temp in temps['coretemp']])

        metrics = SystemMetrics(
            timestamp=time.time(),
            cpu_percent=cpu_percent,
            memory_percent=memory.percent,
            memory_used_mb=memory_used_mb,
            memory_total_mb=memory_total_mb,
            disk_percent=disk_percent,
            network_bytes_sent=network_bytes_sent,
            network_bytes_recv=network_bytes_recv,
            gpu_percent=gpu_percent,
            gpu_memory_percent=gpu_memory_percent,
            gpu_memory_used_mb=gpu_memory_used_mb,
            gpu_memory_total_mb=gpu_memory_total_mb,
            temperature=temperature
        )

        with self.lock:
            self.metrics_buffer.append(metrics)
            self._log_system_metrics(metrics)

        return metrics

    def _log_system_metrics(self, metrics: SystemMetrics):
        """Log system metrics to CSV file."""
        with open(self.log_file_path, 'a', newline='') as csvfile:
            fieldnames = [
                'timestamp', 'cpu_percent', 'memory_percent', 'memory_used_mb',
                'memory_total_mb', 'disk_percent', 'network_bytes_sent',
                'network_bytes_recv', 'gpu_percent', 'gpu_memory_percent',
                'gpu_memory_used_mb', 'gpu_memory_total_mb', 'temperature'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writerow(asdict(metrics))

    def get_current_system_metrics(self) -> Dict[str, Any]:
        """
        Get current system metrics.

        Returns:
            Dictionary containing current system metrics
        """
        with self.lock:
            if not self.metrics_buffer:
                return {}

            latest_metrics = self.metrics_buffer[-1]
            return asdict(latest_metrics)

    def get_system_statistics(self) -> Dict[str, Any]:
        """
        Get statistical analysis of system metrics.

        Returns:
            Dictionary containing statistical analysis
        """
        with self.lock:
            if not self.metrics_buffer:
                return {}

            metrics_list = list(self.metrics_buffer)

            # Extract numerical values for statistics
            cpu_percentages = [m.cpu_percent for m in metrics_list if m.cpu_percent is not None]
            memory_percentages = [m.memory_percent for m in metrics_list if m.memory_percent is not None]
            memory_used = [m.memory_used_mb for m in metrics_list if m.memory_used_mb is not None]
            gpu_percentages = [m.gpu_percent for m in metrics_list if m.gpu_percent is not None]
            temperatures = [m.temperature for m in metrics_list if m.temperature is not None]

            stats = {
                'total_samples': len(metrics_list),
                'time_range': {
                    'start': metrics_list[0].timestamp,
                    'end': metrics_list[-1].timestamp,
                    'duration': metrics_list[-1].timestamp - metrics_list[0].timestamp
                },
                'cpu_usage': {
                    'avg': statistics.mean(cpu_percentages) if cpu_percentages else 0,
                    'min': min(cpu_percentages) if cpu_percentages else 0,
                    'max': max(cpu_percentages) if cpu_percentages else 0,
                    'std': statistics.stdev(cpu_percentages) if len(cpu_percentages) > 1 else 0
                },
                'memory_usage': {
                    'avg': statistics.mean(memory_percentages) if memory_percentages else 0,
                    'min': min(memory_percentages) if memory_percentages else 0,
                    'max': max(memory_percentages) if memory_percentages else 0,
                    'avg_mb': statistics.mean(memory_used) if memory_used else 0,
                    'max_mb': max(memory_used) if memory_used else 0
                },
                'gpu_usage': {
                    'avg': statistics.mean(gpu_percentages) if gpu_percentages else 0,
                    'min': min(gpu_percentages) if gpu_percentages else 0,
                    'max': max(gpu_percentages) if gpu_percentages else 0,
                } if any(gpu_percentages) else None,
                'temperature': {
                    'avg': statistics.mean(temperatures) if temperatures else 0,
                    'min': min(temperatures) if temperatures else 0,
                    'max': max(temperatures) if temperatures else 0,
                } if any(temperatures) else None
            }

            # Add threshold compliance
            stats['threshold_compliance'] = {
                'cpu_under_threshold': sum(1 for cpu in cpu_percentages if cpu <= self.thresholds['cpu_percent']),
                'memory_under_threshold': sum(1 for mem in memory_percentages if mem <= self.thresholds['memory_percent']),
                'gpu_under_threshold': sum(1 for gpu in gpu_percentages if gpu <= self.thresholds['gpu_percent']) if gpu_percentages else 0,
                'temperature_safe': sum(1 for temp in temperatures if temp <= self.thresholds['temperature']) if temperatures else 0
            }

            return stats

    def generate_system_report(self) -> str:
        """
        Generate a comprehensive system performance report.

        Returns:
            Formatted string with system performance report
        """
        stats = self.get_system_statistics()
        if not stats:
            return "No system performance data available."

        report = []
        report.append("=" * 70)
        report.append("SYSTEM PERFORMANCE REPORT")
        report.append("=" * 70)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total samples: {stats['total_samples']}")
        report.append(f"Duration: {stats['time_range']['duration']:.2f}s")
        report.append("")

        # CPU metrics
        cpu_stats = stats['cpu_usage']
        report.append("CPU USAGE:")
        report.append(f"  Average: {cpu_stats['avg']:.2f}%")
        report.append(f"  Min: {cpu_stats['min']:.2f}%")
        report.append(f"  Max: {cpu_stats['max']:.2f}%")
        report.append(f"  Std Dev: {cpu_stats['std']:.2f}%")
        report.append("")

        # Memory metrics
        mem_stats = stats['memory_usage']
        report.append("MEMORY USAGE:")
        report.append(f"  Average: {mem_stats['avg']:.2f}% ({mem_stats['avg_mb']:.1f}MB)")
        report.append(f"  Min: {mem_stats['min']:.2f}%")
        report.append(f"  Max: {mem_stats['max']:.2f}% ({mem_stats['max_mb']:.1f}MB)")
        report.append("")

        # GPU metrics (if available)
        if stats['gpu_usage']:
            gpu_stats = stats['gpu_usage']
            report.append("GPU USAGE:")
            report.append(f"  Average: {gpu_stats['avg']:.2f}%")
            report.append(f"  Min: {gpu_stats['min']:.2f}%")
            report.append(f"  Max: {gpu_stats['max']:.2f}%")
            report.append("")

        # Temperature metrics (if available)
        if stats['temperature']:
            temp_stats = stats['temperature']
            report.append("SYSTEM TEMPERATURE:")
            report.append(f"  Average: {temp_stats['avg']:.2f}°C")
            report.append(f"  Min: {temp_stats['min']:.2f}°C")
            report.append(f"  Max: {temp_stats['max']:.2f}°C")
            report.append("")

        # Compliance check
        cpu_compliance = stats['threshold_compliance']['cpu_under_threshold'] / stats['total_samples'] * 100
        mem_compliance = stats['threshold_compliance']['memory_under_threshold'] / stats['total_samples'] * 100
        gpu_compliance = stats['threshold_compliance']['gpu_under_threshold'] / len([g for g in [m.gpu_percent for m in list(self.metrics_buffer)] if g is not None]) * 100 if any([m.gpu_percent for m in list(self.metrics_buffer)]) else 100
        temp_compliance = stats['threshold_compliance']['temperature_safe'] / len([t for t in [m.temperature for m in list(self.metrics_buffer)] if t is not None]) * 100 if any([m.temperature for m in list(self.metrics_buffer)]) else 100

        report.append("THRESHOLD COMPLIANCE:")
        report.append(f"  CPU usage < {self.thresholds['cpu_percent']:.0f}%: {'✅ PASS' if cpu_compliance >= 95 else '❌ FAIL'} ({cpu_compliance:.1f}%)")
        report.append(f"  Memory usage < {self.thresholds['memory_percent']:.0f}%: {'✅ PASS' if mem_compliance >= 95 else '❌ FAIL'} ({mem_compliance:.1f}%)")
        if any([m.gpu_percent for m in list(self.metrics_buffer)]):
            report.append(f"  GPU usage < {self.thresholds['gpu_percent']:.0f}%: {'✅ PASS' if gpu_compliance >= 95 else '❌ FAIL'} ({gpu_compliance:.1f}%)")
        if any([m.temperature for m in list(self.metrics_buffer)]):
            report.append(f"  Temperature < {self.thresholds['temperature']:.0f}°C: {'✅ PASS' if temp_compliance >= 95 else '❌ FAIL'} ({temp_compliance:.1f}%)")
        report.append("")

        overall_pass = all([
            cpu_compliance >= 95,
            mem_compliance >= 95,
            (gpu_compliance >= 95 if any([m.gpu_percent for m in list(self.metrics_buffer)]) else True),
            (temp_compliance >= 95 if any([m.temperature for m in list(self.metrics_buffer)]) else True)
        ])
        report.append(f"OVERALL: {'✅ PASS' if overall_pass else '❌ FAIL'}")
        report.append("=" * 70)

        return "\n".join(report)

    def start_monitoring(self):
        """Start the system monitoring in a background thread."""
        if self.is_monitoring:
            print("System monitoring is already running.")
            return

        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        print("System monitoring started.")

    def stop_monitoring(self):
        """Stop the system monitoring."""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        print("System monitoring stopped.")

    def _monitoring_loop(self):
        """Internal monitoring loop that collects metrics."""
        while self.is_monitoring:
            self.record_system_metrics()
            time.sleep(self.report_interval)


class ApplicationProfiler:
    """
    Application-Specific Performance Profiling System.

    This class provides detailed profiling capabilities for specific application
    components, measuring execution time, resource usage, and success rates.
    """

    def __init__(self,
                 log_file_path: str = "application_performance_log.csv",
                 buffer_size: int = 1000):
        """
        Initialize the application profiler.

        Args:
            log_file_path: Path to the CSV file for logging application metrics
            buffer_size: Size of the metrics buffer
        """
        self.metrics_buffer = deque(maxlen=buffer_size)
        self.log_file_path = Path(log_file_path)
        self.lock = threading.Lock()

        # Initialize log file with headers
        self._initialize_log_file()

        # Track function profiles
        self.function_profiles = defaultdict(list)

        print(f"Application Profiler initialized")
        print(f"Log file: {self.log_file_path}")

    def _initialize_log_file(self):
        """Initialize the CSV log file with headers."""
        if not self.log_file_path.exists():
            with open(self.log_file_path, 'w', newline='') as csvfile:
                fieldnames = [
                    'timestamp', 'component', 'operation', 'duration', 'cpu_time',
                    'memory_before', 'memory_after', 'success', 'details'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

    def profile_function(self, component: str, operation: str):
        """
        Decorator to profile a function.

        Args:
            component: Name of the component being profiled
            operation: Name of the operation being profiled
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                # Record memory before
                memory_before = psutil.Process().memory_info().rss / (1024 * 1024)  # MB
                cpu_time_before = time.process_time()

                start_time = time.perf_counter()
                try:
                    result = func(*args, **kwargs)
                    success = True
                    error_msg = None
                except Exception as e:
                    result = None
                    success = False
                    error_msg = str(e)
                end_time = time.perf_counter()

                # Record memory after
                memory_after = psutil.Process().memory_info().rss / (1024 * 1024)  # MB
                cpu_time_after = time.process_time()

                duration = end_time - start_time
                cpu_time = cpu_time_after - cpu_time_before

                # Record metrics
                details = {'function_name': func.__name__}
                if error_msg:
                    details['error'] = error_msg

                metrics = ApplicationMetrics(
                    timestamp=time.time(),
                    component=component,
                    operation=operation,
                    duration=duration,
                    cpu_time=cpu_time,
                    memory_before=memory_before,
                    memory_after=memory_after,
                    success=success,
                    details=details
                )

                with self.lock:
                    self.metrics_buffer.append(metrics)
                    self._log_application_metrics(metrics)
                    self.function_profiles[f"{component}.{operation}"].append(duration)

                return result
            return wrapper
        return decorator

    def _log_application_metrics(self, metrics: ApplicationMetrics):
        """Log application metrics to CSV file."""
        with open(self.log_file_path, 'a', newline='') as csvfile:
            fieldnames = [
                'timestamp', 'component', 'operation', 'duration', 'cpu_time',
                'memory_before', 'memory_after', 'success', 'details'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            row_dict = asdict(metrics)
            row_dict['details'] = json.dumps(row_dict['details'])  # Convert dict to JSON string
            writer.writerow(row_dict)

    def get_function_statistics(self, component_operation: str) -> Dict[str, float]:
        """
        Get statistics for a specific component.operation.

        Args:
            component_operation: Combined component and operation name (e.g., "vslam.process_frame")

        Returns:
            Dictionary containing statistical analysis
        """
        with self.lock:
            if component_operation not in self.function_profiles:
                return {}

            durations = self.function_profiles[component_operation]

            if not durations:
                return {}

            stats = {
                'count': len(durations),
                'avg_duration': statistics.mean(durations),
                'min_duration': min(durations),
                'max_duration': max(durations),
                'std_duration': statistics.stdev(durations) if len(durations) > 1 else 0,
                'p50_duration': statistics.median(durations),
                'p95_duration': float(sorted(durations)[int(0.95 * len(durations))]) if durations else 0,
                'p99_duration': float(sorted(durations)[int(0.99 * len(durations))]) if durations else 0
            }

            return stats

    def get_all_component_statistics(self) -> Dict[str, Dict[str, float]]:
        """
        Get statistics for all components.

        Returns:
            Dictionary mapping component_operation to its statistics
        """
        with self.lock:
            all_stats = {}
            for component_operation in self.function_profiles:
                all_stats[component_operation] = self.get_function_statistics(component_operation)
            return all_stats

    def generate_profiling_report(self) -> str:
        """
        Generate a comprehensive profiling report.

        Returns:
            Formatted string with profiling report
        """
        stats = self.get_all_component_statistics()
        if not stats:
            return "No profiling data available."

        report = []
        report.append("=" * 70)
        report.append("APPLICATION PROFILING REPORT")
        report.append("=" * 70)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        for component_operation, component_stats in stats.items():
            report.append(f"Component.Operation: {component_operation}")
            report.append(f"  Calls: {component_stats['count']}")
            report.append(f"  Average Duration: {component_stats['avg_duration'] * 1000:.2f}ms")
            report.append(f"  Min Duration: {component_stats['min_duration'] * 1000:.2f}ms")
            report.append(f"  Max Duration: {component_stats['max_duration'] * 1000:.2f}ms")
            report.append(f"  Std Dev: {component_stats['std_duration'] * 1000:.2f}ms")
            report.append(f"  P95 Duration: {component_stats['p95_duration'] * 1000:.2f}ms")
            report.append(f"  P99 Duration: {component_stats['p99_duration'] * 1000:.2f}ms")
            report.append("")

        report.append("=" * 70)

        return "\n".join(report)


class PerformanceMonitor:
    """
    Comprehensive Performance Monitoring and Profiling System.

    This class combines system-level monitoring with application-specific
    profiling to provide a complete view of performance across the entire
    AI-Robot Brain system.
    """

    def __init__(self):
        """Initialize the comprehensive performance monitor."""
        self.system_monitor = SystemMonitor()
        self.application_profiler = ApplicationProfiler()
        self.is_active = False

    def start_monitoring(self):
        """Start all performance monitoring components."""
        if self.is_active:
            print("Performance monitoring is already active.")
            return

        self.system_monitor.start_monitoring()
        self.is_active = True
        print("Comprehensive performance monitoring started.")

    def stop_monitoring(self):
        """Stop all performance monitoring components."""
        self.system_monitor.stop_monitoring()
        self.is_active = False
        print("Comprehensive performance monitoring stopped.")

    def generate_full_report(self) -> str:
        """
        Generate a full performance report combining system and application metrics.

        Returns:
            Formatted string with full performance report
        """
        system_report = self.system_monitor.generate_system_report()
        profiling_report = self.application_profiler.generate_profiling_report()

        full_report = []
        full_report.append("FULL SYSTEM PERFORMANCE REPORT")
        full_report.append("=" * 70)
        full_report.append("")
        full_report.append("SYSTEM METRICS:")
        full_report.append("-" * 30)
        full_report.extend(system_report.split('\n')[3:])  # Skip the header from system report
        full_report.append("")
        full_report.append("APPLICATION PROFILING:")
        full_report.append("-" * 30)
        full_report.extend(profiling_report.split('\n')[3:])  # Skip the header from profiling report

        return "\n".join(full_report)

    def save_full_report(self, filename: str = "full_performance_report.txt"):
        """
        Save the full performance report to a file.

        Args:
            filename: Name of the file to save the report
        """
        report = self.generate_full_report()
        with open(filename, 'w') as f:
            f.write(report)
        print(f"Full performance report saved to {filename}")

    def get_current_metrics(self) -> Dict[str, Any]:
        """
        Get current metrics from all monitoring components.

        Returns:
            Dictionary containing current metrics from all components
        """
        return {
            'system_metrics': self.system_monitor.get_current_system_metrics(),
            'timestamp': time.time()
        }

    def profile_ros2_component(self, operation: str):
        """
        Get a decorator to profile ROS 2 components.

        Args:
            operation: Name of the ROS 2 operation being profiled

        Returns:
            Decorator function for profiling ROS 2 operations
        """
        return self.application_profiler.profile_function("ros2", operation)

    def profile_isaac_sim_component(self, operation: str):
        """
        Get a decorator to profile Isaac Sim components.

        Args:
            operation: Name of the Isaac Sim operation being profiled

        Returns:
            Decorator function for profiling Isaac Sim operations
        """
        return self.application_profiler.profile_function("isaac_sim", operation)

    def profile_vslam_component(self, operation: str):
        """
        Get a decorator to profile VSLAM components.

        Args:
            operation: Name of the VSLAM operation being profiled

        Returns:
            Decorator function for profiling VSLAM operations
        """
        return self.application_profiler.profile_function("vslam", operation)

    def profile_manipulation_component(self, operation: str):
        """
        Get a decorator to profile manipulation components.

        Args:
            operation: Name of the manipulation operation being profiled

        Returns:
            Decorator function for profiling manipulation operations
        """
        return self.application_profiler.profile_function("manipulation", operation)


# Example usage and testing
def example_usage():
    """Example usage of the performance monitoring and profiling system."""
    print("Example: Comprehensive Performance Monitoring and Profiling")
    print("=" * 60)

    # Initialize the performance monitor
    perf_monitor = PerformanceMonitor()

    # Start monitoring
    perf_monitor.start_monitoring()

    # Example of profiling a function
    @perf_monitor.profile_vslam_component("process_frame")
    def example_vslam_function():
        """Example VSLAM function to profile."""
        # Simulate some processing time
        time.sleep(0.05)  # 50ms processing
        return "VSLAM result"

    @perf_monitor.profile_ros2_component("message_publish")
    def example_ros2_function():
        """Example ROS 2 function to profile."""
        # Simulate some processing time
        time.sleep(0.01)  # 10ms processing
        return "ROS 2 result"

    # Run some example operations to generate data
    print("Running example operations...")
    for i in range(10):
        result1 = example_vslam_function()
        result2 = example_ros2_function()
        time.sleep(0.1)  # Wait between operations

    # Stop monitoring
    perf_monitor.stop_monitoring()

    # Generate and print full report
    full_report = perf_monitor.generate_full_report()
    print("\n" + full_report)

    # Save report to file
    perf_monitor.save_full_report("example_full_performance_report.txt")

    print("\nExample completed. Check 'example_full_performance_report.txt' for results.")


if __name__ == "__main__":
    example_usage()