"""
Final test - minimal drawtext without quotes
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
output = OUTPUT_DIR / "test_SUCCESS.mp4"

# Build minimal command
cmd = [
    FFMPEG_PATH,
    "-y",
    "-i", str(video),
    "-t", str(MAX_DURATION),
    "-vf",
    "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,drawtext=fontfile=C\\\\:/Temp/Anton.ttf:text=WATCH THIS:x=(w-text_w)/2:y=120:fontsize=72:fontcolor=white:borderw=4:bordercolor=black",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "18",
    "-c:a", "aac",
    str(output)
]

print("Testing with escaped colon C\\\\:/Temp...")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"\n✓✓✓ SUCCESS! Text overlay works! ✓✓✓")
    print(f"Output: {output}")
else:
    print("✗ Failed")
    print("\nFull command:")
    print(" ".join(cmd))
    print("\nStderr:")
    print(result.stderr[-1000:] if result.stderr else "No error")
