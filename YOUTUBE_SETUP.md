# 📺 YouTube Auto-Upload - Complete Setup Guide

## Overview

Automatically upload processed Shorts to YouTube with generated metadata and thumbnails.

**Full Pipeline**:
```
Drop Video
    ↓
Process (crop, loop, captions, etc.)
    ↓
Generate Thumbnails
    ↓
Generate Metadata (AI hook → title)
    ↓
Upload to YouTube
    ↓
Get YouTube Link
```

**Result**: Hands-free YouTube publishing!

---

## Prerequisites

1. **Google Account** with YouTube channel
2. **Google Cloud Project** (free)
3. **YouTube Data API v3** enabled
4. **OAuth 2.0 Credentials** downloaded

---

## Setup Steps

### 1. Create Google Cloud Project

1. Go to: https://console.cloud.google.com
2. Click **Create Project**
3. Project name: `Shorts Factory`
4. Click **Create**

### 2. Enable YouTube Data API v3

1. In your project, go to **APIs & Services** → **Library**
2. Search: `YouTube Data API v3`
3. Click on it → Click **Enable**

### 3. Create OAuth 2.0 Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Configure consent screen (if prompted):
   - User type: **External**
   - App name: `Shorts Factory`
   - User support email: Your email
   - Developer email: Your email
   - Add scope: `.../auth/youtube.upload`
   - Add your email as test user
   - Save
4. Create OAuth client ID:
   - Application type: **Desktop app**
   - Name: `Shorts Uploader`
   - Click **Create**
5. **Download JSON** → Save as `credentials.json`

### 4. Add Credentials to Project

Copy `credentials.json` to:
```
D:\Project and backups\shorts-bot\youtube\credentials.json
```

⚠️ **IMPORTANT**: Add to `.gitignore`!

### 5. First-Time Authentication

Run once to authorize:
```bash
cd "D:\Project and backups\shorts-bot\youtube"
python youtube_uploader.py test_video.mp4
```

This will:
1. Open browser for Google login
2. Ask for YouTube upload permission
3. Create `token.pickle` (saved for future)

### 6. Enable Auto-Upload

Add to `.env`:
```bash
ENABLE_YOUTUBE_UPLOAD=true
YOUTUBE_PRIVACY=public     # or 'private' or 'unlisted'
```

### 7. Test Upload

Drop a video into inbox and watch logs:
```bash
docker-compose logs -f worker
```

You should see:
```
[YouTube] Upload complete!
[YouTube] URL: https://youtube.com/shorts/abc123xyz
✅ PUBLISHED TO YOUTUBE: https://youtube.com/shorts/abc123xyz
```

---

## Metadata Generation

### Title (from AI hook)
- AI hook: "THE MOVES WILL BLOW YOUR MIND"
- YouTube title: "THE MOVES WILL BLOW YOUR MIND"

### Description (auto-generated)
```
🔥 THE MOVES WILL BLOW YOUR MIND

Drop a like if this amazed you!
Subscribe for more viral shorts 🚀

#Shorts #Viral #Trending #Amazing
```

### Tags (auto-added)
- shorts
- viral
- trending
- amazing
- youtube shorts

### Thumbnail
- Auto-uploads middle thumbnail (best frame at 1.0s)

---

## Privacy Settings

Control who can see your uploads:

**Public** (default):
```bash
YOUTUBE_PRIVACY=public
```
- Visible to everyone
- Shows in search/recommendations

**Unlisted**:
```bash
YOUTUBE_PRIVACY=unlisted
```
- Anyone with link can view
- Not in search/recommendations

**Private**:
```bash
YOUTUBE_PRIVACY=private
```
- Only you can see
- Perfect for testing

---

## Rate Limits

**YouTube API Quotas**:
- **6 uploads per minute** (hard limit)
- **10,000 quota units per day** (soft limit)
- 1 upload = ~1600 units
- **~6 uploads/day for free tier**

**Solutions**:
1. **Request quota increase** (Google form)
   - Can get 1M units/day (600+ uploads)
2. **Multiple API projects** (not recommended - ToS violation)
3. **Pace uploads**: `--scale worker=1` for slower processing

---

## Troubleshooting

### "credentials.json not found"
- Download from Google Cloud Console
- Place in `youtube/` folder

### "Invalid grant" error
- Delete `token.pickle`
- Re-run authentication

### "Quota exceeded"
- Wait 24 hours for reset
- Request quota increase
- Use `YOUTUBE_PRIVACY=private` for testing

### Upload fails silently
- Check logs: `docker logs shorts-bot-worker-1`
- Verify YouTube channel exists
- Check OAuth permissions

### "Forbidden" error
- YouTube Data API not enabled
- Check Google Cloud Console

---

## Advanced

### Custom Metadata

Edit `youtube_uploader.py` to customize:
- Title format
- Description template
- Tags
- Category (default: People & Blogs)

### Scheduling

Upload as private, then schedule publishing:
```python
'status': {
    'privacyStatus': 'private',
    'publishAt': '2025-01-15T10:00:00Z'  # ISO 8601 format
}
```

### Analytics

Track uploads:
```bash
cat processed/*_youtube.json
```

Each file contains:
- video_id
- url
- title
- upload timestamp

---

## Cost

**YouTube API**: **FREE**
- 10,000 units/day (free tier)
- ~6 uploads/day
- Request increase for more

**Storage**: Your Google Drive quota
- 15GB free
- Videos stored on YouTube (unlimited)

---

## Security

**Protect credentials**:
```bash
# Add to .gitignore
credentials.json
token.pickle
*_youtube.json
```

**Revoke access** anytime:
https://myaccount.google.com/permissions

---

*Full automation • Zero manual work • Drop video → YouTube link* 📺
