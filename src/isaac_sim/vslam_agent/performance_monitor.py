"""
VSLAM Performance Monitoring and Profiling Tools

This module implements comprehensive performance monitoring and profiling tools
for VSLAM (Visual Simultaneous Localization and Mapping) systems. The tools
provide real-time performance metrics, latency measurements, and profiling
information to ensure the system meets real-time requirements.

**Performance Monitoring** is critical for **VSLAM** systems to maintain
real-time operation and ensure consistent performance under varying conditions.
"""

import time
import threading
import json
import csv
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import psutil
import GPUtil
from collections import deque
import statistics


@dataclass
class PerformanceMetrics:
    """Data class to store performance metrics for VSLAM operations."""
    timestamp: float
    processing_time: float  # in seconds
    cpu_usage: float  # percentage
    memory_usage: float  # in MB
    gpu_usage: Optional[float]  # percentage, if available
    gpu_memory: Optional[float]  # in MB, if available
    feature_count: int
    map_quality: float
    tracking_confidence: float
    frame_rate: float


class VSLAMPerformanceMonitor:
    """
    VSLAM Performance Monitoring System

    This class provides real-time performance monitoring for VSLAM operations,
    tracking key metrics such as processing time, resource usage, and quality
    indicators to ensure the system meets performance requirements.
    """

    def __init__(self,
                 metrics_buffer_size: int = 1000,
                 log_file_path: str = "vslam_performance_log.csv",
                 report_interval: float = 1.0):
        """
        Initialize the VSLAM performance monitor.

        Args:
            metrics_buffer_size: Size of the metrics buffer for statistical analysis
            log_file_path: Path to the CSV file for logging performance metrics
            report_interval: Interval in seconds for generating performance reports
        """
        self.metrics_buffer = deque(maxlen=metrics_buffer_size)
        self.log_file_path = Path(log_file_path)
        self.report_interval = report_interval
        self.is_monitoring = False
        self.monitoring_thread = None
        self.lock = threading.Lock()

        # Initialize log file with headers
        self._initialize_log_file()

        # Performance thresholds
        self.thresholds = {
            'processing_time': 0.050,  # 50ms
            'cpu_usage': 80.0,        # 80%
            'memory_usage': 2048.0,   # 2GB
            'gpu_usage': 85.0,        # 85%
            'tracking_confidence': 0.5  # 50%
        }

        print(f"VSLAM Performance Monitor initialized")
        print(f"Log file: {self.log_file_path}")
        print(f"Metrics buffer size: {metrics_buffer_size}")
        print(f"Report interval: {report_interval}s")

    def _initialize_log_file(self):
        """Initialize the CSV log file with headers."""
        if not self.log_file_path.exists():
            with open(self.log_file_path, 'w', newline='') as csvfile:
                fieldnames = [
                    'timestamp', 'processing_time', 'cpu_usage', 'memory_usage',
                    'gpu_usage', 'gpu_memory', 'feature_count', 'map_quality',
                    'tracking_confidence', 'frame_rate'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

    def record_metrics(self,
                      processing_time: float,
                      feature_count: int,
                      map_quality: float,
                      tracking_confidence: float,
                      frame_rate: float = 0.0) -> PerformanceMetrics:
        """
        Record performance metrics for a VSLAM operation.

        Args:
            processing_time: Time taken for VSLAM processing in seconds
            feature_count: Number of features detected
            map_quality: Quality score of the map (0.0 to 1.0)
            tracking_confidence: Confidence in tracking (0.0 to 1.0)
            frame_rate: Current frame rate (optional)

        Returns:
            PerformanceMetrics object with recorded values
        """
        # Get system resource usage
        cpu_percent = psutil.cpu_percent()
        memory_info = psutil.virtual_memory()
        memory_mb = memory_info.used / (1024 * 1024)  # Convert to MB

        # Get GPU usage if available
        gpu_percent = None
        gpu_memory = None
        gpus = GPUtil.getGPUs()
        if gpus:
            gpu = gpus[0]  # Use first GPU
            gpu_percent = gpu.load * 100  # Convert from ratio to percentage
            gpu_memory = gpu.memoryUsed  # Already in MB

        metrics = PerformanceMetrics(
            timestamp=time.time(),
            processing_time=processing_time,
            cpu_usage=cpu_percent,
            memory_usage=memory_mb,
            gpu_usage=gpu_percent,
            gpu_memory=gpu_memory,
            feature_count=feature_count,
            map_quality=map_quality,
            tracking_confidence=tracking_confidence,
            frame_rate=frame_rate
        )

        with self.lock:
            self.metrics_buffer.append(metrics)
            self._log_metrics(metrics)

        return metrics

    def _log_metrics(self, metrics: PerformanceMetrics):
        """Log metrics to CSV file."""
        with open(self.log_file_path, 'a', newline='') as csvfile:
            fieldnames = [
                'timestamp', 'processing_time', 'cpu_usage', 'memory_usage',
                'gpu_usage', 'gpu_memory', 'feature_count', 'map_quality',
                'tracking_confidence', 'frame_rate'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writerow(asdict(metrics))

    def get_current_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics.

        Returns:
            Dictionary containing current performance metrics
        """
        with self.lock:
            if not self.metrics_buffer:
                return {}

            latest_metrics = self.metrics_buffer[-1]
            return asdict(latest_metrics)

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistical analysis of performance metrics.

        Returns:
            Dictionary containing statistical analysis
        """
        with self.lock:
            if not self.metrics_buffer:
                return {}

            metrics_list = list(self.metrics_buffer)

            # Extract numerical values for statistics
            processing_times = [m.processing_time for m in metrics_list]
            cpu_usage = [m.cpu_usage for m in metrics_list]
            memory_usage = [m.memory_usage for m in metrics_list]
            feature_counts = [m.feature_count for m in metrics_list]
            map_qualities = [m.map_quality for m in metrics_list]
            tracking_confidences = [m.tracking_confidence for m in metrics_list]

            stats = {
                'total_samples': len(metrics_list),
                'time_range': {
                    'start': metrics_list[0].timestamp,
                    'end': metrics_list[-1].timestamp,
                    'duration': metrics_list[-1].timestamp - metrics_list[0].timestamp
                },
                'processing_time': {
                    'avg': statistics.mean(processing_times),
                    'min': min(processing_times),
                    'max': max(processing_times),
                    'std': statistics.stdev(processing_times) if len(processing_times) > 1 else 0,
                    'p50': statistics.median(processing_times),
                    'p95': float(sorted(processing_times)[int(0.95 * len(processing_times))]) if processing_times else 0,
                    'p99': float(sorted(processing_times)[int(0.99 * len(processing_times))]) if processing_times else 0
                },
                'cpu_usage': {
                    'avg': statistics.mean(cpu_usage),
                    'min': min(cpu_usage),
                    'max': max(cpu_usage),
                    'std': statistics.stdev(cpu_usage) if len(cpu_usage) > 1 else 0
                },
                'memory_usage': {
                    'avg': statistics.mean(memory_usage),
                    'min': min(memory_usage),
                    'max': max(memory_usage),
                    'std': statistics.stdev(memory_usage) if len(memory_usage) > 1 else 0
                },
                'feature_count': {
                    'avg': statistics.mean(feature_counts),
                    'min': min(feature_counts),
                    'max': max(feature_counts),
                    'std': statistics.stdev(feature_counts) if len(feature_counts) > 1 else 0
                },
                'map_quality': {
                    'avg': statistics.mean(map_qualities),
                    'min': min(map_qualities),
                    'max': max(map_qualities),
                    'std': statistics.stdev(map_qualities) if len(map_qualities) > 1 else 0
                },
                'tracking_confidence': {
                    'avg': statistics.mean(tracking_confidences),
                    'min': min(tracking_confidences),
                    'max': max(tracking_confidences),
                    'std': statistics.stdev(tracking_confidences) if len(tracking_confidences) > 1 else 0
                }
            }

            # Add threshold compliance
            stats['threshold_compliance'] = {
                'processing_time_under_threshold': sum(1 for pt in processing_times if pt <= self.thresholds['processing_time']),
                'cpu_usage_under_threshold': sum(1 for cpu in cpu_usage if cpu <= self.thresholds['cpu_usage']),
                'tracking_confidence_above_threshold': sum(1 for tc in tracking_confidences if tc >= self.thresholds['tracking_confidence'])
            }

            return stats

    def generate_report(self) -> str:
        """
        Generate a comprehensive performance report.

        Returns:
            Formatted string with performance report
        """
        stats = self.get_statistics()
        if not stats:
            return "No performance data available."

        report = []
        report.append("=" * 60)
        report.append("VSLAM PERFORMANCE REPORT")
        report.append("=" * 60)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total samples: {stats['total_samples']}")
        report.append(f"Duration: {stats['time_range']['duration']:.2f}s")
        report.append("")

        # Processing time metrics
        pt_stats = stats['processing_time']
        report.append("PROCESSING TIME:")
        report.append(f"  Average: {pt_stats['avg'] * 1000:.2f}ms")
        report.append(f"  Min: {pt_stats['min'] * 1000:.2f}ms")
        report.append(f"  Max: {pt_stats['max'] * 1000:.2f}ms")
        report.append(f"  Std Dev: {pt_stats['std'] * 1000:.2f}ms")
        report.append(f"  P95: {pt_stats['p95'] * 1000:.2f}ms")
        report.append(f"  P99: {pt_stats['p99'] * 1000:.2f}ms")
        report.append(f"  Threshold compliance: {stats['threshold_compliance']['processing_time_under_threshold']}/{stats['total_samples']} ({stats['threshold_compliance']['processing_time_under_threshold']/stats['total_samples']*100:.1f}%)")
        report.append("")

        # System resource metrics
        report.append("SYSTEM RESOURCES:")
        report.append(f"  CPU Usage - Avg: {stats['cpu_usage']['avg']:.1f}%, Max: {stats['cpu_usage']['max']:.1f}%")
        report.append(f"  Memory Usage - Avg: {stats['memory_usage']['avg']:.1f}MB, Max: {stats['memory_usage']['max']:.1f}MB")
        report.append("")

        # VSLAM quality metrics
        report.append("VSLAM QUALITY:")
        report.append(f"  Feature Count - Avg: {stats['feature_count']['avg']:.1f}, Max: {stats['feature_count']['max']:.1f}")
        report.append(f"  Map Quality - Avg: {stats['map_quality']['avg']:.3f}, Min: {stats['map_quality']['min']:.3f}")
        report.append(f"  Tracking Confidence - Avg: {stats['tracking_confidence']['avg']:.3f}, Min: {stats['tracking_confidence']['min']:.3f}")
        report.append("")

        # Compliance check
        pt_compliance = stats['threshold_compliance']['processing_time_under_threshold'] / stats['total_samples'] * 100
        cpu_compliance = stats['threshold_compliance']['cpu_usage_under_threshold'] / stats['total_samples'] * 100
        tracking_compliance = stats['threshold_compliance']['tracking_confidence_above_threshold'] / stats['total_samples'] * 100

        report.append("COMPLIANCE CHECK:")
        report.append(f"  Processing time < 50ms: {'✅ PASS' if pt_compliance >= 95 else '❌ FAIL'} ({pt_compliance:.1f}%)")
        report.append(f"  CPU usage < 80%: {'✅ PASS' if cpu_compliance >= 95 else '❌ FAIL'} ({cpu_compliance:.1f}%)")
        report.append(f"  Tracking confidence > 0.5: {'✅ PASS' if tracking_compliance >= 90 else '❌ FAIL'} ({tracking_compliance:.1f}%)")
        report.append("")

        overall_pass = all([
            pt_compliance >= 95,
            cpu_compliance >= 95,
            tracking_compliance >= 90
        ])
        report.append(f"OVERALL: {'✅ PASS' if overall_pass else '❌ FAIL'}")
        report.append("=" * 60)

        return "\n".join(report)

    def start_monitoring(self):
        """Start the performance monitoring in a background thread."""
        if self.is_monitoring:
            print("Performance monitoring is already running.")
            return

        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        print("Performance monitoring started.")

    def stop_monitoring(self):
        """Stop the performance monitoring."""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        print("Performance monitoring stopped.")

    def _monitoring_loop(self):
        """Internal monitoring loop that generates periodic reports."""
        while self.is_monitoring:
            time.sleep(self.report_interval)
            if self.is_monitoring:  # Check again after sleep
                # Print a brief status update
                stats = self.get_statistics()
                if stats and stats['total_samples'] > 0:
                    latest = self.get_current_metrics()
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] "
                          f"PT: {latest.get('processing_time', 0) * 1000:.1f}ms, "
                          f"CPU: {latest.get('cpu_usage', 0):.1f}%, "
                          f"Features: {latest.get('feature_count', 0)}")

    def save_report(self, file_path: str = None):
        """
        Save the performance report to a file.

        Args:
            file_path: Path to save the report (default: performance_report.txt)
        """
        if file_path is None:
            file_path = "performance_report.txt"

        report = self.generate_report()
        with open(file_path, 'w') as f:
            f.write(report)

        print(f"Performance report saved to {file_path}")


def profile_vslam_function(func: Callable, monitor: 'VSLAMPerformanceMonitor') -> Callable:
    """
    Decorator to profile a VSLAM function and record performance metrics.

    Args:
        func: The VSLAM function to profile
        monitor: The performance monitor instance

    Returns:
        Profiler wrapper function
    """
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        processing_time = time.perf_counter() - start_time

        # Extract metrics from result if it's a VSLAM result object
        feature_count = getattr(result, 'feature_count', 0)
        map_quality = getattr(result, 'map_quality', 0.0)
        tracking_confidence = getattr(result, 'confidence', 0.0)

        # Record metrics
        monitor.record_metrics(
            processing_time=processing_time,
            feature_count=feature_count,
            map_quality=map_quality,
            tracking_confidence=tracking_confidence,
            frame_rate=0.0  # Could calculate from timing if needed
        )

        return result

    return wrapper


class VSLAMProfiler:
    """
    VSLAM Profiling System

    This class provides detailed profiling capabilities for VSLAM operations,
    including function-level profiling and bottleneck identification.
    """

    def __init__(self, monitor: VSLAMPerformanceMonitor):
        """
        Initialize the VSLAM profiler.

        Args:
            monitor: Performance monitor instance to use for recording metrics
        """
        self.monitor = monitor
        self.profiles = {}

    def profile_function(self, name: str = None):
        """
        Decorator to profile a function with the given name.

        Args:
            name: Name for the profiled function (defaults to function name)
        """
        def decorator(func):
            func_name = name or func.__name__

            def wrapper(*args, **kwargs):
                start_time = time.perf_counter()
                result = func(*args, **kwargs)
                end_time = time.perf_counter()

                processing_time = end_time - start_time

                # Record metrics in the monitor
                self.monitor.record_metrics(
                    processing_time=processing_time,
                    feature_count=0,  # Default values, should be updated based on actual results
                    map_quality=0.0,
                    tracking_confidence=0.0
                )

                # Store function-specific profile data
                if func_name not in self.profiles:
                    self.profiles[func_name] = []
                self.profiles[func_name].append(processing_time)

                return result

            return wrapper
        return decorator

    def get_profile_report(self) -> str:
        """
        Generate a profiling report for all profiled functions.

        Returns:
            Formatted string with profiling report
        """
        if not self.profiles:
            return "No profiled functions available."

        report = []
        report.append("=" * 60)
        report.append("VSLAM PROFILING REPORT")
        report.append("=" * 60)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        for func_name, times in self.profiles.items():
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            total_calls = len(times)

            report.append(f"Function: {func_name}")
            report.append(f"  Total calls: {total_calls}")
            report.append(f"  Average time: {avg_time * 1000:.2f}ms")
            report.append(f"  Min time: {min_time * 1000:.2f}ms")
            report.append(f"  Max time: {max_time * 1000:.2f}ms")
            report.append(f"  Total time: {sum(times) * 1000:.2f}ms")
            report.append("")

        report.append("=" * 60)

        return "\n".join(report)


# Example usage and testing
def example_usage():
    """Example usage of the VSLAM Performance Monitoring tools."""
    print("Example: VSLAM Performance Monitoring")

    # Initialize the monitor
    monitor = VSLAMPerformanceMonitor(
        metrics_buffer_size=500,
        log_file_path="example_vslam_performance.csv",
        report_interval=2.0
    )

    # Start monitoring
    monitor.start_monitoring()

    # Simulate some VSLAM operations
    import random
    for i in range(100):
        # Simulate processing time (between 20-60ms)
        processing_time = random.uniform(0.020, 0.060)

        # Simulate other metrics
        feature_count = random.randint(50, 500)
        map_quality = random.uniform(0.3, 1.0)
        tracking_confidence = random.uniform(0.4, 1.0)

        # Record metrics
        monitor.record_metrics(
            processing_time=processing_time,
            feature_count=feature_count,
            map_quality=map_quality,
            tracking_confidence=tracking_confidence,
            frame_rate=30.0
        )

        time.sleep(0.033)  # ~30 FPS

    # Stop monitoring
    monitor.stop_monitoring()

    # Generate and print report
    report = monitor.generate_report()
    print(report)

    # Save report to file
    monitor.save_report("example_performance_report.txt")

    print("\nExample completed. Check 'example_vslam_performance.csv' and 'example_performance_report.txt' for results.")


if __name__ == "__main__":
    example_usage()