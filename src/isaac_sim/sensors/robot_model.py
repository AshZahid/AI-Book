"""
Robot Model Definition for Isaac Sim VSLAM Testing

This module defines the robot model used in Isaac Sim for VSLAM testing.
The robot model includes physical properties, sensor mounting positions,
and kinematic configurations that match realistic robotic platforms for
valid **VSLAM** algorithm development and testing.

The **RealSense D435i** sensor is properly mounted on the robot platform
to simulate realistic sensor configurations for **VSLAM** applications.
"""

import omni
from omni.isaac.core import World
from omni.isaac.core.utils.stage import add_reference_to_stage, get_stage_default_path
from omni.isaac.core.utils.prims import get_prim_at_path, define_prim
from omni.isaac.core.utils.nucleus import find_nucleus_server
from pxr import Gf, Sdf, UsdGeom, UsdShade, UsdPhysics, PhysxSchema
from omni.isaac.sensor import Camera
import numpy as np


class RobotModel:
    """
    Class representing a configurable robot model for Isaac Sim VSLAM testing
    """

    def __init__(self, name="vslam_robot", position=(0.0, 0.0, 0.1), orientation=(0.0, 0.0, 0.0, 1.0)):
        """
        Initialize the robot model with basic properties

        Args:
            name (str): Name of the robot
            position (tuple): Initial position (x, y, z) in meters
            orientation (tuple): Initial orientation as quaternion (x, y, z, w)
        """
        self.name = name
        self.position = position
        self.orientation = orientation
        self.prim_path = f"/World/{self.name}"
        self.sensors = {}
        self.joints = []
        self.links = []

        # Robot physical properties
        self.mass = 10.0  # kg
        self.dimensions = (0.5, 0.4, 0.3)  # width, length, height in meters

        # RealSense D435i mounting parameters
        self.realsense_mount = {
            "position": (0.1, 0.0, 0.8),  # Relative to robot base
            "orientation": (0.0, 0.0, 0.0, 1.0),  # Pointing forward
            "fov": 87.0,  # Field of view in degrees
            "resolution": (640, 480)  # Resolution in pixels
        }

    def create_robot_base(self, stage):
        """
        Create the main robot base body with proper physics properties

        Args:
            stage: USD stage to add the robot to
        """
        # Create the main robot base as a box
        base_path = f"{self.prim_path}/base"
        base_geom = UsdGeom.Cuboid.Define(stage, base_path)

        # Set dimensions
        base_geom.GetSizeAttr().Set(self.dimensions)

        # Set position and orientation
        xform = UsdGeom.Xformable(base_geom.GetPrim())
        xform.AddTranslateOp().Set(Gf.Vec3f(*self.position))

        # Add rotation if needed
        if self.orientation != (0.0, 0.0, 0.0, 1.0):
            # Convert quaternion to rotation
            import math
            # For simplicity, just setting the orientation attribute
            xform.AddOrientOp().Set(Gf.Quatf(*self.orientation))

        # Add collision properties
        collision_api = UsdPhysics.CollisionAPI.Apply(base_geom.GetPrim())

        # Add rigid body properties
        rigid_body_api = UsdPhysics.RigidBodyAPI.Apply(base_geom.GetPrim())

        # Add mass properties
        mass_api = UsdPhysics.MassAPI.Apply(base_geom.GetPrim())
        mass_api.GetMassAttr().Set(self.mass)

        self.links.append(base_path)

        return base_geom

    def add_realsense_sensor(self, stage):
        """
        Add RealSense D435i sensor to the robot model

        Args:
            stage: USD stage to add the sensor to
        """
        # Create sensor mount point
        sensor_mount_path = f"{self.prim_path}/sensor_mount"
        mount_xform = UsdGeom.Xform.Define(stage, sensor_mount_path)

        # Set mount position relative to robot base
        mount_xform.AddTranslateOp().Set(Gf.Vec3f(*self.realsense_mount["position"]))

        # Create the camera sensor
        camera_path = f"{sensor_mount_path}/realsense_camera"

        # Define the camera geometry
        camera_geom = UsdGeom.Cylinder.Define(stage, camera_path)
        camera_geom.GetRadiusAttr().Set(0.02)  # 2cm radius
        camera_geom.GetHeightAttr().Set(0.04)  # 4cm height

        # Set orientation
        xform = UsdGeom.Xformable(camera_geom.GetPrim())
        xform.AddOrientOp().Set(Gf.Quatf(*self.realsense_mount["orientation"]))

        # Add collision properties to camera
        UsdPhysics.CollisionAPI.Apply(camera_geom.GetPrim())

        self.sensors["realsense"] = {
            "path": camera_path,
            "type": "camera",
            "fov": self.realsense_mount["fov"],
            "resolution": self.realsense_mount["resolution"],
            "position": self.realsense_mount["position"]
        }

        return camera_geom

    def add_basic_wheels(self, stage):
        """
        Add simple wheel representations to the robot

        Args:
            stage: USD stage to add wheels to
        """
        wheel_positions = [
            (0.2, 0.2, 0.0),   # front right
            (0.2, -0.2, 0.0),  # front left
            (-0.2, 0.2, 0.0),  # back right
            (-0.2, -0.2, 0.0)  # back left
        ]

        for i, pos in enumerate(wheel_positions):
            wheel_path = f"{self.prim_path}/wheel_{i}"
            wheel_geom = UsdGeom.Cylinder.Define(stage, wheel_path)

            # Set wheel properties
            wheel_geom.GetRadiusAttr().Set(0.1)  # 10cm radius
            wheel_geom.GetHeightAttr().Set(0.05)  # 5cm width

            # Position the wheel relative to base
            xform = UsdGeom.Xformable(wheel_geom.GetPrim())
            xform.AddTranslateOp().Set(Gf.Vec3f(
                self.position[0] + pos[0],
                self.position[1] + pos[1],
                self.position[2] - 0.15  # Lower than base
            ))

            # Add collision properties
            UsdPhysics.CollisionAPI.Apply(wheel_geom.GetPrim())

            self.links.append(wheel_path)

    def build_robot(self, stage):
        """
        Build the complete robot model in the Isaac Sim stage

        Args:
            stage: USD stage to build the robot in
        """
        print(f"Building robot model: {self.name}")

        # Create the robot base
        self.create_robot_base(stage)

        # Add RealSense sensor
        self.add_realsense_sensor(stage)

        # Add basic wheels for mobility
        self.add_basic_wheels(stage)

        print(f"Robot model {self.name} built successfully with:")
        print(f"  - Base dimensions: {self.dimensions}")
        print(f"  - Mass: {self.mass} kg")
        print(f"  - Sensors: {list(self.sensors.keys())}")
        print(f"  - Links: {len(self.links)} total")

    def get_sensor_info(self, sensor_name=None):
        """
        Get information about the robot's sensors

        Args:
            sensor_name (str, optional): Specific sensor name to query

        Returns:
            dict: Sensor information or all sensors if no name specified
        """
        if sensor_name:
            return self.sensors.get(sensor_name, None)
        else:
            return self.sensors

    def get_robot_pose(self):
        """
        Get the current robot pose

        Returns:
            tuple: Position (x, y, z) and orientation (x, y, z, w) as quaternion
        """
        return self.position, self.orientation

    def set_robot_pose(self, position, orientation):
        """
        Set the robot pose

        Args:
            position (tuple): New position (x, y, z)
            orientation (tuple): New orientation as quaternion (x, y, z, w)
        """
        self.position = position
        self.orientation = orientation


class VSLAMTestingEnvironment:
    """
    Class to set up a complete VSLAM testing environment with robot and scene
    """

    def __init__(self):
        self.world = None
        self.robots = []
        self.scene_objects = []

    def setup_world(self):
        """Initialize the Isaac Sim world"""
        self.world = World(stage_units_in_meters=1.0)
        return self.world

    def add_robot(self, robot_model):
        """
        Add a robot model to the environment

        Args:
            robot_model (RobotModel): Robot model to add
        """
        if self.world:
            robot_model.build_robot(self.world.stage)
            self.robots.append(robot_model)
        else:
            raise RuntimeError("World not initialized. Call setup_world() first.")

    def add_test_environment(self):
        """Add objects to the environment for VSLAM testing"""
        if not self.world:
            raise RuntimeError("World not initialized. Call setup_world() first.")

        # Add some objects that provide good visual features for SLAM
        objects = [
            {"name": "wall_1", "position": (5.0, 0.0, 1.5), "size": (0.1, 10.0, 3.0)},
            {"name": "wall_2", "position": (0.0, 5.0, 1.5), "size": (10.0, 0.1, 3.0)},
            {"name": "table", "position": (2.0, 2.0, 0.4), "size": (1.0, 0.8, 0.8)},
            {"name": "box_1", "position": (2.5, 1.5, 0.25), "size": (0.5, 0.5, 0.5)},
            {"name": "poster_1", "position": (4.5, -0.5, 1.5), "size": (0.01, 1.0, 1.0)},
        ]

        for obj in objects:
            obj_path = f"/World/EnvObjects/{obj['name']}"

            # Create cube primitive for the object
            cube = UsdGeom.Cube.Define(self.world.stage, obj_path)
            cube.GetSizeAttr().Set(max(obj["size"]))
            cube.GetPrim().GetAttribute("xformOp:translate").Set(Gf.Vec3f(*obj["position"]))

            # Add collision and rigid body physics
            UsdPhysics.CollisionAPI.Apply(cube.GetPrim())
            UsdPhysics.RigidBodyAPI.Apply(cube.GetPrim())

            self.scene_objects.append(obj_path)

        print(f"Added {len(objects)} objects for VSLAM testing")

    def setup_complete_environment(self):
        """Set up the complete VSLAM testing environment"""
        print("Setting up complete VSLAM testing environment...")

        # Initialize world
        self.setup_world()

        # Add test environment objects
        self.add_test_environment()

        # Create and add a robot
        robot = RobotModel(name="vslam_test_robot", position=(0.0, 0.0, 0.1))
        self.add_robot(robot)

        print("Complete VSLAM testing environment set up successfully!")
        print(f"  - {len(self.robots)} robots")
        print(f"  - {len(self.scene_objects)} environment objects")


def main():
    """Main function to demonstrate the robot model setup"""
    print("Initializing Isaac Sim Robot Model for VSLAM Testing...")

    # Create the VSLAM testing environment
    env = VSLAMTestingEnvironment()

    # Set up the complete environment
    env.setup_complete_environment()

    # Print information about the robot
    if env.robots:
        robot = env.robots[0]
        print(f"\nRobot Information:")
        print(f"  Name: {robot.name}")
        print(f"  Position: {robot.position}")
        print(f"  Sensors: {list(robot.sensors.keys())}")

        # Print sensor information
        for sensor_name, sensor_info in robot.sensors.items():
            print(f"  {sensor_name}: {sensor_info}")


if __name__ == "__main__":
    main()