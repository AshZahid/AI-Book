# Manipulation Result message for Isaac Sim manipulation agents
# Defines the result of a completed manipulation task

# Header
std_msgs/Header header

# Goal ID
string goal_id

# Success status
bool success

# Execution time
float32 execution_time

# Final gripper state
geometry_msgs/PoseStamped final_gripper_pose
float32 final_gripper_width
bool object_grasped

# Error information
uint8 error_code  # 0=success, 1=collision, 2=timeout, 3=grasp_failure, 4=other
string error_message

# Performance metrics
float32 path_efficiency
float32 trajectory_smoothness
float32 force_profile_max