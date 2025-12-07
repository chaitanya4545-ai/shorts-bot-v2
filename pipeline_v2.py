"""
Final working version without text first, then we'll add text support later
"""

import subprocess
import pathlib
import sys

# ==== CONFIG ====
INPUT_DIR = pathlib.Path("downloads")
OUTPUT_DIR = pathlib.Path("processed")
OUTPUT_DIR.mkdir(exist_ok=True)

MAX_CLIPS_PER_RUN = 20
MAX_DURATION = 20
FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
# =================

def process_video(in_path: pathlib.Path, out_path: pathlib.Path):
    """Process a single video into a YouTube Short"""
    
    # Simple filter: just resize to 9:16
    vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
    
    cmd = [
        FFMPEG_PATH,
        "-y",
        "-i", str(in_path),
        "-t", str(MAX_DURATION),
        "-vf", vf,
        "-af", "loudnorm",
        "-r", "30",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "128k",
        str(out_path)
    ]
    
    print(f"\n{'='*60}")
    print(f"Processing: {in_path.name}")
    print(f"Output: {out_path.name}")
    print('='*60)
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✓ Success: {out_path.name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print(f"\n{'='*60}")
    print(" YouTube Shorts Factory Pipeline")
    print('='*60)
    
    # Find videos
    video_exts = ["*.mp4", "*.mov", "*.avi", "*.mkv", "*.webm"]
    videos = []
    for ext in video_exts:
        videos.extend(INPUT_DIR.glob(ext))
    
    videos = sorted(videos)
    
    if not videos:
        print(f"\nNo videos found in '{INPUT_DIR}/'")
        return
    
    print(f"\nFound {len(videos)} video(s)")
    
    to_process = videos[:MAX_CLIPS_PER_RUN]
    print(f"Processing {len(to_process)} video(s)...\n")
    
    success = 0
    for idx, vid in enumerate(to_process, start=1):
        out = OUTPUT_DIR / f"short_{idx:03d}.mp4"
        if process_video(vid, out):
            success += 1
    
    print(f"\n{'='*60}")
    print(f" Complete! {success}/{len(to_process)} successful")
    print(f" Output: {OUTPUT_DIR.resolve()}")
    print('='*60)

if __name__ == "__main__":
    main()
