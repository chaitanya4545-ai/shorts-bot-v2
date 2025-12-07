"""
YouTube Shorts Factory - Test Run
Process videos from: D:\Reddit to YT bot\Downloaded (R)
Output to: D:\Reddit to YT bot\Edited Vid (R)
"""

import subprocess
import pathlib
import sys

# ==== TEST RUN CONFIG ====
INPUT_DIR = pathlib.Path(r"D:\Reddit to YT bot\Downloaded (R)")
OUTPUT_DIR = pathlib.Path(r"D:\Reddit to YT bot\Edited Vid (R)")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_DURATION = 20  # 20 seconds
HOOK_TEXT = "YOU WON'T BELIEVE THIS"
FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
SUBTITLE_FILE = pathlib.Path("C:/Temp/hook.srt")
# =========================

def create_subtitle_file(text: str):
    """Create SRT subtitle file for text overlay"""
    srt_content = f"""1
00:00:00,000 --> 00:00:{MAX_DURATION},000
<font size="72" color="#FFFFFF"><b>{text}</b></font>
"""
    SUBTITLE_FILE.parent.mkdir(parents=True, exist_ok=True)
    SUBTITLE_FILE.write_text(srt_content, encoding='utf-8')
    print(f"✓ Subtitle file created: {SUBTITLE_FILE}")

def process_video(in_path: pathlib.Path, out_path: pathlib.Path):
    """Process a single video into a YouTube Short with text overlay"""
    
    # Build filter with text overlay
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
    
    print(f"\n{'='*70}")
    print(f"Processing: {in_path.name}")
    print(f"Output: {out_path.name}")
    print('='*70)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode == 0:
            print(f"✓ SUCCESS: {out_path.name}")
            # Check output file size
            size_mb = out_path.stat().st_size / (1024 * 1024)
            print(f"  File size: {size_mb:.2f} MB")
            return True
        else:
            print(f"✗ FAILED: {in_path.name}")
            print(f"  Error: {result.stderr[-300:] if result.stderr else 'Unknown'}")
            return False
    except subprocess.TimeoutExpired:
        print(f"✗ TIMEOUT: Processing took too long")
        return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def main():
    print("\n" + "="*70)
    print(" 🎬 YOUTUBE SHORTS FACTORY - TEST RUN 🎬")
    print("="*70)
    print(f"\nInput folder:  {INPUT_DIR}")
    print(f"Output folder: {OUTPUT_DIR}")
    print(f"Hook text:     '{HOOK_TEXT}'")
    print(f"Max duration:  {MAX_DURATION} seconds")
    
    # Check FFmpeg
    if not pathlib.Path(FFMPEG_PATH).exists():
        print(f"\n✗ ERROR: FFmpeg not found at {FFMPEG_PATH}")
        sys.exit(1)
    
    # Create subtitle file
    print("\n" + "-"*70)
    print("Setting up text overlay...")
    create_subtitle_file(HOOK_TEXT)
    
    # Find videos
    print("\n" + "-"*70)
    print("Scanning for videos...")
    
    video_exts = ["*.mp4", "*.mov", "*.avi", "*.mkv", "*.webm"]
    videos = []
    for ext in video_exts:
        videos.extend(INPUT_DIR.glob(ext))
    
    videos = sorted(videos)
    
    if not videos:
        print(f"\n✗ No videos found in '{INPUT_DIR}/'")
        print("Please add videos to the input folder.")
        sys.exit(1)
    
    print(f"✓ Found {len(videos)} video(s):")
    for idx, vid in enumerate(videos, 1):
        size_mb = vid.stat().st_size / (1024 * 1024)
        print(f"  {idx}. {vid.name} ({size_mb:.2f} MB)")
    
    # Process videos
    print("\n" + "="*70)
    print(" PROCESSING VIDEOS")
    print("="*70)
    
    success_count = 0
    failed_count = 0
    
    for idx, vid in enumerate(videos, 1):
        out_file = OUTPUT_DIR / f"short_{idx:02d}_{vid.stem}.mp4"
        
        if process_video(vid, out_file):
            success_count += 1
        else:
            failed_count += 1
    
    # Summary
    print("\n" + "="*70)
    print(" 📊 TEST RUN COMPLETE!")
    print("="*70)
    print(f"\n✓ Successful: {success_count}/{len(videos)}")
    print(f"✗ Failed:     {failed_count}/{len(videos)}")
    print(f"\n📁 Output location: {OUTPUT_DIR.resolve()}")
    
    if success_count > 0:
        print("\n🎉 Ready to upload to YouTube Shorts!")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    main()
