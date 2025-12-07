"""
S3 CLI Helper - Simplified S3 operations
Usage: python s3_uploader.py [upload-video|upload-thumb|archive-original] <file>
"""
import sys
import os
from pathlib import Path
from uploader import S3Uploader

def main():
    if len(sys.argv) < 3:
        print("Usage: python s3_uploader.py [upload-video|upload-thumb|archive-original] <file>")
        sys.exit(1)
    
    command = sys.argv[1]
    filepath = sys.argv[2]
    
    uploader = S3Uploader()
    
    if not uploader.enable_sync:
        return
    
    if command == 'upload-video':
        uploader.upload_processed_video(filepath)
    elif command == 'upload-thumb':
        uploader.upload_thumbnail(filepath)
    elif command == 'archive-original':
        uploader.archive_original(filepath)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == '__main__':
    main()
