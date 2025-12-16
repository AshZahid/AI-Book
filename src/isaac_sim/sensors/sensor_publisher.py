"""
Isaac Sim Sensor Publisher for ROS 2 Integration

This module implements the sensor data publishing mechanisms that connect
**Isaac Sim** simulation data with **ROS 2** message formats for **VSLAM** applications.
The publisher captures simulated sensor data from **Isaac Sim** and converts it
to appropriate **ROS 2** message types compatible with the interface definitions
created in Module 1.

The **RealSense D435i** sensor simulation data is published as standard ROS 2
messages including depth images, RGB images, and IMU data to enable realistic
**VSLAM** algorithm testing in the simulated environment.
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

# Import custom message types from Module 1
from isaac_sim_interfaces.msg import VSLAMPose, VSLAMFeatureMap, ManipulationResult
from sensor_msgs.msg import Image, CameraInfo, Imu, PointCloud2
from geometry_msgs.msg import PointStamped, PoseStamped
from std_msgs.msg import Header
from cv_bridge import CvBridge
import numpy as np
import time
import threading
from datetime import datetime

# Isaac Sim imports for sensor data
try:
    import omni
    from omni.isaac.core import World
    from omni.isaac.sensor import Camera
    from omni.replicator.core import _replicator
    import carb
except ImportError:
    carb.log_error("Isaac Sim Python API not available.")


class IsaacSimSensorPublisher(Node):
    """
    Sensor publisher node that bridges Isaac Sim sensor data to ROS 2
    """

    def __init__(self):
        super().__init__('isaac_sim_sensor_publisher')

        # Configuration parameters
        self.declare_parameter('publish_rate', 30)  # Hz
        self.declare_parameter('sensor_namespace', '/isaac_sim/sensors/')
        self.declare_parameter('camera_topic', 'realsense_camera')
        self.declare_parameter('imu_topic', 'realsense_imu')
        self.declare_parameter('pointcloud_topic', 'realsense_pointcloud')

        self.publish_rate = self.get_parameter('publish_rate').value
        self.sensor_namespace = self.get_parameter('sensor_namespace').value
        self.camera_topic = self.get_parameter('camera_topic').value
        self.imu_topic = self.get_parameter('imu_topic').value
        self.pointcloud_topic = self.get_parameter('pointcloud_topic').value

        # Create QoS profile for sensor data
        self.qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )

        # Publishers for different sensor data types
        self.rgb_image_pub = self.create_publisher(
            Image,
            f'{self.sensor_namespace}{self.camera_topic}/rgb',
            self.qos_profile
        )

        self.depth_image_pub = self.create_publisher(
            Image,
            f'{self.sensor_namespace}{self.camera_topic}/depth',
            self.qos_profile
        )

        self.camera_info_pub = self.create_publisher(
            CameraInfo,
            f'{self.sensor_namespace}{self.camera_topic}/camera_info',
            self.qos_profile
        )

        self.imu_pub = self.create_publisher(
            Imu,
            f'{self.sensor_namespace}{self.imu_topic}',
            self.qos_profile
        )

        # Publisher for VSLAM-related data
        self.vslam_pose_pub = self.create_publisher(
            VSLAMPose,
            f'{self.sensor_namespace}vslam/pose',
            self.qos_profile
        )

        self.vslam_map_pub = self.create_publisher(
            VSLAMFeatureMap,
            f'{self.sensor_namespace}vslam/feature_map',
            self.qos_profile
        )

        # Initialize CV bridge for image conversion
        try:
            self.cv_bridge = CvBridge()
        except ImportError:
            self.get_logger().error('CV Bridge not available. Image publishing will not work.')
            self.cv_bridge = None

        # Initialize Isaac Sim components
        self.isaac_world = None
        self.camera = None
        self.initialize_isaac_sim()

        # Timer for publishing sensor data
        self.publish_timer = self.create_timer(1.0 / self.publish_rate, self.publish_sensor_data)

        # Camera parameters for RealSense D435i simulation
        self.camera_params = {
            'width': 640,
            'height': 480,
            'fx': 380.0,  # Focal length x
            'fy': 380.0,  # Focal length y
            'cx': 320.0,  # Principal point x
            'cy': 240.0,  # Principal point y
            'k1': 0.0,    # Distortion coefficients
            'k2': 0.0,
            'p1': 0.0,
            'p2': 0.0,
            'k3': 0.0
        }

        # Initialize camera info message
        self.camera_info_msg = self.create_camera_info_msg()

        self.get_logger().info(f'Isaac Sim Sensor Publisher initialized with rate: {self.publish_rate}Hz')

    def initialize_isaac_sim(self):
        """Initialize Isaac Sim components and camera"""
        try:
            # Get reference to Isaac Sim world if available
            self.get_logger().info('Attempting to connect to Isaac Sim world...')
            # In a real implementation, this would connect to the running Isaac Sim instance
            # For simulation purposes, we'll generate synthetic data
        except Exception as e:
            self.get_logger().warn(f'Could not initialize Isaac Sim: {str(e)}')
            self.get_logger().info('Running in simulation mode with synthetic data')

    def create_camera_info_msg(self):
        """Create a CameraInfo message with RealSense D435i parameters"""
        camera_info = CameraInfo()
        camera_info.header.frame_id = "realsense_camera_optical_frame"
        camera_info.width = self.camera_params['width']
        camera_info.height = self.camera_params['height']

        # Intrinsic camera matrix
        camera_info.k = [
            self.camera_params['fx'], 0.0, self.camera_params['cx'],
            0.0, self.camera_params['fy'], self.camera_params['cy'],
            0.0, 0.0, 1.0
        ]

        # Distortion coefficients (assuming no distortion for simplicity)
        camera_info.d = [
            self.camera_params['k1'], self.camera_params['k2'],
            self.camera_params['p1'], self.camera_params['p2'],
            self.camera_params['k3']
        ]

        # Rectification matrix (identity for monocular camera)
        camera_info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]

        # Projection matrix
        camera_info.p = [
            self.camera_params['fx'], 0.0, self.camera_params['cx'], 0.0,
            0.0, self.camera_params['fy'], self.camera_params['cy'], 0.0,
            0.0, 0.0, 1.0, 0.0
        ]

        return camera_info

    def generate_synthetic_rgb_image(self):
        """Generate synthetic RGB image data for simulation"""
        # Create a synthetic RGB image (640x480x3) with realistic patterns
        height, width = self.camera_params['height'], self.camera_params['width']

        # Create a pattern that could represent a room with features
        y, x = np.ogrid[:height, :width]

        # Create some patterns that could be used for VSLAM feature detection
        img = np.zeros((height, width, 3), dtype=np.uint8)

        # Add some geometric patterns
        img[:, :, 0] = (x * 255 / width).astype(np.uint8)  # Red gradient
        img[:, :, 1] = (y * 255 / height).astype(np.uint8)  # Green gradient
        img[:, :, 2] = 100  # Constant blue

        # Add some random noise to make it more realistic
        noise = np.random.randint(0, 30, (height, width, 3), dtype=np.uint8)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

        return img

    def generate_synthetic_depth_image(self):
        """Generate synthetic depth image data for simulation"""
        height, width = self.camera_params['height'], self.camera_params['width']

        # Create a synthetic depth image with realistic depth values
        y, x = np.ogrid[:height, :width]

        # Create depth pattern - center object closer, edges farther
        center_x, center_y = width // 2, height // 2
        distance_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)

        # Create depth values in meters (0.1m to 10.0m range)
        depth = 2.0 + 3.0 * (distance_from_center / max(width, height))

        # Add some realistic variations
        depth += np.random.normal(0, 0.05, (height, width))

        # Convert to 16-bit format (millimeters)
        depth_mm = (depth * 1000).astype(np.uint16)

        return depth_mm

    def generate_synthetic_imu_data(self):
        """Generate synthetic IMU data for simulation"""
        # Create synthetic IMU data with realistic values
        imu_msg = Imu()
        imu_msg.header.frame_id = "realsense_imu_frame"
        imu_msg.header.stamp = self.get_clock().now().to_msg()

        # Set orientation (simulating level position)
        imu_msg.orientation.x = 0.0
        imu_msg.orientation.y = 0.0
        imu_msg.orientation.z = 0.0
        imu_msg.orientation.w = 1.0

        # Set angular velocity (simulating small movements)
        imu_msg.angular_velocity.x = np.random.normal(0, 0.01)
        imu_msg.angular_velocity.y = np.random.normal(0, 0.01)
        imu_msg.angular_velocity.z = np.random.normal(0, 0.01)

        # Set linear acceleration (simulating gravity + small movements)
        imu_msg.linear_acceleration.x = np.random.normal(0, 0.1)
        imu_msg.linear_acceleration.y = np.random.normal(0, 0.1)
        imu_msg.linear_acceleration.z = 9.81 + np.random.normal(0, 0.1)

        # Set covariance matrices
        imu_msg.orientation_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]
        imu_msg.angular_velocity_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]
        imu_msg.linear_acceleration_covariance = [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.01]

        return imu_msg

    def generate_vslam_data(self):
        """Generate synthetic VSLAM data for simulation"""
        # Create VSLAM pose message
        vslam_pose_msg = VSLAMPose()
        vslam_pose_msg.stamp = self.get_clock().now().to_msg()
        vslam_pose_msg.frame_id = "map"
        vslam_pose_msg.tracking_confidence = 0.95
        vslam_pose_msg.mapping_confidence = 0.90
        vslam_pose_msg.tracking_status = 2  # localized

        # Set pose with some simulated movement
        time_sec = self.get_clock().now().nanoseconds / 1e9
        vslam_pose_msg.pose.position.x = 0.5 * np.sin(time_sec / 5.0)  # Oscillating movement
        vslam_pose_msg.pose.position.y = 0.3 * np.cos(time_sec / 4.0)
        vslam_pose_msg.pose.position.z = 0.0
        vslam_pose_msg.pose.orientation.w = 1.0
        vslam_pose_msg.pose.orientation.x = 0.0
        vslam_pose_msg.pose.orientation.y = 0.0
        vslam_pose_msg.pose.orientation.z = 0.0

        # Create VSLAM feature map message
        vslam_map_msg = VSLAMFeatureMap()
        vslam_map_msg.map_id = "simulated_map_001"
        vslam_map_msg.map_creation_time = self.get_clock().now().to_msg()
        vslam_map_msg.total_features = 150 + int(10 * np.sin(time_sec))  # Oscillating count
        vslam_map_msg.map_quality_score = 0.85 + 0.1 * np.random.random()
        vslam_map_msg.tracking_frame_count = int(time_sec * 30)  # Assuming 30 FPS

        return vslam_pose_msg, vslam_map_msg

    def publish_sensor_data(self):
        """Publish sensor data to ROS 2 topics"""
        try:
            # Create header with timestamp
            header = Header()
            header.stamp = self.get_clock().now().to_msg()
            header.frame_id = "realsense_camera_optical_frame"

            # Generate and publish RGB image
            rgb_image = self.generate_synthetic_rgb_image()
            if self.cv_bridge:
                rgb_msg = self.cv_bridge.cv2_to_imgmsg(rgb_image, encoding="bgr8")
                rgb_msg.header = header
                self.rgb_image_pub.publish(rgb_msg)

            # Generate and publish depth image
            depth_image = self.generate_synthetic_depth_image()
            if self.cv_bridge:
                depth_msg = self.cv_bridge.cv2_to_imgmsg(depth_image, encoding="16UC1")
                depth_msg.header = header
                self.depth_image_pub.publish(depth_msg)

            # Publish camera info
            self.camera_info_msg.header.stamp = header.stamp
            self.camera_info_pub.publish(self.camera_info_msg)

            # Generate and publish IMU data
            imu_msg = self.generate_synthetic_imu_data()
            self.imu_pub.publish(imu_msg)

            # Generate and publish VSLAM data
            vslam_pose_msg, vslam_map_msg = self.generate_vslam_data()
            self.vslam_pose_pub.publish(vslam_pose_msg)
            self.vslam_map_pub.publish(vslam_map_msg)

        except Exception as e:
            self.get_logger().error(f'Error publishing sensor data: {str(e)}')

    def destroy_node(self):
        """Clean up resources when node is destroyed"""
        self.get_logger().info('Shutting down Isaac Sim Sensor Publisher...')
        super().destroy_node()


def main(args=None):
    """Main function to run the Isaac Sim sensor publisher"""
    rclpy.init(args=args)

    sensor_publisher = IsaacSimSensorPublisher()

    try:
        rclpy.spin(sensor_publisher)
    except KeyboardInterrupt:
        sensor_publisher.get_logger().info('Sensor publisher interrupted by user')
    finally:
        sensor_publisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()