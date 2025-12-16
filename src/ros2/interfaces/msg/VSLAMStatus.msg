# VSLAM Status message for Isaac Sim VSLAM agents
# Defines the status of the VSLAM system including tracking quality and map information

# Header
std_msgs/Header header

# Tracking status (0=not tracking, 1=coarse tracking, 2=fine tracking)
uint8 tracking_status

# Map quality metrics
float32 map_quality_score
uint32 keyframe_count
uint32 landmark_count

# Performance metrics
float32 processing_time_ms
float32 fps

# Tracking confidence
float32 tracking_confidence

# Status message
string status_message

# Error codes (0=ok, 1=lost, 2=degraded, 3=error)
uint8 error_code