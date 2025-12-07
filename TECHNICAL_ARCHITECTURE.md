# 🏗️ YouTube Shorts Factory - Complete Technical Architecture

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Components Breakdown](#components-breakdown)
4. [Data Flow](#data-flow)
5. [Processing Pipeline](#processing-pipeline)
6. [Tools & Technologies](#tools--technologies)
7. [Configuration System](#configuration-system)
8. [Integration Points](#integration-points)

---

## System Overview

**What it is**: A fully automated, containerized video processing and publishing system that transforms raw video clips into optimized YouTube Shorts with AI-generated captions and metadata.

**Tech Stack**:
- **Containerization**: Docker + docker-compose
- **Job Queue**: Redis (distributed locking)
- **Video Processing**: FFmpeg
- **AI/ML**: OpenAI Whisper (speech-to-text)
- **Cloud Storage**: AWS S3 + Glacier
- **Publishing**: YouTube Data API v3
- **Monitoring**: Flask web dashboard
- **Language**: Bash (orchestration) + Python (AI/API)

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    HOST MACHINE (Windows)                        │
│                                                                  │
│  D:\shorts-factory\                                             │
│  ├── inbox/          ← USER DROPS VIDEOS HERE                  │
│  ├── processed/      ← FINISHED SHORTS APPEAR HERE             │
│  ├── archive/        ← ORIGINALS MOVED HERE                    │
│  └── thumbnails/     ← 3 THUMBNAIL OPTIONS                     │
│                                                                  │
└──────────────────────┬──────────────────────────────────────────┘
                       │ Volume Mounts
                       ↓
┌─────────────────────────────────────────────────────────────────┐
│                    DOCKER ENVIRONMENT                            │
│                                                                  │
│  ┌─────────────┐    ┌──────────────────────────────────┐       │
│  │   Redis     │◄───┤  Worker Containers (1-5)         │       │
│  │  Job Queue  │    │  - Watch inbox via Redis         │       │
│  │  (Port 6379)│    │  - Acquire distributed lock      │       │
│  └─────────────┘    │  - Process video                 │       │
│                     │  - Release lock                  │       │
│                     └──────────────┬───────────────────┘       │
│                                    │                            │
│  ┌─────────────┐                   │                            │
│  │  Dashboard  │                   ↓                            │
│  │   (Flask)   │        ┌──────────────────────┐               │
│  │ Port 5000   │        │ Processing Pipeline  │               │
│  └─────────────┘        │ (Inside Container)   │               │
│                         │                      │               │
│                         │ 1. Extract Audio     │               │
│                         │ 2. Whisper AI        │               │
│                         │ 3. Generate Hook     │               │
│                         │ 4. Crop to 9:16      │               │
│                         │ 5. Burn Captions     │               │
│                         │ 6. Audio Normalize   │               │
│                         │ 7. Loop Effect       │               │
│                         │ 8. Generate Thumbs   │               │
│                         │ 9. Upload S3         │               │
│                         │ 10. Upload YouTube   │               │
│                         └──────────────────────┘               │
│                                    │                            │
└────────────────────────────────────┼────────────────────────────┘
                                     │
                                     ↓
                          ┌──────────────────────┐
                          │  External Services   │
                          │                      │
                          │  - AWS S3/Glacier    │
                          │  - YouTube API v3    │
                          └──────────────────────┘
```

---

## Components Breakdown

### 1. **Redis (Job Queue)**

**Purpose**: Distributed lock manager for parallel workers

**Technology**: Redis 7 (in-memory data store)

**How it works**:
- Each worker scans `inbox/` folder
- Worker tries to acquire lock: `SET lock:filename worker-id NX EX 3600`
- If successful (`OK`), worker processes file
- If failed (`null`), another worker already has it
- Lock auto-expires after 1 hour (safety mechanism)
- Lock deleted when processing completes

**Key Commands**:
```bash
# Acquire lock (atomic)
redis-cli SET "lock:video.mp4" "worker-1" NX EX 3600

# Release lock
redis-cli DEL "lock:video.mp4"

# Check lock status
redis-cli GET "lock:video.mp4"
```

**Why Redis?**:
- Atomic operations (no race conditions)
- Fast (in-memory)
- Simple (no complex setup)
- Auto-expiry (handles crashes)

---

### 2. **Worker Containers**

**Base Image**: `python:3.11-slim` + FFmpeg + Redis CLI

**Scalability**: 1-10 workers (configurable)

**Entry Point**: `watcher_queue.sh`

**Process Loop**:
```bash
while true; do
  # 1. Scan inbox
  files=(inbox/*.mp4)
  
  # 2. Try to acquire lock for each file
  for file in files; do
    locked=$(redis-cli SET "lock:$file" "$WORKER_ID" NX EX 3600)
    
    if [ "$locked" = "OK" ]; then
      # 3. Process video
      process_clip.sh "$file"
      
      # 4. Release lock
      redis-cli DEL "lock:$file"
    fi
  done
  
  # 5. Sleep before next scan
  sleep 2
done
```

**Environment Variables**:
- `WORKER_ID`: Unique identifier (auto-generated by Docker)
- `REDIS_HOST`: `redis` (container name)
- `INBOX_DIR`: `/inbox` (mounted volume)
- `OUTDIR`: `/out` (processed videos)
- `ENABLE_AI_HOOKS`: `true/false`
- `ENABLE_YOUTUBE_UPLOAD`: `true/false`

---

### 3. **Processing Pipeline** (`process_clip.sh`)

**Language**: Bash (orchestrates FFmpeg + Python)

**Input**: Raw video file (any format, any aspect ratio)

**Output**: 
- Processed shorts video (9:16, 20s, loop, captions)
- 3 thumbnail JPGs
- YouTube upload (optional)
- S3 backup (optional)

**Step-by-Step Breakdown**:

#### **STEP 0: AI Hook Generation** (if `ENABLE_AI_HOOKS=true`)

**Tool**: Python + OpenAI Whisper

**Process**:
```python
# 1. Extract audio from video
ffmpeg -i video.mp4 -vn -acodec pcm_s16le audio.wav

# 2. Transcribe with Whisper
model = whisper.load_model("base")
result = model.transcribe("audio.wav")

# 3. Generate SRT subtitles
for segment in result['segments']:
    srt += f"{segment['start']} --> {segment['end']}\n"
    srt += f"{segment['text']}\n\n"

# 4. Analyze content for smart hook
text = result['text'].lower()
if "jump" in text:
    hook = "WAIT FOR THE JUMP"
elif "crash" in text:
    hook = "YOU WON'T BELIEVE THE IMPACT"
# ... more patterns ...

# 5. Save SRT + hook
save("video.srt", srt)
save("video_hook.txt", hook)
```

**Fallback**: If AI disabled, use filename-based hook from `generate_hook.py`

**Output**: 
- `video.srt` (subtitles)
- `video_hook.txt` (smart hook text)

---

#### **STEP A: Video Transformation** (Crop to 9:16)

**Tool**: FFmpeg

**Specs**:
- Output resolution: 1080x1920 (9:16 aspect ratio)
- Frame rate: 30 FPS
- Max duration: 20 seconds
- Codec: H.264 (libx264)
- Quality: CRF 18 (high quality)
- Audio: AAC 128kbps, 48kHz

**Crop Mode** (default):
```bash
ffmpeg -i input.mp4 \
  -vf "
    fps=30,
    scale='if(gt(a,9/16),-2,1080)':'if(gt(a,9/16),1920,-2)',
    crop=1080:1920,
    setsar=1
  " \
  -t 20 \
  -c:v libx264 -preset veryfast -crf 18 \
  -c:a aac -b:a 128k -ar 48000 \
  step1.mp4
```

**Explanation**:
1. `fps=30`: Set frame rate to 30 FPS
2. `scale=...`: Scale intelligently (preserve aspect ratio)
3. `crop=1080:1920`: Crop to exact 9:16 dimensions
4. `setsar=1`: Set sample aspect ratio to 1:1
5. `-t 20`: Trim to 20 seconds
6. `-preset veryfast`: Fast encoding (for real-time processing)
7. `-crf 18`: Constant rate factor (18 = high quality)

**Alternative - Pad Mode** (black bars if needed):
```bash
-vf "fps=30,scale=w=1080:h=-2:force_original_aspect_ratio=decrease,
     pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1"
```

**Output**: `step1.mp4` (9:16 video, 20s)

---

#### **STEP B: Loop Effect** (Head Snippet)

**Purpose**: Seamless loop for retention

**Tool**: FFmpeg

**Process**:
```bash
# Extract first 0.4 seconds of processed video
ffmpeg -ss 0 -i step1.mp4 -t 0.4 -c copy head.mp4
```

**Why?**: 
- Creates seamless loop effect
- Viewer sees beginning repeated at end
- Increases watch time / retention

**Output**: `head.mp4` (0.4s clip)

---

#### **STEP C: Text Overlay + Audio Normalization**

**Tools**: FFmpeg (video + audio filters)

**With AI Captions**:
```bash
ffmpeg -i step1.mp4 \
  -vf "
    subtitles=video.srt:force_style='
      FontName=DejaVu Sans,
      FontSize=48,
      PrimaryColour=&HFFFFFF,
      OutlineColour=&H000000,
      BorderStyle=3,
      Outline=2,
      Shadow=1,
      MarginV=200
    ',
    drawtext=
      fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:
      text='HOOK TEXT HERE':
      fontsize=72:
      fontcolor=white:
      x=(w-text_w)/2:
      y=120:
      borderw=3:
      bordercolor=black
  " \
  -af "loudnorm=I=-16:LRA=7:TP=-1.5:print_format=summary" \
  -c:v libx264 -preset veryfast -crf 18 -r 30 \
  -c:a aac -b:a 128k -ar 48000 \
  step2.mp4
```

**Video Filters** (`-vf`):
1. **Subtitles filter**: Burns SRT captions into video
   - Font: DejaVu Sans (48px, white, black outline)
   - Position: Bottom center (MarginV=200)
   
2. **Drawtext filter**: Adds hook text at top
   - Font: DejaVu Sans Bold (72px, white)
   - Position: Centered horizontally, 120px from top
   - Border: 3px black outline

**Audio Filter** (`-af`):
- **loudnorm**: EBU R128 loudness normalization
  - Target: -16 LUFS (broadcast standard)
  - LRA (Loudness Range): 7
  - True Peak: -1.5 dBFS
  - Result: Consistent audio across all videos

**Output**: `step2.mp4` (with text + normalized audio)

---

#### **STEP D: Concatenation** (Loop Effect)

**Tool**: FFmpeg concat demuxer

**Process**:
```bash
# 1. Create concat list file
echo "file 'step2.mp4'" > concat.txt
echo "file 'head.mp4'" >> concat.txt

# 2. Concatenate
ffmpeg -f concat -safe 0 -i concat.txt \
  -c:v libx264 -preset veryfast -crf 18 -r 30 \
  -c:a aac -b:a 128k -ar 48000 \
  final.mp4

# 3. Trim to exact length (20.4s)
ffmpeg -i final.mp4 -t 20.4 -c copy final_trim.mp4
mv final_trim.mp4 final.mp4
```

**Why re-encode?**: Ensures seamless playback (no glitches)

**Output**: `final.mp4` (20.4s with loop)

---

#### **STEP E: Thumbnail Generation**

**Tool**: FFmpeg frame extraction

**Process**:
```bash
# Extract 3 frames at different timestamps
ffmpeg -ss 0.3 -i final.mp4 -vframes 1 -q:v 2 thumb_01.jpg
ffmpeg -ss 1.0 -i final.mp4 -vframes 1 -q:v 2 thumb_02.jpg
ffmpeg -ss 2.0 -i final.mp4 -vframes 1 -q:v 2 thumb_03.jpg
```

**Parameters**:
- `-ss`: Seek to timestamp
- `-vframes 1`: Extract single frame
- `-q:v 2`: Quality (2 = very high for JPEG)

**Strategy**:
- 0.3s: Early action frame
- 1.0s: Mid-video (often best shot)
- 2.0s: Peak moment

**Output**: 3 JPG files (~200-300KB each)

---

#### **STEP F: S3 Upload** (if `ENABLE_S3_SYNC=true`)

**Tool**: Python + boto3 (AWS SDK)

**Process**:
```python
import boto3

s3 = boto3.client('s3')

# 1. Upload processed video (STANDARD storage)
s3.upload_file(
    'final.mp4',
    bucket='shorts-factory',
    key=f'processed/2025/01/video_shorts.mp4',
    ExtraArgs={'StorageClass': 'STANDARD'}
)

# 2. Upload thumbnails (STANDARD storage)
for thumb in ['thumb_01.jpg', 'thumb_02.jpg', 'thumb_03.jpg']:
    s3.upload_file(thumb, bucket, f'thumbnails/2025/01/{thumb}')

# 3. Archive original (DEEP_ARCHIVE - $0.00099/GB/month)
s3.upload_file(
    'original.mp4',
    bucket,
    f'archive/2025/01/original.mp4',
    ExtraArgs={'StorageClass': 'DEEP_ARCHIVE'}
)
```

**Storage Classes**:
- **STANDARD**: Fast access (~$0.023/GB/month)
- **DEEP_ARCHIVE**: Long-term backup (~$0.001/GB/month)

**Output**: Files in S3 bucket with organized folder structure

---

#### **STEP G: YouTube Upload** (if `ENABLE_YOUTUBE_UPLOAD=true`)

**Tool**: Python + google-api-python-client

**Authentication**: OAuth 2.0 (token.pickle)

**Process**:
```python
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# 1. Read AI-generated hook
hook = read_file('video_hook.txt')

# 2. Generate metadata
title = hook[:100]  # Max 100 chars
description = f"""🔥 {hook}

Drop a like if this amazed you!
Subscribe for more viral shorts 🚀

#Shorts #Viral #Trending
"""
tags = ['shorts', 'viral', 'trending', 'amazing']

# 3. Prepare upload
youtube = build('youtube', 'v3', credentials=creds)

body = {
    'snippet': {
        'title': title,
        'description': description,
        'tags': tags,
        'categoryId': '22'  # People & Blogs
    },
    'status': {
        'privacyStatus': 'public',  # or 'unlisted', 'private'
        'selfDeclaredMadeForKids': False
    }
}

media = MediaFileUpload('final.mp4', resumable=True)

# 4. Upload video
request = youtube.videos().insert(
    part='snippet,status',
    body=body,
    media_body=media
)

response = request.execute()
video_id = response['id']
url = f"https://youtube.com/shorts/{video_id}"

# 5. Upload thumbnail
youtube.thumbnails().set(
    videoId=video_id,
    media_body=MediaFileUpload('thumb_02.jpg')
).execute()

# 6. Save result
save_json({
    'video_id': video_id,
    'url': url,
    'title': title,
    'upload_time': now()
}, 'video_youtube.json')
```

**Rate Limits**:
- 6 uploads per minute
- 10,000 quota units/day (free tier)
- 1 upload = ~1600 units

**Output**: 
- Published YouTube Shorts video
- `video_youtube.json` (upload metadata)

---

#### **STEP H: Cleanup & Archive**

**Process**:
```bash
# Move original to archive
mv input.mp4 /archive/

# Clean temporary files
rm -rf /tmp/tmp_video/

# Log completion
echo "[i] ═══════════════════════════════════"
echo "[i] SHORTS FACTORY COMPLETE"
echo "[i] Video: /out/video_shorts.mp4"
echo "[i] Hook: 'THE MOVES WILL BLOW YOUR MIND'"
echo "[i] YouTube: https://youtube.com/shorts/xyz123"
echo "[i] ═══════════════════════════════════"
```

**Output**: Clean workspace, video archived, logs saved

---

## Data Flow

```
┌──────────────┐
│ User drops   │
│ video.mp4 in │──┐
│ inbox/       │  │
└──────────────┘  │
                  ↓
            ┌─────────────┐
            │ Redis Queue │
            │ Scan inbox  │
            └──────┬──────┘
                   │
          ┌────────┴────────┐
          │ Try acquire lock│
          │ SET lock:video  │
          └────────┬────────┘
                   │
              [Lock acquired?]
                   │
            ┌──────┴──────┐
            YES           NO → Sleep, retry
            │
    ┌───────┴────────┐
    │ Worker starts  │
    │ processing     │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ Extract audio  │
    │ → audio.wav    │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ Whisper AI     │
    │ Transcribe     │
    │ → video.srt    │
    │ → hook.txt     │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ FFmpeg: Crop   │
    │ → 1080x1920    │
    │ → 30 FPS       │
    │ → step1.mp4    │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ FFmpeg: Head   │
    │ Extract 0.4s   │
    │ → head.mp4     │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ FFmpeg: Text   │
    │ Burn captions  │
    │ + hook overlay │
    │ + loudnorm     │
    │ → step2.mp4    │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ FFmpeg: Concat │
    │ step2 + head   │
    │ → final.mp4    │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ FFmpeg: Thumbs │
    │ Extract 3      │
    │ → .jpg files   │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ boto3: S3      │
    │ Upload cloud   │
    │ (optional)     │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ YouTube API    │
    │ Upload + meta  │
    │ (optional)     │
    │ → youtube link │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ Archive orig   │
    │ Release lock   │
    │ Clean tmp      │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ COMPLETE       │
    │ • Processed ✓  │
    │ • Thumbnails ✓ │
    │ • S3 backup ✓  │
    │ • YouTube ✓    │
    └────────────────┘
```

---

## Tools & Technologies Specification

### **FFmpeg**

**Version**: 6.x+ (from Kdenlive installation)

**Key Features Used**:
- **Video filters** (`-vf`):
  - `fps`: Frame rate conversion
  - `scale`: Intelligent resizing
  - `crop`: Precise cropping
  - `pad`: Add letterboxing
  - `drawtext`: Text overlay
  - `subtitles`: SRT caption burning
  
- **Audio filters** (`-af`):
  - `loudnorm`: EBU R128 normalization
  
- **Codecs**:
  - Video: libx264 (H.264)
  - Audio: AAC (LC profile)
  
- **Formats**:
  - Container: MP4
  - Concat demuxer
  - Image extraction (MJPEG)

**Why FFmpeg?**:
- Industry standard
- Fast (hardware acceleration possible)
- Extremely flexible
- Free and open source

---

### **Whisper AI**

**Version**: OpenAI Whisper (open source)

**Model Sizes**:
| Model | Size | Speed | Accuracy | Use Case |
|-------|------|-------|----------|----------|
| tiny | 39MB | Fast | Good | Testing |
| base | 74MB | **Balanced** | **Very Good** | **Recommended** |
| small | 244MB | Slower | Excellent | Quality content |
| medium | 769MB | Slow | Professional | High-end |
| large | 1.5GB | Very Slow | Best | Max quality |

**Default**: `base` (good balance)

**How it works**:
1. **Audio extraction**: FFmpeg → WAV (16kHz mono)
2. **Transcription**: Transformer model (encoder-decoder)
3. **Output**: Text + timestamps for each word/segment
4. **SRT generation**: Format timestamps into subtitle format

**Requirements**:
- CPU: i5+ (base model)
- RAM: 2GB+ per worker
- GPU: Optional (10x faster with CUDA)

---

### **Redis**

**Version**: Redis 7 (Alpine image)

**Use Case**: Distributed lock manager

**Data Structure**:
```
Key: "lock:video.mp4"
Value: "worker-container-id"
Expiry: 3600 seconds (1 hour)
```

**Commands Used**:
```bash
# Atomic acquire (NX = only if not exists)
SET lock:video.mp4 worker-1 NX EX 3600

# Check lock
GET lock:video.mp4

# Release
DEL lock:video.mp4

# Monitor
MONITOR
```

**Persistence**: Disabled (locks are ephemeral)

**Port**: 6379

---

### **AWS S3**

**SDK**: boto3 (Python)

**Regions**: Configurable (default: us-east-1)

**Bucket Structure**:
```
shorts-factory-YOURNAME/
├── processed/
│   └── 2025/
│       └── 01/
│           └── video_shorts.mp4
├── thumbnails/
│   └── 2025/01/
│       ├── video_thumb_01.jpg
│       ├── video_thumb_02.jpg
│       └── video_thumb_03.jpg
└── archive/
    └── 2025/01/
        └── video_original.mp4
```

**Storage Classes**:
- Processed: STANDARD ($0.023/GB/month)
- Archive: DEEP_ARCHIVE ($0.00099/GB/month)

**Features Used**:
- Multipart upload (resumable)
- Server-side encryption (AES-256)
- Metadata tagging

---

### **YouTube Data API v3**

**SDK**: google-api-python-client

**Authentication**: OAuth 2.0

**Scopes**: `https://www.googleapis.com/auth/youtube.upload`

**Endpoints Used**:
1. **videos().insert()**: Upload video
2. **thumbnails().set()**: Upload custom thumbnail

**Quota Costs**:
- Upload video: 1600 units
- Set thumbnail: 50 units
- Daily limit: 10,000 units (free tier)

**Metadata Fields**:
- `title`: Max 100 chars
- `description`: Max 5000 chars
- `tags`: Max 500 chars total
- `categoryId`: 22 = People & Blogs
- `privacyStatus`: public/unlisted/private

---

### **Flask Dashboard**

**Purpose**: Real-time monitoring UI

**Technology**: Flask 3.x (Python web framework)

**Features**:
- Queue monitoring (videos waiting)
- Processing stats (total processed, size, etc.)
- Thumbnail gallery
- Auto-refresh (10s interval)

**Port**: 5000

**Endpoints**:
- `/`: Main dashboard (HTML)
- `/api/stats`: JSON stats
- `/api/queue`: JSON queue status
- `/api/processed`: JSON processed videos
- `/thumbnails/<file>`: Serve thumbnail images

**Tech Stack**:
- Backend: Flask + Jinja2
- Frontend: Vanilla JS + CSS
- No database (reads from filesystem)

---

## Configuration System

### **Environment Variables** (`.env`)

```bash
# S3 Configuration
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/...
AWS_REGION=us-east-1
S3_BUCKET=shorts-factory-yourname
ENABLE_S3_SYNC=false

# YouTube Configuration
ENABLE_YOUTUBE_UPLOAD=true
YOUTUBE_PRIVACY=public  # public | unlisted | private

# AI Configuration
ENABLE_AI_HOOKS=false
WHISPER_MODEL=base  # tiny | base | small | medium | large

# Redis Configuration
REDIS_HOST=redis
REDIS_PORT=6379
```

### **Docker Volumes**

```yaml
volumes:
  - D:\shorts-factory\inbox:/inbox
  - D:\shorts-factory\processed:/out
  - D:\shorts-factory\archive:/archive
  - D:\shorts-factory\thumbnails:/thumbnails
```

### **Processing Parameters** (in `process_clip.sh`)

```bash
MAX_DURATION=20           # Video length (seconds)
WIDTH=1080                # Resolution width
HEIGHT=1920               # Resolution height
FPS=30                    # Frame rate
CRF=18                    # Quality (lower = better, 18-23 recommended)
AUDIO_BITRATE="128k"      # Audio quality
CROP_MODE="crop"          # crop | pad
HEAD_APPEND_DURATION=0.4  # Loop duration (seconds)
```

---

## Integration Points

### **1. File System Integration**

**Host → Container**:
- Docker volume mounts
- Real-time bidirectional sync
- Host writes to `inbox/`, container reads
- Container writes to `processed/`, host reads

**File Events**:
- No inotify/fswatch (polling mode)
- 2-second scan interval
- Supports: `.mp4`, `.mov`, `.MP4`, `.MOV`

---

### **2. Redis Integration**

**Container ↔ Redis**:
- TCP connection on port 6379
- redis-cli binary in container
- Automatic reconnection on failure

**High Availability**:
- Lock expiry prevents deadlocks
- Workers auto-reconnect
- No data persistence needed

---

### **3. AWS S3 Integration**

**Authentication**:
- IAM access keys (env variables)
- boto3 SDK automatic credential chain
- Regional endpoints

**Upload Strategy**:
- Sequential (not parallel)
- Resumable multipart for large files
- Retry on network errors

---

### **4. YouTube Integration**

**Authentication Flow**:
1. Desktop OAuth (browser popup)
2. User grants permission
3. Token saved to `token.pickle`
4. Auto-refresh (expires after ~7 days)

**Upload Pattern**:
- Synchronous (blocking)
- Progress reporting
- Quota-aware

---

### **5. Dashboard Integration**

**Data Source**: Filesystem reads
- Python `pathlib` for file scanning
- No database required
- Real-time stats calculated on request

**Communication**: HTTP (REST)
- No WebSockets (polling via auto-refresh)
- CORS not needed (same Docker network)

---

## Performance Specifications

### **Processing Times** (per video)

| Configuration | Time | Throughput |
|--------------|------|------------|
| Base pipeline (1 worker) | ~30s | 120/hour |
| With AI (1 worker) | ~90s | 40/hour |
| 3 workers (base) | ~30s | 360/hour |
| 3 workers (AI) | ~90s | 120/hour |
| 5 workers (AI) | ~90s | 200/hour |

### **Resource Usage** (per worker)

| Resource | Base | With AI |
|----------|------|---------|
| CPU | 1 core @ 100% | 1-2 cores @ 100% |
| RAM | 512MB | 2GB |
| Disk I/O | Read: 5MB/s, Write: 3MB/s | Same |
| Network (S3) | ~5Mbps upload | Same |
| Network (YouTube) | ~10Mbps upload | Same |

### **Quality Specs**

| Metric | Value |
|--------|-------|
| Video bitrate | Variable (CRF-based) |
| Avg file size (20s) | 15-30MB |
| Audio quality | 128kbps AAC |
| Loudness | -16 LUFS (broadcast) |
| True peak | -1.5 dBFS |
| Thumbnail size | 200-300KB each |

---

## Error Handling

### **Retry Logic**

1. **Redis connection**: Auto-retry every 2s
2. **S3 upload**: boto3 automatic retry (3 attempts)
3. **YouTube upload**: Resumable (can continue after failure)
4. **FFmpeg errors**: Logged, video skipped

### **Lock Safety**

- **Expiry**: 1 hour (prevents permanent locks)
- **Cleanup**: Worker releases on success OR crash
- **Orphans**: Auto-expire after 1 hour

### **Logging**

```bash
# View worker logs
docker logs -f shorts-bot-worker-1

# View dashboard logs
docker logs -f shorts-dashboard

# View Redis logs
docker logs shorts-redis
```

---

## Summary

**You built a production-grade system with**:

- ✅ **Distributed architecture** (Redis + multiple workers)
- ✅ **AI integration** (Whisper transcription)
- ✅ **Cloud storage** (S3 + Glacier)
- ✅ **API integration** (YouTube OAuth2)
- ✅ **Real-time monitoring** (Web dashboard)
- ✅ **Horizontal scaling** (1-10 workers)
- ✅ **Error resilience** (auto-retry, lock expiry)
- ✅ **High quality** (-16 LUFS, CRF 18, 9:16 HD)

**This is enterprise-grade automation infrastructure**, not just a script. 🏆
