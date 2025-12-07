# 🚀 Viral Shorts Assembly Line

Advanced YouTube Shorts factory with smart features for maximum engagement.

## ✨ New Features

### 1. **Auto-Generated Hooks**
- Analyzes filename and generates context-aware hooks
- Keywords: bull, dance, cat, dog, fail, save, epic, etc.
- Example: `bull save video.mp4` → "BULL SAVES THE DAY — WATCH"

### 2. **Crop Modes**
- **CROP** (recommended): Fills entire phone screen, crops edges
- **PAD**: Keeps full video, adds black bars (pillarbox)
- Set via `CROP_MODE` variable

### 3. **Loop Effect**
- Appends 0.4s from start to end
- Creates seamless loop for higher retention
- YouTube thinks viewers are rewatching!

### 4. **Animated Text** (Subtitle-based)
- Text overlay with professional styling
- Burned-in permanently
- 72pt white text, top-centered

### 5. **Broadcast-Quality Audio**
- Loudness normalization (-16 LUFS standard)
- Consistent volume across all videos
- AAC 128kbps for quality

---

## 🎯 Usage

### Quick Start

```bash
cd "D:\Project and backups\shorts-bot"
python viral_factory.py
```

### What It Does

1. **Scans** `D:\Reddit to YT bot\Downloaded (R)` for videos
2. **Generates** smart hook from filename
3. **Processes** each video:
   - Converts to 9:16 (1080x1920)
   - Crops/pads based on mode
   - Trims to 20 seconds
   - Adds auto-generated hook text
   - Normalizes audio
   - Adds loop effect
4. **Saves** to `D:\Reddit to YT bot\Edited Vid (R)`

---

## ⚙️ Configuration

Edit `viral_factory.py`:

```python
MAX_DURATION = 20      # Video length in seconds
CROP_MODE = "crop"     # "crop" or "pad"
CRF = 18               # Quality (18=high, 23=smaller files)
HEAD_LOOP_DURATION = 0.4  # Loop segment length
```

---

## 📊 Quality Settings

| CRF | Quality | File Size | Use Case |
|-----|---------|-----------|----------|
| 18 | Excellent | Large | Best quality |
| 20 | Great | Medium | Recommended |
| 23 | Good | Small | For bulk uploads |

---

## 🎨 Hook Templates

Auto-generated based on filename keywords:

| Keyword | Generated Hook |
|---------|----------------|
| bull | "THIS BULL JUST CHANGED EVERYTHING" |
| dance | "HER MOVE WILL BREAK THE INTERNET" |
| save | "SAVED AT THE LAST SECOND" |
| fail | "THIS WENT TERRIBLY WRONG" |
| epic | "THIS IS ABSOLUTELY INSANE" |

Fallback: "YOU WON'T BELIEVE THIS"

---

## 🚀 Batch Processing

Process multiple videos at once - the script handles all videos in the input folder automatically!

**Performance**: ~2-3 minutes per video (depending on length and CPU)

---

## 💡 Pro Tips

### 1. Use Hooks as Titles
The generated hook = perfect YouTube title!

### 2. Crop Mode Strategy
- **Vertical/Portrait videos** → Use PAD (keeps full frame)
- **Landscape/Square videos** → Use CROP (fills screen better)

### 3. Filename Best Practices
Include keywords for better hooks:
- ❌ `video1.mp4`
- ✅ `epic_dog_save.mp4` → "THIS DOG IS A GENIUS"

### 4. Quality vs Speed
- CRF 18 = 5-10 MB per 20s (high quality)
- CRF 23 = 2-4 MB per 20s (faster uploads)

---

## 📈 Output Specs

Every processed video gets:
- ✅ 9:16 vertical (1080×1920)
- ✅ 20 seconds + 0.4s loop
- ✅ 30 FPS smooth playback
- ✅ Auto-generated hook overlay
- ✅ Normalized audio (-16 LUFS)
- ✅ H.264 + AAC (universal compatibility)
- ✅ Loop effect for retention

---

## 🔄 Workflow

```
1. Download videos → D:\Reddit to YT bot\Downloaded (R)
2. Run: python viral_factory.py
3. Videos appear → D:\Reddit to YT bot\Edited Vid (R)
4. Upload to YouTube Shorts with generated hooks as titles!
```

---

## 🎯 Next Level Upgrades

Want even more automation?

1. **Auto-thumbnails**: Extract best frame
2. **Speech-to-text**: Add auto-captions
3. **Batch upload**: YouTube API integration
4. **A/B testing**: Try multiple hooks per video
5. **Analytics**: Track which hooks perform best

---

*Viral hooks • Loop effects • Broadcast quality • Ready to blow up* 🚀
