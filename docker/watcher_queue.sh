#!/usr/bin/env bash
# Job Queue Watcher - Uses Redis for distributed job queue
set -euo pipefail

INBOX_DIR="${INBOX_DIR:-/inbox}"
REDIS_HOST="${REDIS_HOST:-redis}"
REDIS_PORT="${REDIS_PORT:-6379}"
WORKER_ID="${HOSTNAME:-worker-1}"

echo "[*] Worker $WORKER_ID starting..."
echo "[*] Queue: Redis at $REDIS_HOST:$REDIS_PORT"
echo "[*] Inbox: $INBOX_DIR"

# Wait for Redis
until redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" ping > /dev/null 2>&1; do
  echo "[*] Waiting for Redis..."
  sleep 2
done

echo "[*] Connected to Redis!"
echo "[*] Worker $WORKER_ID ready for jobs"

while true; do
  # Scan inbox for new files
  shopt -s nullglob
  files=("$INBOX_DIR"/*.mp4 "$INBOX_DIR"/*.MP4 "$INBOX_DIR"/*.mov "$INBOX_DIR"/*.MOV)
  shopt -u nullglob

  for f in "${files[@]}"; do
    filename=$(basename "$f")
    
    # Try to acquire lock (atomic operation)
    locked=$(redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" SET "lock:$filename" "$WORKER_ID" NX EX 3600)
    
    if [ "$locked" = "OK" ]; then
      echo ""
      echo "[*] [$WORKER_ID] Acquired job: $filename"
      
      # Process the file
      /app/process_clip.sh "$f" || echo "[!] [$WORKER_ID] Failed processing $filename"
      
      # Release lock (job complete)
      redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" DEL "lock:$filename" > /dev/null
      
      echo "[*] [$WORKER_ID] Completed: $filename"
    fi
  done
  
  # Short sleep to avoid hammering Redis
  sleep 2
done
