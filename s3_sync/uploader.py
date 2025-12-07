"""
S3 Cloud Sync Module
Auto-uploads processed videos and thumbnails to AWS S3
Archives originals to S3 Glacier
"""
import boto3
import os
from pathlib import Path
from datetime import datetime
import json

class S3Uploader:
    def __init__(self):
        self.s3_client = boto3.client('s3')
        self.s3_resource = boto3.resource('s3')
        
        # Configuration from environment
        self.bucket_name = os.getenv('S3_BUCKET', 'shorts-factory')
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.enable_sync = os.getenv('ENABLE_S3_SYNC', 'false').lower() == 'true'
        
    def create_bucket_if_not_exists(self):
        """Create S3 bucket if it doesn't exist"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            print(f"[S3] Bucket {self.bucket_name} exists")
        except:
            print(f"[S3] Creating bucket {self.bucket_name}")
            if self.region == 'us-east-1':
                self.s3_client.create_bucket(Bucket=self.bucket_name)
            else:
                self.s3_client.create_bucket(
                    Bucket=self.bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': self.region}
                )
            print(f"[S3] Bucket created successfully")
    
    def upload_file(self, local_path, s3_key, storage_class='STANDARD'):
        """Upload a file to S3"""
        if not self.enable_sync:
            return False
            
        try:
            extra_args = {
                'StorageClass': storage_class,
                'Metadata': {
                    'upload_date': datetime.now().isoformat(),
                    'original_name': Path(local_path).name
                }
            }
            
            self.s3_client.upload_file(
                str(local_path),
                self.bucket_name,
                s3_key,
                ExtraArgs=extra_args
            )
            
            file_size_mb = Path(local_path).stat().st_size / (1024 * 1024)
            print(f"[S3] Uploaded {s3_key} ({file_size_mb:.2f} MB) - {storage_class}")
            return True
            
        except Exception as e:
            print(f"[S3] Upload failed for {s3_key}: {e}")
            return False
    
    def upload_processed_video(self, video_path):
        """Upload processed video to S3 (STANDARD storage)"""
        filename = Path(video_path).name
        s3_key = f"processed/{datetime.now().strftime('%Y/%m')}/{filename}"
        return self.upload_file(video_path, s3_key, storage_class='STANDARD')
    
    def upload_thumbnail(self, thumb_path):
        """Upload thumbnail to S3"""
        filename = Path(thumb_path).name
        s3_key = f"thumbnails/{datetime.now().strftime('%Y/%m')}/{filename}"
        return self.upload_file(thumb_path, s3_key, storage_class='STANDARD')
    
    def archive_original(self, original_path):
        """Archive original video to S3 Glacier Deep Archive (cheapest)"""
        filename = Path(original_path).name
        s3_key = f"archive/{datetime.now().strftime('%Y/%m')}/{filename}"
        return self.upload_file(original_path, s3_key, storage_class='DEEP_ARCHIVE')
    
    def get_cloudfront_url(self, s3_key):
        """Generate CloudFront URL (if configured)"""
        cloudfront_domain = os.getenv('CLOUDFRONT_DOMAIN')
        if cloudfront_domain:
            return f"https://{cloudfront_domain}/{s3_key}"
        return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
    
    def sync_folders(self, processed_dir, thumb_dir, archive_dir):
        """Sync entire folders to S3"""
        if not self.enable_sync:
            print("[S3] Sync disabled (set ENABLE_S3_SYNC=true to enable)")
            return
        
        print("[S3] Starting sync...")
        
        # Upload processed videos
        for video in Path(processed_dir).glob('*.mp4'):
            self.upload_processed_video(video)
        
        # Upload thumbnails
        for thumb in Path(thumb_dir).glob('*.jpg'):
            self.upload_thumbnail(thumb)
        
        # Archive originals
        for original in Path(archive_dir).glob('*.mp4'):
            self.archive_original(original)
        
        print("[S3] Sync complete!")

# Standalone sync script
if __name__ == '__main__':
    uploader = S3Uploader()
    
    if uploader.enable_sync:
        uploader.create_bucket_if_not_exists()
        uploader.sync_folders(
            processed_dir='/out',
            thumb_dir='/thumbnails',
            archive_dir='/archive'
        )
    else:
        print("S3 sync is disabled. Set ENABLE_S3_SYNC=true to enable.")
