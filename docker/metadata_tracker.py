#!/usr/bin/env python3
"""
Metadata Tracker - JSON Logging System
Tracks all processed videos with source, processing details, and output info
Stores metadata for copyright compliance and analytics
"""
import json
import os
from datetime import datetime
from pathlib import Path

class MetadataTracker:
    def __init__(self, metadata_dir="D:/shorts-factory/metadata"):
        self.metadata_dir = Path(metadata_dir)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.metadata_dir / "index.json"
        self._load_index()
    
    def _load_index(self):
        """Load or create master index"""
        if self.index_file.exists():
            with open(self.index_file, 'r') as f:
                self.index = json.load(f)
        else:
            self.index = {
                "total_processed": 0,
                "videos": []
            }
    
    def _save_index(self):
        """Save master index"""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def log_video(self, video_data):
        """
        Log a processed video
        
        video_data = {
            "source_file": "original.mp4",
            "source_url": "https://reddit.com/...",  # Optional
            "reddit_user": "username",                 # Optional
            "processed_file": "video_shorts.mp4",
            "hook_text": "AMAZING MOMENT",
            "thumbnails": ["thumb_01.jpg", "thumb_02.jpg", "thumb_03.jpg"],
            "duration": 20.4,
            "created_at": "2025-12-07T20:45:00",
            "youtube_id": None,                        # Set when uploaded
            "youtube_url": None,
            "copyright_status": "verified",            # verified/pending/unknown
            "permission_proof": "dm_screenshot.png",   # Optional
            "quality_score": 8.5,                      # Optional: 0-10 quality score
            "quality_flags": ["low_motion"],           # Optional: quality issues
            "quality_recommendation": "GOOD",          # Optional: GOOD/FAIR/POOR
            "youtube_stats": {                         # Analytics seed (manual update)
                "views": None,
                "ctr": None,
                "avg_view_duration_seconds": None,
                "manually_updated_at": None
            }
        }
        """
        
        # Add timestamp if not present
        if "created_at" not in video_data:
            video_data["created_at"] = datetime.now().isoformat()
        
        # Add unique ID
        video_id = f"video_{self.index['total_processed'] + 1:06d}"
        video_data["video_id"] = video_id
        
        # Save individual metadata file
        metadata_file = self.metadata_dir / f"{video_id}.json"
        with open(metadata_file, 'w') as f:
            json.dump(video_data, f, indent=2)
        
        # Update index
        self.index["videos"].append({
            "video_id": video_id,
            "source_file": video_data.get("source_file"),
            "processed_file": video_data.get("processed_file"),
            "created_at": video_data["created_at"],
            "youtube_id": video_data.get("youtube_id")
        })
        self.index["total_processed"] += 1
        self._save_index()
        
        print(f"[Metadata] Logged: {video_id} → {metadata_file}")
        return video_id
    
    def update_youtube_info(self, video_id, youtube_id, youtube_url):
        """Update metadata with YouTube upload info"""
        metadata_file = self.metadata_dir / f"{video_id}.json"
        
        if not metadata_file.exists():
            print(f"[Metadata] ERROR: Video {video_id} not found")
            return False
        
        with open(metadata_file, 'r') as f:
            data = json.load(f)
        
        data["youtube_id"] = youtube_id
        data["youtube_url"] = youtube_url
        data["uploaded_at"] = datetime.now().isoformat()
        
        with open(metadata_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Update index
        for video in self.index["videos"]:
            if video["video_id"] == video_id:
                video["youtube_id"] = youtube_id
                break
        self._save_index()
        
        print(f"[Metadata] Updated YouTube info: {video_id} → {youtube_url}")
        return True
    
    def get_video(self, video_id):
        """Retrieve video metadata"""
        metadata_file = self.metadata_dir / f"{video_id}.json"
        
        if not metadata_file.exists():
            return None
        
        with open(metadata_file, 'r') as f:
            return json.load(f)
    
    def get_all_videos(self):
        """Get all video metadata"""
        return self.index["videos"]
    
    def get_stats(self):
        """Get processing statistics"""
        uploaded_count = sum(1 for v in self.index["videos"] if v.get("youtube_id"))
        
        return {
            "total_processed": self.index["total_processed"],
            "uploaded_to_youtube": uploaded_count,
            "pending_upload": self.index["total_processed"] - uploaded_count
        }

# CLI usage
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python3 metadata_tracker.py <command> [args]")
        print("Commands:")
        print("  log <source_file> <processed_file> <hook_text>")
        print("  stats")
        print("  list")
        sys.exit(1)
    
    tracker = MetadataTracker()
    command = sys.argv[1]
    
    if command == "log":
        if len(sys.argv) < 5:
            print("Usage: log <source_file> <processed_file> <hook_text>")
            sys.exit(1)
        
        video_data = {
            "source_file": sys.argv[2],
            "processed_file": sys.argv[3],
            "hook_text": sys.argv[4],
            "copyright_status": "pending"  # Must be verified manually
        }
        
        video_id = tracker.log_video(video_data)
        print(f"Logged as: {video_id}")
    
    elif command == "stats":
        stats = tracker.get_stats()
        print(json.dumps(stats, indent=2))
    
    elif command == "list":
        videos = tracker.get_all_videos()
        for video in videos[-10:]:  # Last 10
            print(f"{video['video_id']}: {video['source_file']} → {video.get('youtube_id', 'Not uploaded')}")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
