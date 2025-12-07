"""
Test with hardcoded font path to debug
"""
import subprocess
import pathlib

INPUT_DIR = pathlib.Path("downloads")
OUTPUT_DIR = pathlib.Path("processed")
OUTPUT_DIR.mkdir(exist_ok=True)

FFMPEG_PATH = r"C:\Program Files\kdenlive\bin\ffmpeg.exe"
MAX_DURATION = 20

videos = list(INPUT_DIR.glob("*.mp4"))
if not videos:
    print("No videos!")
    exit()

video = videos[0]
output = OUTPUT_DIR / "test_with_text.mp4"

# Try with hardcoded font path
font = r"D:/Project and backups/shorts-bot/fonts/Anton-Regular.ttf"
text = "YOU WON'T BELIEVE THIS"

vf = f"scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,drawtext=fontfile='{font}':text='{text}':x=(w-text_w)/2:y=120:fontsize=72:fontcolor=white:borderw=4:bordercolor=black"

cmd = [
    FFMPEG_PATH,
    "-y",
    "-i", str(video),
    "-t",str(MAX_DURATION),
    "-vf", vf,
    "-c:v", "libx264",
    "-crf", "18",
    "-c:a", "aac",
    str(output)
]

print("Running:", " ".join(cmd))
result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"✓ Success! {output}")
else:
    print("Error:")
    print(result.stderr[-500:])
