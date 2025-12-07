#!/usr/bin/env python3
"""
Video Quality Analyzer - Pre-flight Quality Checks

Analyzes videos for common quality issues:
- Low brightness (too dark)
- Low motion (static/boring)
- Duration issues (too short/too long)
- Potential watermarks (large static regions)

Does NOT reject videos - only flags them for review.
User makes final decision.

Usage:
  python docker/quality_checker.py /path/to/video.mp4

Output:
  JSON quality report with scores and flags
"""

import cv2
import numpy as np
import sys
import json
from pathlib import Path
import subprocess


def get_video_duration(video_path):
    """Get video duration using ffprobe"""
    cmd = [
        'ffprobe',
        '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        video_path
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except Exception as e:
        return 0.0


def analyze_brightness(video_path, sample_frames=30):
    """
    Analyze average brightness
    Returns: score 0-10 (10 = well lit, 0 = too dark)
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return 5.0  # Neutral if can't open
    
    brightness_values = []
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    sample_interval = max(1, frame_count // sample_frames)
    
    for i in range(0, frame_count, sample_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        if not ret:
            break
        
        # Convert to grayscale and get mean brightness
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        brightness_values.append(brightness)
    
    cap.release()
    
    if not brightness_values:
        return 5.0
    
    avg_brightness = np.mean(brightness_values)
    
    # Map 0-255 to 0-10 scale
    # Optimal range: 80-180 (mid grays)
    # Too dark: <60, Too bright: >200
    if avg_brightness < 60:
        score = (avg_brightness / 60) * 4  # 0-4 range
    elif avg_brightness > 200:
        score = 10 - ((avg_brightness - 200) / 55) * 3  # 7-10 range
    else:
        # Optimal range
        score = 7 + ((180 - abs(avg_brightness - 130)) / 50) * 3  # 7-10 range
    
    return max(0, min(10, score))


def analyze_motion(video_path, sample_frames=30):
    """
    Analyze motion/action in video
    Returns: score 0-10 (10 = lots of motion, 0 = static)
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return 5.0
    
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    sample_interval = max(1, frame_count // sample_frames)
    
    motion_scores = []
    prev_gray = None
    
    for i in range(0, frame_count, sample_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        if not ret:
            break
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        if prev_gray is not None:
            # Calculate frame difference
            diff = cv2.absdiff(prev_gray, gray)
            motion_score = np.mean(diff)
            motion_scores.append(motion_score)
        
        prev_gray = gray
    
    cap.release()
    
    if not motion_scores:
        return 5.0
    
    avg_motion = np.mean(motion_scores)
    
    # Map motion to 0-10 scale
    # Typical motion: 5-30 (normal video)
    # Low motion: <3 (static), High motion: >40 (action)
    if avg_motion < 3:
        score = (avg_motion / 3) * 3  # 0-3 range
    elif avg_motion > 40:
        score = 10  # Max score for high action
    else:
        score = 3 + ((avg_motion - 3) / 37) * 7  # 3-10 range
    
    return max(0, min(10, score))


def analyze_duration(video_path, min_duration=3, max_duration=60):
    """
    Check if duration is appropriate
    Returns: score 0-10, warnings
    """
    duration = get_video_duration(video_path)
    
    warnings = []
    if duration < min_duration:
        warnings.append(f"Too short ({duration:.1f}s < {min_duration}s)")
        score = (duration / min_duration) * 5
    elif duration > max_duration:
        warnings.append(f"Too long ({duration:.1f}s > {max_duration}s)")
        score = max(5, 10 - ((duration - max_duration) / max_duration) * 5)
    else:
        score = 10
    
    return score, duration, warnings


def detect_watermark(video_path, sample_frames=10):
    """
    Heuristic watermark detection
    Looks for large static high-contrast regions
    Returns: score 0-10 (10 = no watermark, 0 = large watermark)
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return 10.0  # Assume no watermark if can't analyze
    
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    sample_interval = max(1, frame_count // sample_frames)
    
    # Sample frames
    frames = []
    for i in range(0, frame_count, sample_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    
    cap.release()
    
    if len(frames) < 2:
        return 10.0
    
    # Find static regions (same across frames)
    # This is a simple heuristic - real watermark detection is complex
    first_frame = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    static_mask = np.ones_like(first_frame, dtype=np.uint8) * 255
    
    for frame in frames[1:]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        diff = cv2.absdiff(first_frame, gray)
        # Regions with very low difference are "static"
        static_regions = (diff < 10).astype(np.uint8) * 255
        static_mask = cv2.bitwise_and(static_mask, static_regions)
    
    # Calculate percentage of static pixels
    static_percentage = (np.sum(static_mask) / (static_mask.size * 255)) * 100
    
    # Penalize if large static regions (potential watermark)
    # >30% static = likely watermark or very static video
    if static_percentage > 30:
        score = max(0, 10 - (static_percentage - 30) / 7)
    else:
        score = 10
    
    return max(0, min(10, score))


def analyze_quality(video_path):
    """
    Comprehensive quality analysis
    Returns quality report with scores and flags
    """
    print(f"[Quality Check] Analyzing: {Path(video_path).name}")
    
    # Run all checks
    brightness_score = analyze_brightness(video_path)
    motion_score = analyze_motion(video_path)
    duration_score, duration, duration_warnings = analyze_duration(video_path)
    watermark_score = detect_watermark(video_path)
    
    # Calculate overall quality score (weighted average)
    overall_score = (
        brightness_score * 0.3 +  # 30% weight
        motion_score * 0.4 +       # 40% weight (most important)
        duration_score * 0.2 +     # 20% weight
        watermark_score * 0.1      # 10% weight
    )
    
    # Generate flags
    flags = []
    if brightness_score < 4:
        flags.append("low_brightness")
    if motion_score < 3:
        flags.append("low_motion")
    if duration_score < 7:
        flags.extend(duration_warnings)
    if watermark_score < 6:
        flags.append("potential_watermark")
    
    # Build report
    report = {
        "quality_score": round(overall_score, 1),
        "metrics": {
            "brightness": round(brightness_score, 1),
            "motion": round(motion_score, 1),
            "duration_score": round(duration_score, 1),
            "watermark": round(watermark_score, 1)
        },
        "duration": round(duration, 1),
        "flags": flags,
        "recommendation": get_recommendation(overall_score, flags)
    }
    
    return report


def get_recommendation(score, flags):
    """Get recommendation based on score and flags"""
    if score >= 7 and len(flags) == 0:
        return "GOOD - Process normally"
    elif score >= 5:
        return "FAIR - Review before upload"
    else:
        return "POOR - Manual check recommended"


def main():
    if len(sys.argv) < 2:
        print("Usage: python quality_checker.py <video_path>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    
    if not Path(video_path).exists():
        print(f"Error: Video not found: {video_path}")
        sys.exit(1)
    
    try:
        report = analyze_quality(video_path)
        
        # Print report
        print("\n" + "="*60)
        print(f"QUALITY REPORT: {Path(video_path).name}")
        print("="*60)
        print(f"\nOverall Score: {report['quality_score']}/10")
        print(f"\nMetrics:")
        print(f"  Brightness: {report['metrics']['brightness']}/10")
        print(f"  Motion:     {report['metrics']['motion']}/10")
        print(f"  Duration:   {report['metrics']['duration_score']}/10 ({report['duration']}s)")
        print(f"  Watermark:  {report['metrics']['watermark']}/10")
        
        if report['flags']:
            print(f"\n⚠️  Flags: {', '.join(report['flags'])}")
        else:
            print(f"\n✅ No quality issues detected")
        
        print(f"\nRecommendation: {report['recommendation']}")
        print("="*60 + "\n")
        
        # Output JSON for scripting
        print(json.dumps(report, indent=2))
        
    except Exception as e:
        print(f"Error analyzing video: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
