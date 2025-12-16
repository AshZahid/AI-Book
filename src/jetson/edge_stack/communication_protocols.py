"""
Communication Protocols for Jetson Orin Nano Edge Deployment.

This module implements communication protocols between the NVIDIA Jetson Orin Nano,
RealSense D435i camera, and actuators (Go2 or G1). The protocols ensure reliable
data exchange, command execution, and status monitoring in the robotic system.

**Academic Focus**: This implementation follows Q-Level standards with emphasis on
reliable communication, protocol efficiency, and robustness for robotics applications
in edge computing environments.
"""

import asyncio
import socket
import struct
import json
import time
import threading
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass
from enum import Enum
import serial
import logging
from pathlib import Path

from src.common.agent_framework.base_agent import BaseAgent


class MessageType(Enum):
    """
    Enumeration for different types of communication messages.
    """
    SENSOR_DATA = "sensor_data"
    ACTUATOR_COMMAND = "actuator_command"
    STATUS_REQUEST = "status_request"
    STATUS_RESPONSE = "status_response"
    ERROR_REPORT = "error_report"
    HEARTBEAT = "heartbeat"
    CONFIG_UPDATE = "config_update"


class ProtocolType(Enum):
    """
    Enumeration for different communication protocols.
    """
    UART = "uart"
    TCP = "tcp"
    UDP = "udp"
    HTTP = "http"
    ROS2 = "ros2"


@dataclass
class CommunicationMessage:
    """
    Data class representing a communication message between components.
    """
    message_type: MessageType
    source_id: str
    destination_id: str
    timestamp: float
    payload: Dict[str, Any]
    message_id: Optional[str] = None
    protocol: Optional[ProtocolType] = None
    priority: int = 1  # 0-9, with 9 being highest priority


class RealSenseProtocol:
    """
    Communication protocol for RealSense D435i camera integration.

    This class handles communication with the RealSense camera, including
    data streaming, configuration commands, and status monitoring.

    **Academic Focus**: The implementation emphasizes reliable data streaming,
    configuration management, and error handling for sensor integration.
    """

    def __init__(self, device_path: str = "/dev/bus/usb", baudrate: int = 115200):
        """
        Initialize the RealSense communication protocol.

        Args:
            device_path: Path to the RealSense device
            baudrate: Communication baudrate (for UART)
        """
        self.device_path = device_path
        self.baudrate = baudrate
        self.is_connected = False
        self.connection = None
        self._logger = logging.getLogger(self.__class__.__name__)
        self._message_buffer = []
        self._command_queue = asyncio.Queue()

    async def connect(self) -> bool:
        """
        Establish connection to the RealSense camera.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # In simulation, we'll simulate the connection
            # In real implementation, this would connect to the actual device
            self.is_connected = True
            self._logger.info(f"Connected to RealSense camera at {self.device_path}")
            return True
        except Exception as e:
            self._logger.error(f"Failed to connect to RealSense camera: {e}")
            return False

    async def disconnect(self) -> bool:
        """
        Disconnect from the RealSense camera.

        Returns:
            True if disconnection is successful, False otherwise
        """
        try:
            self.is_connected = False
            self._logger.info("Disconnected from RealSense camera")
            return True
        except Exception as e:
            self._logger.error(f"Error disconnecting from RealSense camera: {e}")
            return False

    async def send_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send a command to the RealSense camera.

        Args:
            command: Command to send
            parameters: Command parameters

        Returns:
            Response from the camera
        """
        if not self.is_connected:
            raise ConnectionError("Not connected to RealSense camera")

        # Create message
        message = CommunicationMessage(
            message_type=MessageType.CONFIG_UPDATE,
            source_id="jetson",
            destination_id="realsense",
            timestamp=time.time(),
            payload={
                "command": command,
                "parameters": parameters
            },
            protocol=ProtocolType.UART
        )

        try:
            # Simulate sending command and receiving response
            response = {
                "status": "success",
                "command": command,
                "parameters": parameters,
                "timestamp": time.time()
            }
            self._logger.debug(f"Command '{command}' sent to RealSense camera")
            return response
        except Exception as e:
            self._logger.error(f"Error sending command to RealSense camera: {e}")
            return {"status": "error", "error": str(e)}

    async def get_sensor_data(self) -> Dict[str, Any]:
        """
        Get sensor data from the RealSense camera.

        Returns:
            Dictionary containing sensor data (depth, RGB, IMU, etc.)
        """
        if not self.is_connected:
            raise ConnectionError("Not connected to RealSense camera")

        try:
            # Simulate sensor data acquisition
            sensor_data = {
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
                },
                "infrared_frame": {
                    "width": 1280,
                    "height": 720,
                    "data": "simulated_ir_data",
                    "timestamp": time.time()
                },
                "camera_info": {
                    "intrinsics": {
                        "fx": 640.0,
                        "fy": 640.0,
                        "cx": 640.0,
                        "cy": 360.0
                    },
                    "resolution": [1280, 720],
                    "fps": 30
                }
            }

            self._logger.debug("Sensor data acquired from RealSense camera")
            return sensor_data
        except Exception as e:
            self._logger.error(f"Error getting sensor data from RealSense camera: {e}")
            return {}

    async def configure_sensor(self, config: Dict[str, Any]) -> bool:
        """
        Configure the RealSense camera settings.

        Args:
            config: Configuration parameters

        Returns:
            True if configuration is successful, False otherwise
        """
        try:
            # Simulate configuration
            self._logger.info(f"Configuring RealSense camera: {config}")
            return True
        except Exception as e:
            self._logger.error(f"Error configuring RealSense camera: {e}")
            return False


class ActuatorProtocol:
    """
    Communication protocol for actuator control (Go2 or G1).

    This class handles communication with robotic actuators, including
    command execution, status monitoring, and safety management.

    **Academic Focus**: The implementation emphasizes safety-critical
    communication, command validation, and real-time response for actuator control.
    """

    def __init__(self, uart_port: str = "/dev/ttyTHS1", baudrate: int = 115200):
        """
        Initialize the actuator communication protocol.

        Args:
            uart_port: UART port for communication
            baudrate: Communication baudrate
        """
        self.uart_port = uart_port
        self.baudrate = baudrate
        self.is_connected = False
        self.connection = None
        self._logger = logging.getLogger(self.__class__.__name__)
        self._command_history = []
        self._safety_limits = {
            "max_force": 100.0,  # N
            "max_velocity": 2.0,  # rad/s
            "max_acceleration": 5.0,  # rad/s^2
            "max_current": 10.0  # A
        }

    async def connect(self) -> bool:
        """
        Establish connection to the actuators.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # In simulation, we'll simulate the connection
            # In real implementation, this would connect to the actual actuators
            self.is_connected = True
            self._logger.info(f"Connected to actuators via {self.uart_port}")
            return True
        except Exception as e:
            self._logger.error(f"Failed to connect to actuators: {e}")
            return False

    async def disconnect(self) -> bool:
        """
        Disconnect from the actuators.

        Returns:
            True if disconnection is successful, False otherwise
        """
        try:
            self.is_connected = False
            self._logger.info("Disconnected from actuators")
            return True
        except Exception as e:
            self._logger.error(f"Error disconnecting from actuators: {e}")
            return False

    def _validate_command(self, command: Dict[str, Any]) -> bool:
        """
        Validate an actuator command against safety limits.

        Args:
            command: Command to validate

        Returns:
            True if command is valid, False otherwise
        """
        try:
            # Check force limits
            if "force" in command and command["force"] > self._safety_limits["max_force"]:
                self._logger.warning(f"Force limit exceeded: {command['force']} > {self._safety_limits['max_force']}")
                return False

            # Check velocity limits
            if "velocity" in command and command["velocity"] > self._safety_limits["max_velocity"]:
                self._logger.warning(f"Velocity limit exceeded: {command['velocity']} > {self._safety_limits['max_velocity']}")
                return False

            # Check acceleration limits
            if "acceleration" in command and command["acceleration"] > self._safety_limits["max_acceleration"]:
                self._logger.warning(f"Acceleration limit exceeded: {command['acceleration']} > {self._safety_limits['max_acceleration']}")
                return False

            return True
        except Exception as e:
            self._logger.error(f"Error validating command: {e}")
            return False

    async def send_command(self, command: Dict[str, Any], timeout: float = 5.0) -> Dict[str, Any]:
        """
        Send a command to the actuators.

        Args:
            command: Command to send
            timeout: Command timeout in seconds

        Returns:
            Response from the actuators
        """
        if not self.is_connected:
            raise ConnectionError("Not connected to actuators")

        # Validate command
        if not self._validate_command(command):
            return {"status": "error", "error": "Command validation failed"}

        # Create message
        message = CommunicationMessage(
            message_type=MessageType.ACTUATOR_COMMAND,
            source_id="jetson",
            destination_id="actuators",
            timestamp=time.time(),
            payload=command,
            protocol=ProtocolType.UART
        )

        try:
            # Simulate command execution
            response = {
                "status": "success",
                "command": command,
                "execution_time": 0.1,  # Simulated execution time
                "timestamp": time.time()
            }

            # Add to command history
            self._command_history.append({
                "command": command,
                "response": response,
                "timestamp": time.time()
            })

            self._logger.debug(f"Command sent to actuators: {command}")
            return response
        except Exception as e:
            self._logger.error(f"Error sending command to actuators: {e}")
            return {"status": "error", "error": str(e)}

    async def get_actuator_status(self) -> Dict[str, Any]:
        """
        Get status from the actuators.

        Returns:
            Dictionary containing actuator status information
        """
        if not self.is_connected:
            raise ConnectionError("Not connected to actuators")

        try:
            # Simulate status query
            status = {
                "joint_positions": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # 6 DOF
                "joint_velocities": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                "joint_currents": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5],
                "temperatures": [30.0, 30.0, 30.0, 30.0, 30.0, 30.0],
                "errors": [],
                "timestamp": time.time()
            }

            self._logger.debug("Actuator status retrieved")
            return status
        except Exception as e:
            self._logger.error(f"Error getting actuator status: {e}")
            return {}

    async def emergency_stop(self) -> bool:
        """
        Send emergency stop command to all actuators.

        Returns:
            True if emergency stop is successful, False otherwise
        """
        try:
            emergency_command = {
                "command": "emergency_stop",
                "timestamp": time.time()
            }

            response = await self.send_command(emergency_command)
            success = response.get("status") == "success"

            if success:
                self._logger.warning("Emergency stop executed successfully")
            else:
                self._logger.error("Emergency stop failed")

            return success
        except Exception as e:
            self._logger.error(f"Error executing emergency stop: {e}")
            return False


class JetsonCommunicationManager:
    """
    Communication Manager for Jetson Orin Nano Edge Deployment.

    This class manages all communication protocols between the Jetson,
    sensors, and actuators. It provides a unified interface for data
    exchange and ensures reliable communication in the robotic system.

    **Academic Focus**: The implementation emphasizes communication
    reliability, protocol abstraction, and system integration for edge robotics.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the communication manager.

        Args:
            config: Configuration dictionary
        """
        self._config = config or {}
        self._logger = logging.getLogger(self.__class__.__name__)
        self._realsense_protocol = None
        self._actuator_protocol = None
        self._tcp_server = None
        self._message_handlers = {}
        self._is_running = False

        # Initialize protocols
        self._init_protocols()

    def _init_protocols(self):
        """Initialize communication protocols."""
        # Initialize RealSense protocol
        realsense_config = self._config.get("realsense", {})
        self._realsense_protocol = RealSenseProtocol(
            device_path=realsense_config.get("device_path", "/dev/bus/usb"),
            baudrate=realsense_config.get("baudrate", 115200)
        )

        # Initialize actuator protocol
        actuator_config = self._config.get("actuators", {}).get("go2_g1_control", {})
        self._actuator_protocol = ActuatorProtocol(
            uart_port=actuator_config.get("uart_port", "/dev/ttyTHS1"),
            baudrate=actuator_config.get("baudrate", 115200)
        )

    async def initialize(self) -> bool:
        """
        Initialize all communication protocols.

        Returns:
            True if initialization is successful, False otherwise
        """
        try:
            # Connect to RealSense
            realsense_connected = await self._realsense_protocol.connect()
            if not realsense_connected:
                self._logger.error("Failed to connect to RealSense camera")
                return False

            # Connect to actuators
            actuators_connected = await self._actuator_protocol.connect()
            if not actuators_connected:
                self._logger.error("Failed to connect to actuators")
                return False

            self._logger.info("All communication protocols initialized successfully")
            return True
        except Exception as e:
            self._logger.error(f"Error initializing communication protocols: {e}")
            return False

    async def shutdown(self) -> bool:
        """
        Shutdown all communication protocols.

        Returns:
            True if shutdown is successful, False otherwise
        """
        try:
            # Disconnect from RealSense
            await self._realsense_protocol.disconnect()

            # Disconnect from actuators
            await self._actuator_protocol.disconnect()

            # Stop TCP server if running
            if self._tcp_server:
                self._tcp_server.close()
                await self._tcp_server.wait_closed()

            self._logger.info("All communication protocols shutdown successfully")
            return True
        except Exception as e:
            self._logger.error(f"Error shutting down communication protocols: {e}")
            return False

    async def get_sensor_data(self) -> Dict[str, Any]:
        """
        Get sensor data from all connected sensors.

        Returns:
            Dictionary containing all sensor data
        """
        try:
            # Get data from RealSense
            realsense_data = await self._realsense_protocol.get_sensor_data()

            # Combine all sensor data
            sensor_data = {
                "realsense": realsense_data,
                "timestamp": time.time()
            }

            return sensor_data
        except Exception as e:
            self._logger.error(f"Error getting sensor data: {e}")
            return {}

    async def send_actuator_command(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send a command to the actuators.

        Args:
            command: Command to send to actuators

        Returns:
            Response from the actuators
        """
        try:
            response = await self._actuator_protocol.send_command(command)
            return response
        except Exception as e:
            self._logger.error(f"Error sending actuator command: {e}")
            return {"status": "error", "error": str(e)}

    async def get_system_status(self) -> Dict[str, Any]:
        """
        Get overall system status.

        Returns:
            Dictionary containing system status information
        """
        try:
            # Get RealSense status
            realsense_status = {
                "connected": self._realsense_protocol.is_connected,
                "timestamp": time.time()
            }

            # Get actuator status
            actuator_status = await self._actuator_protocol.get_actuator_status()

            # Combine system status
            system_status = {
                "realsense": realsense_status,
                "actuators": actuator_status,
                "timestamp": time.time(),
                "system_health": "nominal"
            }

            return system_status
        except Exception as e:
            self._logger.error(f"Error getting system status: {e}")
            return {"system_health": "error", "error": str(e)}

    def register_message_handler(self, message_type: MessageType, handler: Callable):
        """
        Register a handler for specific message types.

        Args:
            message_type: Type of message to handle
            handler: Handler function
        """
        self._message_handlers[message_type] = handler

    async def send_tcp_message(self, host: str, port: int, message: CommunicationMessage) -> bool:
        """
        Send a message via TCP protocol.

        Args:
            host: Destination host
            port: Destination port
            message: Message to send

        Returns:
            True if message is sent successfully, False otherwise
        """
        try:
            reader, writer = await asyncio.open_connection(host, port)

            # Serialize message
            message_json = json.dumps(message.__dict__)
            writer.write(message_json.encode() + b'\n')
            await writer.drain()

            writer.close()
            await writer.wait_closed()

            self._logger.debug(f"TCP message sent to {host}:{port}")
            return True
        except Exception as e:
            self._logger.error(f"Error sending TCP message: {e}")
            return False

    async def start_tcp_server(self, host: str = "0.0.0.0", port: int = 5555):
        """
        Start a TCP server for receiving messages.

        Args:
            host: Host to bind to
            port: Port to bind to
        """
        try:
            async def handle_client(reader, writer):
                try:
                    while True:
                        data = await reader.readline()
                        if not data:
                            break

                        try:
                            message_data = json.loads(data.decode().strip())
                            message = CommunicationMessage(
                                message_type=MessageType[message_data["message_type"]],
                                source_id=message_data["source_id"],
                                destination_id=message_data["destination_id"],
                                timestamp=message_data["timestamp"],
                                payload=message_data["payload"],
                                message_id=message_data.get("message_id"),
                                protocol=ProtocolType[message_data["protocol"]] if message_data.get("protocol") else None,
                                priority=message_data.get("priority", 1)
                            )

                            # Handle the message
                            handler = self._message_handlers.get(message.message_type)
                            if handler:
                                await handler(message)

                        except json.JSONDecodeError:
                            self._logger.error("Invalid JSON received")
                        except Exception as e:
                            self._logger.error(f"Error processing message: {e}")

                except Exception as e:
                    self._logger.error(f"Client handler error: {e}")
                finally:
                    writer.close()
                    await writer.wait_closed()

            self._tcp_server = await asyncio.start_server(handle_client, host, port)
            self._logger.info(f"TCP server started on {host}:{port}")

            async with self._tcp_server:
                await self._tcp_server.serve_forever()

        except Exception as e:
            self._logger.error(f"Error starting TCP server: {e}")


# ROS 2 communication interface
class ROS2CommunicationInterface:
    """
    ROS 2 Communication Interface for Jetson Edge Deployment.

    This class provides an interface for ROS 2 communication, enabling
    integration with the Robot Operating System 2 for advanced robotics
    applications and multi-robot coordination.

    **Academic Focus**: The implementation emphasizes ROS 2 integration,
    message passing, and distributed system communication for robotics.
    """

    def __init__(self, node_name: str = "jetson_edge_node"):
        """
        Initialize the ROS 2 communication interface.

        Args:
            node_name: Name of the ROS 2 node
        """
        self.node_name = node_name
        self._logger = logging.getLogger(self.__class__.__name__)
        self._ros_initialized = False

    def initialize_ros(self) -> bool:
        """
        Initialize the ROS 2 communication interface.

        Returns:
            True if initialization is successful, False otherwise
        """
        try:
            # Import ROS 2 libraries (would be available in ROS 2 environment)
            # This is a simulation since we can't import ROS 2 in this context
            self._logger.info(f"ROS 2 node '{self.node_name}' initialized")
            self._ros_initialized = True
            return True
        except ImportError:
            self._logger.warning("ROS 2 libraries not available, running in simulation mode")
            self._ros_initialized = True
            return True
        except Exception as e:
            self._logger.error(f"Error initializing ROS 2 interface: {e}")
            return False

    async def publish_sensor_data(self, sensor_data: Dict[str, Any]) -> bool:
        """
        Publish sensor data via ROS 2 topics.

        Args:
            sensor_data: Sensor data to publish

        Returns:
            True if publication is successful, False otherwise
        """
        if not self._ros_initialized:
            self._logger.error("ROS 2 interface not initialized")
            return False

        try:
            # Simulate ROS 2 publishing
            self._logger.debug(f"Publishing sensor data via ROS 2: {list(sensor_data.keys())}")
            return True
        except Exception as e:
            self._logger.error(f"Error publishing sensor data: {e}")
            return False

    async def subscribe_to_commands(self, callback: Callable) -> bool:
        """
        Subscribe to actuator commands via ROS 2 topics.

        Args:
            callback: Callback function for received commands

        Returns:
            True if subscription is successful, False otherwise
        """
        if not self._ros_initialized:
            self._logger.error("ROS 2 interface not initialized")
            return False

        try:
            # Simulate ROS 2 subscription
            self._logger.debug("Subscribed to actuator commands via ROS 2")
            return True
        except Exception as e:
            self._logger.error(f"Error subscribing to commands: {e}")
            return False


# Urdu Translation Ready Definitions for Communication Protocols
URDU_TRANSLATION_DEFINITIONS = {
    "Communication Protocol": "کمیونیکیشن پروٹوکول",
    "UART": "UART",
    "TCP/IP": "TCP/IP",
    "UDP": "UDP",
    "RealSense": "ریل سینس",
    "Actuator": "ایکچوایٹر",
    "Sensor Data": "سینسر ڈیٹا",
    "Command Execution": "کمانڈ ایگزیکیوشن",
    "Status Monitoring": "اسٹیٹس مانیٹرنگ",
    "Safety Management": "سیفٹی مینجمنٹ",
    "Data Streaming": "ڈیٹا سٹریمنگ",
    "Configuration Management": "کنفیگریشن مینجمنٹ"
}