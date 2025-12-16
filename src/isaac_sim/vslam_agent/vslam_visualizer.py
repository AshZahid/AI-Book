"""
VSLAM Data Visualization Tools for Debugging

This module provides visualization capabilities for **VSLAM** (Visual Simultaneous
Localization and Mapping) debugging. The tools enable real-time visualization of
feature tracking, pose estimation, and map building processes to facilitate
algorithm development and validation.

The visualization system processes **RGB**, **Depth**, and **IMU** data streams
from the **RealSense D435i** sensor to provide comprehensive debugging information
for **VSLAM** algorithm performance analysis.
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

# Import custom message types
from isaac_sim_interfaces.msg import VSLAMPose, VSLAMFeatureMap, VSLAMStatus
from sensor_msgs.msg import Image, CameraInfo, Imu
from geometry_msgs.msg import Point, PointStamped
from std_msgs.msg import Header, ColorRGBA
from cv_bridge import CvBridge
import numpy as np
import cv2
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
import threading
import time
from collections import deque

try:
    import open3d as o3d
    OPEN3D_AVAILABLE = True
except ImportError:
    OPEN3D_AVAILABLE = False
    print("Open3D not available. 3D visualization features will be disabled.")


class VSLAMVisualizer(Node):
    """
    VSLAM visualizer node that provides debugging visualization tools
    """

    def __init__(self):
        super().__init__('vslam_visualizer')

        # Configuration parameters
        self.declare_parameter('visualization_rate', 10)  # Hz
        self.declare_parameter('show_feature_tracks', True)
        self.declare_parameter('show_pose_history', True)
        self.declare_parameter('show_triangulated_points', True)
        self.declare_parameter('max_pose_history', 1000)
        self.declare_parameter('feature_point_size', 3)
        self.declare_parameter('pose_line_width', 2)

        self.visualization_rate = self.get_parameter('visualization_rate').value
        self.show_feature_tracks = self.get_parameter('show_feature_tracks').value
        self.show_pose_history = self.get_parameter('show_pose_history').value
        self.show_triangulated_points = self.get_parameter('show_triangulated_points').value
        self.max_pose_history = self.get_parameter('max_pose_history').value
        self.feature_point_size = self.get_parameter('feature_point_size').value
        self.pose_line_width = self.get_parameter('pose_line_width').value

        # Create QoS profile for visualization
        self.qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )

        # Subscribers for VSLAM data
        self.vslam_pose_sub = self.create_subscription(
            VSLAMPose,
            '/isaac_sim/vslam/pose',
            self.vslam_pose_callback,
            self.qos_profile
        )

        self.vslam_map_sub = self.create_subscription(
            VSLAMFeatureMap,
            '/isaac_sim/vslam/feature_map',
            self.vslam_map_callback,
            self.qos_profile
        )

        self.vslam_status_sub = self.create_subscription(
            VSLAMStatus,
            '/isaac_sim/vslam/status',
            self.vslam_status_callback,
            self.qos_profile
        )

        # Subscribers for sensor data
        self.rgb_sub = self.create_subscription(
            Image,
            '/isaac_sim/sensors/realsense_camera/rgb',
            self.rgb_callback,
            self.qos_profile
        )

        self.depth_sub = self.create_subscription(
            Image,
            '/isaac_sim/sensors/realsense_camera/depth',
            self.depth_callback,
            self.qos_profile
        )

        # Initialize CV bridge
        try:
            self.cv_bridge = CvBridge()
        except ImportError:
            self.get_logger().error('CV Bridge not available. Visualization will not work.')
            self.cv_bridge = None

        # Visualization state variables
        self.current_rgb = None
        self.current_depth = None
        self.current_pose = None
        self.pose_history = deque(maxlen=self.max_pose_history)
        self.feature_points = []  # Store feature points for visualization
        self.feature_tracks = {}  # Store feature tracks
        self.feature_id_counter = 0
        self.vslam_status = None
        self.vslam_map = None

        # Visualization windows
        self.visualization_enabled = True
        self.feature_colors = plt.cm.get_cmap('tab20', 20)  # Color map for features

        # Timer for visualization updates
        self.vis_timer = self.create_timer(1.0 / self.visualization_rate, self.update_visualization)

        self.get_logger().info(f'VSLAM Visualizer initialized with rate: {self.visualization_rate}Hz')
        self.get_logger().info(f'Feature tracks visualization: {self.show_feature_tracks}')
        self.get_logger().info(f'Pose history visualization: {self.show_pose_history}')

    def vslam_pose_callback(self, msg):
        """Handle VSLAM pose messages"""
        self.current_pose = msg

        # Add to pose history for trajectory visualization
        if self.show_pose_history:
            pose_3d = np.array([
                msg.pose.position.x,
                msg.pose.position.y,
                msg.pose.position.z
            ])
            self.pose_history.append(pose_3d)

    def vslam_map_callback(self, msg):
        """Handle VSLAM feature map messages"""
        self.vslam_map = msg

    def vslam_status_callback(self, msg):
        """Handle VSLAM status messages"""
        self.vslam_status = msg

    def rgb_callback(self, msg):
        """Handle RGB image messages for visualization"""
        try:
            if self.cv_bridge:
                self.current_rgb = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Error processing RGB image for visualization: {str(e)}')

    def depth_callback(self, msg):
        """Handle depth image messages for visualization"""
        try:
            if self.cv_bridge:
                self.current_depth = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='16UC1')
                # Convert to float32 meters
                self.current_depth = self.current_depth.astype(np.float32) / 1000.0
        except Exception as e:
            self.get_logger().error(f'Error processing depth image for visualization: {str(e)}')

    def draw_features_on_image(self, image):
        """Draw feature points and tracks on the RGB image"""
        if image is None:
            return image

        vis_image = image.copy()

        # Draw pose information if available
        if self.current_pose:
            # Draw current position
            pos = (int(self.current_pose.pose.position.x * 50 + 100),
                   int(self.current_pose.pose.position.y * 50 + 100))

            # Draw coordinate frame
            cv2.circle(vis_image, pos, 5, (0, 255, 0), -1)  # Green for current position
            cv2.putText(vis_image, f'Pose: ({self.current_pose.pose.position.x:.2f}, {self.current_pose.pose.position.y:.2f})',
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        # Draw feature points if available
        if len(self.feature_points) > 0:
            for i, pt in enumerate(self.feature_points):
                color = tuple(map(int, self.feature_colors(i % 20)[:3] * 255))
                cv2.circle(vis_image, (int(pt[0]), int(pt[1])), self.feature_point_size, color, -1)

        # Draw status information
        if self.vslam_status:
            cv2.putText(vis_image, f'Features: {self.vslam_status.feature_count}',
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(vis_image, f'Frame: {self.vslam_status.frame_count}',
                       (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(vis_image, f'Tracking: {["Lost", "Tracking", "Localized"][self.vslam_status.tracking_status]}',
                       (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        return vis_image

    def create_trajectory_plot(self):
        """Create a 2D trajectory plot of the camera path"""
        if len(self.pose_history) < 2:
            return

        # Convert pose history to numpy array
        poses = np.array(self.pose_history)

        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(8, 6))

        # Plot trajectory
        ax.plot(poses[:, 0], poses[:, 1], 'b-', linewidth=self.pose_line_width, label='Trajectory')
        ax.scatter(poses[0, 0], poses[0, 1], c='green', s=100, label='Start', zorder=5)
        ax.scatter(poses[-1, 0], poses[-1, 1], c='red', s=100, label='Current', zorder=5)

        ax.set_xlabel('X (m)')
        ax.set_ylabel('Y (m)')
        ax.set_title('VSLAM Trajectory')
        ax.grid(True)
        ax.legend()

        # Convert to image
        canvas = FigureCanvas(fig)
        canvas.draw()
        width, height = canvas.get_width_height()
        image_array = np.frombuffer(canvas.tostring_rgb(), dtype='uint8')
        image_array = image_array.reshape(height, width, 3)

        plt.close(fig)

        return image_array

    def create_3d_visualization(self):
        """Create a 3D visualization of the map and trajectory"""
        if not OPEN3D_AVAILABLE:
            return None

        # Create Open3D visualizer
        vis = o3d.visualization.Visualizer()
        vis.create_window(window_name='VSLAM 3D Map', width=800, height=600, visible=True)

        # Create point cloud from pose history
        if len(self.pose_history) > 0:
            trajectory_pcd = o3d.geometry.PointCloud()
            trajectory_pcd.points = o3d.utility.Vector3dVector(np.array(self.pose_history))
            trajectory_pcd.paint_uniform_color([1, 0, 0])  # Red for trajectory
            vis.add_geometry(trajectory_pcd)

        # Add coordinate frame
        frame = o3d.geometry.TriangleMesh.create_coordinate_frame(size=0.5)
        vis.add_geometry(frame)

        # Run visualizer
        vis.run()
        vis.destroy_window()

    def update_visualization(self):
        """Update visualization windows"""
        if not self.visualization_enabled:
            return

        # Visualize RGB image with overlays
        if self.current_rgb is not None:
            vis_image = self.draw_features_on_image(self.current_rgb)
            if vis_image is not None:
                cv2.imshow('VSLAM Visualization - RGB + Features', vis_image)
                cv2.waitKey(1)

        # Create and show trajectory plot
        if len(self.pose_history) > 1 and self.show_pose_history:
            traj_image = self.create_trajectory_plot()
            if traj_image is not None:
                cv2.imshow('VSLAM Trajectory', traj_image)
                cv2.waitKey(1)

        # Show depth image if available
        if self.current_depth is not None:
            # Normalize depth for visualization
            depth_vis = cv2.normalize(self.current_depth, None, 0, 255, cv2.NORM_MINMAX)
            depth_vis = depth_vis.astype(np.uint8)
            depth_vis = cv2.applyColorMap(depth_vis, cv2.COLORMAP_JET)
            cv2.imshow('VSLAM Visualization - Depth', depth_vis)
            cv2.waitKey(1)

    def create_debug_dashboard(self):
        """Create a comprehensive debug dashboard showing VSLAM metrics"""
        if not self.vslam_status:
            return

        # Create a blank dashboard image
        dashboard = np.zeros((400, 600, 3), dtype=np.uint8)

        # Add title
        cv2.putText(dashboard, 'VSLAM Debug Dashboard', (20, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Add status information
        y_offset = 60
        if self.vslam_status:
            cv2.putText(dashboard, f'Feature Count: {self.vslam_status.feature_count}',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y_offset += 30

            cv2.putText(dashboard, f'Frame Count: {self.vslam_status.frame_count}',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y_offset += 30

            tracking_status = ["Lost", "Tracking", "Localized"][self.vslam_status.tracking_status]
            cv2.putText(dashboard, f'Tracking Status: {tracking_status}',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y_offset += 30

            cv2.putText(dashboard, f'Processing Time: {self.vslam_status.processing_time:.3f}s',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y_offset += 30

        # Add pose information if available
        if self.current_pose:
            cv2.putText(dashboard, f'Position: ({self.current_pose.pose.position.x:.2f}, {self.current_pose.pose.position.y:.2f}, {self.current_pose.pose.position.z:.2f})',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
            y_offset += 30

            cv2.putText(dashboard, f'Orientation: ({self.current_pose.pose.orientation.x:.2f}, {self.current_pose.pose.orientation.y:.2f}, {self.current_pose.pose.orientation.z:.2f}, {self.current_pose.pose.orientation.w:.2f})',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
            y_offset += 30

        # Add map information if available
        if self.vslam_map:
            cv2.putText(dashboard, f'Map ID: {self.vslam_map.map_id}',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)
            y_offset += 30

            cv2.putText(dashboard, f'Total Features: {self.vslam_map.total_features}',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)
            y_offset += 30

            cv2.putText(dashboard, f'Map Quality: {self.vslam_map.map_quality_score:.2f}',
                       (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)
            y_offset += 30

        cv2.imshow('VSLAM Debug Dashboard', dashboard)
        cv2.waitKey(1)

    def run_dashboard(self):
        """Run the debug dashboard in a separate thread"""
        while self.visualization_enabled:
            self.create_debug_dashboard()
            time.sleep(1.0 / self.visualization_rate)

    def destroy_node(self):
        """Clean up resources when node is destroyed"""
        self.visualization_enabled = False
        cv2.destroyAllWindows()
        self.get_logger().info('Shutting down VSLAM Visualizer...')
        super().destroy_node()


def main(args=None):
    """Main function to run the VSLAM visualizer"""
    rclpy.init(args=args)

    vslam_visualizer = VSLAMVisualizer()

    try:
        # Start dashboard in a separate thread
        dashboard_thread = threading.Thread(target=vslam_visualizer.run_dashboard, daemon=True)
        dashboard_thread.start()

        rclpy.spin(vslam_visualizer)
    except KeyboardInterrupt:
        vslam_visualizer.get_logger().info('VSLAM visualizer interrupted by user')
    finally:
        vslam_visualizer.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()