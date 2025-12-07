# 🐳 Docker Shorts Factory

Automated, daemonized YouTube Shorts processing using Docker Desktop on Windows.

## Quick Start

### 1. Build the Docker image
```bash
cd "D:\Project and backups\shorts-bot\docker"
docker build -t shorts-processor:latest .
```

### 2. Run the daemon
```powershell
docker run -d `
  --name shorts-processor `
  --restart unless-stopped `
  -v "D:\shorts-factory\inbox:/inbox" `
  -v "D:\shorts-factory\processed:/out" `
  -v "D:\shorts-factory\archive:/archive" `
  shorts-processor:latest
```

### 3. Use it!
- Drop videos into: `D:\shorts-factory\inbox\`
- Processed Shorts appear in: `D:\shorts-factory\processed\`
- Originals archived in: `D:\shorts-factory\archive\`

## How It Works

**Auto-watcher daemon**:
- Monitors inbox folder every 5 seconds
- Processes any `.mp4` or `.mov` files automatically
-Applies full viral factory pipeline:
  - Smart hook generation
  - 9:16 crop mode
  - Loop effect
  - Audio normalization
  - Text overlay
- Moves originals to archive

**Auto-restart**:
- `--restart unless-stopped` ensures daemon survives:
  - Container crashes
  - Docker restarts
  - Windows reboots (if Docker Desktop auto-starts)

## Commands

**View logs**:
```bash
docker logs -f shorts-processor
```

**Stop daemon**:
```bash
docker stop shorts-processor
```

**Start daemon**:
```bash
docker start shorts-processor
```

**Restart daemon**:
```bash
docker restart shorts-processor
```

**Remove container** (rebuild needed):
```bash
docker stop shorts-processor
docker rm shorts-processor
```

## Folder Structure

```
D:\shorts-factory\
├── inbox\       ← Drop raw videos here
├── processed\   ← Finished Shorts appear here
└── archive\     ← Originals moved here
```

## Configuration

Edit `docker/process_clip.sh` to change:
- `MAX_DURATION` - video length (default: 20s)
- `CRF` - quality (18=high, 23=smaller files)
- `CROP_MODE` - "crop" or "pad"
- `HEAD_APPEND_DURATION` - loop length (default: 0.4s)

After changes, rebuild:
```bash
docker build -t shorts-processor:latest .
docker stop shorts-processor
docker rm shorts-processor
# Re-run the docker run command
```

## Troubleshooting

**Container not starting?**
```bash
docker logs shorts-processor
```

**No files being processed?**
- Check Docker Desktop is running
- Check logs: `docker logs -f shorts-processor`
- Verify files are `.mp4` or `.mov`

**Want to process manually?**
```bash
docker exec shorts-processor /app/process_clip.sh /inbox/yourfile.mp4
```

---

*Set it and forget it* 🚀
