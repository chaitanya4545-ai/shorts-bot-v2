"""
Simple Test Pipeline - No Text Overlay
Just tests basic video conversion to 9:16
"""

import subprocess
import pathlib

INPUT_DIR = pathlib.Path("downloads")
OUTPUT_DIR = pathlib.Path("processed")
OUTPUT_DIR.mkdir(exist_ok=True)

FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
MAX_DURATION = 20

# Find videos
videos = list(INPUT_DIR.glob("*.mp4"))

if not videos:
    print("No videos found!")
    exit(1)

video = videos[0]
output = OUTPUT_DIR / "test_output.mp4"

print(f"Processing: {video}")

cmd = [
    FFMPEG_PATH,
    "-y",
    "-i", str(video),
    "-t", str(MAX_DURATION),
    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "18",
    "-c:a", "aac",
    str(output)
]

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"✓ Success! Output: {output}")
else:
    print(f"✗ Error:")
    print(result.stderr)
