# VSLAM Feature Map message
# Contains feature map information from Visual Simultaneous Localization and Mapping

# Feature points in the map
geometry_msgs/Point[] feature_points
int32[] feature_ids
float64[] feature_descriptors

# Map information
string map_id
builtin_interfaces/Time map_creation_time
int32 total_features

# Tracking information
float64 map_quality_score
int32 tracking_frame_count