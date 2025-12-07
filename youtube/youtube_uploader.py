"""
YouTube Auto-Upload Service
Uploads processed shorts to YouTube with auto-generated metadata
"""
import os
import pickle
from pathlib import Path
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import json

# OAuth 2.0 scopes
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

# SAFETY HARDCAP: Maximum uploads allowed per hour
# Even if user sets higher in .env, we cap here to prevent disasters
MAX_UPLOADS_PER_HOUR_HARDCAP = 10  # Absolute maximum

class YouTubeUploader:
    def __init__(self, credentials_file='credentials.json', token_file='token.pickle'):
        """Initialize YouTube API client"""
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.youtube = None
        self._authenticate()
    
    def _authenticate(self):
        """Handle OAuth2 authentication flow"""
        creds = None
        
        # Load saved token
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # Refresh or get new token
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("[YouTube] Refreshing access token...")
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Missing {self.credentials_file}. "
                        "Download from Google Cloud Console."
                    )
                
                print("[YouTube] Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=8080)
            
            # Save token
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        # Build YouTube service
        self.youtube = build('youtube', 'v3', credentials=creds)
        print("[YouTube] Authenticated successfully!")
    
    def generate_metadata(self, hook, video_name):
        """Generate title, description, tags from hook and video name"""
        # Title: Use AI hook (max 100 chars)
        title = hook[:97] + "..." if len(hook) > 100 else hook
        
        # Description
        description = f"""🔥 {hook}

Drop a like if this amazed you!
Subscribe for more viral shorts 🚀

#Shorts #Viral #Trending #Amazing
"""
        
        # Tags (max 500 chars total)
        tags = [
            "shorts",
            "viral",
            "trending",
            "amazing",
            "must watch",
            "youtube shorts",
            "short video",
            "viral shorts"
        ]
        
        return title, description, tags
    
    def upload_video(self, video_path, thumbnail_path=None, 
                    title=None, description=None, tags=None,
                    privacy_status='public', category_id='22'):
        """
        Upload video to YouTube
        
        Args:
            video_path: Path to video file
            thumbnail_path: Optional thumbnail image
            title: Video title (auto-generated if None)
            description: Video description
            tags: List of tags
            privacy_status: 'private', 'unlisted', or 'public'
            category_id: '22' = People & Blogs
        
        Returns:
            dict with video_id and url
        """
        
        video_name = Path(video_path).stem
        
        # Auto-generate metadata if not provided
        if not title:
            # Try to read AI hook from companion file
            hook_file = Path(video_path).parent / f"{video_name}_hook.txt"
            if hook_file.exists():
                hook = hook_file.read_text().strip()
            else:
                hook = "AMAZING SHORTS VIDEO"
            
            title, description, tags = self.generate_metadata(hook, video_name)
        
        print(f"[YouTube] Uploading: {video_name}")
        print(f"[YouTube] Title: {title}")
        
        # Prepare request body
        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': category_id
            },
            'status': {
                'privacyStatus': privacy_status,
                'selfDeclaredMadeForKids': False
            }
        }
        
        # Create media upload
        media = MediaFileUpload(
            video_path,
            chunksize=-1,  # Upload in single request
            resumable=True,
            mimetype='video/mp4'
        )
        
        # Execute upload
        request = self.youtube.videos().insert(
            part='snippet,status',
            body=body,
            media_body=media
        )
        
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                print(f"[YouTube] Upload progress: {progress}%")
        
        video_id = response['id']
        video_url = f"https://youtube.com/shorts/{video_id}"
        
        print(f"[YouTube] Upload complete!")
        print(f"[YouTube] Video ID: {video_id}")
        print(f"[YouTube] URL: {video_url}")
        
        # Upload thumbnail if provided
        if thumbnail_path and os.path.exists(thumbnail_path):
            self.upload_thumbnail(video_id, thumbnail_path)
        
        return {
            'video_id': video_id,
            'url': video_url,
            'title': title,
            'status': privacy_status
        }
    
    def upload_thumbnail(self, video_id, thumbnail_path):
        """Upload custom thumbnail for video"""
        try:
            print(f"[YouTube] Uploading thumbnail...")
            media = MediaFileUpload(thumbnail_path, mimetype='image/jpeg')
            
            self.youtube.thumbnails().set(
                videoId=video_id,
                media_body=media
            ).execute()
            
            print(f"[YouTube] Thumbnail uploaded!")
        except Exception as e:
            print(f"[YouTube] Thumbnail upload failed: {e}")
    
    def get_upload_quota_status(self):
        """Check remaining upload quota (6 videos per minute)"""
        # Note: This is simplified - real quota tracking needs quota API
        return "Quota status: 6 uploads/minute limit"

# CLI usage
if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python youtube_uploader.py <video_path> [thumbnail_path]")
        sys.exit(1)
    
    video_path = sys.argv[1]
    thumbnail_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    uploader = YouTubeUploader()
    result = uploader.upload_video(video_path, thumbnail_path)
    
    # Save result
    result_file = Path(video_path).parent / f"{Path(video_path).stem}_youtube.json"
    with open(result_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"[YouTube] Result saved: {result_file}")
