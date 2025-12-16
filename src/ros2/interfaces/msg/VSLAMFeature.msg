# VSLAM Feature message for Isaac Sim VSLAM agents
# Defines a single visual feature detected by the VSLAM system

# Feature ID
uint32 id

# 2D image coordinates
float32 u
float32 v

# 3D world coordinates (if available)
float32 x
float32 y
float32 z

# Feature descriptor (simplified)
float32[64] descriptor

# Feature response (strength)
float32 response

# Pyramid level
uint8 octave

# Tracking status (0=lost, 1=tracked, 2=new)
uint8 status