#!/usr/bin/env python3
"""
Scene-Aware Thumbnail Picker - OpenCV Edition
Analyzes video frames and picks the 3 best based on:
  - Sharpness (Laplacian variance)
  - Motion energy (frame difference)
  - Color variance (more colorful = better)
  - Face detection (optional, if faces present)
"""
import sys
import os
import cv2
import numpy as np

def calculate_sharpness(frame):
    """Higher is sharper (Laplacian variance)"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    return laplacian.var()

def calculate_color_variance(frame):
    """Higher is more colorful"""
    return np.std(frame)

def calculate_motion(prev_frame, curr_frame):
    """Frame difference = motion intensity"""
    if prev_frame is None:
        return 0
    diff = cv2.absdiff(curr_frame, prev_frame)
    return np.sum(diff)

def detect_faces(frame):
    """Count faces (bonus score)"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    return len(faces)

def score_frame(prev_frame, curr_frame):
    """Composite score for frame quality"""
    sharpness = calculate_sharpness(curr_frame)
    color_var = calculate_color_variance(curr_frame)
    motion = calculate_motion(prev_frame, curr_frame)
    faces = detect_faces(curr_frame)
    
    # Weighted scoring
    score = (
        sharpness * 0.4 +       # Sharpness most important
        color_var * 0.3 +       # Colorful attracts eyes
        motion * 0.0001 +       # Motion adds interest (scaled down)
        faces * 50              # Faces = human connection
    )
    
    return score

def pick_best_thumbnails(video_path, output_dir, video_name, num_thumbs=3):
    """Main function: analyze video and extract best frames"""
    
    print(f"[Thumbnail] Analyzing: {video_path}")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[Thumbnail] ERROR: Cannot open video")
        return []
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Analyze only first 10 seconds (or full video if shorter)
    max_analyze_frames = min(int(fps * 10), total_frames)
    
    print(f"[Thumbnail] FPS: {fps}, analyzing first {max_analyze_frames} frames")
    
    scored_frames = []
    prev_frame = None
    frame_idx = 0
    
    while frame_idx < max_analyze_frames:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Skip every 3rd frame to speed up (analyze ~10 fps)
        if frame_idx % 3 != 0:
            frame_idx += 1
            continue
        
        try:
            score = score_frame(prev_frame, frame)
            scored_frames.append((score, frame_idx, frame.copy()))
        except Exception as e:
            print(f"[Thumbnail] Warning: Frame {frame_idx} error: {e}")
        
        prev_frame = frame
        frame_idx += 1
    
    cap.release()
    
    if len(scored_frames) < num_thumbs:
        print(f"[Thumbnail] Warning: Only {len(scored_frames)} frames analyzed")
        num_thumbs = len(scored_frames)
    
    # Sort by score (highest first) and pick top N
    scored_frames.sort(reverse=True, key=lambda x: x[0])
    best_frames = scored_frames[:num_thumbs]
    
    # Save thumbnails
    os.makedirs(output_dir, exist_ok=True)
    saved_paths = []
    
    for i, (score, frame_idx, frame) in enumerate(best_frames, 1):
        timestamp = frame_idx / fps
        output_path = os.path.join(output_dir, f"{video_name}_thumb_{i:02d}.jpg")
        
        # Save with high quality
        cv2.imwrite(output_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        
        saved_paths.append(output_path)
        print(f"[Thumbnail] #{i} - Score: {score:.1f}, Frame: {frame_idx}, Time: {timestamp:.1f}s → {output_path}")
    
    return saved_paths

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 thumbnail_picker.py <video_path> <output_dir> <video_name>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_dir = sys.argv[2]
    video_name = sys.argv[3]
    
    thumbnails = pick_best_thumbnails(video_path, output_dir, video_name)
    
    if thumbnails:
        print(f"[Thumbnail] SUCCESS: Generated {len(thumbnails)} thumbnails")
    else:
        print(f"[Thumbnail] FAILED: No thumbnails generated")
        sys.exit(1)
