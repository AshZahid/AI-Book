# Manipulation Goal message for Isaac Sim manipulation agents
# Defines a manipulation task goal with target pose and constraints

# Header
std_msgs/Header header

# Goal ID
string goal_id

# Target pose for manipulation
geometry_msgs/PoseStamped target_pose

# Object to manipulate
string object_name
string object_class

# Manipulation type (0=grasp, 1=place, 2=move, 3=release)
uint8 manipulation_type

# Gripper configuration
float32 gripper_width
float32 gripper_force_limit

# Constraints
float32 position_tolerance
float32 orientation_tolerance
float32 max_approach_velocity
bool allow_pregrasp

# Priority (0=low, 1=normal, 2=high, 3=critical)
uint8 priority