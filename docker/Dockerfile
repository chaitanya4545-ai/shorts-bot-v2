FROM python:3.11-slim

# Install ffmpeg + fonts
RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy pipeline files
COPY generate_hook.py process_clip.sh watcher.sh ./

# Make scripts executable
RUN chmod +x /app/process_clip.sh /app/watcher.sh && \
    chmod +x /app/generate_hook.py

# Create mount points
RUN mkdir -p /inbox /out /archive /thumbnails

# Environment variables for folder locations
ENV OUTDIR=/out
ENV ARCHIVE_DIR=/archive
ENV INBOX_DIR=/inbox
ENV THUMB_DIR=/thumbnails

# Entry point: run watcher
CMD ["/app/watcher.sh"]
