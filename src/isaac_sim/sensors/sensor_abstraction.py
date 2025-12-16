"""
Sensor Abstraction Layer for Simulation-to-Real Transfer

This module implements a sensor abstraction layer that allows seamless transfer
between simulated sensors in Isaac Sim and real sensors in deployment scenarios.
The abstraction provides a unified interface for accessing sensor data regardless
of whether it comes from simulation or real hardware.

**Sensor Abstraction** is critical for **simulation-to-real transfer** as it
enables the same algorithms and code to operate on both simulated and real sensor
data, reducing the reality gap between simulation and deployment.
"""

import asyncio
import time
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass
from enum import Enum
import numpy as np
import cv2


class SensorType(Enum):
    """Enumeration of supported sensor types."""
    RGB_CAMERA = "rgb_camera"
    DEPTH_CAMERA = "depth_camera"
    IMU = "imu"
    LIDAR = "lidar"
    REALSENSE_D435I = "realsense_d435i"
    GENERIC_CAMERA = "generic_camera"


@dataclass
class SensorData:
    """Data class to hold sensor data with metadata."""
    timestamp: float
    sensor_type: SensorType
    data: Any
    frame_id: str = ""
    confidence: float = 1.0
    quality_metrics: Dict[str, float] = None


class BaseSensor(ABC):
    """
    Abstract base class for all sensors.

    This class defines the common interface that all sensors must implement,
    whether they are simulated or real. This enables the sensor abstraction
    layer to work uniformly across different sensor types and sources.
    """

    def __init__(self, sensor_id: str, sensor_type: SensorType, config: Dict[str, Any]):
        """
        Initialize the base sensor.

        Args:
            sensor_id: Unique identifier for the sensor
            sensor_type: Type of sensor
            config: Configuration parameters for the sensor
        """
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.config = config
        self.is_active = False
        self.last_timestamp = 0.0

    @abstractmethod
    async def start(self) -> bool:
        """
        Start the sensor.

        Returns:
            True if start was successful, False otherwise
        """
        pass

    @abstractmethod
    async def stop(self) -> bool:
        """
        Stop the sensor.

        Returns:
            True if stop was successful, False otherwise
        """
        pass

    @abstractmethod
    async def get_data(self) -> Optional[SensorData]:
        """
        Get the latest sensor data.

        Returns:
            SensorData object or None if no data available
        """
        pass

    @abstractmethod
    def get_info(self) -> Dict[str, Any]:
        """
        Get sensor information and capabilities.

        Returns:
            Dictionary containing sensor information
        """
        pass


class IsaacSimSensor(BaseSensor):
    """
    Isaac Sim Sensor Implementation.

    This class implements sensor access for sensors simulated in Isaac Sim.
    It provides the same interface as real sensors but retrieves data from
    the simulation environment.
    """

    def __init__(self, sensor_id: str, sensor_type: SensorType, config: Dict[str, Any]):
        super().__init__(sensor_id, sensor_type, config)

        # Import Isaac Sim modules (will be None if not available)
        try:
            import omni
            import carb
            from omni.isaac.core import World
            from omni.isaac.core.utils import stage, viewports
            from omni.isaac.sensor import Camera
            self.omni = omni
            self.carb = carb
            self.World = World
            self.Camera = Camera
        except ImportError:
            self.omni = None
            self.carb = None
            self.World = None
            self.Camera = None

        # Sensor-specific configuration
        self.isaac_sim_sensor = None
        self.sim_world = None

    async def start(self) -> bool:
        """Start the Isaac Sim sensor."""
        try:
            if self.omni is None:
                print("Isaac Sim modules not available - running in simulation mode")
                self.is_active = True
                return True

            # In a real implementation, this would connect to Isaac Sim
            # For now, we'll simulate the connection
            self.is_active = True
            print(f"Isaac Sim sensor {self.sensor_id} started")
            return True

        except Exception as e:
            print(f"Error starting Isaac Sim sensor {self.sensor_id}: {e}")
            return False

    async def stop(self) -> bool:
        """Stop the Isaac Sim sensor."""
        try:
            self.is_active = False
            if self.isaac_sim_sensor:
                # Clean up Isaac Sim sensor
                pass
            print(f"Isaac Sim sensor {self.sensor_id} stopped")
            return True

        except Exception as e:
            print(f"Error stopping Isaac Sim sensor {self.sensor_id}: {e}")
            return False

    async def get_data(self) -> Optional[SensorData]:
        """Get sensor data from Isaac Sim."""
        if not self.is_active:
            return None

        try:
            current_time = time.time()

            # Simulate different sensor data based on type
            if self.sensor_type in [SensorType.RGB_CAMERA, SensorType.REALSENSE_D435I, SensorType.GENERIC_CAMERA]:
                # Generate simulated RGB image
                height = self.config.get('height', 480)
                width = self.config.get('width', 640)
                channels = 3

                # Create a realistic test image
                image = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)

                # Add some simulated features
                cv2.rectangle(image, (width//4, height//4), (3*width//4, 3*height//4), (100, 150, 200), -1)
                cv2.circle(image, (width//2, height//2), min(width, height)//8, (50, 200, 100), -1)

                sensor_data = SensorData(
                    timestamp=current_time,
                    sensor_type=self.sensor_type,
                    data=image,
                    frame_id=self.config.get('frame_id', f'{self.sensor_id}_frame'),
                    quality_metrics={'brightness': float(np.mean(image)), 'contrast': float(np.std(image))}
                )

            elif self.sensor_type == SensorType.DEPTH_CAMERA:
                # Generate simulated depth image
                height = self.config.get('height', 480)
                width = self.config.get('width', 640)

                # Create a depth map with realistic values (0.1m to 10m)
                depth_data = np.random.uniform(0.1, 10.0, (height, width)).astype(np.float32)

                sensor_data = SensorData(
                    timestamp=current_time,
                    sensor_type=self.sensor_type,
                    data=depth_data,
                    frame_id=self.config.get('frame_id', f'{self.sensor_id}_frame'),
                    quality_metrics={'min_depth': float(np.min(depth_data)), 'max_depth': float(np.max(depth_data))}
                )

            elif self.sensor_type == SensorType.IMU:
                # Generate simulated IMU data
                imu_data = {
                    'linear_acceleration': {
                        'x': np.random.normal(0, 0.1),
                        'y': np.random.normal(0, 0.1),
                        'z': np.random.normal(9.81, 0.1)  # gravity
                    },
                    'angular_velocity': {
                        'x': np.random.normal(0, 0.01),
                        'y': np.random.normal(0, 0.01),
                        'z': np.random.normal(0, 0.01)
                    },
                    'orientation': {
                        'x': 0.0,
                        'y': 0.0,
                        'z': 0.0,
                        'w': 1.0
                    }
                }

                sensor_data = SensorData(
                    timestamp=current_time,
                    sensor_type=self.sensor_type,
                    data=imu_data,
                    frame_id=self.config.get('frame_id', f'{self.sensor_id}_frame'),
                    quality_metrics={'temperature': 25.0 + np.random.normal(0, 2)}
                )

            else:
                # Default case - return None for unsupported sensor types
                return None

            self.last_timestamp = current_time
            return sensor_data

        except Exception as e:
            print(f"Error getting data from Isaac Sim sensor {self.sensor_id}: {e}")
            return None

    def get_info(self) -> Dict[str, Any]:
        """Get sensor information."""
        return {
            'sensor_id': self.sensor_id,
            'sensor_type': self.sensor_type.value,
            'is_simulated': True,
            'config': self.config,
            'is_active': self.is_active
        }


class RealSensor(BaseSensor):
    """
    Real Sensor Implementation.

    This class implements sensor access for real hardware sensors. It provides
    the same interface as simulated sensors but retrieves data from actual
    hardware devices.
    """

    def __init__(self, sensor_id: str, sensor_type: SensorType, config: Dict[str, Any]):
        super().__init__(sensor_id, sensor_type, config)

        # Initialize sensor-specific attributes
        self.device_handle = None
        self.device_connected = False

    async def start(self) -> bool:
        """Start the real sensor."""
        try:
            # In a real implementation, this would connect to the actual hardware
            # For now, we'll simulate the connection
            self.device_connected = True
            self.is_active = True
            print(f"Real sensor {self.sensor_id} started (simulated)")
            return True

        except Exception as e:
            print(f"Error starting real sensor {self.sensor_id}: {e}")
            return False

    async def stop(self) -> bool:
        """Stop the real sensor."""
        try:
            self.is_active = False
            if self.device_handle:
                # In a real implementation, this would disconnect from the hardware
                pass
            self.device_connected = False
            print(f"Real sensor {self.sensor_id} stopped (simulated)")
            return True

        except Exception as e:
            print(f"Error stopping real sensor {self.sensor_id}: {e}")
            return False

    async def get_data(self) -> Optional[SensorData]:
        """Get sensor data from real hardware."""
        if not self.is_active or not self.device_connected:
            return None

        try:
            current_time = time.time()

            # Simulate different sensor data based on type
            if self.sensor_type in [SensorType.RGB_CAMERA, SensorType.REALSENSE_D435I, SensorType.GENERIC_CAMERA]:
                # Simulate real camera data
                height = self.config.get('height', 480)
                width = self.config.get('width', 640)
                channels = 3

                # Create realistic camera image with some noise
                image = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)

                # Add realistic camera noise
                noise = np.random.normal(0, 10, image.shape).astype(np.int16)
                image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)

                sensor_data = SensorData(
                    timestamp=current_time,
                    sensor_type=self.sensor_type,
                    data=image,
                    frame_id=self.config.get('frame_id', f'{self.sensor_id}_frame'),
                    quality_metrics={'brightness': float(np.mean(image)), 'noise_level': float(np.std(noise))}
                )

            elif self.sensor_type == SensorType.DEPTH_CAMERA:
                # Simulate real depth camera data with realistic noise
                height = self.config.get('height', 480)
                width = self.config.get('width', 640)

                # Create depth map with realistic values and noise
                depth_data = np.random.uniform(0.1, 10.0, (height, width)).astype(np.float32)

                # Add realistic depth noise (proportional to depth)
                noise_factor = 0.01  # 1cm noise at 1m, scales with depth
                depth_noise = np.random.normal(0, noise_factor * depth_data)
                depth_data = np.clip(depth_data + depth_noise, 0.01, 20.0).astype(np.float32)

                sensor_data = SensorData(
                    timestamp=current_time,
                    sensor_type=self.sensor_type,
                    data=depth_data,
                    frame_id=self.config.get('frame_id', f'{self.sensor_id}_frame'),
                    quality_metrics={'min_depth': float(np.min(depth_data)), 'max_depth': float(np.max(depth_data))}
                )

            elif self.sensor_type == SensorType.IMU:
                # Simulate real IMU data with realistic noise
                imu_data = {
                    'linear_acceleration': {
                        'x': np.random.normal(0, 0.05),  # Less noise than simulation
                        'y': np.random.normal(0, 0.05),
                        'z': np.random.normal(9.81, 0.05)
                    },
                    'angular_velocity': {
                        'x': np.random.normal(0, 0.005),  # Less noise than simulation
                        'y': np.random.normal(0, 0.005),
                        'z': np.random.normal(0, 0.005)
                    },
                    'orientation': {
                        'x': 0.0,
                        'y': 0.0,
                        'z': 0.0,
                        'w': 1.0
                    }
                }

                sensor_data = SensorData(
                    timestamp=current_time,
                    sensor_type=self.sensor_type,
                    data=imu_data,
                    frame_id=self.config.get('frame_id', f'{self.sensor_id}_frame'),
                    quality_metrics={'temperature': 25.0 + np.random.normal(0, 1)}
                )

            else:
                # Default case - return None for unsupported sensor types
                return None

            self.last_timestamp = current_time
            return sensor_data

        except Exception as e:
            print(f"Error getting data from real sensor {self.sensor_id}: {e}")
            return None

    def get_info(self) -> Dict[str, Any]:
        """Get sensor information."""
        return {
            'sensor_id': self.sensor_id,
            'sensor_type': self.sensor_type.value,
            'is_simulated': False,
            'config': self.config,
            'is_active': self.is_active,
            'device_connected': self.device_connected
        }


class SensorManager:
    """
    Sensor Manager for Simulation-to-Real Transfer.

    This class manages multiple sensors and provides a unified interface for
    accessing sensor data regardless of whether it comes from simulation or
    real hardware. It enables seamless switching between simulated and real
    sensors based on configuration.
    """

    def __init__(self):
        """Initialize the sensor manager."""
        self.sensors: Dict[str, BaseSensor] = {}
        self.active_sensors: List[str] = []

    def register_sensor(self, sensor: BaseSensor) -> bool:
        """
        Register a sensor with the manager.

        Args:
            sensor: Sensor instance to register

        Returns:
            True if registration was successful, False otherwise
        """
        try:
            if sensor.sensor_id in self.sensors:
                print(f"Sensor {sensor.sensor_id} already registered")
                return False

            self.sensors[sensor.sensor_id] = sensor
            print(f"Sensor {sensor.sensor_id} registered successfully")
            return True

        except Exception as e:
            print(f"Error registering sensor {sensor.sensor_id}: {e}")
            return False

    def configure_sensor(self, sensor_id: str, config: Dict[str, Any]) -> bool:
        """
        Configure a registered sensor.

        Args:
            sensor_id: ID of the sensor to configure
            config: Configuration parameters

        Returns:
            True if configuration was successful, False otherwise
        """
        if sensor_id not in self.sensors:
            print(f"Sensor {sensor_id} not found")
            return False

        try:
            self.sensors[sensor_id].config.update(config)
            print(f"Sensor {sensor_id} configured successfully")
            return True

        except Exception as e:
            print(f"Error configuring sensor {sensor_id}: {e}")
            return False

    async def start_sensor(self, sensor_id: str) -> bool:
        """
        Start a specific sensor.

        Args:
            sensor_id: ID of the sensor to start

        Returns:
            True if start was successful, False otherwise
        """
        if sensor_id not in self.sensors:
            print(f"Sensor {sensor_id} not found")
            return False

        success = await self.sensors[sensor_id].start()
        if success:
            self.active_sensors.append(sensor_id)
            print(f"Sensor {sensor_id} started successfully")
        else:
            print(f"Failed to start sensor {sensor_id}")

        return success

    async def stop_sensor(self, sensor_id: str) -> bool:
        """
        Stop a specific sensor.

        Args:
            sensor_id: ID of the sensor to stop

        Returns:
            True if stop was successful, False otherwise
        """
        if sensor_id not in self.sensors:
            print(f"Sensor {sensor_id} not found")
            return False

        success = await self.sensors[sensor_id].stop()
        if success:
            if sensor_id in self.active_sensors:
                self.active_sensors.remove(sensor_id)
            print(f"Sensor {sensor_id} stopped successfully")
        else:
            print(f"Failed to stop sensor {sensor_id}")

        return success

    async def get_sensor_data(self, sensor_id: str) -> Optional[SensorData]:
        """
        Get data from a specific sensor.

        Args:
            sensor_id: ID of the sensor to get data from

        Returns:
            SensorData object or None if no data available
        """
        if sensor_id not in self.sensors:
            print(f"Sensor {sensor_id} not found")
            return None

        return await self.sensors[sensor_id].get_data()

    async def get_all_sensor_data(self) -> Dict[str, Optional[SensorData]]:
        """
        Get data from all active sensors.

        Returns:
            Dictionary mapping sensor IDs to their data
        """
        data_dict = {}
        for sensor_id in self.active_sensors:
            data_dict[sensor_id] = await self.get_sensor_data(sensor_id)

        return data_dict

    def get_sensor_info(self, sensor_id: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific sensor.

        Args:
            sensor_id: ID of the sensor to get info for

        Returns:
            Dictionary containing sensor information or None if not found
        """
        if sensor_id not in self.sensors:
            return None

        return self.sensors[sensor_id].get_info()

    def list_sensors(self) -> List[str]:
        """
        Get a list of all registered sensor IDs.

        Returns:
            List of sensor IDs
        """
        return list(self.sensors.keys())

    async def start_all_sensors(self) -> Dict[str, bool]:
        """
        Start all registered sensors.

        Returns:
            Dictionary mapping sensor IDs to start success status
        """
        results = {}
        for sensor_id in self.sensors:
            results[sensor_id] = await self.start_sensor(sensor_id)

        return results

    async def stop_all_sensors(self) -> Dict[str, bool]:
        """
        Stop all active sensors.

        Returns:
            Dictionary mapping sensor IDs to stop success status
        """
        results = {}
        for sensor_id in self.active_sensors.copy():
            results[sensor_id] = await self.stop_sensor(sensor_id)

        return results


class SensorAdapterFactory:
    """
    Sensor Adapter Factory for Creating Sensors.

    This factory class creates appropriate sensor implementations based on
    configuration, enabling seamless switching between simulated and real sensors.
    """

    @staticmethod
    def create_sensor(sensor_id: str, sensor_type: SensorType, config: Dict[str, Any]) -> BaseSensor:
        """
        Create a sensor based on configuration.

        Args:
            sensor_id: Unique identifier for the sensor
            sensor_type: Type of sensor to create
            config: Configuration parameters including 'source' ('simulated' or 'real')

        Returns:
            Appropriate sensor implementation based on configuration
        """
        source = config.get('source', 'simulated').lower()

        if source == 'simulated':
            return IsaacSimSensor(sensor_id, sensor_type, config)
        elif source == 'real':
            return RealSensor(sensor_id, sensor_type, config)
        else:
            # Default to simulated if source is not specified or invalid
            print(f"Unknown sensor source '{source}', defaulting to simulated")
            return IsaacSimSensor(sensor_id, sensor_type, config)


# Example usage and testing
async def example_usage():
    """Example usage of the sensor abstraction layer."""
    print("Example: Sensor Abstraction Layer for Simulation-to-Real Transfer")
    print("=" * 65)

    # Create sensor manager
    sensor_manager = SensorManager()

    # Create sensors using the factory
    # Simulated RGB camera
    rgb_config = {
        'source': 'simulated',
        'width': 640,
        'height': 480,
        'frame_id': 'camera_rgb_frame',
        'format': 'rgb8'
    }
    rgb_sensor = SensorAdapterFactory.create_sensor('rgb_camera_1', SensorType.RGB_CAMERA, rgb_config)
    sensor_manager.register_sensor(rgb_sensor)

    # Simulated depth camera
    depth_config = {
        'source': 'simulated',
        'width': 640,
        'height': 480,
        'frame_id': 'camera_depth_frame',
        'format': '32FC1'
    }
    depth_sensor = SensorAdapterFactory.create_sensor('depth_camera_1', SensorType.DEPTH_CAMERA, depth_config)
    sensor_manager.register_sensor(depth_sensor)

    # Real IMU (simulated for this example)
    imu_config = {
        'source': 'real',
        'frame_id': 'imu_frame',
        'update_rate': 100
    }
    imu_sensor = SensorAdapterFactory.create_sensor('imu_1', SensorType.IMU, imu_config)
    sensor_manager.register_sensor(imu_sensor)

    # Start all sensors
    start_results = await sensor_manager.start_all_sensors()
    print(f"Sensor start results: {start_results}")

    # Get data from sensors
    print("\nGetting sensor data...")
    for _ in range(5):  # Get 5 samples
        all_data = await sensor_manager.get_all_sensor_data()

        for sensor_id, sensor_data in all_data.items():
            if sensor_data:
                if isinstance(sensor_data.data, np.ndarray):
                    print(f"{sensor_id}: {sensor_data.sensor_type.value}, shape: {sensor_data.data.shape}")
                else:
                    print(f"{sensor_id}: {sensor_data.sensor_type.value}, data type: {type(sensor_data.data)}")
            else:
                print(f"{sensor_id}: No data available")

        await asyncio.sleep(0.1)  # Small delay between samples

    # Get sensor information
    print(f"\nSensor info for rgb_camera_1: {sensor_manager.get_sensor_info('rgb_camera_1')}")
    print(f"Sensor info for depth_camera_1: {sensor_manager.get_sensor_info('depth_camera_1')}")

    # Stop all sensors
    stop_results = await sensor_manager.stop_all_sensors()
    print(f"\nSensor stop results: {stop_results}")

    print("\nExample completed successfully!")


if __name__ == "__main__":
    # Run the example
    asyncio.run(example_usage())