"""
utils.py - Utility Functions
Contains helper functions for sound, quotes, and summary display
"""

import cv2
import numpy as np
import random

# Try to import winsound (Windows only)
try:
    import winsound
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False


def play_beep():
    """Play a beep sound when rep is completed"""
    try:
        if SOUND_AVAILABLE:
            # Windows beep: frequency 1000Hz, duration 100ms
            winsound.Beep(1000, 100)
        else:
            print("🔔")
    except RuntimeError:
        # Fallback if sound fails
        print("🔔")


def get_motivational_quote():
    """Get a random motivational quote"""
    quotes = [
        "The only bad workout is the one that didn't happen!",
        "Your body can stand almost anything. It's your mind you have to convince.",
        "Success is the sum of small efforts repeated day in and day out.",
        "Don't stop when you're tired. Stop when you're done!",
        "The pain you feel today will be the strength you feel tomorrow.",
        "Push yourself because no one else is going to do it for you.",
        "Great things never come from comfort zones.",
        "Believe in yourself and all that you are!",
        "The difference between try and triumph is a little umph!",
        "You're stronger than you think!",
        "Yoga is the journey of the self, through the self, to the self.",
        "The pose begins when you want to leave it.",
        "Breathe in peace, breathe out stress.",
        "Balance is not something you find, it's something you create."
    ]
    return random.choice(quotes)


def show_summary_window(exercise_type, reps, calories, hold_time=0):
    """
    Display a summary window with workout results

    Args:
        exercise_type: Type of exercise ('pushup', 'squat', etc.)
        reps: Number of repetitions completed
        calories: Total calories burned
        hold_time: Time pose was held (for yoga, in seconds)
    """
    # Create a blank image for summary (900x700)
    summary = np.zeros((700, 900, 3), dtype=np.uint8)
    summary[:] = (245, 245, 245)  # Light gray background

    # Add subtle gradient at top
    for i in range(200):
        color_val = 245 - int(i * 0.15)
        cv2.line(summary, (0, i), (900, i), (color_val, color_val, color_val + 10), 1)

    # Title "WORKOUT COMPLETED" - Large and bold
    title_text = "WORKOUT COMPLETED"
    # Draw shadow for depth
    cv2.putText(summary, title_text, (152, 102),
                cv2.FONT_HERSHEY_DUPLEX, 2.2, (100, 100, 100), 4, cv2.LINE_AA)
    # Main title
    cv2.putText(summary, title_text, (150, 100),
                cv2.FONT_HERSHEY_DUPLEX, 2.2, (50, 180, 80), 4, cv2.LINE_AA)

    # Decorative line under title
    cv2.line(summary, (150, 120), (750, 120), (50, 180, 80), 3)

    # Exercise details section
    exercise_names = {
        'pushup': 'Push-ups',
        'squat': 'Squats',
        'tree': 'Vrksasana',
        'warrior2': 'Virabhadrasana II',
        'triangle': 'Trikonasana',
        'padahastasana': 'Padahastasana',
        'bhujangasana': 'Bhujangasana'
    }

    exercise_display_name = exercise_names.get(exercise_type, exercise_type.upper())

    # Exercise name and stats
    y_pos = 220
    if exercise_type in ['tree', 'warrior2', 'triangle', 'padahastasana', 'bhujangasana']:
        # Yoga pose - show hold time
        exercise_text = f"{exercise_display_name}"
        cv2.putText(summary, exercise_text, (180, y_pos),
                    cv2.FONT_HERSHEY_DUPLEX, 1.6, (40, 40, 40), 3, cv2.LINE_AA)

        # Hold time
        y_pos = 300
        hold_text = f"Hold Time: {int(hold_time)}s"
        cv2.putText(summary, hold_text, (280, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (40, 40, 40), 2, cv2.LINE_AA)
    else:
        # Exercise - show reps
        exercise_text = f"{exercise_display_name}: {reps} reps"
        cv2.putText(summary, exercise_text, (220, y_pos),
                    cv2.FONT_HERSHEY_DUPLEX, 1.8, (40, 40, 40), 3, cv2.LINE_AA)

    # Calories burned section
    y_pos = 380
    calories_label = "Total calories burned:"
    cv2.putText(summary, calories_label, (200, y_pos),
                cv2.FONT_HERSHEY_SIMPLEX, 1.3, (40, 40, 40), 2, cv2.LINE_AA)

    # Calories number - bigger and highlighted
    calories_text = f"{calories:.1f} cal"
    cv2.putText(summary, calories_text, (320, y_pos + 70),
                cv2.FONT_HERSHEY_DUPLEX, 2.0, (255, 100, 50), 4, cv2.LINE_AA)

    # Quote section - elegant box
    quote = get_motivational_quote()

    # Quote box with subtle border
    cv2.rectangle(summary, (80, 500), (820, 630), (220, 220, 230), -1)
    cv2.rectangle(summary, (80, 500), (820, 630), (180, 180, 190), 2)

    # Word wrap the quote
    words = quote.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + word + " "
        if len(test_line) > 50:
            lines.append(current_line.strip())
            current_line = word + " "
        else:
            current_line = test_line

    if current_line:
        lines.append(current_line.strip())

    # Opening quote mark
    cv2.putText(summary, '"', (100, 550),
                cv2.FONT_HERSHEY_COMPLEX, 1.5, (100, 100, 100), 2, cv2.LINE_AA)

    # Draw quote lines
    y_offset = 570
    for line in lines:
        cv2.putText(summary, line, (140, y_offset),
                    cv2.FONT_HERSHEY_COMPLEX_SMALL, 1.0, (80, 80, 80), 1, cv2.LINE_AA)
        y_offset += 30

    # Closing quote mark
    cv2.putText(summary, '"', (780, y_offset - 10),
                cv2.FONT_HERSHEY_COMPLEX, 1.5, (100, 100, 100), 2, cv2.LINE_AA)

    # Footer instruction
    cv2.putText(summary, 'Press any key to close', (330, 670),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (120, 120, 120), 1, cv2.LINE_AA)

    # Show the summary window
    cv2.imshow('Workout Summary', summary)
    cv2.waitKey(0)
    cv2.destroyWindow('Workout Summary')