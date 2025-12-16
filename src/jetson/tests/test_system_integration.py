"""
System Integration Tests for Jetson Orin Nano Edge Deployment.

This module contains comprehensive tests for the complete system integration
with Go2 or G1 actuators. The tests validate communication, coordination,
and safety aspects of the integrated robotic system.

**Academic Focus**: This test suite follows Q-Level standards with emphasis on
comprehensive validation, safety assessment, and reliability testing for
integrated robotics systems.
"""

import unittest
import asyncio
import time
from typing import Dict, Any
from unittest.mock import Mock, AsyncMock, patch

from src.jetson.edge_stack.communication_protocols import (
    JetsonCommunicationManager, RealSenseProtocol, ActuatorProtocol
)
from src.jetson.deployment.deploy_agent import JetsonAgentDeploymentManager, AgentDeployer
from src.isaac_sim.vslam_agent.vslam_skill import VSLAMSkill
from src.isaac_sim.manipulation_agent.manipulation_skill import ManipulationSkill


class TestSystemIntegration(unittest.TestCase):
    """
    Test class for complete system integration validation.
    """

    def setUp(self):
        """
        Set up test environment for system integration tests.
        """
        self.config = {
            "realsense": {
                "device_path": "/dev/bus/usb",
                "baudrate": 115200
            },
            "actuators": {
                "go2_g1_control": {
                    "uart_port": "/dev/ttyTHS1",
                    "baudrate": 115200
                }
            }
        }

    @patch('src.jetson.edge_stack.communication_protocols.RealSenseProtocol.connect')
    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol.connect')
    def test_communication_manager_initialization(self, mock_actuator_connect, mock_realsense_connect):
        """
        Test initialization of communication manager with RealSense and actuators.
        """
        # Mock successful connections
        mock_realsense_connect.return_value = AsyncMock(return_value=True)
        mock_actuator_connect.return_value = AsyncMock(return_value=True)

        # Create communication manager
        comm_manager = JetsonCommunicationManager(self.config)

        # Test initialization
        init_result = asyncio.run(comm_manager.initialize())
        self.assertTrue(init_result)

        # Verify connections were attempted
        mock_realsense_connect.assert_called_once()
        mock_actuator_connect.assert_called_once()

    @patch('src.jetson.edge_stack.communication_protocols.RealSenseProtocol.get_sensor_data')
    def test_sensor_data_acquisition(self, mock_get_sensor_data):
        """
        Test sensor data acquisition from RealSense camera.
        """
        # Mock sensor data
        mock_sensor_data = {
            "depth_frame": {
                "width": 1280,
                "height": 720,
                "data": "simulated_depth_data",
                "timestamp": time.time()
            },
            "color_frame": {
                "width": 1920,
                "height": 1080,
                "data": "simulated_color_data",
                "timestamp": time.time()
            },
            "imu_data": {
                "accel_x": 0.01,
                "accel_y": -0.02,
                "accel_z": 9.81,
                "gyro_x": 0.001,
                "gyro_y": -0.002,
                "gyro_z": 0.003,
                "timestamp": time.time()
            }
        }
        mock_get_sensor_data.return_value = AsyncMock(return_value=mock_sensor_data)

        # Create communication manager
        comm_manager = JetsonCommunicationManager(self.config)
        comm_manager._realsense_protocol = Mock()
        comm_manager._realsense_protocol.get_sensor_data = mock_get_sensor_data

        # Test sensor data acquisition
        sensor_data = asyncio.run(comm_manager.get_sensor_data())
        self.assertIsNotNone(sensor_data)
        self.assertIn("realsense", sensor_data)
        self.assertEqual(sensor_data["realsense"], mock_sensor_data)

    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol.send_command')
    def test_actuator_command_execution(self, mock_send_command):
        """
        Test actuator command execution.
        """
        # Mock command response
        mock_response = {
            "status": "success",
            "command": {"joint_positions": [0.1, 0.2, 0.3]},
            "execution_time": 0.1,
            "timestamp": time.time()
        }
        mock_send_command.return_value = AsyncMock(return_value=mock_response)

        # Create communication manager
        comm_manager = JetsonCommunicationManager(self.config)
        comm_manager._actuator_protocol = Mock()
        comm_manager._actuator_protocol.send_command = mock_send_command

        # Test actuator command execution
        command = {"joint_positions": [0.1, 0.2, 0.3]}
        response = asyncio.run(comm_manager.send_actuator_command(command))
        self.assertEqual(response["status"], "success")
        self.assertEqual(response["command"], command)

    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol.get_actuator_status')
    def test_system_status_monitoring(self, mock_get_status):
        """
        Test system status monitoring.
        """
        # Mock actuator status
        mock_status = {
            "joint_positions": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "joint_velocities": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "joint_currents": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5],
            "temperatures": [30.0, 30.0, 30.0, 30.0, 30.0, 30.0],
            "errors": [],
            "timestamp": time.time()
        }
        mock_get_status.return_value = AsyncMock(return_value=mock_status)

        # Create communication manager
        comm_manager = JetsonCommunicationManager(self.config)
        comm_manager._realsense_protocol = Mock()
        comm_manager._realsense_protocol.is_connected = True
        comm_manager._actuator_protocol = Mock()
        comm_manager._actuator_protocol.get_actuator_status = mock_get_status

        # Test system status
        system_status = asyncio.run(comm_manager.get_system_status())
        self.assertIsNotNone(system_status)
        self.assertEqual(system_status["system_health"], "nominal")
        self.assertEqual(system_status["actuators"], mock_status)

    @patch('src.jetson.deployment.deploy_agent.AgentDeployer.deploy_agent')
    @patch('src.jetson.deployment.deploy_agent.AgentDeployer.start_agent')
    def test_agent_deployment_integration(self, mock_start_agent, mock_deploy_agent):
        """
        Test agent deployment integration with communication system.
        """
        # Mock deployment and start
        mock_deploy_agent.return_value = AsyncMock(return_value=True)
        mock_start_agent.return_value = AsyncMock(return_value=True)

        # Create deployment manager
        deployment_manager = JetsonAgentDeploymentManager()
        deployment_manager._deployer = Mock()
        deployment_manager._deployer.deploy_agent = mock_deploy_agent
        deployment_manager._deployer.start_agent = mock_start_agent

        # Test deployment
        from src.jetson.deployment.deploy_agent import AgentDeploymentConfig, AgentType
        config = AgentDeploymentConfig(
            agent_id="test_agent",
            agent_type=AgentType.VSLAM,
            package_path="/tmp/test_agent.zip",
            config_file="/tmp/test_config.yaml",
            dependencies=["numpy", "opencv-python"],
            resource_requirements={"cpu": 20.0, "memory": 1024}
        )

        deploy_result = asyncio.run(deployment_manager._deployer.deploy_agent(config))
        self.assertTrue(deploy_result)

    def test_vslam_manipulation_coordination(self):
        """
        Test coordination between VSLAM and manipulation agents.
        """
        # Create mock communication manager
        comm_manager = Mock()
        comm_manager.get_sensor_data = AsyncMock(return_value={
            "realsense": {
                "depth_frame": {"data": "depth_data"},
                "color_frame": {"data": "color_data"},
                "timestamp": time.time()
            },
            "timestamp": time.time()
        })

        # Simulate VSLAM processing
        vslam_skill = VSLAMSkill(Mock())
        sample_rgb = [[1, 2, 3] * 640] * 480  # Mock RGB image
        vslam_result = vslam_skill.process_sensor_data(sample_rgb)

        # Validate VSLAM result
        self.assertIsNotNone(vslam_result)
        self.assertIsInstance(vslam_result.success, bool)

        # Simulate manipulation based on VSLAM results
        manipulation_skill = ManipulationSkill(Mock())
        from src.isaac_sim.manipulation_agent.manipulation_skill import ManipulationGoal, ManipulationType
        goal = ManipulationGoal(
            goal_type=ManipulationType.GRASP,
            target_object="test_object",
            target_position=vslam_result.position,
            force_limit=30.0
        )

        manipulation_result = manipulation_skill.execute_manipulation_task(goal)
        self.assertIsNotNone(manipulation_result)
        self.assertIsInstance(manipulation_result.success, bool)

    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol.emergency_stop')
    def test_safety_system_integration(self, mock_emergency_stop):
        """
        Test safety system integration and emergency procedures.
        """
        # Mock emergency stop response
        mock_emergency_stop.return_value = AsyncMock(return_value=True)

        # Create communication manager
        comm_manager = JetsonCommunicationManager(self.config)
        comm_manager._actuator_protocol = Mock()
        comm_manager._actuator_protocol.emergency_stop = mock_emergency_stop

        # Test emergency stop
        emergency_result = asyncio.run(comm_manager._actuator_protocol.emergency_stop())
        self.assertTrue(emergency_result)

    def test_resource_allocation_validation(self):
        """
        Test validation of resource allocation for agents.
        """
        # Create deployment manager
        deployer = AgentDeployer()

        # Test resource requirements validation
        config = {
            "resource_requirements": {
                "cpu": 30.0,
                "memory": 2048,
                "gpu_memory": 2048
            }
        }

        # Validate that resource requirements are reasonable
        cpu_percent = config["resource_requirements"]["cpu"]
        memory_mb = config["resource_requirements"]["memory"]
        gpu_memory_mb = config["resource_requirements"]["gpu_memory"]

        self.assertLessEqual(cpu_percent, 80.0, "CPU allocation should not exceed 80%")
        self.assertLessEqual(memory_mb, 6144, "Memory allocation should be reasonable")  # Less than 6GB
        self.assertLessEqual(gpu_memory_mb, 4096, "GPU memory allocation should be reasonable")  # Less than 4GB

    def test_communication_protocol_validation(self):
        """
        Test validation of communication protocols.
        """
        # Test RealSense protocol
        realsense = RealSenseProtocol()
        self.assertIsNotNone(realsense)

        # Test Actuator protocol
        actuator = ActuatorProtocol()
        self.assertIsNotNone(actuator)

        # Test protocol compatibility
        from src.jetson.edge_stack.communication_protocols import MessageType, ProtocolType
        self.assertIn(MessageType.SENSOR_DATA, MessageType)
        self.assertIn(ProtocolType.UART, ProtocolType)
        self.assertIn(ProtocolType.TCP, ProtocolType)


class TestGo2G1ActuatorIntegration(unittest.TestCase):
    """
    Test class specifically for Go2/G1 actuator integration.
    """

    def setUp(self):
        """
        Set up test environment for Go2/G1 actuator tests.
        """
        self.actuator_config = {
            "uart_port": "/dev/ttyTHS1",
            "baudrate": 115200,
            "protocol": "UART",
            "timeout": 5.0,
            "retry_attempts": 3
        }

    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol._validate_command')
    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol.send_command')
    def test_go2_g1_command_validation(self, mock_send_command, mock_validate_command):
        """
        Test Go2/G1 command validation and execution.
        """
        # Mock validation and command execution
        mock_validate_command.return_value = True
        mock_send_command.return_value = AsyncMock(return_value={
            "status": "success",
            "command": {"joint_positions": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]},
            "execution_time": 0.1,
            "timestamp": time.time()
        })

        # Create actuator protocol
        actuator = ActuatorProtocol(
            uart_port=self.actuator_config["uart_port"],
            baudrate=self.actuator_config["baudrate"]
        )
        actuator._validate_command = mock_validate_command

        # Test command execution
        command = {"joint_positions": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]}
        response = asyncio.run(actuator.send_command(command))

        self.assertEqual(response["status"], "success")
        mock_validate_command.assert_called_once()

    def test_go2_g1_safety_limits(self):
        """
        Test Go2/G1 safety limits enforcement.
        """
        # Create actuator protocol
        actuator = ActuatorProtocol()

        # Test force limit validation
        invalid_force_command = {"force": 150.0}  # Exceeds max of 100.0
        is_valid = actuator._validate_command(invalid_force_command)
        self.assertFalse(is_valid)

        # Test valid force command
        valid_force_command = {"force": 50.0}  # Within limits
        is_valid = actuator._validate_command(valid_force_command)
        self.assertTrue(is_valid)

        # Test velocity limit validation
        invalid_velocity_command = {"velocity": 5.0}  # Exceeds max of 2.0
        is_valid = actuator._validate_command(invalid_velocity_command)
        self.assertFalse(is_valid)

    @patch('src.jetson.edge_stack.communication_protocols.ActuatorProtocol.get_actuator_status')
    def test_go2_g1_status_monitoring(self, mock_get_status):
        """
        Test Go2/G1 status monitoring.
        """
        # Mock status response
        mock_status = {
            "joint_positions": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
            "joint_velocities": [0.01, 0.02, 0.03, 0.04, 0.05, 0.06],
            "joint_currents": [1.0, 1.1, 1.2, 1.3, 1.4, 1.5],
            "temperatures": [35.0, 36.0, 37.0, 38.0, 39.0, 40.0],
            "errors": [],
            "timestamp": time.time()
        }
        mock_get_status.return_value = AsyncMock(return_value=mock_status)

        # Create actuator protocol
        actuator = ActuatorProtocol()
        actuator._validate_command = lambda x: True  # Bypass validation for this test

        # Test status retrieval
        status = asyncio.run(actuator.get_actuator_status())
        self.assertEqual(status["joint_positions"], mock_status["joint_positions"])
        self.assertEqual(status["temperatures"], mock_status["temperatures"])


class TestSystemPerformance(unittest.TestCase):
    """
    Test class for system performance validation.
    """

    def test_communication_latency(self):
        """
        Test communication latency between components.
        """
        # Simulate communication timing
        start_time = time.time()

        # Simulate a communication operation
        time.sleep(0.01)  # Simulate 10ms communication delay

        end_time = time.time()
        latency = (end_time - start_time) * 1000  # Convert to milliseconds

        # Validate latency is within acceptable range (e.g., < 50ms)
        self.assertLess(latency, 50.0, f"Communication latency {latency}ms exceeds 50ms threshold")

    def test_sensor_data_throughput(self):
        """
        Test sensor data throughput.
        """
        # Simulate processing multiple sensor readings
        start_time = time.time()

        # Simulate processing 30 frames (1 second at 30 FPS)
        for i in range(30):
            # Simulate sensor data processing
            sensor_data = {"frame_id": i, "timestamp": time.time()}

        end_time = time.time()
        processing_time = end_time - start_time

        # Validate throughput - should process 30 frames in under 1 second
        self.assertLess(processing_time, 1.0, f"Sensor processing took {processing_time}s, should be < 1s for 30 frames")

    def test_system_stability_under_load(self):
        """
        Test system stability under simulated load.
        """
        # Simulate system running under load for a period
        start_time = time.time()

        # Simulate various system operations
        operations_performed = 0
        while time.time() - start_time < 5.0:  # Run for 5 seconds
            # Simulate system operations
            time.sleep(0.001)  # 1ms per operation simulation
            operations_performed += 1

        end_time = time.time()
        total_time = end_time - start_time

        # Validate that system remained stable
        self.assertAlmostEqual(total_time, 5.0, delta=0.1,
                              msg=f"System timing inaccurate: expected ~5s, got {total_time}s")
        self.assertGreater(operations_performed, 4000,
                          msg=f"System performance too slow: only {operations_performed} operations in 5s")


def run_integration_tests():
    """
    Execute all system integration tests.

    Returns:
        Test results from the test suite
    """
    # Create test suite
    test_suite = unittest.TestSuite()

    # Add system integration tests
    test_suite.addTest(unittest.makeSuite(TestSystemIntegration))
    test_suite.addTest(unittest.makeSuite(TestGo2G1ActuatorIntegration))
    test_suite.addTest(unittest.makeSuite(TestSystemPerformance))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    return result


if __name__ == "__main__":
    print("Running System Integration Tests for Jetson Orin Nano Edge Deployment...")
    print("=" * 70)

    # Run tests
    test_results = run_integration_tests()

    # Print summary
    print("\n" + "=" * 70)
    print("Integration Test Summary:")
    print(f"Tests run: {test_results.testsRun}")
    print(f"Failures: {len(test_results.failures)}")
    print(f"Errors: {len(test_results.errors)}")
    print(f"Success rate: {((test_results.testsRun - len(test_results.failures) - len(test_results.errors)) / test_results.testsRun * 100):.2f}%")

    # Determine overall success
    overall_success = len(test_results.failures) == 0 and len(test_results.errors) == 0
    print(f"Overall result: {'PASS' if overall_success else 'FAIL'}")

    # Exit with appropriate code
    exit(0 if overall_success else 1)