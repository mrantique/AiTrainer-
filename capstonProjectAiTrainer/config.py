"""
config.py - Configuration Settings
Contains all thresholds, calorie rates, and constants
"""

# ============================================================================
# CALORIE BURN RATES
# ============================================================================
CALORIES_PER_PUSHUP = 0.32  # Calories per push-up rep
CALORIES_PER_SQUAT = 0.4    # Calories per squat rep
CALORIES_PER_LUNGE = 0.35   # Calories per lunge rep
CALORIES_PER_MINUTE_YOGA = 3.5  # Calories per minute of yoga


# ============================================================================
# EXERCISE ANGLE THRESHOLDS
# ============================================================================

# Push-up thresholds (elbow angle)
PUSHUP_UP = 130    # Angle when arms are extended (up position)
PUSHUP_DOWN = 100  # Angle when chest is near ground (down position)

# Squat thresholds (knee angle)
SQUAT_UP = 160     # Angle when standing (up position)
SQUAT_DOWN = 90    # Angle when squatting down (down position)

# Lunge thresholds (front knee angle) - SIMPLIFIED
LUNGE_UP = 150     # Angle when standing (up position)
LUNGE_DOWN = 120   # Angle when lunging down (down position)


# ============================================================================
# YOGA POSE THRESHOLDS
# ============================================================================

# Tree Pose
TREE_KNEE_ANGLE_MIN = 80   # Minimum bent knee angle
TREE_KNEE_ANGLE_MAX = 110  # Maximum bent knee angle
TREE_KNEE_SEPARATION = 0.15  # Minimum knee separation distance

# Warrior II
WARRIOR2_KNEE_ANGLE_MIN = 80   # Minimum front knee angle
WARRIOR2_KNEE_ANGLE_MAX = 110  # Maximum front knee angle
WARRIOR2_ARM_EXTENSION = 0.4   # Minimum arm separation distance

# Triangle Pose
TRIANGLE_HIP_ANGLE_MIN = 130   # Minimum hip angle
TRIANGLE_HIP_ANGLE_MAX = 160   # Maximum hip angle

# Padahastasana (Forward Bend)
PADAHASTASANA_HIP_ANGLE = 90   # Maximum hip angle for forward bend

# Bhujangasana (Cobra)
BHUJANGASANA_BACK_ANGLE = 160  # Minimum back extension angle


# ============================================================================
# MEDIAPIPE SETTINGS
# ============================================================================
MIN_DETECTION_CONFIDENCE = 0.4  # Lowered for better detection (was 0.5)
MIN_TRACKING_CONFIDENCE = 0.4   # Lowered for better tracking (was 0.5)


# ============================================================================
# CAMERA SETTINGS
# ============================================================================
CAMERA_INDEX = 0  # Default camera (0 = built-in, 1 = external)


# ============================================================================
# UI COLORS (BGR format for OpenCV)
# ============================================================================
COLOR_PUSHUP = (50, 150, 255)   # Blue
COLOR_SQUAT = (255, 150, 50)    # Orange
COLOR_LUNGE = (100, 200, 100)   # Green
COLOR_YOGA = (255, 100, 200)    # Pink
COLOR_GOOD_FORM = (0, 200, 0)   # Green
COLOR_ADJUST = (0, 165, 255)    # Orange
COLOR_BACKGROUND = (40, 40, 40) # Dark gray