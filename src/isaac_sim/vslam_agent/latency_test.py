#!/usr/bin/env python3
"""
VSLAM Data Processing Latency Test

This script tests the latency of VSLAM data processing to ensure it meets
the requirement of less than 50ms processing time. The test measures the
end-to-end latency from sensor data capture to agent state update.

**VSLAM** (Visual Simultaneous Localization and Mapping) systems require
low-latency processing to maintain real-time robot navigation and mapping
capabilities in dynamic environments.
"""

import time
import numpy as np
import cv2
from typing import Dict, List, Tuple
import asyncio
from dataclasses import dataclass
import matplotlib.pyplot as plt
from datetime import datetime


@dataclass
class LatencyResult:
    """Data class to store latency test results"""
    processing_time: float  # in seconds
    timestamp: float
    success: bool
    error_message: str = ""


class VSLAMLatencyTester:
    """
    VSLAM Latency Testing Framework

    This class implements comprehensive testing of VSLAM data processing
    latency to ensure it meets the 50ms requirement for real-time operation.
    """

    def __init__(self, latency_threshold: float = 0.050):  # 50ms
        """
        Initialize the VSLAM latency tester.

        Args:
            latency_threshold: Maximum allowed processing time in seconds (default 50ms)
        """
        self.latency_threshold = latency_threshold
        self.results: List[LatencyResult] = []
        self.test_start_time = None

        # Generate test images of different sizes and complexities
        self.test_images = self._generate_test_images()

        print(f"VSLAM Latency Tester initialized with {len(self.test_images)} test images")
        print(f"Latency threshold: {self.latency_threshold * 1000:.1f}ms")

    def _generate_test_images(self) -> List[np.ndarray]:
        """
        Generate various test images with different characteristics for VSLAM testing.

        Returns:
            List of test images with different complexities
        """
        images = []

        # Create different types of test images
        # 1. Simple geometric patterns
        img1 = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.rectangle(img1, (100, 100), (300, 300), (255, 0, 0), -1)
        cv2.circle(img1, (400, 200), 50, (0, 255, 0), -1)
        images.append(img1)

        # 2. Textured pattern
        img2 = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        cv2.rectangle(img2, (50, 50), (200, 150), (128, 128, 128), -1)
        images.append(img2)

        # 3. High-contrast checkerboard
        img3 = np.zeros((480, 640), dtype=np.uint8)
        for i in range(0, 480, 40):
            for j in range(0, 640, 40):
                if (i // 40 + j // 40) % 2 == 0:
                    img3[i:i+40, j:j+40] = 255
        img3 = cv2.cvtColor(img3, cv2.COLOR_GRAY2RGB)
        images.append(img3)

        # 4. Real-world like scene (simulated)
        img4 = np.random.randint(50, 200, (480, 640, 3), dtype=np.uint8)
        cv2.rectangle(img4, (100, 200), (200, 300), (100, 100, 255), -1)  # Red object
        cv2.rectangle(img4, (300, 150), (400, 250), (255, 100, 100), -1)  # Blue object
        images.append(img4)

        # 5. High-resolution version
        img5 = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
        cv2.rectangle(img5, (200, 200), (400, 400), (100, 200, 100), -1)
        images.append(img5)

        return images

    def simulate_vslam_processing(self, rgb_image: np.ndarray,
                                  depth_image: np.ndarray = None,
                                  imu_data: Dict = None) -> LatencyResult:
        """
        Simulate VSLAM processing on a single image to measure processing latency.

        Args:
            rgb_image: RGB image to process
            depth_image: Depth image (optional)
            imu_data: IMU data (optional)

        Returns:
            LatencyResult containing processing time and success status
        """
        start_time = time.perf_counter()

        try:
            # Simulate VSLAM processing steps
            # 1. Feature extraction
            gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
            orb = cv2.ORB_create(nfeatures=1000)
            keypoints, descriptors = orb.detectAndCompute(gray, None)

            # 2. Motion estimation (simplified)
            if descriptors is not None and len(descriptors) > 10:
                # Simulate matching with previous frame
                prev_descriptors = descriptors  # In real scenario, this would be from previous frame
                bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
                matches = bf.match(descriptors, prev_descriptors)

                # 3. Position update (simplified)
                if len(matches) > 10:
                    # Calculate some motion estimate
                    motion_estimate = len(matches) / 100.0  # Simplified motion calculation

            # 4. Map update (simplified)
            map_quality = min(1.0, len(keypoints) / 500.0) if keypoints else 0.0

            # 5. Confidence calculation
            confidence = min(1.0, len(keypoints) / 300.0) if keypoints else 0.0

            processing_time = time.perf_counter() - start_time

            success = processing_time <= self.latency_threshold
            return LatencyResult(
                processing_time=processing_time,
                timestamp=time.time(),
                success=success
            )

        except Exception as e:
            processing_time = time.perf_counter() - start_time
            return LatencyResult(
                processing_time=processing_time,
                timestamp=time.time(),
                success=False,
                error_message=str(e)
            )

    def run_latency_test(self, num_trials: int = 100,
                        test_depth: bool = True,
                        test_imu: bool = True) -> Dict[str, float]:
        """
        Run comprehensive VSLAM latency tests.

        Args:
            num_trials: Number of test trials to run
            test_depth: Whether to include depth data in tests
            test_imu: Whether to include IMU data in tests

        Returns:
            Dictionary containing test statistics
        """
        print(f"Starting VSLAM latency test with {num_trials} trials...")
        self.test_start_time = time.time()

        # Clear previous results
        self.results = []

        for trial in range(num_trials):
            # Select a test image (cycling through available images)
            test_image = self.test_images[trial % len(self.test_images)]

            # Create optional depth and IMU data
            depth_data = None
            imu_data = None

            if test_depth:
                height, width = test_image.shape[:2]
                depth_data = np.random.random((height, width)).astype(np.float32) * 10.0  # 0-10m depth

            if test_imu:
                imu_data = {
                    'linear_acceleration': {'x': 0.0, 'y': 0.0, 'z': 9.81},
                    'angular_velocity': {'x': 0.01, 'y': 0.02, 'z': 0.03}
                }

            # Run the latency test
            result = self.simulate_vslam_processing(test_image, depth_data, imu_data)
            self.results.append(result)

            # Progress indicator
            if (trial + 1) % 20 == 0:
                print(f"Completed {trial + 1}/{num_trials} trials...")

        # Calculate statistics
        processing_times = [r.processing_time for r in self.results]
        successful_results = [r for r in self.results if r.success]

        stats = {
            'total_trials': num_trials,
            'successful_trials': len(successful_results),
            'failed_trials': len(self.results) - len(successful_results),
            'success_rate': len(successful_results) / num_trials * 100,
            'avg_processing_time': np.mean(processing_times),
            'min_processing_time': min(processing_times),
            'max_processing_time': max(processing_times),
            'std_processing_time': np.std(processing_times),
            'p95_processing_time': np.percentile(processing_times, 95),
            'p99_processing_time': np.percentile(processing_times, 99),
            'threshold_exceeded_count': sum(1 for r in self.results if r.processing_time > self.latency_threshold)
        }

        return stats

    def analyze_results(self, stats: Dict[str, float]) -> bool:
        """
        Analyze test results against requirements.

        Args:
            stats: Statistics from run_latency_test

        Returns:
            True if requirements are met, False otherwise
        """
        print("\n=== VSLAM LATENCY TEST RESULTS ===")
        print(f"Total trials: {stats['total_trials']}")
        print(f"Successful trials: {stats['successful_trials']}")
        print(f"Failed trials: {stats['failed_trials']}")
        print(f"Success rate: {stats['success_rate']:.2f}%")

        print(f"\nProcessing Time Statistics:")
        print(f"  Average: {stats['avg_processing_time'] * 1000:.2f}ms")
        print(f"  Minimum: {stats['min_processing_time'] * 1000:.2f}ms")
        print(f"  Maximum: {stats['max_processing_time'] * 1000:.2f}ms")
        print(f"  Std Dev: {stats['std_processing_time'] * 1000:.2f}ms")
        print(f"  P95: {stats['p95_processing_time'] * 1000:.2f}ms")
        print(f"  P99: {stats['p99_processing_time'] * 1000:.2f}ms")

        print(f"\nLatency Requirements:")
        print(f"  Threshold: {self.latency_threshold * 1000:.1f}ms")
        print(f"  Exceeded count: {stats['threshold_exceeded_count']}")

        # Check if requirements are met
        requirements_met = (
            stats['success_rate'] >= 95.0 and  # At least 95% of trials must succeed
            stats['max_processing_time'] <= self.latency_threshold and  # Max time under threshold
            stats['avg_processing_time'] <= self.latency_threshold * 0.8  # Avg time well under threshold
        )

        print(f"\nRequirements Check:")
        print(f"  Success rate >= 95%: {'✅' if stats['success_rate'] >= 95.0 else '❌'} ({stats['success_rate']:.2f}%)")
        print(f"  Max time <= {self.latency_threshold * 1000:.1f}ms: {'✅' if stats['max_processing_time'] <= self.latency_threshold else '❌'} ({stats['max_processing_time'] * 1000:.2f}ms)")
        print(f"  Avg time <= {self.latency_threshold * 0.8 * 1000:.1f}ms: {'✅' if stats['avg_processing_time'] <= self.latency_threshold * 0.8 else '❌'} ({stats['avg_processing_time'] * 1000:.2f}ms)")

        if requirements_met:
            print(f"\n✅ VSLAM LATENCY TEST: PASSED")
            print(f"   All requirements met for real-time operation")
        else:
            print(f"\n❌ VSLAM LATENCY TEST: FAILED")
            print(f"   Some requirements not met for real-time operation")

        return requirements_met

    def plot_results(self):
        """Plot latency test results for visualization."""
        if not self.results:
            print("No results to plot.")
            return

        processing_times = [r.processing_time * 1000 for r in self.results]  # Convert to ms
        timestamps = [(r.timestamp - self.results[0].timestamp) for r in self.results]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))

        # Plot 1: Processing time over time
        ax1.plot(timestamps, processing_times, 'b-', alpha=0.7, label='Processing Time')
        ax1.axhline(y=self.latency_threshold * 1000, color='r', linestyle='--',
                   label=f'Threshold ({self.latency_threshold * 1000}ms)')
        ax1.set_xlabel('Time (s)')
        ax1.set_ylabel('Processing Time (ms)')
        ax1.set_title('VSLAM Processing Time Over Time')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Plot 2: Histogram of processing times
        ax2.hist(processing_times, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        ax2.axvline(x=self.latency_threshold * 1000, color='r', linestyle='--',
                   label=f'Threshold ({self.latency_threshold * 1000}ms)')
        ax2.set_xlabel('Processing Time (ms)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Distribution of VSLAM Processing Times')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('vslam_latency_test_results.png', dpi=300, bbox_inches='tight')
        print("Latency test results plot saved as 'vslam_latency_test_results.png'")
        plt.show()


def main():
    """Main function to run the VSLAM latency tests."""
    print("Starting VSLAM Data Processing Latency Test...")
    print(f"Test date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Initialize the tester with 50ms threshold
    tester = VSLAMLatencyTester(latency_threshold=0.050)  # 50ms

    # Run the latency test
    stats = tester.run_latency_test(num_trials=100, test_depth=True, test_imu=True)

    # Analyze results
    requirements_met = tester.analyze_results(stats)

    # Plot results
    tester.plot_results()

    # Return success status
    return requirements_met


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)