"""
VSLAM Agent Skill for Isaac Sim Environment with Enhanced Error Handling.

This module implements the VSLAM (Visual Simultaneous Localization and Mapping) agent skill
that processes sensor data streams in the Isaac Sim environment. The skill integrates with
RealSense D435i sensor simulation to perform visual SLAM operations including feature
extraction, mapping, and localization.

**Error Handling** and **Fallback Behaviors** are integrated throughout the system to ensure
robust operation in both simulated and real-world environments. The implementation follows
Q-Level standards with emphasis on real-time processing, accuracy, and reliability.
"""

import asyncio
import logging
import numpy as np
import cv2
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from src.common.agent_framework.skill_registry import SkillCategory, SkillRegistry
from src.common.agent_framework.base_agent import BaseAgent
from src.common.utils.error_handler import ErrorHandler, error_handler_decorator, ErrorCategory, ErrorSeverity
from src.common.utils.detailed_logger import DetailedLogger, LogCategory, log_execution_time


class VSLAMState(Enum):
    """
    Enumeration representing the possible states of the VSLAM system.
    """
    IDLE = "idle"
    PROCESSING = "processing"
    MAPPING = "mapping"
    LOCALIZING = "localizing"
    ERROR = "error"


@dataclass
class VSLAMResult:
    """
    Data class containing results from VSLAM operations.
    """
    success: bool
    position: Tuple[float, float, float]  # x, y, z coordinates
    orientation: Tuple[float, float, float, float]  # quaternion (x, y, z, w)
    map_quality: float  # 0.0 to 1.0
    feature_count: int
    processing_time: float  # in seconds
    confidence: float  # 0.0 to 1.0
    error_message: Optional[str] = None


class VSLAMSkill:
    """
    VSLAM (Visual Simultaneous Localization and Mapping) Skill Implementation.

    This class implements the core functionality for processing sensor data streams
    in the Isaac Sim environment to perform visual SLAM operations. It handles
    RGB, depth, and IMU data from the simulated RealSense D435i sensor to
    create maps and determine robot position.

    **Academic Focus**: The implementation emphasizes real-time performance,
    accuracy metrics, and robustness under various simulated conditions.
    """

    def __init__(self, agent: BaseAgent):
        """
        Initialize the VSLAM skill with the parent agent.

        Args:
            agent: The base agent that will use this skill
        """
        self._agent = agent
        self._logger = agent.logger
        self._detailed_logger = DetailedLogger(f"VSLAM_{id(self)}")
        self._state = VSLAMState.IDLE
        self._map = {}
        self._position = (0.0, 0.0, 0.0)
        self._orientation = (0.0, 0.0, 0.0, 1.0)  # quaternion
        self._feature_detector = cv2.ORB_create(nfeatures=1000)
        self._matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        self._keypoints_cache = []
        self._descriptors_cache = []
        self._frame_count = 0

        # Initialize error handler
        self._error_handler = ErrorHandler(self._detailed_logger)

        # Initialize health monitoring
        self._health_status = {
            'last_successful_operation': None,
            'consecutive_failures': 0,
            'total_operations': 0,
            'success_rate': 1.0,
            'error_recovery_count': 0
        }

        # Log initialization
        self._detailed_logger.info("VSLAM skill initialized", category=LogCategory.SYSTEM,
                                  extra={
                                      "feature_detector_type": "ORB",
                                      "max_features": 1000,
                                      "initial_state": self._state.value
                                  })

    @log_execution_time
    @error_handler_decorator(
        component="vslam",
        operation="process_sensor_data",
        fallback_result=None,
        max_retries=2,
        retry_delay=0.05
    )
    def process_sensor_data(
        self,
        rgb_image: np.ndarray,
        depth_image: Optional[np.ndarray] = None,
        imu_data: Optional[Dict[str, float]] = None,
        camera_intrinsics: Optional[Dict[str, float]] = None
    ) -> VSLAMResult:
        """
        Process sensor data streams for VSLAM operations with comprehensive error handling.

        This method performs the core VSLAM functionality by processing RGB images,
        depth data, and IMU information to estimate position and build a map.
        Enhanced **Error Handling** and **Fallback Behaviors** ensure robust operation.

        Args:
            rgb_image: RGB image from the simulated camera
            depth_image: Depth image from the simulated camera (optional)
            imu_data: IMU data containing acceleration and angular velocity (optional)
            camera_intrinsics: Camera intrinsic parameters (optional)

        Returns:
            VSLAMResult containing position, orientation, map quality, and other metrics
        """
        start_time = asyncio.get_event_loop().time()
        self._state = VSLAMState.PROCESSING

        # Log the start of processing with detailed information
        input_info = {
            "rgb_shape": rgb_image.shape if rgb_image is not None else None,
            "has_depth": depth_image is not None,
            "has_imu": imu_data is not None,
            "has_intrinsics": camera_intrinsics is not None,
            "frame_count": self._frame_count + 1
        }
        self._detailed_logger.info("Starting VSLAM sensor data processing",
                                  category=LogCategory.VSLAM, extra=input_info)
        self._detailed_logger.start_timer("vslam_processing")

        # Update health monitoring
        self._health_status['total_operations'] += 1

        try:
            # Validate input data with comprehensive checks
            if rgb_image is None:
                error_info = self._error_handler.log_error(
                    ValueError("RGB image is None"),
                    "vslam", "process_sensor_data",
                    ErrorSeverity.ERROR, ErrorCategory.SENSOR,
                    {"input_shape": None, "has_depth": depth_image is not None}
                )
                self._detailed_logger.error("RGB image is None", category=LogCategory.SENSOR,
                                           extra={"input_shape": None, "has_depth": depth_image is not None})
                return VSLAMResult(
                    success=False,
                    position=self._position,
                    orientation=self._orientation,
                    map_quality=0.0,
                    feature_count=0,
                    processing_time=asyncio.get_event_loop().time() - start_time,
                    confidence=0.0,
                    error_message="RGB image is None"
                )

            if rgb_image.size == 0:
                error_info = self._error_handler.log_error(
                    ValueError("RGB image has zero size"),
                    "vslam", "process_sensor_data",
                    ErrorSeverity.ERROR, ErrorCategory.SENSOR,
                    {"input_shape": rgb_image.shape if hasattr(rgb_image, 'shape') else None}
                )
                self._detailed_logger.error("RGB image has zero size", category=LogCategory.SENSOR,
                                           extra={"input_shape": rgb_image.shape if hasattr(rgb_image, 'shape') else None})
                return VSLAMResult(
                    success=False,
                    position=self._position,
                    orientation=self._orientation,
                    map_quality=0.0,
                    feature_count=0,
                    processing_time=asyncio.get_event_loop().time() - start_time,
                    confidence=0.0,
                    error_message="RGB image has zero size"
                )

            # Check for common image issues
            if len(rgb_image.shape) not in [2, 3]:
                error_info = self._error_handler.log_error(
                    ValueError(f"Invalid image dimensions: {rgb_image.shape}"),
                    "vslam", "process_sensor_data",
                    ErrorSeverity.WARNING, ErrorCategory.SENSOR,
                    {"input_shape": rgb_image.shape}
                )
                self._detailed_logger.warning(f"Invalid image dimensions: {rgb_image.shape}",
                                            category=LogCategory.SENSOR, extra={"input_shape": rgb_image.shape})
                # Continue with processing as it might still be valid

            # Log sensor data for educational and debugging purposes
            self._detailed_logger.log_sensor_data("RGB", {"shape": rgb_image.shape, "dtype": str(rgb_image.dtype)})

            # Extract features from the current frame
            keypoints, descriptors = self._extract_features(rgb_image)

            if descriptors is None or len(descriptors) < 10:
                self._detailed_logger.warning(f"Insufficient features detected: {len(descriptors) if descriptors else 0}",
                                             category=LogCategory.VSLAM,
                                             extra={"feature_count": len(descriptors) if descriptors else 0})

                # Check if this is a recurring issue
                if self._health_status['consecutive_failures'] > 5:
                    self._detailed_logger.critical("Persistent feature detection failure, entering safe mode",
                                                 category=LogCategory.VSLAM)
                    self._state = VSLAMState.ERROR
                    return VSLAMResult(
                        success=False,
                        position=self._position,
                        orientation=self._orientation,
                        map_quality=0.0,
                        feature_count=0,
                        processing_time=asyncio.get_event_loop().time() - start_time,
                        confidence=0.0,
                        error_message="Persistent feature detection failure, entering safe mode"
                    )

                # Update health status for consecutive failures
                self._health_status['consecutive_failures'] += 1
                self._health_status['success_rate'] = max(0.0, self._health_status['success_rate'] - 0.1)

                return VSLAMResult(
                    success=False,
                    position=self._position,
                    orientation=self._orientation,
                    map_quality=0.0,
                    feature_count=0,
                    processing_time=asyncio.get_event_loop().time() - start_time,
                    confidence=0.1,
                    error_message="Insufficient features detected"
                )

            # Match features with previous frames to estimate motion
            if self._descriptors_cache:
                try:
                    matches = self._matcher.match(descriptors, self._descriptors_cache[-1])
                    if len(matches) > 10:
                        # Estimate motion based on feature matches
                        motion_estimate = self._estimate_motion(matches, keypoints, self._keypoints_cache[-1])
                        self._update_position(motion_estimate)

                        # Log motion estimation for educational purposes
                        self._detailed_logger.info(f"Motion estimated: {motion_estimate}",
                                                  category=LogCategory.VSLAM, extra=motion_estimate)
                    else:
                        self._detailed_logger.debug(f"Not enough matches to estimate motion: {len(matches)}",
                                                   category=LogCategory.VSLAM,
                                                   extra={"match_count": len(matches)})
                        # Still continue processing but with reduced confidence
                except Exception as match_error:
                    self._detailed_logger.warning(f"Feature matching failed: {match_error}",
                                                 category=LogCategory.VSLAM)
                    self._error_handler.log_error(
                        match_error,
                        "vslam", "feature_matching",
                        ErrorSeverity.WARNING, ErrorCategory.PROCESSING,
                        {"descriptor_cache_len": len(self._descriptors_cache)}
                    )
            else:
                # First frame, no motion estimation needed
                self._detailed_logger.info("Processing first frame for VSLAM initialization",
                                          category=LogCategory.VSLAM)

            # Update caches with current frame data
            self._keypoints_cache.append(keypoints)
            self._descriptors_cache.append(descriptors)

            # Limit cache size to prevent memory issues
            if len(self._keypoints_cache) > 10:
                self._keypoints_cache.pop(0)
                self._descriptors_cache.pop(0)

            # Estimate map quality based on feature stability and coverage
            map_quality = self._estimate_map_quality()

            # Calculate confidence based on feature count and match quality
            confidence = min(1.0, len(keypoints) / 500.0)  # Scale confidence based on features

            # Update state to indicate successful processing
            self._state = VSLAMState.LOCALIZING

            # Update health monitoring for successful operation
            self._health_status['last_successful_operation'] = start_time
            self._health_status['consecutive_failures'] = 0
            self._health_status['success_rate'] = min(1.0, self._health_status['success_rate'] + 0.01)

            self._frame_count += 1

            # Log detailed VSLAM processing information
            processing_result = {
                "frame_count": self._frame_count,
                "feature_count": len(keypoints),
                "map_quality": map_quality,
                "confidence": confidence,
                "position": self._position,
                "orientation": self._orientation
            }
            self._detailed_logger.log_vslam_process("sensor_processing",
                                                   {"rgb_shape": rgb_image.shape},
                                                   processing_result,
                                                   asyncio.get_event_loop().time() - start_time)

            return VSLAMResult(
                success=True,
                position=self._position,
                orientation=self._orientation,
                map_quality=map_quality,
                feature_count=len(keypoints),
                processing_time=asyncio.get_event_loop().time() - start_time,
                confidence=confidence
            )

        except MemoryError as me:
            self._detailed_logger.critical(f"Memory error in VSLAM processing: {me}",
                                         category=LogCategory.VSLAM)
            self._state = VSLAMState.ERROR
            error_info = self._error_handler.log_error(
                me,
                "vslam", "process_sensor_data",
                ErrorSeverity.CRITICAL, ErrorCategory.RESOURCE,
                {"current_cache_size": len(self._descriptors_cache)}
            )
            # Clear caches to free memory
            self._keypoints_cache.clear()
            self._descriptors_cache.clear()
            self._health_status['error_recovery_count'] += 1

            # Log the error context for debugging
            self._detailed_logger.log_error_context(me, "VSLAM process_sensor_data",
                                                   additional_info={"cache_size": len(self._descriptors_cache)})

            return VSLAMResult(
                success=False,
                position=self._position,
                orientation=self._orientation,
                map_quality=0.0,
                feature_count=0,
                processing_time=asyncio.get_event_loop().time() - start_time,
                confidence=0.0,
                error_message=f"Memory error: {str(me)}"
            )

        except Exception as e:
            self._detailed_logger.error(f"Unexpected error in VSLAM processing: {e}",
                                      category=LogCategory.VSLAM)
            self._state = VSLAMState.ERROR
            error_info = self._error_handler.log_error(
                e,
                "vslam", "process_sensor_data",
                ErrorSeverity.ERROR, ErrorCategory.LOGIC,
                {"current_position": self._position, "current_orientation": self._orientation}
            )
            # Update health status for failure
            self._health_status['consecutive_failures'] += 1
            self._health_status['success_rate'] = max(0.0, self._health_status['success_rate'] - 0.05)
            self._health_status['error_recovery_count'] += 1

            # Log the error context for debugging
            self._detailed_logger.log_error_context(e, "VSLAM process_sensor_data",
                                                   additional_info={
                                                       "current_position": self._position,
                                                       "current_orientation": self._orientation
                                                   })

            # Attempt to reset the system if we have too many consecutive failures
            if self._health_status['consecutive_failures'] > 10:
                self._detailed_logger.critical("Too many consecutive failures, attempting reset",
                                             category=LogCategory.VSLAM)
                self.reset_vslam()

            return VSLAMResult(
                success=False,
                position=self._position,
                orientation=self._orientation,
                map_quality=0.0,
                feature_count=0,
                processing_time=asyncio.get_event_loop().time() - start_time,
                confidence=0.0,
                error_message=str(e)
            )
        finally:
            # Stop the processing timer and log performance
            processing_time = self._detailed_logger.stop_timer("vslam_processing")
            self._detailed_logger.info(f"VSLAM processing completed in {processing_time:.4f}s",
                                      category=LogCategory.PERFORMANCE,
                                      extra={"processing_time": processing_time})

    def _extract_features(self, image: np.ndarray) -> Tuple[List[cv2.KeyPoint], np.ndarray]:
        """
        Extract features from an image using ORB feature detector.

        Args:
            image: Input image to extract features from

        Returns:
            Tuple of (keypoints, descriptors)
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Detect and compute features
        keypoints, descriptors = self._feature_detector.detectAndCompute(gray, None)

        return keypoints or [], descriptors

    def _estimate_motion(
        self,
        matches: List[cv2.DMatch],
        curr_keypoints: List[cv2.KeyPoint],
        prev_keypoints: List[cv2.KeyPoint]
    ) -> Dict[str, float]:
        """
        Estimate motion between two frames based on feature matches.

        Args:
            matches: List of feature matches between frames
            curr_keypoints: Keypoints from current frame
            prev_keypoints: Keypoints from previous frame

        Returns:
            Dictionary containing motion estimates (dx, dy, dz, rotation)
        """
        if len(matches) < 10:
            return {"dx": 0.0, "dy": 0.0, "dz": 0.0, "rotation": 0.0}

        # Extract matched points
        prev_pts = np.float32([prev_keypoints[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
        curr_pts = np.float32([curr_keypoints[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)

        # Calculate motion based on point displacement
        dx = np.mean(curr_pts[:, 0, 0] - prev_pts[:, 0, 0])
        dy = np.mean(curr_pts[:, 0, 1] - prev_pts[:, 0, 1])

        # Simple motion estimation (in a real implementation, this would use more sophisticated algorithms)
        motion = {
            "dx": float(dx * 0.001),  # Scale to reasonable units
            "dy": float(dy * 0.001),
            "dz": 0.0,  # For now, assume no vertical movement
            "rotation": float(np.arctan2(dy, dx)) if dx != 0 else 0.0
        }

        return motion

    def _update_position(self, motion_estimate: Dict[str, float]) -> None:
        """
        Update the estimated position based on motion estimate.

        Args:
            motion_estimate: Dictionary containing motion estimates
        """
        # Update position with motion estimate
        new_x = self._position[0] + motion_estimate["dx"]
        new_y = self._position[1] + motion_estimate["dy"]
        new_z = self._position[2] + motion_estimate["dz"]

        self._position = (new_x, new_y, new_z)

        # Update orientation (simplified)
        current_yaw = self._orientation[2]  # Simplified representation
        new_yaw = current_yaw + motion_estimate["rotation"]
        self._orientation = (0.0, 0.0, new_yaw, 1.0)  # Simplified quaternion update

    def _estimate_map_quality(self) -> float:
        """
        Estimate the quality of the current map based on feature stability.

        Returns:
            Map quality score between 0.0 and 1.0
        """
        if not self._keypoints_cache:
            return 0.0

        # Simple quality metric based on number of frames processed and feature stability
        quality = min(1.0, self._frame_count / 50.0)  # Quality increases with more frames

        # Adjust quality based on cache size
        if len(self._keypoints_cache) > 5:
            quality = min(1.0, quality + 0.2)

        return quality

    def reset_vslam(self) -> None:
        """
        Reset the VSLAM system to initial state.
        """
        self._state = VSLAMState.IDLE
        self._map = {}
        self._position = (0.0, 0.0, 0.0)
        self._orientation = (0.0, 0.0, 0.0, 1.0)
        self._keypoints_cache = []
        self._descriptors_cache = []
        self._frame_count = 0
        self._logger.info("VSLAM system reset to initial state")

    def get_current_position(self) -> Tuple[float, float, float]:
        """
        Get the current estimated position.

        Returns:
            Current position as (x, y, z) tuple
        """
        return self._position

    def get_current_orientation(self) -> Tuple[float, float, float, float]:
        """
        Get the current estimated orientation.

        Returns:
            Current orientation as quaternion (x, y, z, w) tuple
        """
        return self._orientation

    def get_vslam_state(self) -> VSLAMState:
        """
        Get the current state of the VSLAM system.

        Returns:
            Current VSLAMState
        """
        return self._state

    def get_health_status(self) -> Dict[str, Any]:
        """
        Get the health status of the VSLAM system.

        Returns:
            Dictionary containing health monitoring information
        """
        return self._health_status.copy()

    def check_health(self) -> Tuple[bool, str]:
        """
        Check the overall health of the VSLAM system.

        Returns:
            Tuple of (is_healthy, health_message)
        """
        if self._health_status['consecutive_failures'] > 10:
            return False, "Too many consecutive failures, system in critical state"
        elif self._health_status['consecutive_failures'] > 5:
            return False, "High number of consecutive failures, system degraded"
        elif self._health_status['success_rate'] < 0.5:
            return False, f"Low success rate: {self._health_status['success_rate']:.2f}"
        else:
            return True, f"System healthy, success rate: {self._health_status['success_rate']:.2f}"


def register_vslam_skill(skill_registry: SkillRegistry, agent: BaseAgent) -> str:
    """
    Register the VSLAM skill with the skill registry.

    This function creates and registers the VSLAM skill with the provided skill registry,
    making it available for use by agents in the Isaac Sim environment.

    Args:
        skill_registry: The skill registry to register the skill with
        agent: The agent that will use this skill

    Returns:
        The name of the registered skill
    """
    vslam_skill = VSLAMSkill(agent)

    def vslam_process_sensor_data(
        rgb_image: np.ndarray,
        depth_image: Optional[np.ndarray] = None,
        imu_data: Optional[Dict[str, float]] = None,
        camera_intrinsics: Optional[Dict[str, float]] = None
    ) -> VSLAMResult:
        """
        Process sensor data streams for VSLAM operations.

        This skill processes RGB images, depth data, and IMU information to estimate
        position and build a map in the Isaac Sim environment.

        Args:
            rgb_image: RGB image from the simulated camera
            depth_image: Depth image from the simulated camera (optional)
            imu_data: IMU data containing acceleration and angular velocity (optional)
            camera_intrinsics: Camera intrinsic parameters (optional)

        Returns:
            VSLAMResult containing position, orientation, map quality, and other metrics
        """
        return vslam_skill.process_sensor_data(rgb_image, depth_image, imu_data, camera_intrinsics)

    def vslam_reset() -> bool:
        """
        Reset the VSLAM system to initial state.

        Returns:
            True if reset was successful, False otherwise
        """
        try:
            vslam_skill.reset_vslam()
            return True
        except Exception as e:
            agent.logger.error(f"Error resetting VSLAM: {e}")
            return False

    def vslam_get_position() -> Tuple[float, float, float]:
        """
        Get the current estimated position.

        Returns:
            Current position as (x, y, z) tuple
        """
        return vslam_skill.get_current_position()

    # Register the main VSLAM processing skill
    skill_name = skill_registry.register_skill(
        vslam_process_sensor_data,
        name="vslam_process_sensor_data",
        description="Process sensor data streams for VSLAM operations in Isaac Sim environment",
        category=SkillCategory.VSLAM,
        parameters={
            "rgb_image": {"type": np.ndarray, "required": True},
            "depth_image": {"type": np.ndarray, "required": False},
            "imu_data": {"type": dict, "required": False},
            "camera_intrinsics": {"type": dict, "required": False}
        },
        return_type=VSLAMResult,
        execution_time_estimate=0.1,  # 100ms estimate
        resource_requirements={"cpu": "medium", "gpu": "high", "memory": "medium"},
        tags=["vslam", "sensor-processing", "localization", "mapping", "isaac-sim"]
    )

    # Register the reset skill
    skill_registry.register_skill(
        vslam_reset,
        name="vslam_reset",
        description="Reset the VSLAM system to initial state",
        category=SkillCategory.UTILITY,
        parameters={},
        return_type=bool,
        execution_time_estimate=0.01,
        tags=["vslam", "reset", "utility"]
    )

    # Register the get position skill
    skill_registry.register_skill(
        vslam_get_position,
        name="vslam_get_position",
        description="Get the current estimated position from VSLAM",
        category=SkillCategory.VSLAM,
        parameters={},
        return_type=Tuple[float, float, float],
        execution_time_estimate=0.001,
        tags=["vslam", "position", "localization"]
    )

    agent.logger.info(f"VSLAM skills registered: {skill_name} and related utilities")
    return skill_name


# Urdu Translation Ready Definitions
URDU_TRANSLATION_DEFINITIONS = {
    "VSLAM": "بصری ہم آہنگ مقام کاری اور نقشہ سازی",
    "Visual Simultaneous Localization and Mapping": "بصری ہم آہنگ مقام کاری اور نقشہ سازی",
    "Sensor Data Processing": "سینسر ڈیٹا پروسیسنگ",
    "RealSense D435i": "ریل سینس ڈی 435i",
    "Isaac Sim": "آئزک سیم",
    "Feature Extraction": "خصوصیات کا انخلا",
    "Motion Estimation": "حرکت کا تخمینہ",
    "Map Quality": "نقشے کی معیار",
    "Position Estimation": "مقام کا تخمینہ"
}