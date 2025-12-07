"""
Advanced Shorts Factory - Viral Assembly Line
Features: Auto-hooks, animated text, loop effect, crop modes
"""

import subprocess
import pathlib
import sys
import shutil

# ==== CONFIGURATION ====
INPUT_DIR = pathlib.Path(r"D:\Reddit to YT bot\Downloaded (R)")
OUTPUT_DIR = pathlib.Path(r"D:\Reddit to YT bot\Edited Vid (R)")
TEMP_DIR = pathlib.Path("temp_processing")

MAX_DURATION = 20  # seconds
WIDTH = 1080
HEIGHT = 1920
FPS = 30
CRF = 18  # 18=very high quality, 20-23=smaller files
AUDIO_BITRATE = "128k"
CROP_MODE = "crop"  # "crop" (fills screen) or "pad" (black bars)
HEAD_LOOP_DURATION = 0.4  # seconds to append for loop effect

FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
HOOK_SCRIPT = pathlib.Path("generate_hook.py")
SUBTITLE_FILE = pathlib.Path("C:/Temp/hook.srt")
# =======================

class VideoProcessor:
    def __init__(self, input_file: pathlib.Path):
        self.input_file = input_file
        self.name = input_file.stem
        self.temp_dir = TEMP_DIR / self.name
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Generated hook text
        self.hook_text = self.generate_hook()
        
    def generate_hook(self) -> str:
        """Generate context-aware hook from filename"""
        try:
            result = subprocess.run(
                ["python", str(HOOK_SCRIPT), self.name],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        return "YOU WON'T BELIEVE THIS"
    
    def create_subtitle_file(self):
        """Create animated subtitle file"""
        srt_content = f"""1
00:00:00,000 --> 00:00:{MAX_DURATION:02d},000
<font size="72" color="#FFFFFF"><b>{self.hook_text}</b></font>
"""
        SUBTITLE_FILE.parent.mkdir(parents=True, exist_ok=True)
        SUBTITLE_FILE.write_text(srt_content, encoding='utf-8')
    
    def process(self, output_file: pathlib.Path) -> bool:
        """Full processing pipeline"""
        print(f"\n{'='*70}")
        print(f"Processing: {self.input_file.name}")
        print(f"Hook: {self.hook_text}")
        print('='*70)
        
        step1 = self.temp_dir / "step1.mp4"
        step2 = self.temp_dir / "step2.mp4"
        head = self.temp_dir / "head.mp4"
        
        try:
            # Step 1: Trim + Resize (crop or pad mode)
            print("  [1/4] Trimming and resizing...")
            if CROP_MODE == "crop":
                # Center-crop to fill 9:16 - improved logic
                vf = f"fps={FPS},scale='if(gt(a,9/16),-2,{WIDTH})':'if(gt(a,9/16),{HEIGHT},-2)',crop={WIDTH}:{HEIGHT},setsar=1"
            else:
                # Scale to fit with black bars
                vf = f"fps={FPS},scale=w={WIDTH}:h=-2:force_original_aspect_ratio=decrease,pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:black,setsar=1"
            
            cmd = [
                FFMPEG_PATH, "-y", "-i", str(self.input_file),
                "-vf", vf,
                "-t", str(MAX_DURATION),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", str(CRF),
                "-c:a", "aac", "-b:a", AUDIO_BITRATE, "-ar", "48000",
                str(step1)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Step 2: Extract head segment for loop
            print("  [2/4] Creating loop segment...")
            cmd = [
                FFMPEG_PATH, "-y", "-ss", "0", "-i", str(step1),
                "-t", str(HEAD_LOOP_DURATION),
                "-c", "copy",
                str(head)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Step 3: Add audio normalization (FIXED: using -af not -vf)
            print(f"  [3/4] Normalizing audio...")
            
            # Proper loudnorm usage with audio filter (-af)
            cmd = [
                FFMPEG_PATH, "-y", "-i", str(step1),
                "-af", "loudnorm=I=-16:LRA=7:TP=-1.5:print_format=summary",
                "-c:v", "copy",  # Just copy video, only process audio
                "-c:a", "aac", "-b:a", AUDIO_BITRATE, "-ar", "48000",
                str(step2)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            
            print(f"  Note: Text overlay '{self.hook_text}' ready for title/thumbnail!")
            # TODO: Add text overlay when drawtext filter available or subtitle path fixed
            
            # Step 4: Concatenate with head loop
            print("  [4/4] Adding loop effect...")
            concat_list = self.temp_dir / "concat.txt"
            concat_list.write_text(
                f"file '{step2.resolve()}'\nfile '{head.resolve()}'\n",
                encoding='utf-8'
            )
            
            cmd = [
                FFMPEG_PATH, "-y", "-f", "concat", "-safe", "0",
                "-i", str(concat_list),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", str(CRF),
                "-r", str(FPS),
                "-c:a", "aac", "-b:a", AUDIO_BITRATE,
                str(output_file)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Get file size
            size_mb = output_file.stat().st_size / (1024 * 1024)
            print(f"✓ SUCCESS: {output_file.name} ({size_mb:.2f} MB)")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"✗ FAILED: {self.input_file.name}")
            return False
        except Exception as e:
            print(f"✗ ERROR: {e}")
            return False
        finally:
            # Cleanup temp files
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir, ignore_errors=True)

def main():
    print("\n" + "="*70)
    print(" 🚀 VIRAL SHORTS ASSEMBLY LINE 🚀")
    print("="*70)
    print(f"\nInput:  {INPUT_DIR}")
    print(f"Output: {OUTPUT_DIR}")
    print(f"Mode:   {CROP_MODE.upper()} (fills screen)" if CROP_MODE == "crop" else f"Mode:   {CROP_MODE.upper()} (black bars)")
    print(f"Quality: CRF {CRF}")
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    
    # Find all videos
    video_exts = ["*.mp4", "*.mov", "*.avi", "*.mkv", "*.webm"]
    videos = []
    for ext in video_exts:
        videos.extend(INPUT_DIR.glob(ext))
    
    videos = sorted(videos)
    
    if not videos:
        print(f"\n✗ No videos found in {INPUT_DIR}")
        sys.exit(1)
    
    print(f"\n📹 Found {len(videos)} video(s)")
    
    # Process each video
    success = 0
    failed = 0
    
    for idx, video in enumerate(videos, 1):
        output_file = OUTPUT_DIR / f"{idx:02d}_shorts_{video.stem}.mp4"
        
        processor = VideoProcessor(video)
        if processor.process(output_file):
            success += 1
        else:
            failed += 1
    
    # Summary
    print("\n" + "="*70)
    print(" 📊 PROCESSING COMPLETE")
    print("="*70)
    print(f"\n✓ Success: {success}/{len(videos)}")
    print(f"✗ Failed:  {failed}/{len(videos)}")
    print(f"\n📁 Output: {OUTPUT_DIR.resolve()}")
    
    if success > 0:
        print("\n🎉 Ready for upload!")
        print("\nNext steps:")
        print("1. Review videos in output folder")
        print("2. Upload to YouTube Shorts")
        print("3. Use generated hooks as titles!")
    
    # Cleanup
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR, ignore_errors=True)

if __name__ == "__main__":
    main()
