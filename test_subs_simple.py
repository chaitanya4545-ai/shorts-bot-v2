"""
Subtitles with simple path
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
output = OUTPUT_DIR / "test_subs_final.mp4"

# Simple path for subtitles
cmd = [
    FFMPEG_PATH,
    "-y",
    "-i", str(video),
    "-t", str(MAX_DURATION),
    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,subtitles=C\\\\:/Temp/hook.srt",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "18",
    "-c:a", "aac",
    str(output)
]

print("Testing subtitles with C:/Temp path...")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"\n✓✓ SUCCESS! ✓✓")
    print(f"Output: {output}")
else:
    print("✗ Failed")
    print(result.stderr[-800:] if result.stderr else "No error")
