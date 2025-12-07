#!/usr/bin/env python3
"""
Reddit Fetcher - Download videos with permission tracking

Usage:
  python tools/reddit_fetcher.py <reddit_post_url>

What it does:
1. Downloads the Reddit video (via yt-dlp)
2. Extracts metadata (author, subreddit, timestamp)
3. REQUIRES manual permission confirmation
4. Logs permission proof for legal compliance
5. Moves to inbox only after confirmation

Example:
  python tools/reddit_fetcher.py https://reddit.com/r/videos/comments/abc123/

Dependencies:
  pip install yt-dlp
"""

import os
import sys
import subprocess
import json
import datetime
import uuid
from pathlib import Path

# Configuration
DOWNLOAD_QUEUE = Path(r"D:\shorts-factory\download_queue")
INBOX = Path(r"D:\shorts-factory\inbox")
METADATA_DIR = Path(r"D:\shorts-factory\metadata")
PERMISSIONS_DIR = Path(r"D:\shorts-factory\permissions")

# Create directories
for dir_path in [DOWNLOAD_QUEUE, INBOX, METADATA_DIR, PERMISSIONS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)


def download_video(url):
    """Download video using yt-dlp"""
    video_id = str(uuid.uuid4())[:8]
    output_template = str(DOWNLOAD_QUEUE / f"{video_id}.%(ext)s")
    
    cmd = [
        "yt-dlp",
        "-o", output_template,
        "--no-warnings",
        "--no-overwrites",
        "--user-agent", "Mozilla/5.0",
        "--referer", "https://reddit.com",
        url
    ]
    
    print(f"[Download] Fetching video from Reddit...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"[Error] Download failed:")
        print(result.stderr)
        return None, None
    
    # Find downloaded file
    files = list(DOWNLOAD_QUEUE.glob(f"{video_id}.*"))
    if not files:
        print("[Error] No file found after download")
        return None, None
    
    video_file = files[0]
    print(f"[Success] Downloaded: {video_file.name}")
    
    return video_file, video_id


def extract_metadata(url, video_id):
    """Extract metadata using yt-dlp"""
    cmd = ["yt-dlp", "--dump-single-json", "--no-warnings", url]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        metadata = json.loads(result.stdout)
    except json.JSONDecodeError:
        metadata = {"source_url": url, "note": "metadata extraction failed"}
    
    # Build clean metadata record
    meta_record = {
        "id": video_id,
        "source_url": url,
        "downloaded_at": datetime.datetime.utcnow().isoformat() + "Z",
        "title": metadata.get("title", "Unknown"),
        "author": metadata.get("uploader", metadata.get("channel", "Unknown")),
        "subreddit": metadata.get("channel", "Unknown"),
        "duration": metadata.get("duration", 0),
        "upload_date": metadata.get("upload_date", "Unknown"),
        "permission_status": "pending",
        "copyright_cleared": False
    }
    
    # Save metadata
    meta_file = METADATA_DIR / f"{video_id}.json"
    with open(meta_file, 'w', encoding='utf-8') as f:
        json.dump(meta_record, f, indent=2)
    
    print(f"[Metadata] Saved to: {meta_file}")
    
    return meta_record


def confirm_permission(url, video_id, metadata):
    """Interactive permission confirmation"""
    print("\n" + "="*70)
    print("⚠️  COPYRIGHT PERMISSION REQUIRED")
    print("="*70)
    print(f"\nVideo: {metadata.get('title', 'Unknown')}")
    print(f"Author: {metadata.get('author', 'Unknown')}")
    print(f"Source: {url}")
    print("\n" + "="*70)
    print("\nBEFORE PROCEEDING, YOU MUST:")
    print("1. Visit the source URL and check the post for license/permission")
    print("2. DM the author if needed: 'Can I repost your video? I'll credit you.'")
    print("3. Save any permission response (screenshot or text)")
    print("\n⚠️  Processing copyrighted content without permission = copyright strike!")
    print("="*70 + "\n")
    
    confirm = input("Type YES to confirm you have permission: ").strip()
    
    if confirm.upper() != "YES":
        print("\n[Aborted] Permission not confirmed.")
        print(f"[Info] Video remains in: {DOWNLOAD_QUEUE}")
        print("[Info] To process later, re-run this script with the URL.")
        return False
    
    # Record permission
    print("\n" + "-"*70)
    print("PERMISSION DOCUMENTATION")
    print("-"*70)
    
    permission_type = input(
        "\nPermission type:\n"
        "  [1] CC0/CC-BY licensed (public)\n"
        "  [2] Creator gave written permission (DM/email)\n"
        "  [3] I am the original creator\n"
        "Choose (1/2/3): "
    ).strip()
    
    permission_notes = input("\nPaste permission text or write notes: ").strip()
    
    # Save permission record
    perm_record = {
        "video_id": video_id,
        "source_url": url,
        "recorded_at": datetime.datetime.utcnow().isoformat() + "Z",
        "permission_type": {
            "1": "CC0/CC-BY Licensed",
            "2": "Creator Permission",
            "3": "Original Creator"
        }.get(permission_type, "Unknown"),
        "notes": permission_notes,
        "confirmed_by_user": True
    }
    
    perm_file = PERMISSIONS_DIR / f"{video_id}_permission.json"
    with open(perm_file, 'w', encoding='utf-8') as f:
        json.dump(perm_record, f, indent=2)
    
    # Also save as text for easy viewing
    perm_txt = PERMISSIONS_DIR / f"{video_id}_permission.txt"
    with open(perm_txt, 'w', encoding='utf-8') as f:
        f.write(f"Permission Record for Video: {video_id}\n")
        f.write(f"Recorded: {perm_record['recorded_at']}\n")
        f.write(f"Source: {url}\n")
        f.write(f"Type: {perm_record['permission_type']}\n")
        f.write(f"\nNotes:\n{permission_notes}\n")
    
    print(f"\n[Saved] Permission logged to: {perm_file}")
    print(f"[Saved] Text record: {perm_txt}")
    
    return True


def move_to_inbox(video_file, video_id):
    """Move approved video to inbox for processing"""
    inbox_file = INBOX / f"{video_id}{video_file.suffix}"
    video_file.rename(inbox_file)
    
    print(f"\n✅ [Approved] Video moved to inbox: {inbox_file}")
    print(f"✅ [Ready] System will process automatically")
    print(f"\n📊 Check results:")
    print(f"   - Processed: D:\\shorts-factory\\review\\")
    print(f"   - Thumbnails: D:\\shorts-factory\\thumbnails\\")
    print(f"   - Metadata: D:\\shorts-factory\\metadata\\{video_id}.json")
    
    return inbox_file


def main():
    if len(sys.argv) < 2:
        print("Usage: python tools/reddit_fetcher.py <reddit_post_url>")
        print("\nExample:")
        print("  python tools/reddit_fetcher.py https://reddit.com/r/videos/comments/abc123/")
        sys.exit(1)
    
    url = sys.argv[1]
    
    # Validate URL
    if "reddit.com" not in url:
        print("[Error] Not a Reddit URL")
        sys.exit(1)
    
    print("\n🚀 Reddit Video Fetcher v2.1")
    print("="*70 + "\n")
    
    # Step 1: Download
    video_file, video_id = download_video(url)
    if not video_file:
        sys.exit(1)
    
    # Step 2: Extract metadata
    metadata = extract_metadata(url, video_id)
    
    # Step 3: Confirm permission
    if not confirm_permission(url, video_id, metadata):
        sys.exit(0)
    
    # Step 4: Move to inbox
    inbox_file = move_to_inbox(video_file, video_id)
    
    print("\n" + "="*70)
    print("✅ SUCCESS - Video queued for processing")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[Cancelled] Operation aborted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[Error] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
