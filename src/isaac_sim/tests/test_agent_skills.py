"""
Test Suite for Isaac Sim Agent Skills.

This module contains comprehensive tests for the VSLAM and Manipulation agent skills
in the Isaac Sim environment. The tests validate functionality, performance, and
reliability of the implemented skills under various simulated conditions.

**Academic Focus**: This test suite follows Q-Level standards with emphasis on
comprehensive validation, performance benchmarking, and reliability assessment
for robotics applications.
"""

import unittest
import numpy as np
import asyncio
import time
from typing import Dict, Any
from dataclasses import dataclass

from src.common.agent_framework.base_agent import BaseAgent, AgentConfig
from src.common.agent_framework.skill_registry import SkillRegistry, SkillCategory
from src.isaac_sim.vslam_agent.vslam_skill import (
    VSLAMSkill, VSLAMResult, ManipulationState, register_vslam_skill
)
from src.isaac_sim.manipulation_agent.manipulation_skill import (
    ManipulationSkill, ManipulationResult, ManipulationGoal, ManipulationType, register_manipulation_skill
)


class MockAgent(BaseAgent):
    """
    Mock agent for testing purposes that inherits from BaseAgent.
    """
    def __init__(self, config: AgentConfig = None):
        super().__init__(config)

    async def run(self):
        """
        Required abstract method implementation for testing.
        """
        pass


class TestVSLAMAgentSkills(unittest.TestCase):
    """
    Test class for VSLAM agent skills validation.
    """

    def setUp(self):
        """
        Set up test environment for VSLAM skills.
        """
        self.agent_config = AgentConfig(name="test_vslam_agent")
        self.agent = MockAgent(self.agent_config)
        self.skill_registry = SkillRegistry()

        # Register VSLAM skills
        register_vslam_skill(self.skill_registry, self.agent)

        # Create a sample RGB image for testing
        self.sample_rgb = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        self.sample_depth = np.random.rand(480, 640).astype(np.float32) * 10.0  # 0-10m depth
        self.sample_imu = {"accel_x": 0.0, "accel_y": 0.0, "accel_z": 9.81,
                           "gyro_x": 0.0, "gyro_y": 0.0, "gyro_z": 0.0}
        self.sample_intrinsics = {"fx": 320.0, "fy": 320.0, "cx": 320.0, "cy": 240.0}

    def test_vslam_skill_registration(self):
        """
        Test that VSLAM skills are properly registered.
        """
        registered_skills = self.skill_registry.list_skills()
        self.assertIn("vslam_process_sensor_data", registered_skills)
        self.assertIn("vslam_reset", registered_skills)
        self.assertIn("vslam_get_position", registered_skills)

        # Check that skills have proper metadata
        vslam_metadata = self.skill_registry.get_skill_metadata("vslam_process_sensor_data")
        self.assertIsNotNone(vslam_metadata)
        self.assertEqual(vslam_metadata.category, SkillCategory.VSLAM)

    def test_vslam_sensor_processing(self):
        """
        Test VSLAM sensor data processing functionality.
        """
        # Get the registered skill
        vslam_skill_func = self.skill_registry.get_skill("vslam_process_sensor_data")
        self.assertIsNotNone(vslam_skill_func)

        # Process sensor data
        result = vslam_skill_func(self.sample_rgb, self.sample_depth, self.sample_imu, self.sample_intrinsics)

        # Validate result
        self.assertIsInstance(result, VSLAMResult)
        self.assertIsInstance(result.success, bool)
        self.assertIsInstance(result.position, tuple)
        self.assertEqual(len(result.position), 3)
        self.assertIsInstance(result.orientation, tuple)
        self.assertEqual(len(result.orientation), 4)
        self.assertIsInstance(result.map_quality, float)
        self.assertIsInstance(result.feature_count, int)
        self.assertIsInstance(result.processing_time, float)
        self.assertIsInstance(result.confidence, float)

        # Basic validation of values
        self.assertGreaterEqual(result.map_quality, 0.0)
        self.assertLessEqual(result.map_quality, 1.0)
        self.assertGreaterEqual(result.confidence, 0.0)
        self.assertLessEqual(result.confidence, 1.0)

    def test_vslam_position_retrieval(self):
        """
        Test VSLAM position retrieval functionality.
        """
        # Get position skill
        pos_skill_func = self.skill_registry.get_skill("vslam_get_position")
        self.assertIsNotNone(pos_skill_func)

        # Get position
        position = pos_skill_func()

        # Validate position
        self.assertIsInstance(position, tuple)
        self.assertEqual(len(position), 3)
        for coord in position:
            self.assertIsInstance(coord, float)

    def test_vslam_reset_functionality(self):
        """
        Test VSLAM reset functionality.
        """
        # Get reset skill
        reset_skill_func = self.skill_registry.get_skill("vslam_reset")
        self.assertIsNotNone(reset_skill_func)

        # Execute reset
        result = reset_skill_func()

        # Validate result
        self.assertTrue(result)


class TestManipulationAgentSkills(unittest.TestCase):
    """
    Test class for Manipulation agent skills validation.
    """

    def setUp(self):
        """
        Set up test environment for Manipulation skills.
        """
        self.agent_config = AgentConfig(name="test_manipulation_agent")
        self.agent = MockAgent(self.agent_config)
        self.skill_registry = SkillRegistry()

        # Register Manipulation skills
        register_manipulation_skill(self.skill_registry, self.agent)

        # Create a sample manipulation goal
        self.sample_goal = ManipulationGoal(
            goal_type=ManipulationType.GRASP,
            target_object="test_object",
            target_position=(1.0, 2.0, 3.0),
            target_orientation=(0.0, 0.0, 0.0, 1.0),
            grasp_position=(1.0, 2.0, 3.1),
            grasp_orientation=(0.0, 0.0, 0.0, 1.0),
            force_limit=30.0,
            precision_required=True
        )

    def test_manipulation_skill_registration(self):
        """
        Test that Manipulation skills are properly registered.
        """
        registered_skills = self.skill_registry.list_skills()
        self.assertIn("manipulation_execute_task", registered_skills)
        self.assertIn("manipulation_reset", registered_skills)
        self.assertIn("manipulation_get_position", registered_skills)

        # Check that skills have proper metadata
        manip_metadata = self.skill_registry.get_skill_metadata("manipulation_execute_task")
        self.assertIsNotNone(manip_metadata)
        self.assertEqual(manip_metadata.category, SkillCategory.MANIPULATION)

    def test_manipulation_task_execution(self):
        """
        Test Manipulation task execution functionality.
        """
        # Get the registered skill
        manip_skill_func = self.skill_registry.get_skill("manipulation_execute_task")
        self.assertIsNotNone(manip_skill_func)

        # Execute manipulation task
        result = manip_skill_func(self.sample_goal)

        # Validate result
        self.assertIsInstance(result, ManipulationResult)
        self.assertIsInstance(result.success, bool)
        self.assertIn(result.operation_type, ManipulationType)
        self.assertIsInstance(result.execution_time, float)
        self.assertIsInstance(result.precision_score, float)
        self.assertIsInstance(result.safety_score, float)
        self.assertIsInstance(result.force_feedback, dict)
        self.assertIsInstance(result.object_status, str)

        # Basic validation of values
        self.assertGreaterEqual(result.precision_score, 0.0)
        self.assertLessEqual(result.precision_score, 1.0)
        self.assertGreaterEqual(result.safety_score, 0.0)
        self.assertLessEqual(result.safety_score, 1.0)

    def test_manipulation_position_retrieval(self):
        """
        Test Manipulation position retrieval functionality.
        """
        # Get position skill
        pos_skill_func = self.skill_registry.get_skill("manipulation_get_position")
        self.assertIsNotNone(pos_skill_func)

        # Get position
        position = pos_skill_func()

        # Validate position
        self.assertIsInstance(position, tuple)
        self.assertEqual(len(position), 3)
        for coord in position:
            self.assertIsInstance(coord, float)

    def test_manipulation_reset_functionality(self):
        """
        Test Manipulation reset functionality.
        """
        # Get reset skill
        reset_skill_func = self.skill_registry.get_skill("manipulation_reset")
        self.assertIsNotNone(reset_skill_func)

        # Execute reset
        result = reset_skill_func()

        # Validate result
        self.assertTrue(result)


class TestAgentPerformance(unittest.TestCase):
    """
    Test class for agent performance validation.
    """

    def setUp(self):
        """
        Set up test environment for performance testing.
        """
        self.agent_config = AgentConfig(name="test_performance_agent")
        self.agent = MockAgent(self.agent_config)
        self.skill_registry = SkillRegistry()

        # Register both VSLAM and Manipulation skills
        register_vslam_skill(self.skill_registry, self.agent)
        register_manipulation_skill(self.skill_registry, self.agent)

    def test_vslam_processing_performance(self):
        """
        Test VSLAM processing performance requirements.
        """
        # Get VSLAM skill
        vslam_skill_func = self.skill_registry.get_skill("vslam_process_sensor_data")

        # Create sample data
        sample_rgb = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)

        # Measure processing time
        start_time = time.time()
        for _ in range(10):  # Test 10 consecutive calls
            result = vslam_skill_func(sample_rgb)
        end_time = time.time()

        total_time = end_time - start_time
        avg_time = total_time / 10

        # Validate performance (should be under 100ms average per call)
        self.assertLess(avg_time, 0.1, f"VSLAM processing too slow: {avg_time:.3f}s avg")

        # Validate that all calls were successful
        self.assertTrue(result.success)

    def test_manipulation_execution_performance(self):
        """
        Test Manipulation execution performance requirements.
        """
        # Get Manipulation skill
        manip_skill_func = self.skill_registry.get_skill("manipulation_execute_task")

        # Create sample goal
        sample_goal = ManipulationGoal(
            goal_type=ManipulationType.GRASP,
            target_object="test_object",
            target_position=(1.0, 2.0, 3.0),
            force_limit=30.0
        )

        # Measure execution time
        start_time = time.time()
        result = manip_skill_func(sample_goal)
        end_time = time.time()

        execution_time = end_time - start_time

        # Validate performance (should be under 2 seconds for complex tasks)
        self.assertLess(execution_time, 2.0, f"Manipulation execution too slow: {execution_time:.3f}s")

        # Validate result
        self.assertIsInstance(result, ManipulationResult)


class TestAgentIntegration(unittest.TestCase):
    """
    Test class for agent integration validation.
    """

    def setUp(self):
        """
        Set up test environment for integration testing.
        """
        self.agent_config = AgentConfig(name="test_integration_agent")
        self.agent = MockAgent(self.agent_config)
        self.skill_registry = SkillRegistry()

        # Register both VSLAM and Manipulation skills
        register_vslam_skill(self.skill_registry, self.agent)
        register_manipulation_skill(self.skill_registry, self.agent)

    def test_skill_compatibility(self):
        """
        Test that skills are compatible with the agent framework.
        """
        # Test VSLAM skill compatibility
        vslam_result = self.skill_registry.validate_skill_compatibility("vslam_process_sensor_data", self.agent)
        self.assertTrue(vslam_result)

        # Test Manipulation skill compatibility
        manip_result = self.skill_registry.validate_skill_compatibility("manipulation_execute_task", self.agent)
        self.assertTrue(manip_result)

    def test_skill_execution_workflow(self):
        """
        Test a complete skill execution workflow.
        """
        # Execute a sequence of operations
        # 1. Process VSLAM data
        sample_rgb = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        vslam_skill_func = self.skill_registry.get_skill("vslam_process_sensor_data")
        vslam_result = vslam_skill_func(sample_rgb)

        self.assertTrue(vslam_result.success)

        # 2. Get current position from VSLAM
        get_pos_func = self.skill_registry.get_skill("vslam_get_position")
        position = get_pos_func()

        self.assertIsInstance(position, tuple)
        self.assertEqual(len(position), 3)

        # 3. Execute a manipulation task
        manip_goal = ManipulationGoal(
            goal_type=ManipulationType.GRASP,
            target_object="test_object",
            target_position=position,  # Use VSLAM position as target
            force_limit=25.0
        )

        manip_skill_func = self.skill_registry.get_skill("manipulation_execute_task")
        manip_result = manip_skill_func(manip_goal)

        self.assertIsInstance(manip_result, ManipulationResult)


def run_tests():
    """
    Execute all tests and return results.

    Returns:
        Test results from the test suite
    """
    # Create test suite
    test_suite = unittest.TestSuite()

    # Add tests
    test_suite.addTest(unittest.makeSuite(TestVSLAMAgentSkills))
    test_suite.addTest(unittest.makeSuite(TestManipulationAgentSkills))
    test_suite.addTest(unittest.makeSuite(TestAgentPerformance))
    test_suite.addTest(unittest.makeSuite(TestAgentIntegration))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    return result


if __name__ == "__main__":
    print("Running Isaac Sim Agent Skills Test Suite...")
    print("=" * 50)

    # Run tests
    test_results = run_tests()

    # Print summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print(f"Tests run: {test_results.testsRun}")
    print(f"Failures: {len(test_results.failures)}")
    print(f"Errors: {len(test_results.errors)}")
    print(f"Success rate: {((test_results.testsRun - len(test_results.failures) - len(test_results.errors)) / test_results.testsRun * 100):.2f}%")

    # Determine overall success
    overall_success = len(test_results.failures) == 0 and len(test_results.errors) == 0
    print(f"Overall result: {'PASS' if overall_success else 'FAIL'}")

    # Exit with appropriate code
    exit(0 if overall_success else 1)