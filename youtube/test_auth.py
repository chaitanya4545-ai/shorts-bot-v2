"""
Test YouTube OAuth Authentication
Just authenticate without uploading
"""
from youtube_uploader import YouTubeUploader

if __name__ == '__main__':
    print("Testing YouTube authentication...")
    try:
        uploader = YouTubeUploader()
        print("\n✅ SUCCESS: YouTube authentication complete!")
        print("✅ Token saved to: token.pickle")
        print("\nYou can now enable auto-upload in your Docker containers.")
        print("Add to .env:")
        print("  ENABLE_YOUTUBE_UPLOAD=true")
        print("  YOUTUBE_PRIVACY=public")
    except Exception as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\nMake sure:")
        print("1. credentials.json is in this folder")
        print("2. YouTube Data API v3 is enabled")
        print("3. Your Google account has a YouTube channel")
