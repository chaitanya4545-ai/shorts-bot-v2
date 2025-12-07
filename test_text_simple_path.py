"""
Test text overlay with simple path (no spaces)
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
output = OUTPUT_DIR / "test_text_simple.mp4"

# Use simple path without spaces
font = "C:/Temp/Anton.ttf"
text = "YOU WON'T BELIEVE THIS"

# Build filter
vf = f"scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,drawtext=fontfile='{font}':text='{text}':x=(w-text_w)/2:y=120:fontsize=72:fontcolor=white:borderw=4:bordercolor=black"

cmd = [
    FFMPEG_PATH,
    "-y",
    "-i", str(video),
    "-t", str(MAX_DURATION),
    "-vf", vf,
    "-c:v", "libx264",
    "-crf", "18",
    "-c:a", "aac",
    str(output)
]

print("Testing with simple path: C:/Temp/Anton.ttf")
print(f"Filter: {vf}\n")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"✓ SUCCESS! Text overlay works with simple path!")
    print(f"Output: {output}")
else:
    print("✗ Failed")
    print("Error:", result.stderr[-500:] if result.stderr else "Unknown error")
