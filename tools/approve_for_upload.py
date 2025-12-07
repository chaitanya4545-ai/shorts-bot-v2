#!/usr/bin/env python3
"""
Approve for Upload - Move videos from review to upload queue

Usage:
  python tools/approve_for_upload.py <filename_in_review>

Example:
  python tools/approve_for_upload.py video_shorts.mp4

What it does:
1. Moves video from review/ to upload_queue/
2. Updates metadata JSON with approval status
3. Logs approval timestamp
"""

import os
import shutil
import sys
import json
from pathlib import Path
import datetime

# Configuration
REVIEW_DIR = Path(r"D:\shorts-factory\review")
UPLOAD_QUEUE = Path(r"D:\shorts-factory\upload_queue")
METADATA_DIR = Path(r"D:\shorts-factory\metadata")

# Create directories
UPLOAD_QUEUE.mkdir(parents=True, exist_ok=True)


def approve_video(filename):
    """Approve a video for upload"""
    
    # Check if file exists in review
    source_path = REVIEW_DIR / filename
    if not source_path.exists():
        print(f"[Error] File not found in review: {filename}")
        print(f"\nAvailable files in review/:")
        review_files = list(REVIEW_DIR.glob("*.mp4"))
        if review_files:
            for f in review_files:
                print(f"  - {f.name}")
        else:
            print("  (No files in review)")
        return False
    
    # Move to upload queue
    dest_path = UPLOAD_QUEUE / filename
    shutil.move(str(source_path), str(dest_path))
    print(f"✅ [Moved] {filename}")
    print(f"   From: review/")
    print(f"   To:   upload_queue/")
    
    # Update metadata
    video_id = filename.replace("_shorts.mp4", "")
    meta_file = METADATA_DIR / f"{video_id}.json"
    
    if meta_file.exists():
        try:
            with open(meta_file, 'r') as f:
                metadata = json.load(f)
            
            metadata['approved_for_upload'] = True
            metadata['approved_at'] = datetime.datetime.now().isoformat()
            metadata['status'] = 'queued_for_upload'
            
            with open(meta_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print(f"✅ [Updated] Metadata marked as approved")
        except Exception as e:
            print(f"⚠️  [Warning] Could not update metadata: {e}")
    else:
        print(f"⚠️  [Warning] No metadata file found: {meta_file}")
    
    print(f"\n📊 Status:")
    print(f"   - Video in upload queue")
    print(f"   - Will upload when uploader is enabled")
    print(f"   - Privacy will be: unlisted (check .env)")
    
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python tools/approve_for_upload.py <filename>")
        print("\nExample:")
        print("  python tools/approve_for_upload.py video_shorts.mp4")
        print("\nTo see available files:")
        print("  dir D:\\shorts-factory\\review\\")
        sys.exit(1)
    
    filename = sys.argv[1]
    
    print("\n🎯 Approve for Upload")
    print("="*70 + "\n")
    
    if approve_video(filename):
        print("\n" + "="*70)
        print("✅ SUCCESS - Video approved for upload")
        print("="*70 + "\n")
    else:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[Cancelled] Operation aborted")
        sys.exit(0)
    except Exception as e:
        print(f"\n[Error] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
