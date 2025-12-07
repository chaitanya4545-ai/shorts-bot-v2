"""
Use textfile parameter instead of text parameter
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
output = OUTPUT_DIR / "test_text_file.mp4"

font = "C:/Temp/Anton.ttf"
textfile = "hook_text.txt"

# Use textfile instead of text to avoid escaping issues
vf = (
    "scale=1080:1920:force_original_aspect_ratio=decrease,"
    "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,"
    f"drawtext=fontfile={font}"
    f":textfile={textfile}"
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

print("Testing with textfile parameter...")
print(f"Font: {font}")
print(f"Text file: {textfile}")
print(f"\nFilter:\n{vf}\n")

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"✓ SUCCESS! Text overlay works with textfile!")
    print(f"Output: {output}")
else:
    print("✗ Failed")
    print("\nStderr:")
    print(result.stderr if result.stderr else "No error")
