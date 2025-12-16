# VSLAM Pose Estimation message
# Contains pose information from Visual Simultaneous Localization and Mapping

# Pose information
geometry_msgs/Pose pose
float64 tracking_confidence
float64 mapping_confidence
int32 tracking_status  # 0=lost, 1=tracking, 2=localized

# Timestamp information
builtin_interfaces/Time stamp
string frame_id

# Covariance information (optional)
float64[36] covariance