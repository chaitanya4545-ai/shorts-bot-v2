"""
YouTube Shorts Factory Pipeline
Batch processes videos into 9:16 Shorts with hook text and audio normalization
"""

import subprocess
import pathlib
import sys

# ==== CONFIG ====
INPUT_DIR = pathlib.Path("downloads")
OUTPUT_DIR = pathlib.Path("processed")
OUTPUT_DIR.mkdir(exist_ok=True)

MAX_CLIPS_PER_RUN = 20   # process first 20 files
MAX_DURATION = 20        # seconds
HOOK_TEXT = "YOU WON'T BELIEVE THIS"
FONT_FILE = "fonts/Anton-Regular.ttf"  # change if you use another font

# FFmpeg path - using the one bundled with Kdenlive
FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
# =================

def build_filtergraph(text: str) -> str:
    """
    Build FFmpeg video filter chain:
    - Scale to 1080x1920 (9:16)
    - Add black padding if needed
    - Hook text at top
    """
    # Escape special characters for ffmpeg drawtext
    safe_text = text.replace(":", r"\:").replace("'", r"\'")
    
    # Get absolute font path and convert to forward slashes
    font_abs_path = str(pathlib.Path(FONT_FILE).resolve())
    # Replace backslashes with forward slashes for FFmpeg
    font_path = font_abs_path.replace("\\", "/")
    # Escape the colon in the drive letter
    if ":" in font_path:
        font_path = font_path.replace(":", r"\:", 1)  # Only escape first colon (drive letter)
    
    # Build filter - simplified without zoompan which was causing issues
    vf = (
        # 1) Scale to fit inside 1080x1920, keep aspect ratio
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        # 2) Pad with black bars so final is exactly 1080x1920
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,"
        # 3) Hook text at top
        f"drawtext=fontfile='{font_path}':"
        f"text='{safe_text}':"
        "x=(w-text_w)/2:"
        "y=120:"
        "fontsize=72:"
        "fontcolor=white:"
        "borderw=4:bordercolor=black:"
        "shadowx=2:shadowy=2"
    )
    
    return vf

def process_video(in_path: pathlib.Path, out_path: pathlib.Path, hook: str):
    """
    Process a single video into a YouTube Short
    """
    vf = build_filtergraph(hook)
    
    cmd = [
        FFMPEG_PATH,
        "-y",                    # overwrite output files
        "-i", str(in_path),
        "-t", str(MAX_DURATION), # trim to max duration
        "-vf", vf,               # video filters
        "-af", "loudnorm",       # normalize audio loudness
        "-r", "30",              # 30 fps
        "-c:v", "libx264",       # H.264 codec
        "-preset", "veryfast",   # encoding speed
        "-crf", "18",            # quality (lower = better, 18 is high quality)
        "-c:a", "aac",           # AAC audio codec
        "-b:a", "128k",          # audio bitrate
        str(out_path)
    ]
    
    print("\n" + "="*60)
    print(f"Processing: {in_path.name}")
    print(f"Output: {out_path.name}")
    print("="*60)
    
    try:
        subprocess.run(cmd, check=True)
        print(f"✓ Success: {out_path.name}")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error processing {in_path.name}: {e}")
        return False
    
    return True

def main():
    """
    Main pipeline: find videos and process them
    """
    print("\n" + "="*60)
    print(" YouTube Shorts Factory Pipeline")
    print("="*60)
    
    # Check if FFmpeg exists
    if not pathlib.Path(FFMPEG_PATH).exists():
        print(f"ERROR: FFmpeg not found at {FFMPEG_PATH}")
        print("Please check the FFMPEG_PATH in the config section.")
        sys.exit(1)
    
    # Find all video files
    video_extensions = ["*.mp4", "*.mov", "*.avi", "*.mkv", "*.webm"]
    videos = []
    for ext in video_extensions:
        videos.extend(INPUT_DIR.glob(ext))
    
    videos = sorted(videos)
    
    if not videos:
        print(f"\nNo videos found in '{INPUT_DIR}/'")
        print("Please add videos to the downloads/ folder or run download_reddit.bat first.")
        return
    
    print(f"\nFound {len(videos)} video(s)")
    
    # Process up to MAX_CLIPS_PER_RUN videos
    to_process = videos[:MAX_CLIPS_PER_RUN]
    print(f"Processing first {len(to_process)} video(s)...\n")
    
    success_count = 0
    for idx, vid in enumerate(to_process, start=1):
        out_file = OUTPUT_DIR / f"short_{idx:03d}.mp4"
        if process_video(vid, out_file, HOOK_TEXT):
            success_count += 1
    
    print("\n" + "="*60)
    print(f" Processing Complete!")
    print(f" Successfully processed: {success_count}/{len(to_process)}")
    print(f" Output folder: {OUTPUT_DIR.resolve()}")
    print("="*60)

if __name__ == "__main__":
    main()
