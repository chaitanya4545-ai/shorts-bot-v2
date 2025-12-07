# 🚀 Parallel Workers - Setup Guide

## Overview

Process multiple videos simultaneously with distributed worker containers.

**Performance Gains**:
- 1 worker = 1x speed (baseline ~30s per video)
- 3 workers = 3x speed (90 videos/hour)
- 5 workers = 5x speed (150 videos/hour)

---

## How It Works

**Architecture**:
```
Inbox Folder
    ↓
Redis Job Queue (distributed locks)
    ↓
Worker 1  →  Processing Video A
Worker 2  →  Processing Video B
Worker 3  →  Processing Video C
    ↓
Processed Folder
```

**Redis Locking**:
- Each worker scans inbox
- First worker to acquire Redis lock processes the file
- Other workers skip (no duplicates)
- Lock released when processing completes

---

## Quick Start

### Option 1: Interactive
```bash
.\start_parallel.bat
```
- Prompts for number of workers
- Recommended: 3-5 workers

### Option 2: Command Line
```bash
docker-compose -f docker-compose-parallel.yml up -d --scale worker=5
```

---

## Scaling

**Start with 3 workers**:
```bash
docker-compose -f docker-compose-parallel.yml up -d --scale worker=3
```

**Scale up to 5 workers** (without restart):
```bash
docker-compose -f docker-compose-parallel.yml up -d --scale worker=5
```

**Scale down to 1 worker**:
```bash
docker-compose -f docker-compose-parallel.yml up -d --scale worker=1
```

---

## Monitoring

### View All Workers
```bash
docker-compose -f docker-compose-parallel.yml ps
```

### Watch Worker Logs
```bash
docker-compose -f docker-compose-parallel.yml logs -f worker
```

**Example output**:
```
worker-1 | [*] Worker shorts-bot-worker-1 acquired job: video1.mp4
worker-2 | [*] Worker shorts-bot-worker-2 acquired job: video2.mp4
worker-3 | [*] Worker shorts-bot-worker-3 acquired job: video3.mp4
worker-1 | [*] Worker shorts-bot-worker-1 completed: video1.mp4
worker-1 | [*] Worker shorts-bot-worker-1 acquired job: video4.mp4
```

### Dashboard
Still available at: http://localhost:5000

---

## Performance Guide

| Workers | Videos/Hour | Best For |
|---------|-------------|----------|
| 1 | ~30 | Testing, low volume |
| 3 | ~90 | Daily uploads (10-20/day) |
| 5 | ~150 | High volume (50-100/day) |
| 10 | ~300 | Bulk processing batches |

**CPU Usage**:
- Each worker = ~1 CPU core during processing
- 5 workers = ~5 cores utilized
- Ensure your machine has enough cores!

---

## Testing Parallel Processing

1. Drop 10 videos into inbox
2. Watch logs:
   ```bash
   docker-compose -f docker-compose-parallel.yml logs -f worker
   ```
3. See multiple workers processing simultaneously
4. Check dashboard to see throughput

---

## Troubleshooting

**Workers not picking up jobs?**
- Check Redis: `docker logs shorts-redis`
- Verify inbox folder mounted correctly

**Duplicate processing?**
- Redis locks prevent this automatically
- Check Redis connection in worker logs

**Slow performance?**
- Check CPU usage (Task Manager)
- Reduce workers if CPU maxed out
- Each worker needs ~1 core

**Redis connection errors?**
- Restart: `docker-compose -f docker-compose-parallel.yml restart redis`

---

## Resource Requirements

**Recommended specs**:
- CPU: 8+ cores for 5 workers
- RAM: 8GB minimum (16GB for 5+ workers)
- Storage: SSD recommended

**Per worker**:
- CPU: 1 core @ 100% during processing
- RAM: ~500MB-1GB
- Disk I/O: Read + Write (SSD helps)

---

## Advanced

### Custom Worker Configuration

Create `.env`:
```bash
# Number of workers (can override with --scale)
WORKER_COUNT=3

# Redis configuration
REDIS_HOST=redis
REDIS_PORT=6379
```

### Redis Persistence

Redis data persists in Docker volume `redis-data`.

To clear job queue:
```bash
docker exec shorts-redis redis-cli FLUSHALL
```

---

*3-5x faster processing • Distributed job queue • Horizontal scaling* 🚀
