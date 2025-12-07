"""
Use subtitles filter as alternative to drawtext
"""
import subprocess
import pathlib

INPUT_DIR = pathlib.Path("downloads")
OUTPUT_DIR = pathlib.Path("processed")

FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
MAX_DURATION = 20

videos = list(INPUT_DIR.glob("*.mp4"))
if not videos:
    print("No videos!")
    exit()

video = videos[0]
output = OUTPUT_DIR / "test_subtitles.mp4"

# Use subtitles filter with SRT file
subtitle_file = "hook.srt"

# Escape the path properly for subtitles filter
subtitle_path = str(pathlib.Path(subtitle_file).resolve()).replace("\\", "/").replace(":", r"\:")

vf = f"scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,subtitles={subtitle_path}"

cmd = [
    FFMPEG_PATH,
    "-y",
    "-i", str(video),
    "-t", str(MAX_DURATION),
    "-vf", vf,
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "18",
    "-c:a", "aac",
    str(output)
]

print("Testing with subtitles filter...")
print(f"Subtitle file: {subtitle_file}")
print(f"Filter: {vf}\n")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"\n✓✓✓ SUCCESS! Text overlay works using subtitles! ✓✓✓")
    print(f"Output: {output}")
else:
    print("✗ Failed")
    print("\nStderr:")
    print(result.stderr[-1000:] if result.stderr else "No error")
