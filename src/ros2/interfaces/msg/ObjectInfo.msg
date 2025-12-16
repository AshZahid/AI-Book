# Object Information message for Isaac Sim manipulation agents
# Defines properties of objects in the environment

# Object ID
string object_id

# Object name
string name

# Pose of the object
geometry_msgs/PoseStamped pose

# Object dimensions (x, y, z in meters)
float32[3] dimensions

# Object mass (in kg)
float32 mass

# Object category (e.g., "cup", "box", "tool")
string category

# Physical properties
float32 friction_coefficient
float32 restitution  # bounciness
bool is_graspable

# Visual properties
string color
string material
string texture