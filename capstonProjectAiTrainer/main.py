"""
main.py - AI Fitness Trainer Main Program
Runs the fitness tracking application with exercise detection
"""

import cv2
import mediapipe as mp
import numpy as np

# Import our custom modules
from config import *
from utils import play_beep, show_summary_window
from exercises import detect_pushup, detect_squat
import exercises  # Import module to reset frame counters
# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
pose = mp_pose.Pose(
    min_detection_confidence=MIN_DETECTION_CONFIDENCE,
    min_tracking_confidence=MIN_TRACKING_CONFIDENCE
)

# Initialize video capture
cap = cv2.VideoCapture(CAMERA_INDEX)

if not cap.isOpened():
    print("=" * 70)
    print("❌ ERROR: Cannot open camera!")
    print("=" * 70)
    print("Please check if:")
    print("  1. Camera is connected")
    print("  2. No other application is using the camera")
    print("  3. Try changing CAMERA_INDEX in config.py from 0 to 1")
    print("=" * 70)
    exit()

# State variables
current_exercise = None  # 'pushup' or 'squat'
counter = 0
stage = None
calories_burned = 0.0

# Print welcome message
print("=" * 70)
print("🏋️  AI FITNESS TRAINER - PUSH-UPS & SQUATS  🏋️")
print("=" * 70)
print("\n📋 INSTRUCTIONS:")
print("   1️⃣  Press 'P' for Push-ups | 'S' for Squats")
print("   2️⃣  Position yourself properly:")
print("      • All exercises: SIDE VIEW to camera")
print("      • Stand 5-6 feet from camera")
print("   3️⃣  Start exercising!")
print("\n⌨️  CONTROLS:")
print("   Q = Quit | R = Reset Counter")
print("   P = Push-ups | S = Squats")
print("=" * 70)

# Main loop
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("ERROR: Cannot read frame from camera!")
        break

    # Flip frame horizontally for mirror view
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    # Process frame with MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rgb_frame.flags.writeable = False
    results = pose.process(rgb_frame)
    rgb_frame.flags.writeable = True
    frame = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2BGR)

    # Add semi-transparent overlay for better text visibility
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 120), COLOR_BACKGROUND, -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    # Initialize feedback variables
    position_text = ""
    position_color = (0, 0, 0)

    # Exercise detection logic
    try:
        if results.pose_landmarks is not None and current_exercise:
            landmarks = results.pose_landmarks.landmark

            # Detect exercise based on current mode
            if current_exercise == 'pushup':
                result = detect_pushup(landmarks, mp_pose, stage)
            elif current_exercise == 'squat':
                result = detect_squat(landmarks, mp_pose, stage)
            else:
                result = None

            # Process result
            if result:
                # Update stage
                stage = result['stage']

                # Count rep if completed
                if result['rep_counted']:
                    counter += 1
                    if current_exercise == 'pushup':
                        calories_burned = counter * CALORIES_PER_PUSHUP
                        print(f"✓ Push-up #{counter} | Calories: {calories_burned:.1f}")
                    elif current_exercise == 'squat':
                        calories_burned = counter * CALORIES_PER_SQUAT
                        print(f"✓ Squat #{counter} | Calories: {calories_burned:.1f}")
                    play_beep()

                # Get feedback
                position_text = result['feedback']
                position_color = COLOR_GOOD_FORM if result['position_valid'] else COLOR_ADJUST

                # Draw angle on screen
                angle_pos = tuple(np.multiply(result['angle_position'], [w, h]).astype(int))
                cv2.circle(frame, angle_pos, 8, (0, 255, 255), -1)
                cv2.putText(frame, f"{int(result['angle'])}°",
                           (angle_pos[0] + 20, angle_pos[1]),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2, cv2.LINE_AA)

            # Draw position status bar at bottom
            if position_text:
                overlay_bottom = frame.copy()
                cv2.rectangle(overlay_bottom, (0, h - 60), (w, h), position_color, -1)
                cv2.addWeighted(overlay_bottom, 0.8, frame, 0.2, 0, frame)
                cv2.putText(frame, position_text, (20, h - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)

                # Show frame smoothing indicator
                if result['position_valid']:
                    smoothing_text = "✓ LOCKED"
                    cv2.putText(frame, smoothing_text, (w - 150, h - 20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv2.LINE_AA)
                else:
                    # Show progress toward lock
                    if current_exercise == 'pushup':
                        progress = exercises.pushup_valid_frames
                    else:
                        progress = exercises.squat_valid_frames
                    smoothing_text = f"Stabilizing {progress}/2"
                    cv2.putText(frame, smoothing_text, (w - 200, h - 20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2, cv2.LINE_AA)

            # Draw skeleton
            mp_drawing.draw_landmarks(
                frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=3, circle_radius=4),
                mp_drawing.DrawingSpec(color=(0, 200, 255), thickness=3, circle_radius=3)
            )

    except Exception as e:
        # Silently handle errors (landmarks not detected, etc.)
        pass

    # UI Elements
    if current_exercise:
        # Exercise name and color
        exercise_names = {
            'pushup': ('PUSH-UPS 💪', COLOR_PUSHUP),
            'squat': ('SQUATS 🦵', COLOR_SQUAT)
        }

        exercise_name, exercise_color = exercise_names.get(current_exercise, ('EXERCISE', (100, 100, 100)))

        # Exercise name box
        cv2.rectangle(frame, (20, 20), (300, 80), exercise_color, -1)
        cv2.rectangle(frame, (20, 20), (300, 80), (255, 255, 255), 3)
        cv2.putText(frame, exercise_name, (35, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 3, cv2.LINE_AA)

        # Counter box
        cv2.rectangle(frame, (320, 20), (520, 80), (60, 60, 60), -1)
        cv2.rectangle(frame, (320, 20), (520, 80), (0, 255, 100), 3)
        cv2.putText(frame, f'REPS: {counter}', (340, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 100), 3, cv2.LINE_AA)

        # Calories box
        cv2.rectangle(frame, (540, 20), (800, 80), (60, 60, 60), -1)
        cv2.rectangle(frame, (540, 20), (800, 80), (255, 100, 0), 3)
        cv2.putText(frame, f'🔥 {calories_burned:.1f} cal', (560, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)

        # Stage indicator
        if stage:
            stage_color = (0, 255, 0) if stage == "up" else (255, 165, 0)
            cv2.circle(frame, (w - 80, 50), 35, stage_color, -1)
            cv2.circle(frame, (w - 80, 50), 35, (255, 255, 255), 3)

    else:
        # Selection screen
        cv2.rectangle(frame, (w // 2 - 280, h // 2 - 120),
                     (w // 2 + 280, h // 2 + 120), (40, 40, 40), -1)
        cv2.rectangle(frame, (w // 2 - 280, h // 2 - 120),
                     (w // 2 + 280, h // 2 + 120), (255, 255, 255), 3)

        cv2.putText(frame, 'SELECT EXERCISE', (w // 2 - 180, h // 2 - 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3, cv2.LINE_AA)
        cv2.putText(frame, 'P - Push-ups', (w // 2 - 120, h // 2),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (100, 200, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, 'S - Squats', (w // 2 - 120, h // 2 + 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (100, 200, 255), 2, cv2.LINE_AA)

    # Controls at bottom
    controls_text = 'Q: Quit | R: Reset | P: Push-ups | S: Squats'
    cv2.putText(frame, controls_text, (20, h - 10),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)

    # Display frame
    cv2.imshow('AI Fitness Trainer', frame)

    # Keyboard controls
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break
    elif key == ord('r'):
        counter = 0
        stage = None
        calories_burned = 0.0
        exercises.pushup_valid_frames = 0  # Reset frame counter
        exercises.squat_valid_frames = 0   # Reset frame counter
        print("✓ Counter reset!")
    elif key == ord('p'):
        current_exercise = 'pushup'
        counter = 0
        stage = None
        calories_burned = 0.0
        exercises.pushup_valid_frames = 0  # Reset frame counter
        exercises.squat_valid_frames = 0   # Reset frame counter
        print("\n🏋️ Push-up mode activated!")
    elif key == ord('s'):
        current_exercise = 'squat'
        counter = 0
        stage = None
        calories_burned = 0.0
        exercises.pushup_valid_frames = 0  # Reset frame counter
        exercises.squat_valid_frames = 0   # Reset frame counter
        print("\n🦵 Squat mode activated!")

# Cleanup
cap.release()
cv2.destroyAllWindows()
pose.close()

# Show summary window if user completed any reps
if counter > 0 and current_exercise:
    show_summary_window(current_exercise, counter, calories_burned)

# Print final summary
print("\n" + "=" * 70)
print("📊 WORKOUT SUMMARY")
print("=" * 70)
if current_exercise:
    exercise_display_names = {
        'pushup': 'Push-ups',
        'squat': 'Squats'
    }
    final_exercise_name = exercise_display_names.get(current_exercise, current_exercise)
    print(f"Exercise: {final_exercise_name}")
    print(f"Total Reps: {counter}")
    print(f"Calories Burned: {calories_burned:.2f} cal")
print("=" * 70)
print("💪 Great work! Keep it up!")
print("=" * 70) 