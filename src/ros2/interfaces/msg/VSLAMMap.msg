# VSLAM Map message for Isaac Sim VSLAM agents
# Defines the complete map structure from the VSLAM system

# Header
std_msgs/Header header

# List of keyframes
geometry_msgs/PoseStamped[] keyframes

# List of landmarks
geometry_msgs/PointStamped[] landmarks

# Covariance information for landmarks
float32[] landmark_covariances

# Map ID
string map_id

# Map creation timestamp
builtin_interfaces/Time creation_time

# Map size information
uint32 total_features
uint32 total_keyframes