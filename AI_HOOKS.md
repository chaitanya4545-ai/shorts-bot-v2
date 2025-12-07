# 🤖 AI Hooks & Captions - Whisper Integration

## Overview

Automatically transcribe videos and generate smart, context-aware hooks using OpenAI Whisper.

**Features**:
- 🎤 Auto speech-to-text transcription
- 📝 Auto-generated SRT captions (burned in)
- 🧠 Smart hook generation from content
- ♿ Accessibility (captions for hearing-impaired)
- 📈 Higher retention (captions keep viewers engaged)

---

## How It Works

```
Video Input
    ↓
Extract Audio
    ↓
 Whisper AI Transcription
    ↓
├─ Generate SRT Captions
├─ Analyze Content
└─ Generate Smart Hook
    ↓
Burn Captions + Hook into Video
    ↓
Output with Auto-Captions
```

---

## Smart Hook Examples

**Filename-based** (old):
- `bull_save.mp4` → "THIS BULL JUST CHANGED EVERYTHING"

**AI-powered** (new):
- Audio: "watch him jump over the fence"
  → "WAIT FOR THE JUMP"
- Audio: "this dance move is incredible"
  → "THE MOVES WILL BLOW YOUR MIND"
- Audio: "the dog saves the baby"
  → "THE SAVE AT THE END IS INSANE"

---

## Enable AI Mode

### Option 1: Docker Compose (Recommended)

Use `docker-compose-ai.yml`:

```bash
docker-compose -f docker-compose-ai.yml up -d --scale worker=3
```

### Option 2: Environment Variable

Add to `.env`:
```bash
ENABLE_AI_HOOKS=true
WHISPER_MODEL=base
```

**Model sizes**:
- `tiny` - Fastest, less accurate (~75s per video)
- `base` - **Recommended** balance (~90s per video)
- `small` - More accurate (~120s per video)
- `medium` - Professional (~180s per video)
- `large` - Best quality (~300s per video)

---

## Performance

**Without AI** (filename hooks):
- Speed: ~30s per video
- Hook quality: Random keyword matching

**With AI** (Whisper base):
- Speed: ~90s per video (3x slower)
- Hook quality: Content-aware, context-specific
- **Bonus**: Auto-captions included!

**Recommendation**:
- 1-2 workers with AI = ~40 videos/hour
- 3-5 workers with AI = ~120 videos/hour

---

## Caption Styling

Auto-generated captions use:
- Font: DejaVu Sans (bold)
- Size: 48px
- Color: White with black outline
- Position: Bottom center
- Shadow: enabled for readability

**Customize** in `process_clip_ai.sh`:
```bash
FontSize=48        # Text size
MarginV=200       # Distance from bottom
OutlineColour     # Border color
```

---

## Examples

### Input Video (Audio):
> "Look at this cat jumping off the roof... oh no that's a bad landing!"

### Output:
- **Hook**: "CATS AREN'T SUPPOSED TO DO THIS"
- **Captions**: 
  ```
  00:00:00 → Look at this cat
  00:00:02 → jumping off the roof
  00:00:04 → oh no that's a bad landing!
  ```

---

## Resource Requirements

**CPU-only** (works on any machine):
- Whisper base: ~1-2GB RAM per worker
- Processing time: ~90s per video

**GPU-accelerated** (optional):
- NVIDIA GPU with CUDA
- 10x faster transcription  
- (Advanced setup, not covered here)

---

## Troubleshooting

**Slow processing?**
- Use smaller model: `WHISPER_MODEL=tiny`
- Reduce workers: `--scale worker=2`

**No captions appearing?**
- Check `ENABLE_AI_HOOKS=true` in `.env`
- View logs: `docker logs shorts-bot-worker-ai-1`

**Hook not smart?**
- Video has no audio/speech
- Falls back to filename-based hook

**Out of memory?**
- Use `tiny` model instead of `base`
- Reduce parallel workers

---

## Cost Comparison

**OpenAI Whisper API** (cloud):
- $0.006 per minute
- 100 videos @ 20s each = ~$2

**This Setup** (local Whisper):
- **FREE** (runs on your machine)
- Unlimited transcriptions

---

*AI-powered hooks • Auto-captions • Content-aware* 🤖
