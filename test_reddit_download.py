"""
Test if yt-dlp can download from Reddit at all
This tests with Reddit's homepage to verify connectivity
"""
import subprocess

ytdlp = "yt-dlp.exe"

print("Testing yt-dlp functionality...")
print("=" * 60)

# Test 1: Check yt-dlp version
print("\n1. Checking yt-dlp version...")
result = subprocess.run([ytdlp, "--version"], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ yt-dlp version: {result.stdout.strip()}")
else:
    print("✗ yt-dlp not working")
    exit(1)

# Test 2: Check supported sites
print("\n2. Checking if Reddit is supported...")
result = subprocess.run([ytdlp, "--list-extractors"], capture_output=True, text=True)
if "reddit" in result.stdout.lower():
    print("✓ Reddit extractor is available")
else:
    print("⚠ Reddit extractor not found (but might still work)")

# Test 3: List available formats for a Reddit post (without downloading)
print("\n3. Testing Reddit connectivity (dry run)...")
print("   Attempting to fetch info from r/videos...")

# Using a subreddit page (not downloading, just checking connectivity)
test_url = "https://www.reddit.com/r/videos/"

result = subprocess.run(
    [ytdlp, "--dump-json", "--playlist-items", "1", test_url],
    capture_output=True,
    text=True,
    timeout=30
)

if result.returncode == 0:
    print("✓ Successfully connected to Reddit!")
    print("✓ yt-dlp can access Reddit's API")
else:
    print("✗ Failed to connect to Reddit")
    print(f"   Error: {result.stderr[:200] if result.stderr else 'Unknown'}")

print("\n" + "=" * 60)
print("CONCLUSION:")
print("=" * 60)

if result.returncode == 0:
    print("✓ yt-dlp is working correctly")
    print("✓ Reddit downloads should work")
    print("\nNext step:")
    print("1. Find a Reddit video post URL")
    print("2. Add it to urls.txt")
    print("3. Run download_reddit.bat")
else:
    print("⚠ Reddit connectivity issue detected")
    print("\nPossible causes:")
    print("- Reddit API rate limiting")
    print("- Network/firewall blocking Reddit")
    print("- yt-dlp needs updating")
    print("\nWorkaround:")
    print("- Download videos manually from Reddit")
    print("- Drop MP4 files directly into downloads/")
