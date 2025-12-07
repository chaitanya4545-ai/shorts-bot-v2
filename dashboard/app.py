"""
Shorts Factory Dashboard - Real-time monitoring
Monitors: Queue, Processing Stats, Thumbnails, Logs
"""
from flask import Flask, render_template, jsonify
import os
import pathlib
from datetime import datetime
import json

app = Flask(__name__)

# Folder paths (mounted from host)
INBOX_DIR = pathlib.Path(os.getenv('INBOX_DIR', '/inbox'))
PROCESSED_DIR = pathlib.Path(os.getenv('OUTDIR', '/out'))
ARCHIVE_DIR = pathlib.Path(os.getenv('ARCHIVE_DIR', '/archive'))
THUMB_DIR = pathlib.Path(os.getenv('THUMB_DIR', '/thumbnails'))

def get_file_info(filepath):
    """Get file metadata"""
    stat = filepath.stat()
    return {
        'name': filepath.name,
        'size_mb': round(stat.st_size / (1024 * 1024), 2),
        'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
    }

def get_queue():
    """Get videos waiting in inbox"""
    videos = []
    for ext in ['*.mp4', '*.MP4', '*.mov', '*.MOV']:
        videos.extend(INBOX_DIR.glob(ext))
    return [get_file_info(v) for v in sorted(videos)]

def get_processed():
    """Get processed videos with thumbnails"""
    videos = []
    for ext in ['*.mp4', '*.MP4']:
        for video in sorted(PROCESSED_DIR.glob(ext), key=lambda x: x.stat().st_mtime, reverse=True):
            info = get_file_info(video)
            
            # Find thumbnails
            base_name = video.stem
            thumbs = []
            for i in range(1, 4):
                thumb = THUMB_DIR / f"{base_name}_thumb_0{i}.jpg"
                if thumb.exists():
                    thumbs.append(f"/thumbnails/{thumb.name}")
            
            info['thumbnails'] = thumbs
            videos.append(info)
    
    return videos[:20]  # Latest 20

def get_stats():
    """Get processing statistics"""
    processed_count = len(list(PROCESSED_DIR.glob('*.mp4')))
    archived_count = len(list(ARCHIVE_DIR.glob('*.mp4')))
    queue_count = len(list(INBOX_DIR.glob('*.mp4'))) + len(list(INBOX_DIR.glob('*.mov')))
    thumb_count = len(list(THUMB_DIR.glob('*.jpg')))
    
    # Calculate total size
    total_size = sum(f.stat().st_size for f in PROCESSED_DIR.glob('*.mp4'))
    total_size_mb = round(total_size / (1024 * 1024), 2)
    
    return {
        'processed': processed_count,
        'archived': archived_count,
        'queue': queue_count,
        'thumbnails': thumb_count,
        'total_size_mb': total_size_mb
    }

@app.route('/')
def index():
    """Main dashboard page"""
    stats = get_stats()
    queue = get_queue()
    processed = get_processed()
    
    return render_template('dashboard.html',
                         stats=stats,
                         queue=queue,
                         processed=processed)

@app.route('/api/stats')
def api_stats():
    """API endpoint for stats"""
    return jsonify(get_stats())

@app.route('/api/queue')
def api_queue():
    """API endpoint for queue"""
    return jsonify(get_queue())

@app.route('/api/processed')
def api_processed():
    """API endpoint for processed videos"""
    return jsonify(get_processed())

@app.route('/thumbnails/<filename>')
def serve_thumbnail(filename):
    """Serve thumbnail images"""
    from flask import send_from_directory
    return send_from_directory(THUMB_DIR, filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
