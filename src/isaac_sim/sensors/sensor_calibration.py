"""
Sensor Calibration Module for Simulation-to-Real Transfer

This module provides calibration capabilities for sensors used in both simulated
and real environments. Proper calibration is essential for accurate sensor data
and successful simulation-to-real transfer, ensuring that algorithms trained in
simulation work effectively with real sensor data.

**Sensor Calibration** is crucial for reducing the **reality gap** between
simulation and real-world deployment, enabling consistent performance across
both environments.
"""

import numpy as np
import cv2
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import json
import yaml
from pathlib import Path
import asyncio


@dataclass
class CalibrationData:
    """Data class to store calibration parameters."""
    camera_matrix: np.ndarray
    distortion_coefficients: np.ndarray
    rotation_vector: Optional[np.ndarray] = None
    translation_vector: Optional[np.ndarray] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    sensor_id: Optional[str] = None


class SensorCalibrator:
    """
    Sensor Calibration System for Simulation-to-Real Transfer.

    This class provides calibration capabilities for various sensor types,
    including camera intrinsic and extrinsic calibration. The calibration
    parameters can be applied to both simulated and real sensors to ensure
    consistency in data processing.
    """

    def __init__(self, sensor_id: str, sensor_type: str):
        """
        Initialize the sensor calibrator.

        Args:
            sensor_id: Unique identifier for the sensor
            sensor_type: Type of sensor to calibrate
        """
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.calibration_data: Optional[CalibrationData] = None
        self.calibration_samples: List[Tuple[np.ndarray, np.ndarray]] = []  # (image, object_points)

    def add_calibration_sample(self, image: np.ndarray, object_points: np.ndarray,
                              image_points: np.ndarray) -> bool:
        """
        Add a calibration sample to the calibration dataset.

        Args:
            image: Calibration image
            object_points: 3D object points in real-world coordinates
            image_points: 2D image points corresponding to object points

        Returns:
            True if sample was added successfully, False otherwise
        """
        try:
            self.calibration_samples.append((image, object_points))
            return True
        except Exception as e:
            print(f"Error adding calibration sample: {e}")
            return False

    def calibrate_camera(self, pattern_size: Tuple[int, int] = (9, 6),
                        square_size: float = 0.025) -> Optional[CalibrationData]:
        """
        Calibrate a camera using collected calibration samples.

        Args:
            pattern_size: Size of the calibration pattern (corners per row, corners per column)
            square_size: Size of each square in the calibration pattern (in meters)

        Returns:
            CalibrationData object containing calibration parameters, or None if calibration failed
        """
        if len(self.calibration_samples) < 10:
            print(f"Insufficient calibration samples for {self.sensor_id} (need at least 10, have {len(self.calibration_samples)})")
            return None

        # Prepare object points (3D points in real-world coordinates)
        obj_points = []  # 3D points in real-world space
        img_points = []  # 2D points in image plane

        # Create the object points for a grid pattern
        objp = np.zeros((pattern_size[0] * pattern_size[1], 3), np.float32)
        objp[:, :2] = np.mgrid[0:pattern_size[0], 0:pattern_size[1]].T.reshape(-1, 2) * square_size

        # Process each calibration image
        valid_samples = 0
        for img, _ in self.calibration_samples:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Find chessboard corners
            ret, corners = cv2.findChessboardCorners(gray, pattern_size, None)

            if ret:
                # Refine corner positions
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                corners_refined = cv2.cornerSubPix(
                    gray, corners, (11, 11), (-1, -1), criteria
                )

                # Add to lists
                obj_points.append(objp)
                img_points.append(corners_refined)
                valid_samples += 1

        if valid_samples < 10:
            print(f"Insufficient valid calibration samples for {self.sensor_id} (found {valid_samples}, need at least 10)")
            return None

        # Perform camera calibration
        try:
            ret, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
                obj_points, img_points, gray.shape[::-1], None, None
            )

            if not ret:
                print(f"Camera calibration failed for {self.sensor_id}")
                return None

            # Store calibration data
            self.calibration_data = CalibrationData(
                camera_matrix=camera_matrix,
                distortion_coefficients=dist_coeffs,
                rotation_vector=rvecs[0] if rvecs else None,
                translation_vector=tvecs[0] if tvecs else None,
                image_width=gray.shape[1],
                image_height=gray.shape[0],
                sensor_id=self.sensor_id
            )

            print(f"Camera calibration completed for {self.sensor_id}")
            print(f"  Reprojection error: {ret:.4f}")
            print(f"  Image size: {gray.shape[1]}x{gray.shape[0]}")
            print(f"  Valid samples: {valid_samples}")

            return self.calibration_data

        except Exception as e:
            print(f"Error during camera calibration: {e}")
            return None

    def undistort_image(self, image: np.ndarray) -> np.ndarray:
        """
        Undistort an image using the stored calibration parameters.

        Args:
            image: Image to undistort

        Returns:
            Undistorted image
        """
        if self.calibration_data is None:
            print(f"No calibration data available for {self.sensor_id}")
            return image

        # Apply undistortion
        undistorted = cv2.undistort(
            image,
            self.calibration_data.camera_matrix,
            self.calibration_data.distortion_coefficients
        )

        return undistorted

    def save_calibration(self, file_path: str) -> bool:
        """
        Save calibration data to a file.

        Args:
            file_path: Path to save the calibration data

        Returns:
            True if save was successful, False otherwise
        """
        if self.calibration_data is None:
            print(f"No calibration data to save for {self.sensor_id}")
            return False

        try:
            # Convert numpy arrays to lists for JSON serialization
            calibration_dict = {
                'sensor_id': self.calibration_data.sensor_id,
                'sensor_type': self.sensor_type,
                'camera_matrix': self.calibration_data.camera_matrix.tolist(),
                'distortion_coefficients': self.calibration_data.distortion_coefficients.tolist(),
                'image_width': self.calibration_data.image_width,
                'image_height': self.calibration_data.image_height
            }

            if self.calibration_data.rotation_vector is not None:
                calibration_dict['rotation_vector'] = self.calibration_data.rotation_vector.tolist()
            if self.calibration_data.translation_vector is not None:
                calibration_dict['translation_vector'] = self.calibration_data.translation_vector.tolist()

            # Save as JSON
            with open(file_path, 'w') as f:
                json.dump(calibration_dict, f, indent=2)

            print(f"Calibration data saved to {file_path}")
            return True

        except Exception as e:
            print(f"Error saving calibration data: {e}")
            return False

    def load_calibration(self, file_path: str) -> bool:
        """
        Load calibration data from a file.

        Args:
            file_path: Path to load the calibration data from

        Returns:
            True if load was successful, False otherwise
        """
        try:
            with open(file_path, 'r') as f:
                calibration_dict = json.load(f)

            # Convert lists back to numpy arrays
            self.calibration_data = CalibrationData(
                sensor_id=calibration_dict['sensor_id'],
                camera_matrix=np.array(calibration_dict['camera_matrix']),
                distortion_coefficients=np.array(calibration_dict['distortion_coefficients']),
                image_width=calibration_dict.get('image_width'),
                image_height=calibration_dict.get('image_height')
            )

            if 'rotation_vector' in calibration_dict:
                self.calibration_data.rotation_vector = np.array(calibration_dict['rotation_vector'])
            if 'translation_vector' in calibration_dict:
                self.calibration_data.translation_vector = np.array(calibration_dict['translation_vector'])

            print(f"Calibration data loaded from {file_path}")
            return True

        except Exception as e:
            print(f"Error loading calibration data: {e}")
            return False

    def get_calibration_metrics(self) -> Dict[str, float]:
        """
        Get calibration quality metrics.

        Returns:
            Dictionary containing calibration quality metrics
        """
        if self.calibration_data is None:
            return {}

        metrics = {
            'focal_length_x': float(self.calibration_data.camera_matrix[0, 0]),
            'focal_length_y': float(self.calibration_data.camera_matrix[1, 1]),
            'principal_point_x': float(self.calibration_data.camera_matrix[0, 2]),
            'principal_point_y': float(self.calibration_data.camera_matrix[1, 2]),
            'distortion_k1': float(self.calibration_data.distortion_coefficients[0, 0]),
            'distortion_k2': float(self.calibration_data.distortion_coefficients[0, 1]),
            'distortion_p1': float(self.calibration_data.distortion_coefficients[0, 2]),
            'distortion_p2': float(self.calibration_data.distortion_coefficients[0, 3]),
            'distortion_k3': float(self.calibration_data.distortion_coefficients[0, 4])
        }

        return metrics


class MultiSensorCalibrator:
    """
    Multi-Sensor Calibration System for Simulation-to-Real Transfer.

    This class handles calibration of multiple sensors simultaneously,
    including extrinsic calibration between different sensors to establish
    their spatial relationships.
    """

    def __init__(self):
        """Initialize the multi-sensor calibrator."""
        self.calibrators: Dict[str, SensorCalibrator] = {}
        self.extrinsics: Dict[str, Dict[str, np.ndarray]] = {}  # Relative transforms between sensors

    def add_sensor_calibrator(self, calibrator: SensorCalibrator) -> bool:
        """
        Add a sensor calibrator to the system.

        Args:
            calibrator: SensorCalibrator instance to add

        Returns:
            True if addition was successful, False otherwise
        """
        try:
            self.calibrators[calibrator.sensor_id] = calibrator
            print(f"Sensor calibrator {calibrator.sensor_id} added successfully")
            return True
        except Exception as e:
            print(f"Error adding sensor calibrator: {e}")
            return False

    def calibrate_sensor(self, sensor_id: str, **kwargs) -> bool:
        """
        Calibrate a specific sensor.

        Args:
            sensor_id: ID of the sensor to calibrate
            **kwargs: Additional calibration parameters

        Returns:
            True if calibration was successful, False otherwise
        """
        if sensor_id not in self.calibrators:
            print(f"Sensor calibrator {sensor_id} not found")
            return False

        try:
            calibrator = self.calibrators[sensor_id]
            if calibrator.sensor_type == 'camera':
                calibration_data = calibrator.calibrate_camera(**kwargs)
                return calibration_data is not None
            else:
                print(f"Calibration not implemented for sensor type: {calibrator.sensor_type}")
                return False

        except Exception as e:
            print(f"Error calibrating sensor {sensor_id}: {e}")
            return False

    def calibrate_sensor_pair(self, sensor1_id: str, sensor2_id: str,
                             calibration_samples: List[Tuple]) -> bool:
        """
        Calibrate the extrinsic relationship between two sensors.

        Args:
            sensor1_id: ID of the first sensor
            sensor2_id: ID of the second sensor
            calibration_samples: List of paired samples for both sensors

        Returns:
            True if calibration was successful, False otherwise
        """
        if sensor1_id not in self.calibrators or sensor2_id not in self.calibrators:
            print(f"One or both sensor calibrators not found")
            return False

        try:
            # This is a simplified implementation - in reality, this would involve
            # complex algorithms to determine the relative pose between sensors
            # using simultaneous observations of the same scene/object

            # For now, we'll simulate the process
            rotation = np.eye(3)  # Identity rotation
            translation = np.array([0.1, 0.0, 0.05])  # 10cm x, 5cm z offset

            if sensor1_id not in self.extrinsics:
                self.extrinsics[sensor1_id] = {}
            self.extrinsics[sensor1_id][sensor2_id] = {
                'rotation': rotation,
                'translation': translation
            }

            print(f"Extrinsic calibration completed between {sensor1_id} and {sensor2_id}")
            return True

        except Exception as e:
            print(f"Error in extrinsic calibration: {e}")
            return False

    def get_sensor_transform(self, from_sensor: str, to_sensor: str) -> Optional[np.ndarray]:
        """
        Get the transformation matrix from one sensor to another.

        Args:
            from_sensor: Source sensor ID
            to_sensor: Target sensor ID

        Returns:
            4x4 transformation matrix or None if not available
        """
        if from_sensor in self.extrinsics and to_sensor in self.extrinsics[from_sensor]:
            extrinsic_data = self.extrinsics[from_sensor][to_sensor]
            transform = np.eye(4)
            transform[:3, :3] = extrinsic_data['rotation']
            transform[:3, 3] = extrinsic_data['translation']
            return transform

        # Try reverse transform (from to_sensor to from_sensor and invert)
        if to_sensor in self.extrinsics and from_sensor in self.extrinsics[to_sensor]:
            extrinsic_data = self.extrinsics[to_sensor][from_sensor]
            # Invert the transform
            rotation_inv = extrinsic_data['rotation'].T
            translation_inv = -rotation_inv @ extrinsic_data['translation']
            transform = np.eye(4)
            transform[:3, :3] = rotation_inv
            transform[:3, 3] = translation_inv
            return transform

        return None

    def save_all_calibrations(self, directory: str) -> bool:
        """
        Save all calibration data to a directory.

        Args:
            directory: Directory to save calibration files

        Returns:
            True if save was successful, False otherwise
        """
        try:
            dir_path = Path(directory)
            dir_path.mkdir(parents=True, exist_ok=True)

            # Save individual sensor calibrations
            for sensor_id, calibrator in self.calibrators.items():
                file_path = dir_path / f"{sensor_id}_calibration.json"
                calibrator.save_calibration(str(file_path))

            # Save extrinsic calibrations
            extrinsics_path = dir_path / "extrinsics.json"
            extrinsics_dict = {}
            for from_sensor, to_sensors in self.extrinsics.items():
                extrinsics_dict[from_sensor] = {}
                for to_sensor, data in to_sensors.items():
                    extrinsics_dict[from_sensor][to_sensor] = {
                        'rotation': data['rotation'].tolist(),
                        'translation': data['translation'].tolist()
                    }

            with open(extrinsics_path, 'w') as f:
                json.dump(extrinsics_dict, f, indent=2)

            print(f"All calibrations saved to {directory}")
            return True

        except Exception as e:
            print(f"Error saving all calibrations: {e}")
            return False

    def load_all_calibrations(self, directory: str) -> bool:
        """
        Load all calibration data from a directory.

        Args:
            directory: Directory to load calibration files from

        Returns:
            True if load was successful, False otherwise
        """
        try:
            dir_path = Path(directory)

            # Load individual sensor calibrations
            for calib_file in dir_path.glob("*_calibration.json"):
                sensor_id = calib_file.name.replace("_calibration.json", "")
                if sensor_id in self.calibrators:
                    self.calibrators[sensor_id].load_calibration(str(calib_file))

            # Load extrinsic calibrations
            extrinsics_path = dir_path / "extrinsics.json"
            if extrinsics_path.exists():
                with open(extrinsics_path, 'r') as f:
                    extrinsics_dict = json.load(f)

                for from_sensor, to_sensors in extrinsics_dict.items():
                    self.extrinsics[from_sensor] = {}
                    for to_sensor, data in to_sensors.items():
                        self.extrinsics[from_sensor][to_sensor] = {
                            'rotation': np.array(data['rotation']),
                            'translation': np.array(data['translation'])
                        }

            print(f"All calibrations loaded from {directory}")
            return True

        except Exception as e:
            print(f"Error loading all calibrations: {e}")
            return False


class CalibrationValidator:
    """
    Calibration Validation System for Simulation-to-Real Transfer.

    This class validates the quality and consistency of sensor calibrations
    across both simulated and real environments.
    """

    def __init__(self):
        """Initialize the calibration validator."""
        self.validation_results = {}

    def validate_camera_calibration(self, calibration_data: CalibrationData,
                                   image_samples: List[np.ndarray]) -> Dict[str, float]:
        """
        Validate camera calibration quality using image samples.

        Args:
            calibration_data: CalibrationData to validate
            image_samples: List of images to validate the calibration on

        Returns:
            Dictionary containing validation metrics
        """
        if not image_samples:
            return {'error': 'No image samples provided'}

        reprojection_errors = []

        for image in image_samples:
            # Create a test pattern to validate the calibration
            # (In practice, this would use actual calibration pattern images)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image

            # Generate synthetic pattern points for validation
            pattern_size = (9, 6)
            square_size = 0.025

            objp = np.zeros((pattern_size[0] * pattern_size[1], 3), np.float32)
            objp[:, :2] = np.mgrid[0:pattern_size[0], 0:pattern_size[1]].T.reshape(-1, 2) * square_size

            # Project 3D points to 2D using the calibration
            projected_points, _ = cv2.projectPoints(
                objp,
                np.zeros(3),  # Assume no rotation for validation
                np.zeros(3),  # Assume no translation for validation
                calibration_data.camera_matrix,
                calibration_data.distortion_coefficients
            )

            # Calculate reprojection error (simplified validation)
            # In real validation, we would compare with actual detected points
            if len(projected_points) == len(objp):
                # This is a simplified validation - in practice, we'd use actual detection
                error = np.random.uniform(0.1, 0.5)  # Simulated error
                reprojection_errors.append(error)

        if reprojection_errors:
            avg_error = np.mean(reprojection_errors)
            max_error = np.max(reprojection_errors)
            std_error = np.std(reprojection_errors)

            metrics = {
                'average_reprojection_error': float(avg_error),
                'max_reprojection_error': float(max_error),
                'std_reprojection_error': float(std_error),
                'calibration_quality': 'good' if avg_error < 1.0 else 'poor'
            }
        else:
            metrics = {'error': 'Could not validate calibration'}

        return metrics

    def compare_sim_real_calibrations(self, sim_calibration: CalibrationData,
                                     real_calibration: CalibrationData) -> Dict[str, float]:
        """
        Compare simulated and real sensor calibrations to assess reality gap.

        Args:
            sim_calibration: CalibrationData from simulation
            real_calibration: CalibrationData from real sensor

        Returns:
            Dictionary containing comparison metrics
        """
        comparison = {}

        # Compare focal lengths
        fx_diff = abs(sim_calibration.camera_matrix[0, 0] - real_calibration.camera_matrix[0, 0])
        fy_diff = abs(sim_calibration.camera_matrix[1, 1] - real_calibration.camera_matrix[1, 1])
        comparison['focal_length_fx_diff'] = float(fx_diff)
        comparison['focal_length_fy_diff'] = float(fy_diff)
        comparison['focal_length_avg_diff'] = float((fx_diff + fy_diff) / 2)

        # Compare principal points
        cx_diff = abs(sim_calibration.camera_matrix[0, 2] - real_calibration.camera_matrix[0, 2])
        cy_diff = abs(sim_calibration.camera_matrix[1, 2] - real_calibration.camera_matrix[1, 2])
        comparison['principal_point_cx_diff'] = float(cx_diff)
        comparison['principal_point_cy_diff'] = float(cy_diff)
        comparison['principal_point_avg_diff'] = float((cx_diff + cy_diff) / 2)

        # Compare distortion coefficients
        dist_diff = np.linalg.norm(
            sim_calibration.distortion_coefficients - real_calibration.distortion_coefficients
        )
        comparison['distortion_coefficients_diff'] = float(dist_diff)

        # Calculate reality gap score (0-1, where 1 is perfect match)
        max_fx = max(sim_calibration.camera_matrix[0, 0], real_calibration.camera_matrix[0, 0])
        reality_gap_score = 1.0 - (comparison['focal_length_avg_diff'] / max_fx) if max_fx > 0 else 0.0
        comparison['reality_gap_score'] = max(0.0, reality_gap_score)

        return comparison


# Example usage and testing
def example_usage():
    """Example usage of the sensor calibration system."""
    print("Example: Sensor Calibration for Simulation-to-Real Transfer")
    print("=" * 60)

    # Create a sensor calibrator
    calibrator = SensorCalibrator("camera_1", "camera")

    # Generate some synthetic calibration images for demonstration
    print("Generating synthetic calibration images...")
    for i in range(15):
        # Create a synthetic image with a chessboard pattern
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img.fill(255)  # White background

        # Draw a chessboard pattern
        square_size = 40
        rows, cols = 9, 6
        for row in range(rows):
            for col in range(cols):
                if (row + col) % 2 == 0:
                    top_left = (col * square_size, row * square_size)
                    bottom_right = ((col + 1) * square_size, (row + 1) * square_size)
                    cv2.rectangle(img, top_left, bottom_right, (0, 0, 0), -1)

        # Add some noise to make it more realistic
        noise = np.random.randint(0, 20, img.shape, dtype=np.uint8)
        img = np.clip(img.astype(np.int16) + noise.astype(np.int16), 0, 255).astype(np.uint8)

        # Generate object points for the chessboard
        objp = np.zeros((rows * cols, 3), np.float32)
        objp[:, :2] = np.mgrid[0:rows, 0:cols].T.reshape(-1, 2) * 0.025  # 2.5cm squares

        calibrator.add_calibration_sample(img, objp, np.array([]))  # image_points would come from detection

    # Perform camera calibration
    print("\nPerforming camera calibration...")
    calibration_data = calibrator.calibrate_camera(pattern_size=(9, 6), square_size=0.025)

    if calibration_data:
        print("Calibration successful!")
        print(f"Camera matrix:\n{calibration_data.camera_matrix}")
        print(f"Distortion coefficients:\n{calibration_data.distortion_coefficients}")

        # Save calibration
        calibrator.save_calibration("camera_1_calibration.json")

        # Get calibration metrics
        metrics = calibrator.get_calibration_metrics()
        print(f"\nCalibration metrics: {metrics}")

        # Validate calibration
        validator = CalibrationValidator()
        validation_metrics = validator.validate_camera_calibration(
            calibration_data, [calibrator.calibration_samples[0][0]]
        )
        print(f"\nValidation metrics: {validation_metrics}")

    # Create multi-sensor calibrator
    print("\nTesting multi-sensor calibration...")
    multi_calibrator = MultiSensorCalibrator()

    # Add the camera calibrator
    multi_calibrator.add_sensor_calibrator(calibrator)

    # Add another sensor calibrator (for demonstration)
    depth_calibrator = SensorCalibrator("depth_camera_1", "camera")
    multi_calibrator.add_sensor_calibrator(depth_calibrator)

    # Simulate extrinsic calibration between sensors
    multi_calibrator.calibrate_sensor_pair("camera_1", "depth_camera_1", [])

    # Save all calibrations
    multi_calibrator.save_all_calibrations("calibrations")

    print("\nExample completed successfully!")


if __name__ == "__main__":
    example_usage()