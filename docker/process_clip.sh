#!/usr/bin/env bash
# process_clip.sh - Container-aware processing script
# Usage: ./process_clip.sh /inbox/file.mp4

set -euo pipefail

INPUT="$1"
BASENAME="$(basename "$INPUT")"
NAME="${BASENAME%.*}"

OUTDIR="${OUTDIR:-/out}"
ARCHIVE_DIR="${ARCHIVE_DIR:-/archive}"
TMPDIR="/tmp/tmp_${NAME}"
mkdir -p "$OUTDIR" "$ARCHIVE_DIR" "$TMPDIR"

MAX_DURATION=25  # Maximum allowed duration
WIDTH=1080
HEIGHT=1920
FPS=30
CRF=18
AUDIO_BITRATE="128k"
FONT_PATH="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HOOK_SCRIPT="/app/generate_hook.py"
CROP_MODE="crop"
HEAD_APPEND_DURATION=0.4

# Get actual video duration
ACTUAL_DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$INPUT")
ACTUAL_DURATION=$(python3 -c "print(min(float('$ACTUAL_DURATION'), $MAX_DURATION))")

echo "[i] Original duration: ${ACTUAL_DURATION}s (max: ${MAX_DURATION}s)"

# Use actual duration if under max, otherwise use max
TRIM_DURATION="$ACTUAL_DURATION"

HOOK_TEXT="$($HOOK_SCRIPT "$NAME" 2>/dev/null || echo "YOU WON'T BELIEVE THIS")"

# Optional: Quality Pre-flight Check
ENABLE_QUALITY_CHECK="${ENABLE_QUALITY_CHECK:-false}"
QUALITY_CHECKER="/app/quality_checker.py"

if [ "$ENABLE_QUALITY_CHECK" = "true" ] && [ -f "$QUALITY_CHECKER" ]; then
  echo "[i] Running quality pre-flight check..."
  QUALITY_REPORT=$(python3 "$QUALITY_CHECKER" "$INPUT" 2>/dev/null || echo '{"quality_score": 5, "quality_flags": [], "quality_recommendation": "Unknown"}')
  
  # Extract quality data (basic parsing)
  QUALITY_SCORE=$(echo "$QUALITY_REPORT" | grep -o '"quality_score": [0-9.]*' | grep -o '[0-9.]*' | head -1)
  echo "[i] Quality Score: ${QUALITY_SCORE}/10"
  
  # We don't reject - just log for later review
  # User can check metadata for flagged videos
fi

STEP1="$TMPDIR/step1.mp4"
STEP2="$TMPDIR/step2.mp4"
HEAD="$TMPDIR/head.mp4"
FINAL="$OUTDIR/${NAME}_shorts.mp4"

echo "[i] Processing: $INPUT"
echo "[i] Hook: $HOOK_TEXT"

# Step A: trim + 9:16 + fps
if [ "$CROP_MODE" = "crop" ]; then
  ffmpeg -y -i "$INPUT" \
    -vf "fps=$FPS,scale='if(gt(a,9/16),-2,$WIDTH)':'if(gt(a,9/16),$HEIGHT,-2)',crop=$WIDTH:$HEIGHT,setsar=1" \
    -t "$TRIM_DURATION" \
    -c:v libx264 -preset veryfast -crf $CRF \
    -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
    "$STEP1"
else
  ffmpeg -y -i "$INPUT" \
    -vf "fps=$FPS,scale=w=$WIDTH:h=-2:force_original_aspect_ratio=decrease,pad=$WIDTH:$HEIGHT:(ow-iw)/2:(oh-ih)/2:black,setsar=1" \
    -t "$TRIM_DURATION" \
    -c:v libx264 -preset veryfast -crf $CRF \
    -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
    "$STEP1"
fi

# Step B: head snippet for loop
ffmpeg -y -ss 0 -i "$STEP1" -t "$HEAD_APPEND_DURATION" -c copy "$HEAD"

# Step C: text overlay + loudnorm
FONT_SIZE=72
Y_POS=120

ffmpeg -y -i "$STEP1" \
  -vf "drawtext=fontfile=${FONT_PATH}:text='${HOOK_TEXT}':fontsize=${FONT_SIZE}:fontcolor=white:x=(w-text_w)/2:y=${Y_POS}:borderw=3:bordercolor=black" \
  -af "loudnorm=I=-16:LRA=7:TP=-1.5:print_format=summary" \
  -c:v libx264 -preset veryfast -crf $CRF -r $FPS \
  -c:a aac -b:a $AUDIO_BITRATE -ar 48000 \
  "$STEP2"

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
print(${TRIM_DURATION} + ${HEAD_APPEND_DURATION})
PY
)

ffmpeg -y -i "$FINAL" -t "$MAX_TOTAL" -c copy "${FINAL%.mp4}_trim.mp4" && mv "${FINAL%.mp4}_trim.mp4" "$FINAL"

# Step E: Generate 3 thumbnail options for A/B testing
THUMB_DIR="${THUMB_DIR:-/thumbnails}"
mkdir -p "$THUMB_DIR"

echo "[i] Generating thumbnails..."

# Thumbnail 1 - Early frame (0.3s)
ffmpeg -y -ss 0.3 -i "$FINAL" -vframes 1 -q:v 2 "$THUMB_DIR/${NAME}_thumb_01.jpg" 2>/dev/null

# Thumbnail 2 - Mid frame (1.0s)
ffmpeg -y -ss 1.0 -i "$FINAL" -vframes 1 -q:v 2 "$THUMB_DIR/${NAME}_thumb_02.jpg" 2>/dev/null

# Thumbnail 3 - Peak frame (2.0s)
ffmpeg -y -ss 2.0 -i "$FINAL" -vframes 1 -q:v 2 "$THUMB_DIR/${NAME}_thumb_03.jpg" 2>/dev/null

echo "[i] Thumbnails: ${NAME}_thumb_01.jpg, _02.jpg, _03.jpg"

# Archive original
mv "$INPUT" "$ARCHIVE_DIR/$BASENAME" || rm -f "$INPUT"

#Step F: Review Stage - decide destination based on upload flag
REVIEW_DIR="${REVIEW_DIR:-/review}"
UPLOAD_QUEUE_DIR="${UPLOAD_QUEUE_DIR:-/upload_queue}"
mkdir -p "$REVIEW_DIR" "$UPLOAD_QUEUE_DIR"

# Check if uploader is enabled via environment variable
ENABLE_YOUTUBE_UPLOAD="${ENABLE_YOUTUBE_UPLOAD:-false}"
DANGEROUS_AUTOMATION="${DANGEROUS_AUTOMATION_I_UNDERSTAND:-false}"

# Add quality score to filename if available
if [ -n "$QUALITY_SCORE" ]; then
  # Prefix with quality score for visual sorting
  FINAL_WITH_QUALITY="${FINAL%/*}/q${QUALITY_SCORE}_${FINAL##*/}"
  mv "$FINAL" "$FINAL_WITH_QUALITY"
  FINAL="$FINAL_WITH_QUALITY"
fi

if [ "$ENABLE_YOUTUBE_UPLOAD" = "true" ] && [ "$DANGEROUS_AUTOMATION" = "true" ]; then
  # Move to upload queue
  mv "$FINAL" "$UPLOAD_QUEUE_DIR/"
  echo "[i] Moved to upload queue: $UPLOAD_QUEUE_DIR"
else
  # Move to review folder (default safe behavior)
  mv "$FINAL" "$REVIEW_DIR/"
  echo "[i] Moved to review: $REVIEW_DIR"
  echo "[i] Use tools/approve_for_upload.py to approve for upload"
fi

echo "[i] Hook: '$HOOK_TEXT' (use as YouTube title!)"
rm -rf "$TMPDIR"

