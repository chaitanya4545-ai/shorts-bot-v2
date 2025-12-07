# YouTube Shorts Factory — Stable Windows Edition (v2.1)

This repo is a **creator tool** for turning short clips into upload-ready YouTube Shorts.  
Designed for Windows + Docker Desktop (16GB RAM laptop). NOT an enterprise-grade SaaS.  
**Defaults are conservative and safe**: uploads & cloud sync are OFF by default.

See `/docs/` for full technical documentation and benchmarks.

---

## ⚠️ Important Safety Notice

**To enable uploads or S3 sync you must set `DANGEROUS_AUTOMATION_I_UNDERSTAND=true` AND then `ENABLE_YOUTUBE_UPLOAD=true` or `ENABLE_S3_SYNC=true`.**

This double-confirm prevents accidental mass uploads or credential leaks.

---

## 🚀 Quick Start

### Prerequisites
- Windows 10/11
- Docker Desktop (configure: 6 CPUs, 10-12GB RAM)
- Git

### Installation

```bash
# 1. Clone
git clone https://github.com/chaitanya4545-ai/shorts-bot-v2.git
cd shorts-bot-v2

# 2. Create folders
mkdir D:\shorts-factory\inbox
mkdir D:\shorts-factory\processed
mkdir D:\shorts-factory\review
mkdir D:\shorts-factory\metadata

# 3. Configure
copy .env.example .env
notepad .env   # Edit settings

# 4. Build and start
docker-compose -f docker-compose-realistic.yml build
docker-compose -f docker-compose-realistic.yml up -d

# 5. Drop a test video
copy test.mp4 D:\shorts-factory\inbox\

# 6. Check output
dir D:\shorts-factory\review\
```

**Dashboard**: http://localhost:5000

---

## 📋 Creator Mode (Recommended Daily Workflow)

See [Creator Mode Guide](docs/creator_mode.md) for the recommended routine:

1. **Morning**: Drop 20-50 clips in `inbox/` (FAST mode, no AI)
2. **Process**: Videos auto-process to `review/` folder
3. **Review**: Watch outputs, select best 5-10
4. **Optional AI**: Enable captions for selected videos
5. **Approve**: `python tools/approve_for_upload.py video.mp4`
6. **Upload**: Start uploader (keeps unlisted for 24-48h)

---

## 📊 Features

### Core Processing
- ✅ 9:16 aspect ratio conversion
- ✅ Scene-aware thumbnails (OpenCV)
- ✅ 100+ viral hook patterns
- ✅ Audio normalization (-16 LUFS)
- ✅ Seamless loop effect

### Safety & Compliance
- ✅ **Permission tracking** (Reddit fetcher with logs)
- ✅ **Review stage** (manual approval before upload)
- ✅ **Safety locks** (DANGEROUS_AUTOMATION flag)
- ✅ **Honest benchmarks** (test on YOUR hardware)

### Optional Features
- ⚙️ AI captions (Whisper - disabled by default)
- ⚙️ YouTube auto-upload (locked by default)
- ⚙️ S3 cloud backup (disabled by default)

---

## 🛠️ Tools

### Download from Reddit (with permission tracking)
```bash
python tools/reddit_fetcher.py https://reddit.com/r/.../video_post
# Downloads video + requires permission confirmation
```

### Approve for Upload
```bash
python tools/approve_for_upload.py video_shorts.mp4
# Moves from review/ to upload_queue/
```

### Run Benchmarks
```bash
python benchmark/measure.py
# Tests processing speed on your hardware
```

---

## 📚 Documentation

- [Creator Mode Guide](docs/creator_mode.md) - Daily workflow
- [Architecture](docs/architecture.md) - Technical details
- [Benchmarks](docs/benchmarks.md) - Performance testing
- [Legal Compliance](docs/legal.md) - Copyright guide
- [Windows Deployment](docs/deployment_windows.md) - Docker tuning

---

## ⚖️ Legal & Ethics

**YOU are responsible for copyright compliance.**

- ✅ Only process content you have rights to
- ✅ Use Reddit fetcher to log permissions
- ✅ Review videos before uploading
- ✅ Start with "unlisted" privacy

Read [Legal Compliance Guide](docs/legal.md) before processing ANY content.

---

## 📊 Realistic Performance

**Tested on**: Intel Ultra 5 125H, 16GB RAM, Windows 11

- **FAST mode**: ~30s per video (60/hour realistic)
- **QUALITY mode** (with AI): ~90s per video (15-20/hour)
- **File size**: ~25MB per 20s video

See [Benchmarks](docs/benchmarks.md) for detailed measurements.

---

## 🔧 Configuration Modes

### MODE 1: FAST (Daily Production)
```env
ENABLE_AI_HOOKS=false
ENABLE_YOUTUBE_UPLOAD=false
CRF=20
```
Best for: Bulk processing, quick turnaround

### MODE 2: QUALITY (Selective)
```env
ENABLE_AI_HOOKS=true
WHISPER_MODEL=tiny
```
Best for: High-quality content with captions

### MODE 3: PUBLISH (Approved Only)
```env
DANGEROUS_AUTOMATION_I_UNDERSTAND=true
ENABLE_YOUTUBE_UPLOAD=true
YOUTUBE_PRIVACY=unlisted
```
Best for: Final approved content

---

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/chaitanya4545-ai/shorts-bot-v2/issues)
- **Docs**: `/docs` folder
- **Benchmarks**: Run `benchmark/measure.py`

---

## 📜 License

MIT License - See [LICENSE](LICENSE)

**Disclaimer**: This tool is for legally compliant video processing only. You are responsible for copyright compliance and platform ToS adherence.

---

## 🌟 What's New in v2.1

- 🛡️ **Safety locks**: DANGEROUS_AUTOMATION double-confirm
- 📋 **Permission tracking**: Reddit fetcher with audit logs
- 📊 **Honest benchmarks**: Measure on YOUR hardware
- ✅ **Review workflow**: Approve before upload
- 📚 **Creator Mode**: Daily routine guide
- 🎯 **Realistic claims**: No marketing BS

**Built for reality. Optimized for results. No bullshit.** 💪
