# YouTube Shorts Factory — Stable Windows Edition (v2.2)

**A creator tool for turning short clips into upload-ready YouTube Shorts.**

Designed for Windows + Docker Desktop (16GB RAM laptop). NOT an enterprise-grade SaaS.  
**Defaults are conservative and safe**: uploads & cloud sync are OFF by default.

---

## ⚠️ Critical Safety Notice

**To enable uploads or S3 sync:**
1. Set `DANGEROUS_AUTOMATION_I_UNDERSTAND=true` (conscious decision)
2. Set `ENABLE_YOUTUBE_UPLOAD=true` or `ENABLE_S3_SYNC=true`

This double-confirm prevents accidental mass uploads or credential leaks.

---

## 🚀 Quick Start (5 Steps)

```bash
# 1. Install Docker Desktop
# Download from: https://docker.com/products/docker-desktop
# Configure: 6 CPUs, 10-12GB RAM

# 2. Clone Repository
git clone https://github.com/chaitanya4545-ai/shorts-bot-v2.git
cd shorts-bot-v2

# 3. Create Folders
mkdir D:\shorts-factory\inbox
mkdir D:\shorts-factory\review
mkdir D:\shorts-factory\metadata
mkdir D:\shorts-factory\permissions

# 4. Configure
copy .env.example .env
notepad .env   # Verify safety flags

# 5. Start
docker-compose -f docker-compose-realistic.yml build
docker-compose -f docker-compose-realistic.yml up -d
```

**Drop test video**: `copy test.mp4 D:\shorts-factory\inbox\`  
**Check output**: `dir D:\shorts-factory\review\`  
**Dashboard**: http://localhost:5000

---

## ✨ What It Does

### Core Features
- ✅ **9:16 Conversion** - Perfect vertical format
- ✅ **Smart Thumbnails** - OpenCV scene analysis (3 options)
- ✅ **Viral Hooks** - 100+ patterns across 20+ categories
- ✅ **Audio Normalization** - -16 LUFS broadcast standard
- ✅ **Loop Effect** - Seamless replay for retention

### Safety & Compliance
- ✅ **Permission Tracking** - Reddit fetcher with audit logs
- ✅ **Review Workflow** - Manual approval before upload
- ✅ **Quality Checks** - Flag bad videos (optional)
- ✅ **Weekly Audits** - Compliance reminders

### Optional Features (OFF by default)
- ⚙️ **AI Captions** - Whisper transcription
- ⚙️ **YouTube Upload** - Auto-publish (double-locked)
- ⚙️ **S3 Backup** - Cloud storage

---

## 📋 Daily Workflow

```bash
# 1. Morning - Collect & Process (15-30 min)
copy D:\content\*.mp4 D:\shorts-factory\inbox\
# System auto-processes → review/

# 2. Mid-Day - Review & Select (30-60 min)
dir D:\shorts-factory\review\
# Watch videos, select best 5-10

# 3. Evening - Approve (15-30 min)
python tools/approve_for_upload.py video001_shorts.mp4
python tools/approve_for_upload.py video005_shorts.mp4

# 4. Weekly - Audit (10 min)
python tools/list_reddit_sources.py
python tools/list_flagged.py --stats
```

**See**: [Creator Mode Guide](docs/creator_mode.md) for detailed workflow

---

## 🛠️ Tools

```bash
# Download from Reddit (with permission tracking)
python tools/reddit_fetcher.py https://reddit.com/r/.../post

# Weekly audit (legal compliance)
python tools/list_reddit_sources.py

# Quality flagged videos
python tools/list_flagged.py

# Benchmark your hardware
python benchmark/measure.py
```

---

## ⚖️ Legal Compliance

**⚠️ YOU are responsible for copyright compliance!**

### Safe Sources:
- ✅ Your own videos
- ✅ CC0/CC-BY licensed
- ✅ Reddit with permission (use `reddit_fetcher.py`!)
- ✅ Stock footage (keep receipts)

### Prohibited:
- ❌ TikTok reposts (violates ToS)
- ❌ YouTube clips (needs permission)
- ❌ Movie/TV content

**Read**: [Legal Compliance Guide](docs/legal.md) before processing ANY content

---

## 📊 Performance

**Tested on**: Intel Ultra 5 125H, 16GB RAM, Windows 11

- **FAST mode**: ~30s/video → 60 videos/hour
- **QUALITY mode**: ~90s/video → 15-20 videos/hour (with AI)

Run your own benchmarks: `python benchmark/measure.py`

---

## 📚 Documentation

**For Creators**:
- [Creator Mode](docs/creator_mode.md) - Daily workflow
- [Legal Guide](docs/legal.md) - Copyright compliance
- [Benchmarks](docs/benchmarks.md) - Performance testing

**For Developers**:
- [Complete Guide](docs/complete_guide.md) - Technical deep-dive
- [Architecture](docs/architecture.md) - System design
- [Windows Deployment](docs/deployment_windows.md) - Docker tuning

---

## 🔧 Configuration

### MODE 1: FAST (Daily Production)
```env
ENABLE_AI_HOOKS=false
ENABLE_YOUTUBE_UPLOAD=false
CRF=20
```
→ Bulk processing, ~60 videos/hour

### MODE 2: QUALITY (Selective)
```env
ENABLE_AI_HOOKS=true
WHISPER_MODEL=tiny
CRF=18
```
→ Captions, ~15-20 videos/hour

### MODE 3: PUBLISH (Approved Only)
```env
DANGEROUS_AUTOMATION_I_UNDERSTAND=true
ENABLE_YOUTUBE_UPLOAD=true
YOUTUBE_PRIVACY=unlisted
```
→ Final reviewed content

---

## 🆘 Troubleshooting

**Docker won't start?**
- Ensure Docker Desktop running
- Check WSL2 installed: `wsl --install`

**Slow processing?**
- Add D:\shorts-factory\ to antivirus exclusions
- Check Docker allocated 6+ CPUs, 10+ GB RAM

**File permission errors?**
- Right-click shorts-factory → Properties → Security
- Give your user Full Control

**More**: [Complete Guide](docs/complete_guide.md) → Troubleshooting section

---

## 🌟 What's New in v2.2

- 🎯 **Quality Checks**: Pre-flight analysis (brightness, motion, watermarks)
- 🔍 **Flagged Videos Tool**: View quality-flagged content
- 📊 **Enhanced Metadata**: Quality scores in tracking
- 📖 **Reorganized Docs**: User vs Developer guides

---

## 📜 License

MIT License - See [LICENSE](LICENSE)

**Disclaimer**: For legally compliant video processing only. You are responsible for copyright compliance.

---

## 🔗 Links

- **Repository**: https://github.com/chaitanya4545-ai/shorts-bot-v2
- **Issues**: https://github.com/chaitanya4545-ai/shorts-bot-v2/issues
- **Releases**: https://github.com/chaitanya4545-ai/shorts-bot-v2/releases

---

**Built for reality. Optimized for results. No bullshit.** 💪

---

<details>
<summary>📦 Version History</summary>

- **v2.2** (Dec 2025) - Quality checks + doc restructure
- **v2.1.1** (Dec 2025) - Reddit audit tool + Windows troubleshooting
- **v2.1** (Dec 2025) - Safety & honesty release
- **v2.0** (Dec 2025) - Realistic Windows optimization
- **v1.0** (Dec 2025) - Initial release

</details>
