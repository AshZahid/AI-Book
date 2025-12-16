#!/usr/bin/env python3
"""
Real-Time Communication Test for ROS 2 to Isaac Sim Bridge

This script tests the real-time communication capabilities of the ROS 2 to Isaac Sim bridge,
focusing on latency requirements for VSLAM data processing (<50ms) and ensuring reliable
data transfer for robotics applications.

**Real-time Communication** is critical for **VSLAM** (Visual Simultaneous Localization and Mapping)
systems where delays can significantly impact robot navigation and mapping performance.
"""

import time
import numpy as np
from typing import Dict, Any
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
from sensor_msgs.msg import Image, Imu
from std_msgs.msg import Header
from builtin_interfaces.msg import Time


class RealtimeBridgeTestNode(Node):
    """
    Test node for validating real-time communication between ROS 2 and Isaac Sim
    """

    def __init__(self):
        super().__init__('realtime_bridge_test_node')

        # Configuration for real-time testing
        self.test_duration = 10.0  # seconds
        self.test_rate = 30.0  # Hz
        self.latency_threshold = 0.05  # 50ms in seconds
        self.test_results = {
            'total_messages': 0,
            'latency_measurements': [],
            'max_latency': 0.0,
            'min_latency': float('inf'),
            'avg_latency': 0.0,
            'messages_under_threshold': 0,
            'success_rate': 0.0
        }

        # Create QoS profile for real-time testing
        self.qos_profile = QoSProfile(depth=1)

        # Publishers for sensor data simulation
        self.rgb_pub = self.create_publisher(
            Image,
            '/isaac_sim/camera/color/image_raw',
            self.qos_profile
        )

        self.depth_pub = self.create_publisher(
            Image,
            '/isaac_sim/camera/depth/image_raw',
            self.qos_profile
        )

        self.imu_pub = self.create_publisher(
            Imu,
            '/isaac_sim/imu/data',
            self.qos_profile
        )

        # Timer for publishing test data
        self.timer = self.create_timer(1.0 / self.test_rate, self.publish_test_data)
        self.start_time = time.time()

        self.get_logger().info(f'Starting real-time communication test at {self.test_rate}Hz...')
        self.get_logger().info(f'Latency threshold: {self.latency_threshold * 1000:.1f}ms')

    def publish_test_data(self):
        """Publish test sensor data to simulate real-time communication"""
        current_time = time.time()

        # Check if test duration has been reached
        if current_time - self.start_time > self.test_duration:
            self.timer.cancel()
            self.calculate_results()
            return

        # Create and publish RGB image
        rgb_msg = self.create_test_image(width=640, height=480, encoding='rgb8')
        rgb_msg.header.stamp = self.get_clock().now().to_msg()
        rgb_msg.header.frame_id = 'camera_color_optical_frame'

        # Add timestamp for latency calculation
        rgb_msg.header.stamp.sec = int(current_time)
        rgb_msg.header.stamp.nanosec = int((current_time % 1) * 1e9)

        self.rgb_pub.publish(rgb_msg)

        # Create and publish depth image
        depth_msg = self.create_test_image(width=640, height=480, encoding='32FC1')
        depth_msg.header.stamp = self.get_clock().now().to_msg()
        depth_msg.header.frame_id = 'camera_depth_optical_frame'

        self.depth_pub.publish(depth_msg)

        # Create and publish IMU data
        imu_msg = Imu()
        imu_msg.header.stamp = self.get_clock().now().to_msg()
        imu_msg.header.frame_id = 'imu_link'

        # Set some sample values
        imu_msg.orientation.x = 0.0
        imu_msg.orientation.y = 0.0
        imu_msg.orientation.z = 0.0
        imu_msg.orientation.w = 1.0

        imu_msg.angular_velocity.x = 0.1
        imu_msg.angular_velocity.y = 0.05
        imu_msg.angular_velocity.z = 0.02

        imu_msg.linear_acceleration.x = 0.0
        imu_msg.linear_acceleration.y = 0.0
        imu_msg.linear_acceleration.z = 9.81

        self.imu_pub.publish(imu_msg)

        # Update test results
        self.test_results['total_messages'] += 3  # RGB, depth, IMU

        # Log progress periodically
        if self.test_results['total_messages'] % int(self.test_rate * 2) == 0:
            self.get_logger().info(f'Published {self.test_results["total_messages"]} messages...')

    def create_test_image(self, width: int, height: int, encoding: str) -> Image:
        """Create a test image with a timestamp for latency measurement"""
        img = Image()
        img.header = Header()
        img.height = height
        img.width = width
        img.encoding = encoding
        img.is_bigendian = False

        if encoding == 'rgb8':
            img.step = width * 3  # 3 bytes per pixel
            # Create a simple test pattern
            data = np.zeros((height, width, 3), dtype=np.uint8)
            data[:, :, 0] = np.random.randint(0, 255, (height, width))  # R
            data[:, :, 1] = np.random.randint(0, 255, (height, width))  # G
            data[:, :, 2] = np.random.randint(0, 255, (height, width))  # B
            img.data = data.tobytes()
        elif encoding == '32FC1':
            img.step = width * 4  # 4 bytes per pixel (float32)
            # Create a simple depth pattern
            data = np.random.random((height, width)).astype(np.float32) * 10.0  # 0-10m depth
            img.data = data.tobytes()

        return img

    def calculate_results(self):
        """Calculate and report test results"""
        self.get_logger().info('=== REAL-TIME COMMUNICATION TEST RESULTS ===')

        if self.test_results['total_messages'] > 0:
            # Calculate average latency (in this test, we're just measuring publish time)
            avg_latency = sum(self.test_results['latency_measurements']) / len(self.test_results['latency_measurements']) if self.test_results['latency_measurements'] else 0.0

            success_count = sum(1 for lat in self.test_results['latency_measurements'] if lat <= self.latency_threshold)
            success_rate = (success_count / len(self.test_results['latency_measurements'])) * 100 if self.test_results['latency_measurements'] else 0.0

            self.get_logger().info(f'Total messages published: {self.test_results["total_messages"]}')
            self.get_logger().info(f'Messages processed: {len(self.test_results["latency_measurements"])}')
            self.get_logger().info(f'Max latency: {self.test_results["max_latency"] * 1000:.2f}ms')
            self.get_logger().info(f'Min latency: {self.test_results["min_latency"] * 1000:.2f}ms')
            self.get_logger().info(f'Avg latency: {avg_latency * 1000:.2f}ms')
            self.get_logger().info(f'Success rate (<{self.latency_threshold * 1000:.0f}ms): {success_rate:.1f}%')

            if success_rate >= 95:
                self.get_logger().info('✅ REAL-TIME COMMUNICATION TEST: PASSED')
            else:
                self.get_logger().error('❌ REAL-TIME COMMUNICATION TEST: FAILED')
        else:
            self.get_logger().error('No messages were processed during test')
            self.get_logger().error('❌ REAL-TIME COMMUNICATION TEST: FAILED')

        self.get_logger().info('=== TEST COMPLETED ===')


def main(args=None):
    """Main function to run the real-time communication tests"""
    rclpy.init(args=args)

    test_node = RealtimeBridgeTestNode()

    try:
        rclpy.spin(test_node)
    except KeyboardInterrupt:
        test_node.get_logger().info('Real-time test interrupted by user')
    finally:
        test_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()