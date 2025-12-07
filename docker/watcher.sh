#!/usr/bin/env bash
# watcher.sh - Auto-watches inbox folder for new videos
set -euo pipefail

INBOX_DIR="${INBOX_DIR:-/inbox}"

echo "[*] Shorts factory daemon starting..."
echo "[*] Watching: $INBOX_DIR"
echo "[*] Output: ${OUTDIR:-/out}"
echo "[*] Archive: ${ARCHIVE_DIR:-/archive}"

while true; do
  shopt -s nullglob
  files=("$INBOX_DIR"/*.mp4 "$INBOX_DIR"/*.MP4 "$INBOX_DIR"/*.mov "$INBOX_DIR"/*.MOV)
  shopt -u nullglob

  if [ ${#files[@]} -eq 0 ]; then
    sleep 5
    continue
  fi

  for f in "${files[@]}"; do
    echo ""
    echo "[*] Found file: $(basename "$f")"
    /app/process_clip.sh "$f" || echo "[!] Failed processing $f"
  done
done
