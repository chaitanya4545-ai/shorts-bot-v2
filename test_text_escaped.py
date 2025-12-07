"""
Test with proper escaping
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
output = OUTPUT_DIR / "test_text_working.mp4"

# Use simple path
font = "C:/Temp/Anton.ttf"

# Build filter with proper escaping - using : as separator, need to escape colons in values
# Text without special characters first
text = "WATCH THIS"

vf = (
    "scale=1080:1920:force_original_aspect_ratio=decrease,"
    "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,"
    f"drawtext=fontfile='{font}'"
    f":text='{text}'"
    ":x=(w-text_w)/2"
    ":y=120"
    ":fontsize=72"
    ":fontcolor=white"
    ":borderw=4"
    ":bordercolor=black"
)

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

print("Testing with proper escaping...")
print(f"Font: {font}")
print(f"Text: {text}")
print(f"\nFilter chain:\n{vf}\n")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"✓ SUCCESS! Text overlay works!")
    print(f"Output: {output}")
else:
    print("✗ Failed")
    print("\nStderr:")
    print(result.stderr[-800:] if result.stderr else "No error output")
