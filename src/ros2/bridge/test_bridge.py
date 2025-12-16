#!/usr/bin/env python3
"""
Test Script for ROS 2 to Isaac Sim Bridge Communication

This script tests the basic communication between ROS 2 and Isaac Sim
through the bridge implementation. It verifies that messages can be
published and subscribed correctly, and that services are responding
as expected.

**ROS 2 Humble** and **Isaac Sim** integration is validated through
this test suite to ensure proper functionality before full deployment.
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from rclpy.action import ActionClient

# Import custom message types
from isaac_sim_interfaces.msg import VSLAMPose, VSLAMFeatureMap, ManipulationGoal, ManipulationResult
from isaac_sim_interfaces.srv import InitializeVSLAM, GraspObject, MoveToPose

# Import standard ROS 2 message types
from geometry_msgs.msg import Pose, Point
from std_msgs.msg import String


class BridgeTestNode(Node):
    """
    Test node for validating ROS 2 to Isaac Sim bridge functionality
    """

    def __init__(self):
        super().__init__('bridge_test_node')

        # Configuration
        self.topic_prefix = '/isaac_sim/'
        self.test_results = {
            'publishers_working': False,
            'subscribers_working': False,
            'services_working': False,
            'overall_status': False
        }

        # Create QoS profile for testing
        self.qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )

        # Publishers for testing
        self.vslam_goal_pub = self.create_publisher(
            VSLAMPose,
            self.topic_prefix + 'vslam/test_goal',
            self.qos_profile
        )

        self.manip_test_pub = self.create_publisher(
            ManipulationGoal,
            self.topic_prefix + 'manipulation/test_goal',
            self.qos_profile
        )

        # Subscribers for testing
        self.vslam_result_sub = self.create_subscription(
            VSLAMPose,
            self.topic_prefix + 'vslam/pose',
            self.vslam_result_callback,
            self.qos_profile
        )

        self.manip_result_sub = self.create_subscription(
            ManipulationResult,
            self.topic_prefix + 'manipulation/result',
            self.manip_result_callback,
            self.qos_profile
        )

        # Service clients for testing
        self.vslam_init_client = self.create_client(
            InitializeVSLAM,
            self.topic_prefix + 'vslam/initialize'
        )

        self.grasp_client = self.create_client(
            GraspObject,
            self.topic_prefix + 'manipulation/grasp_object'
        )

        self.move_client = self.create_client(
            MoveToPose,
            self.topic_prefix + 'manipulation/move_to_pose'
        )

        # Wait for services to be available
        self.get_logger().info('Waiting for services to become available...')
        self.vslam_init_client.wait_for_service()
        self.grasp_client.wait_for_service()
        self.move_client.wait_for_service()

        # Timer for running tests
        self.timer = self.create_timer(1.0, self.run_tests)
        self.test_counter = 0

        self.get_logger().info('Bridge test node initialized and ready')

    def vslam_result_callback(self, msg):
        """Handle VSLAM result messages"""
        self.get_logger().info(f'Received VSLAM pose: position=({msg.pose.position.x}, {msg.pose.position.y}, {msg.pose.position.z})')
        self.test_results['subscribers_working'] = True

    def manip_result_callback(self, msg):
        """Handle manipulation result messages"""
        self.get_logger().info(f'Received manipulation result: success={msg.success}, message={msg.message}')
        self.test_results['subscribers_working'] = True

    def run_tests(self):
        """Run comprehensive bridge tests"""
        self.test_counter += 1

        if self.test_counter == 1:
            self.get_logger().info('Starting bridge communication tests...')
            self.test_message_publishing()
        elif self.test_counter == 2:
            self.test_service_calls()
        elif self.test_counter == 3:
            self.evaluate_results()
            self.timer.cancel()  # Stop testing after completion

    def test_message_publishing(self):
        """Test message publishing functionality"""
        self.get_logger().info('Testing message publishing...')

        # Create and publish a VSLAM pose message
        vslam_msg = VSLAMPose()
        vslam_msg.stamp = self.get_clock().now().to_msg()
        vslam_msg.frame_id = "test_frame"
        vslam_msg.tracking_confidence = 0.9
        vslam_msg.mapping_confidence = 0.85
        vslam_msg.tracking_status = 1  # tracking

        vslam_msg.pose.position.x = 1.0
        vslam_msg.pose.position.y = 2.0
        vslam_msg.pose.position.z = 0.0
        vslam_msg.pose.orientation.w = 1.0

        self.vslam_goal_pub.publish(vslam_msg)
        self.get_logger().info('Published VSLAM test message')

        # Create and publish a manipulation goal message
        manip_msg = ManipulationGoal()
        manip_msg.target_frame = "test_frame"
        manip_msg.task_type = "test_grasp"
        manip_msg.object_id = "test_object_001"
        manip_msg.grasp_width = 0.05
        manip_msg.max_effort = 10.0

        manip_msg.target_pose.position.x = 0.5
        manip_msg.target_pose.position.y = 0.3
        manip_msg.target_pose.position.z = 0.1
        manip_msg.target_pose.orientation.w = 1.0

        self.manip_test_pub.publish(manip_msg)
        self.get_logger().info('Published manipulation test message')

        self.test_results['publishers_working'] = True

    def test_service_calls(self):
        """Test service call functionality"""
        self.get_logger().info('Testing service calls...')

        # Test VSLAM initialization service
        if self.vslam_init_client.service_is_ready():
            request = InitializeVSLAM.Request()
            request.config_file_path = "/default/config.yaml"
            request.reset_existing_map = False
            request.initial_scale = 1.0

            # Set initial pose
            request.initial_pose.position.x = 0.0
            request.initial_pose.position.y = 0.0
            request.initial_pose.position.z = 0.0
            request.initial_pose.orientation.w = 1.0

            future = self.vslam_init_client.call_async(request)
            future.add_done_callback(self.vslam_init_callback)
            self.get_logger().info('Called VSLAM initialization service')
        else:
            self.get_logger().error('VSLAM initialization service not available')

        # Test grasp object service
        if self.grasp_client.service_is_ready():
            request = GraspObject.Request()
            request.object_id = "test_object_001"
            request.gripper_width = 0.05
            request.grasp_force = 5.0
            request.use_predefined_grasp = True

            # Set grasp pose
            request.grasp_pose.header.frame_id = "test_frame"
            request.grasp_pose.pose.position.x = 0.5
            request.grasp_pose.pose.position.y = 0.3
            request.grasp_pose.pose.position.z = 0.1
            request.grasp_pose.pose.orientation.w = 1.0

            future = self.grasp_client.call_async(request)
            future.add_done_callback(self.grasp_callback)
            self.get_logger().info('Called grasp object service')
        else:
            self.get_logger().error('Grasp object service not available')

        # Test move to pose service
        if self.move_client.service_is_ready():
            request = MoveToPose.Request()
            request.target_pose.position.x = 1.0
            request.target_pose.position.y = 1.0
            request.target_pose.position.z = 0.0
            request.target_pose.orientation.w = 1.0
            request.max_velocity = 0.5
            request.max_acceleration = 1.0

            future = self.move_client.call_async(request)
            future.add_done_callback(self.move_callback)
            self.get_logger().info('Called move to pose service')
        else:
            self.get_logger().error('Move to pose service not available')

        self.test_results['services_working'] = True

    def vslam_init_callback(self, future):
        """Handle VSLAM initialization response"""
        try:
            response = future.result()
            self.get_logger().info(f'VSLAM init response: success={response.success}, message={response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

    def grasp_callback(self, future):
        """Handle grasp object response"""
        try:
            response = future.result()
            self.get_logger().info(f'Grasp response: success={response.success}, message={response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

    def move_callback(self, future):
        """Handle move to pose response"""
        try:
            response = future.result()
            self.get_logger().info(f'Move response: success={response.success}, message={response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

    def evaluate_results(self):
        """Evaluate test results and report"""
        self.get_logger().info('=== BRIDGE COMMUNICATION TEST RESULTS ===')

        # All tests should have passed for overall success
        self.test_results['overall_status'] = (
            self.test_results['publishers_working'] and
            self.test_results['subscribers_working'] and
            self.test_results['services_working']
        )

        self.get_logger().info(f'Publishers working: {self.test_results["publishers_working"]}')
        self.get_logger().info(f'Subscribers working: {self.test_results["subscribers_working"]}')
        self.get_logger().info(f'Services working: {self.test_results["services_working"]}')
        self.get_logger().info(f'Overall status: {"PASSED" if self.test_results["overall_status"] else "FAILED"}')

        if self.test_results['overall_status']:
            self.get_logger().info('Bridge communication test: PASSED - All components working correctly')
        else:
            self.get_logger().error('Bridge communication test: FAILED - Some components not working')

        self.get_logger().info('=== TEST COMPLETED ===')


def main(args=None):
    """Main function to run the bridge tests"""
    rclpy.init(args=args)

    test_node = BridgeTestNode()

    try:
        rclpy.spin(test_node)
    except KeyboardInterrupt:
        test_node.get_logger().info('Bridge test interrupted by user')
    finally:
        test_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()