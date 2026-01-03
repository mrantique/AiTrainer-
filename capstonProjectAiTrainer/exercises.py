"""
exercises.py - Exercise Detection Module
Contains logic for Push-ups and Squats
Enhanced with dual-side detection and frame smoothing
"""

import numpy as np
from config import *


def calculate_angle(a, b, c):
    """Calculate angle between three points"""
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle_value = np.abs(radians * 180.0 / np.pi)

    if angle_value > 180.0:
        angle_value = 360 - angle_value

    return angle_value


# Frame smoothing state for push-ups
pushup_valid_frames = 0
REQUIRED_VALID_FRAMES = 2  # Must be valid for 2 consecutive frames


def detect_pushup(landmarks, mp_pose, stage):
    """
    Detect push-up exercise with DUAL-SIDE detection and frame smoothing

    Args:
        landmarks: MediaPipe pose landmarks
        mp_pose: MediaPipe pose module
        stage: Current stage ('up' or 'down')

    Returns:
        dict: Detection results
    """
    global pushup_valid_frames

    # Get landmarks for BOTH sides
    left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                     landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    left_elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                  landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
    left_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                  landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    left_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    left_knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                 landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
    left_ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                  landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]

    right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                      landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
    right_elbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                   landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
    right_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                   landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
    right_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                 landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    right_knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                  landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
    right_ankle = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x,
                   landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]

    # Calculate angles for BOTH sides
    left_elbow_angle = calculate_angle(left_shoulder, left_elbow, left_wrist)
    left_body_angle = calculate_angle(left_shoulder, left_hip, left_knee)

    right_elbow_angle = calculate_angle(right_shoulder, right_elbow, right_wrist)
    right_body_angle = calculate_angle(right_shoulder, right_hip, right_knee)

    # Choose the side with better visibility (more horizontal body angle indicates side view)
    # Side view body angle should be close to 180 degrees
    left_side_quality = abs(180 - left_body_angle)
    right_side_quality = abs(180 - right_body_angle)

    if left_side_quality < right_side_quality:
        # Use LEFT side
        shoulder = left_shoulder
        elbow = left_elbow
        wrist = left_wrist
        hip = left_hip
        knee = left_knee
        ankle = left_ankle
        elbow_angle = left_elbow_angle
        body_angle = left_body_angle
        side_used = "LEFT"
    else:
        # Use RIGHT side
        shoulder = right_shoulder
        elbow = right_elbow
        wrist = right_wrist
        hip = right_hip
        knee = right_knee
        ankle = right_ankle
        elbow_angle = right_elbow_angle
        body_angle = right_body_angle
        side_used = "RIGHT"

    # STRICT PUSH-UP VALIDATION - ALL must be true!

    # 1. Body must be HORIZONTAL (lying down position)
    body_horizontal = 160 < body_angle < 200

    # 2. Shoulder and hip MUST be at very similar Y-coordinates (not standing)
    shoulder_hip_diff = abs(shoulder[1] - hip[1])
    in_horizontal_position = shoulder_hip_diff < 0.2

    # 3. Wrist MUST be at ground level (below or at hip level)
    wrist_at_ground = wrist[1] > hip[1] - 0.05

    # 4. Legs must be extended (not kneeling or standing)
    hip_ankle_vertical_diff = abs(hip[1] - ankle[1])
    legs_extended = hip_ankle_vertical_diff < 0.25

    # 5. Person must be facing sideways (not front view)
    body_width = abs(shoulder[0] - hip[0])
    side_view = body_width < 0.35

    # ALL conditions must be TRUE for valid push-up
    current_frame_valid = (body_horizontal and in_horizontal_position and
                          wrist_at_ground and legs_extended and side_view)

    # FRAME SMOOTHING: Position must be valid for consecutive frames
    if current_frame_valid:
        pushup_valid_frames += 1
    else:
        pushup_valid_frames = 0

    # Only consider position valid after required consecutive frames
    valid_position = pushup_valid_frames >= REQUIRED_VALID_FRAMES

    # Detect rep only if ALL validation passes
    rep_counted = False
    new_stage = stage

    if valid_position:
        if elbow_angle > PUSHUP_UP:
            new_stage = "up"
        elif elbow_angle < PUSHUP_DOWN and stage == "up":
            new_stage = "down"
            rep_counted = True

        feedback = f"✓ GOOD FORM ({side_used})"
    else:
        feedback = "⚠ Get in Plank Position - Side View Required"
        new_stage = None  # Reset stage when not in valid position

    return {
        'angle': elbow_angle,
        'stage': new_stage,
        'rep_counted': rep_counted,
        'position_valid': valid_position,
        'feedback': feedback,
        'angle_position': elbow
    }


# Frame smoothing state for squats
squat_valid_frames = 0


def detect_squat(landmarks, mp_pose, stage):
    """
    Detect squat exercise with DUAL-SIDE detection and frame smoothing

    Args:
        landmarks: MediaPipe pose landmarks
        mp_pose: MediaPipe pose module
        stage: Current stage ('up' or 'down')

    Returns:
        dict: Detection results
    """
    global squat_valid_frames

    # Get landmarks for BOTH sides
    left_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    left_knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                 landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
    left_ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                  landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                     landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]

    right_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                 landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    right_knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                  landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
    right_ankle = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x,
                   landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
    right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                      landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]

    # Calculate knee angles for BOTH sides
    left_knee_angle = calculate_angle(left_hip, left_knee, left_ankle)
    right_knee_angle = calculate_angle(right_hip, right_knee, right_ankle)

    # Check uprightness for both sides
    left_upright = abs(left_shoulder[0] - left_hip[0]) < 0.3
    right_upright = abs(right_shoulder[0] - right_hip[0]) < 0.3

    # Use the side that's more upright (better side view)
    if left_upright:
        knee = left_knee
        knee_angle = left_knee_angle
        shoulder = left_shoulder
        hip = left_hip
        upright = left_upright
        side_used = "LEFT"
    else:
        knee = right_knee
        knee_angle = right_knee_angle
        shoulder = right_shoulder
        hip = right_hip
        upright = right_upright
        side_used = "RIGHT"

    # FRAME SMOOTHING: Position must be upright for consecutive frames
    if upright:
        squat_valid_frames += 1
    else:
        squat_valid_frames = 0

    # Only consider position valid after required consecutive frames
    valid_position = squat_valid_frames >= REQUIRED_VALID_FRAMES

    # Detect rep
    rep_counted = False
    new_stage = stage

    if valid_position:
        if knee_angle > SQUAT_UP:
            new_stage = "up"
        elif knee_angle < SQUAT_DOWN and stage == "up":
            new_stage = "down"
            rep_counted = True

        feedback = f"✓ GOOD FORM ({side_used})"
    else:
        feedback = "⚠ Stand Upright (Side View)"

    return {
        'angle': knee_angle,
        'stage': new_stage,
        'rep_counted': rep_counted,
        'position_valid': valid_position,
        'feedback': feedback,
        'angle_position': knee
    }