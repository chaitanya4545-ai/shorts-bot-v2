#!/usr/bin/env bash
# Full Pipeline with YouTube Upload
set -euo pipefail

INPUT="$1"
BASENAME="$(basename "$INPUT")"
NAME="${BASENAME%.*}"

OUTDIR="${OUTDIR:-/out}"
ARCHIVE_DIR="${ARCHIVE_DIR:-/archive}"
THUMB_DIR="${THUMB_DIR:-/thumbnails}"
TMPDIR="/tmp/tmp_${NAME}"
mkdir -p "$OUTDIR" "$ARCHIVE_DIR" "$TMPDIR"

MAX_DURATION=20
WIDTH=1080
HEIGHT=1920
FPS=30
CRF=18
AUDIO_BITRATE="128k"
FONT_PATH="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HOOK_SCRIPT="/app/generate_hook.py"
CROP_MODE="crop"
HEAD_APPEND_DURATION=0.4
ENABLE_AI_HOOKS="${ENABLE_AI_HOOKS:-false}"
ENABLE_YOUTUBE_UPLOAD="${ENABLE_YOUTUBE_UPLOAD:-false}"
YOUTUBE_PRIVACY="${YOUTUBE_PRIVACY:-public}"

STEP1="$TMPDIR/step1.mp4"
STEP2="$TMPDIR/step2.mp4"
HEAD="$TMPDIR/head.mp4"
FINAL="$OUTDIR/${NAME}_shorts.mp4"

echo "[i] Processing: $INPUT"

# Step 0: AI Hook & Caption Generation (if enabled)
if [ "$ENABLE_AI_HOOKS" = "true" ]; then
  echo "[i] AI: Generating smart hook and captions..."
  SRT_FILE="$TMPDIR/${NAME}.srt"
  HOOK_FILE="$TMPDIR/${NAME}_hook.txt"
  
  python3 /app/ai_hooks.py "$INPUT" "$SRT_FILE"
  
  if [ -f "$HOOK_FILE" ]; then
    HOOK_TEXT=$(cat "$HOOK_FILE")
    echo "[i] AI Hook: $HOOK_TEXT"
  else
    HOOK_TEXT="YOU WON'T BELIEVE THIS"
  fi
else
  # Fallback to filename-based hook
  HOOK_TEXT=$($HOOK_SCRIPT "$NAME" 2>/dev/null || echo "YOU WON'T BELIEVE THIS")
  SRT_FILE=""
fi

echo "[i] Hook: $HOOK_TEXT"

# Step A: trim + 9:16 + fps
if [ "$CROP_MODE" = "crop" ]; then
  ffmpeg -y -i "$INPUT" \
    -vf "fps=$FPS,scale='if(gt(a,9/16),-2,$WIDTH)':'if(gt(a,9/16),$HEIGHT,-2)',crop=$WIDTH:$HEIGHT,setsar=1" \
    -t "$MAX_DURATION" \
    -c:v libx264 -preset veryfast -crf $CRF \
    -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
    "$STEP1"
else
  ffmpeg -y -i "$INPUT" \
    -vf "fps=$FPS,scale=w=$WIDTH:h=-2:force_original_aspect_ratio=decrease,pad=$WIDTH:$HEIGHT:(ow-iw)/2:(oh-ih)/2:black,setsar=1" \
    -t "$MAX_DURATION" \
    -c:v libx264 -preset veryfast -crf $CRF \
    -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
    "$STEP1"
fi

# Step B: head snippet for loop
ffmpeg -y -ss 0 -i "$STEP1" -t "$HEAD_APPEND_DURATION" -c copy "$HEAD"

# Step C: text overlay + captions (if AI) + loudnorm
FONT_SIZE=72
Y_POS=120

if [ -n "$SRT_FILE" ] && [ -f "$SRT_FILE" ]; then
  # Burn AI captions + hook text
  echo "[i] Burning AI captions + hook text..."
  ffmpeg -y -i "$STEP1" \
    -vf "subtitles=${SRT_FILE}:force_style='FontName=DejaVu Sans,FontSize=48,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=3,Outline=2,Shadow=1,MarginV=200',drawtext=fontfile=${FONT_PATH}:text='${HOOK_TEXT}':fontsize=${FONT_SIZE}:fontcolor=white:x=(w-text_w)/2:y=${Y_POS}:borderw=3:bordercolor=black" \
    -af "loudnorm=I=-16:LRA=7:TP=-1.5:print_format=summary" \
    -c:v libx264 -preset veryfast -crf $CRF -r $FPS \
    -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
    "$STEP2"
else
  # Just hook text
  ffmpeg -y -i "$STEP1" \
    -vf "drawtext=fontfile=${FONT_PATH}:text='${HOOK_TEXT}':fontsize=${FONT_SIZE}:fontcolor=white:x=(w-text_w)/2:y=${Y_POS}:borderw=3:bordercolor=black" \
    -af "loudnorm=I=-16:LRA=7:TP=-1.5:print_format=summary" \
    -c:v libx264 -preset veryfast -crf $CRF -r $FPS \
    -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
    "$STEP2"
fi

# Step D: concat for loop effect
CONCAT_LIST="$TMPDIR/concat.txt"

ffmpeg -y -i "$STEP2" -c copy "$TMPDIR/step2_copy.mp4"
ffmpeg -y -i "$HEAD" -c copy "$TMPDIR/head_copy.mp4"

printf "file '%s'\nfile '%s'\n" "$TMPDIR/step2_copy.mp4" "$TMPDIR/head_copy.mp4" > "$CONCAT_LIST"

ffmpeg -y -f concat -safe 0 -i "$CONCAT_LIST" \
  -c:v libx264 -preset veryfast -crf $CRF -r $FPS \
  -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
  "$FINAL"

# Trim to exact duration
MAX_TOTAL=$(python3 - <<PY
print(${MAX_DURATION} + ${HEAD_APPEND_DURATION})
PY
)

ffmpeg -y -i "$FINAL" -t "$MAX_TOTAL" -c copy "${FINAL%.mp4}_trim.mp4" && mv "${FINAL%.mp4}_trim.mp4" "$FINAL"

# Step E: Generate thumbnails
mkdir -p "$THUMB_DIR"

echo "[i] Generating thumbnails..."
ffmpeg -y -ss 0.3 -i "$FINAL" -vframes 1 -q:v 2 "$THUMB_DIR/${NAME}_thumb_01.jpg" 2>/dev/null
ffmpeg -y -ss 1.0 -i "$FINAL" -vframes 1 -q:v 2 "$THUMB_DIR/${NAME}_thumb_02.jpg" 2>/dev/null
ffmpeg -y -ss 2.0 -i "$FINAL" -vframes 1 -q:v 2 "$THUMB_DIR/${NAME}_thumb_03.jpg" 2>/dev/null

BEST_THUMB="$THUMB_DIR/${NAME}_thumb_02.jpg"

echo "[i] Video processing complete: $FINAL"

# Step F: YouTube Upload (if enabled)
if [ "$ENABLE_YOUTUBE_UPLOAD" = "true" ]; then
  echo "[i] Starting YouTube upload..."
  
  # Save hook for upload script
  HOOK_FILE="$OUTDIR/${NAME}_hook.txt"
  echo "$HOOK_TEXT" > "$HOOK_FILE"
  
  # Upload to YouTube
  python3 /app/youtube_uploader.py "$FINAL" "$BEST_THUMB"
  
  # Read result
  RESULT_FILE="$OUTDIR/${NAME}_youtube.json"
  if [ -f "$RESULT_FILE" ]; then
    VIDEO_URL=$(python3 - <<PY
import json
with open('$RESULT_FILE') as f:
    data = json.load(f)
    print(data.get('url', 'Unknown'))
PY
)
    echo "[i] ✅ PUBLISHED TO YOUTUBE: $VIDEO_URL"
  else
    echo "[!] YouTube upload failed - check logs"
  fi
fi

# Archive original
mv "$INPUT" "$ARCHIVE_DIR/$BASENAME" || rm -f "$INPUT"

echo "[i] ═══════════════════════════════════"
echo "[i] SHORTS FACTORY COMPLETE"
echo "[i] Video: $FINAL"
echo "[i] Hook: '$HOOK_TEXT'"
if [ "$ENABLE_YOUTUBE_UPLOAD" = "true" ] && [ -n "${VIDEO_URL:-}" ]; then
  echo "[i] YouTube: $VIDEO_URL"
fi
echo "[i] ═══════════════════════════════════"

rm -rf "$TMPDIR"
