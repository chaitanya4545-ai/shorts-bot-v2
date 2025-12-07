"""
YouTube Shorts Factory Pipeline - WITH TEXT OVERLAY
Uses subtitles filter (workaround for missing drawtext filter in Kdenlive FFmpeg)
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
HOOK_TEXT = "YOU WON'T BELIEVE THIS"
FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"

# Subtitle file for text overlay (created automatically)
SUBTITLE_FILE = pathlib.Path("C:/Temp/hook.srt")
# =================

def create_subtitle_file(text: str):
    """Create SRT subtitle file for text overlay"""
    srt_content = f"""1
00:00:00,000 --> 00:00:{MAX_DURATION},000
<font size="72" color="#FFFFFF"><b>{text}</b></font>
"""
    SUBTITLE_FILE.parent.mkdir(parents=True, exist_ok=True)
    SUBTITLE_FILE.write_text(srt_content, encoding='utf-8')

def process_video(in_path: pathlib.Path, out_path: pathlib.Path):
    """Process a single video into a YouTube Short with text overlay"""
    
    # Build filter - using subtitles instead of drawtext
    vf = f"scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,subtitles=C\\\\:/Temp/hook.srt"
    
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
    print(" YouTube Shorts Factory - WITH TEXT OVERLAY")
    print('='*60)
    
    if not pathlib.Path(FFMPEG_PATH).exists():
        print(f"ERROR: FFmpeg not found at {FFMPEG_PATH}")
        sys.exit(1)
    
    # Create subtitle file for text overlay
    print(f"\nCreating subtitle overlay: '{HOOK_TEXT}'")
    create_subtitle_file(HOOK_TEXT)
    print(f"✓ Subtitle file created at {SUBTITLE_FILE}")
    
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
