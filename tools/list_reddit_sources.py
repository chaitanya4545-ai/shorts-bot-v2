#!/usr/bin/env python3
"""
List Reddit Sources - Audit Tool for Downloaded Content

Usage:
  python tools/list_reddit_sources.py            # List all
  python tools/list_reddit_sources.py --pending  # Only pending review
  python tools/list_reddit_sources.py --stats    # Show statistics

What it shows:
- All Reddit videos downloaded via reddit_fetcher.py
- Permission status for each
- Approval status
- YouTube upload status
- Copyright warnings

Run weekly to audit your content library!
"""

import json
import os
from pathlib import Path
from datetime import datetime
import sys

# Configuration
METADATA_DIR = Path(r"D:\shorts-factory\metadata")
PERMISSIONS_DIR = Path(r"D:\shorts-factory\permissions")
REVIEW_DIR = Path(r"D:\shorts-factory\review")
UPLOAD_QUEUE = Path(r"D:\shorts-factory\upload_queue")


def load_metadata_files():
    """Load all metadata JSON files"""
    if not METADATA_DIR.exists():
        print(f"[Warning] Metadata directory not found: {METADATA_DIR}")
        return []
    
    metadata_files = list(METADATA_DIR.glob("*.json"))
    records = []
    
    for meta_file in metadata_files:
        try:
            with open(meta_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Only include if it has source_url (Reddit content)
                if 'source_url' in data and 'reddit.com' in data.get('source_url', ''):
                    records.append(data)
        except Exception as e:
            print(f"[Error] Failed to load {meta_file.name}: {e}")
    
    return records


def check_permission_proof(video_id):
    """Check if permission proof exists"""
    perm_json = PERMISSIONS_DIR / f"{video_id}_permission.json"
    perm_txt = PERMISSIONS_DIR / f"{video_id}_permission.txt"
    
    has_json = perm_json.exists()
    has_txt = perm_txt.exists()
    
    if has_json:
        try:
            with open(perm_json, 'r') as f:
                perm_data = json.load(f)
                return perm_data.get('permission_type', 'Unknown')
        except:
            pass
    
    if has_txt:
        return "Text Record"
    
    return "MISSING"


def get_status(record):
    """Determine current status of video"""
    video_id = record.get('id', 'unknown')
    
    # Check if uploaded
    if record.get('youtube_id'):
        return f"UPLOADED ({record.get('youtube_url', 'URL missing')})"
    
    # Check if approved
    if record.get('approved_for_upload'):
        # Check if in upload queue
        upload_files = list(UPLOAD_QUEUE.glob(f"{video_id}*.mp4"))
        if upload_files:
            return "IN UPLOAD QUEUE"
        else:
            return "APPROVED (awaiting queue)"
    
    # Check if in review
    review_files = list(REVIEW_DIR.glob(f"{video_id}*.mp4"))
    if review_files:
        return "IN REVIEW"
    
    # Otherwise pending
    return "PENDING"


def print_summary(records):
    """Print summary table"""
    print("\n" + "="*100)
    print(" REDDIT CONTENT AUDIT - SOURCE TRACKING")
    print("="*100 + "\n")
    
    if not records:
        print("No Reddit content found in metadata.")
        print(f"\nTo download Reddit content:")
        print(f"  python tools/reddit_fetcher.py <reddit_url>")
        return
    
    # Header
    print(f"{'ID':<12} {'Permission':<20} {'Status':<25} {'Source':<40}")
    print("-"*100)
    
    # Sort by created date (newest first)
    sorted_records = sorted(records, key=lambda x: x.get('downloaded_at', x.get('created_at', '')), reverse=True)
    
    warnings = []
    
    for record in sorted_records:
        video_id = record.get('id', 'unknown')[:12]
        perm_type = check_permission_proof(record.get('id', 'unknown'))
        status = get_status(record)
        source_url = record.get('source_url', 'Unknown')[:40]
        
        # Color coding (basic)
        if perm_type == "MISSING":
            perm_display = "⚠️  MISSING"
            warnings.append(f"{video_id}: No permission proof!")
        elif "Permission" in perm_type:
            perm_display = f"✅ {perm_type}"
        elif "Creator" in perm_type:
            perm_display = f"✅ {perm_type}"
        elif "Licensed" in perm_type:
            perm_display = f"✅ {perm_type}"
        else:
            perm_display = perm_type
        
        print(f"{video_id:<12} {perm_display:<20} {status:<25} {source_url:<40}")
    
    print("\n" + "="*100)
    
    # Warnings
    if warnings:
        print("\n⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  - {warning}")
        print("\nAction: Review these videos and add permission proof manually.")
    
    print()


def print_stats(records):
    """Print statistics"""
    total = len(records)
    
    # Count by permission type
    perm_types = {}
    missing_perm = 0
    
    for record in records:
        perm = check_permission_proof(record.get('id', 'unknown'))
        if perm == "MISSING":
            missing_perm += 1
        else:
            perm_types[perm] = perm_types.get(perm, 0) + 1
    
    # Count by status
    uploaded = sum(1 for r in records if r.get('youtube_id'))
    approved = sum(1 for r in records if r.get('approved_for_upload'))
    in_review = sum(1 for r in records if get_status(r) == "IN REVIEW")
    pending = total - uploaded - approved - in_review
    
    print("\n" + "="*60)
    print(" REDDIT CONTENT STATISTICS")
    print("="*60)
    print(f"\nTotal Reddit Videos: {total}")
    print(f"\nPermission Status:")
    print(f"  ✅ With permission proof: {total - missing_perm}")
    for ptype, count in perm_types.items():
        print(f"     - {ptype}: {count}")
    print(f"  ⚠️  Missing permission: {missing_perm}")
    
    print(f"\nProcessing Status:")
    print(f"  📤 Uploaded to YouTube: {uploaded}")
    print(f"  ✅ Approved for upload: {approved}")
    print(f"  👀 In review: {in_review}")
    print(f"  ⏳ Pending: {pending}")
    
    if missing_perm > 0:
        print(f"\n⚠️  WARNING: {missing_perm} video(s) lack permission proof!")
        print(f"   This is a COPYRIGHT RISK. Add permission logs ASAP.")
    
    print("\n" + "="*60 + "\n")


def print_pending(records):
    """Show only videos pending review"""
    pending = [r for r in records if get_status(r) in ["PENDING", "IN REVIEW"]]
    
    if not pending:
        print("\n✅ No pending Reddit videos. All processed!")
        return
    
    print("\n" + "="*100)
    print(" PENDING REDDIT VIDEOS")
    print("="*100 + "\n")
    
    for record in pending:
        video_id = record.get('id', 'unknown')
        perm_type = check_permission_proof(video_id)
        status = get_status(record)
        source = record.get('source_url', 'Unknown')
        
        print(f"ID: {video_id}")
        print(f"  Source: {source}")
        print(f"  Permission: {perm_type}")
        print(f"  Status: {status}")
        print()
    
    print(f"Total pending: {len(pending)}\n")


def main():
    # Parse args
    show_stats = '--stats' in sys.argv
    show_pending = '--pending' in sys.argv
    
    # Load metadata
    records = load_metadata_files()
    
    if show_stats:
        print_stats(records)
    elif show_pending:
        print_pending(records)
    else:
        print_summary(records)
        print("\n💡 TIP: Run weekly to audit Reddit content:")
        print("   python tools/list_reddit_sources.py")
        print("\n📊 For statistics:")
        print("   python tools/list_reddit_sources.py --stats")
        print("\n⏳ For pending only:")
        print("   python tools/list_reddit_sources.py --pending\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[Cancelled]")
        sys.exit(0)
    except Exception as e:
        print(f"\n[Error] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
