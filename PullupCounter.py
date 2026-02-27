"""
Pull-up Counter using OpenCV and MediaPipe

Automatically counts pull-ups from video using pose estimation.
"""

import cv2
import numpy as np
import time
import urllib.request
import os
import argparse

def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description='AI-powered Pull-up Counter')
    parser.add_argument('-v', '--video', type=str, default='test_video.mp4',
                        help='Path to input video file (default: test_video.mp4)')
    parser.add_argument('-r', '--rotate', type=int, choices=[0, 1, 2], default=2,
                        help='Rotation: 0=90°CW, 1=180°, 2=90°CCW (default: 2)')
    parser.add_argument('--top-threshold', type=float, default=0.68,
                        help='Y-threshold for top position (default: 0.68)')
    parser.add_argument('--bottom-threshold', type=float, default=0.70,
                        help='Y-threshold for bottom position (default: 0.70)')
    parser.add_argument('--no-display', action='store_true',
                        help='Run without display window')
    return parser.parse_args()

# Parse arguments
args = parse_arguments()

# Download MediaPipe pose model if not present
MODEL_PATH = "pose_landmarker_lite.task"
if not os.path.exists(MODEL_PATH):
    print("Downloading pose model...")
    url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
    urllib.request.urlretrieve(url, MODEL_PATH)
    print("Model downloaded!")

# Import MediaPipe
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Initialize MediaPipe Pose Landmarker
base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.PoseLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    min_pose_detection_confidence=0.5,
    min_pose_presence_confidence=0.5,
    min_tracking_confidence=0.5
)
pose_landmarker = vision.PoseLandmarker.create_from_options(options)

# Configuration from arguments
VIDEO_PATH = args.video
ROTATION_MAP = {0: cv2.ROTATE_90_CLOCKWISE, 1: cv2.ROTATE_180, 2: cv2.ROTATE_90_COUNTERCLOCKWISE}
MANUAL_ROTATION_CODE = ROTATION_MAP.get(args.rotate)
TOP_Y_THRESHOLD = args.top_threshold
BOTTOM_Y_THRESHOLD = args.bottom_threshold
MESSAGE_DISPLAY_DURATION_FRAMES = 30

# State variables
pullup_count = 0
current_pullup_state = "down"
display_message = ""
message_frames_left = 0

# Video capture
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print(f"Error: Could not open video file at {VIDEO_PATH}")
    exit()

original_frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
original_frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

print(f"Video Resolution: {original_frame_width}x{original_frame_height}, FPS: {fps}")

# Main processing loop
frame_count = 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("End of video.")
        break

    frame_count += 1
    
    if MANUAL_ROTATION_CODE is not None:
        frame = cv2.rotate(frame, MANUAL_ROTATION_CODE)

    frame_height, frame_width, _ = frame.shape

    # Convert to RGB for MediaPipe
    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
    timestamp_ms = int(frame_count * (1000 / fps))
    
    # Detect pose
    results = pose_landmarker.detect_for_video(mp_image, timestamp_ms)
    image = frame.copy()

    # Process landmarks
    if results.pose_landmarks:
        pose_landmarks = results.pose_landmarks[0]
        
        # Draw landmarks
        for landmark in pose_landmarks:
            x = int(landmark.x * frame_width)
            y = int(landmark.y * frame_height)
            cv2.circle(image, (x, y), 3, (245, 66, 230), -1)

        try:
            # Get shoulder positions (landmarks 11 and 12)
            left_shoulder_y = pose_landmarks[11].y
            right_shoulder_y = pose_landmarks[12].y
            avg_shoulder_y = (left_shoulder_y + right_shoulder_y) / 2

            # Draw threshold lines
            top_line_y = int(TOP_Y_THRESHOLD * frame_height)
            bottom_line_y = int(BOTTOM_Y_THRESHOLD * frame_height)
            cv2.line(image, (0, top_line_y), (frame_width, top_line_y), (0, 255, 255), 2)
            cv2.line(image, (0, bottom_line_y), (frame_width, bottom_line_y), (255, 0, 255), 2)

            # Pull-up counting logic
            if current_pullup_state == "down":
                if avg_shoulder_y < TOP_Y_THRESHOLD:
                    current_pullup_state = "up"
            elif current_pullup_state == "up":
                if avg_shoulder_y > BOTTOM_Y_THRESHOLD:
                    pullup_count += 1
                    current_pullup_state = "down"
                    display_message = "PULL-UP!"
                    message_frames_left = MESSAGE_DISPLAY_DURATION_FRAMES

            # Display debug info
            cv2.putText(image, f'Shoulder Y: {avg_shoulder_y:.2f}', (10, frame_height - 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(image, f'State: {current_pullup_state}', (10, frame_height - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

        except Exception as e:
            pass

    # Display pull-up count
    cv2.putText(image, f'Pull-ups: {pullup_count}', (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3, cv2.LINE_AA)

    # Display temporary message
    if message_frames_left > 0:
        text_size = cv2.getTextSize(display_message, cv2.FONT_HERSHEY_SIMPLEX, 2, 4)[0]
        text_x = (frame_width - text_size[0]) // 2
        text_y = (frame_height + text_size[1]) // 2
        cv2.putText(image, display_message, (text_x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4, cv2.LINE_AA)
        message_frames_left -= 1

    # Show display window unless disabled
    if not args.no_display:
        cv2.imshow('Pull-up Counter', image)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    else:
        # Print progress for non-display mode
        if pullup_count != getattr(parse_arguments, 'last_count', 0):
            print(f"Pull-up #{pullup_count} detected!")
            parse_arguments.last_count = pullup_count

cap.release()
cv2.destroyAllWindows()
print(f"Processing finished. Total Pull-ups: {pullup_count}")
