#!/usr/bin/env python3
"""
Benchmark Script - Measure Real Processing Performance

Usage:
  1. Place test videos in D:\shorts-factory\benchmark_inbox\
  2. Run: python benchmark/measure.py
  3. Results saved to D:\shorts-factory\benchmark_processed\

This measures actual processing time on YOUR hardware.
No marketing BS - just real numbers.
"""

import subprocess
import time
import os
import json
import statistics
from pathlib import Path
import datetime

# Configuration
BENCHMARK_INBOX = Path(r"D:\shorts-factory\benchmark_inbox")
BENCHMARK_PROCESSED = Path(r"D:\shorts-factory\benchmark_processed")
CONTAINER_NAME = "shorts-processor"

# Create directories
BENCHMARK_INBOX.mkdir(parents=True, exist_ok=True)
BENCHMARK_PROCESSED.mkdir(parents=True, exist_ok=True)


def check_docker():
    """Verify Docker is running"""
    try:
        result = subprocess.run(
            ["docker", "ps"],
            capture_output=True,
            text=True,
            check=True
        )
        if CONTAINER_NAME not in result.stdout:
            print(f"[Error] Container '{CONTAINER_NAME}' not running")
            print("Start with: docker-compose -f docker-compose-realistic.yml up -d")
            return False
        return True
    except subprocess.CalledProcessError:
        print("[Error] Docker not running. Start Docker Desktop first.")
        return False


def get_test_files():
    """Get list of test video files"""
    extensions = ('.mp4', '.mov', '.MP4', '.MOV')
    files = [f for f in BENCHMARK_INBOX.iterdir() if f.suffix in extensions]
    
    if not files:
        print(f"[Error] No test videos found in {BENCHMARK_INBOX}")
        print("\nTo run benchmarks:")
        print("1. Copy 5-10 representative test videos to benchmark_inbox/")
        print("2. Run this script again")
        return []
    
    return files


def process_video(video_file):
    """Process a single video and measure time"""
    filename = video_file.name
    
    # Copy to actual inbox for processing
    inbox_path = Path(r"D:\shorts-factory\inbox") / filename
    
    try:
        # Copy to inbox
        import shutil
        shutil.copy2(video_file, inbox_path)
        
        print(f"\n[Processing] {filename}")
        start_time = time.time()
        
        # Wait for processing to complete (poll for output)
        processed_path = Path(r"D:\shorts-factory\processed") / f"{video_file.stem}_shorts.mp4"
        timeout = 300  # 5 minutes max
        poll_interval = 2
        elapsed = 0
        
        while elapsed < timeout:
            if processed_path.exists():
                break
            time.sleep(poll_interval)
            elapsed += poll_interval
        
        end_time = time.time()
        duration = end_time - start_time
        
        if not processed_path.exists():
            print(f"[Timeout] Processing took > {timeout}s")
            return None
        
        print(f"[Complete] {duration:.2f}s")
        
        # Move processed file to benchmark folder
        benchmark_out = BENCHMARK_PROCESSED / processed_path.name
        processed_path.rename(benchmark_out)
        
        return {
            "filename": filename,
            "duration_seconds": round(duration, 2),
            "timestamp": datetime.datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"[Error] {filename}: {e}")
        return None
    finally:
        # Clean up inbox
        if inbox_path.exists():
            inbox_path.unlink()


def save_results(results):
    """Save benchmark results"""
    if not results:
        print("\n[No Results] No videos were successfully processed")
        return
    
    durations = [r["duration_seconds"] for r in results]
    
    summary = {
        "test_date": datetime.datetime.now().isoformat(),
        "total_videos": len(results),
        "mean_seconds": round(statistics.mean(durations), 2),
        "median_seconds": round(statistics.median(durations), 2),
        "stdev_seconds": round(statistics.stdev(durations), 2) if len(durations) > 1 else 0,
        "min_seconds": round(min(durations), 2),
        "max_seconds": round(max(durations), 2),
        "videos_per_hour": round(3600 / statistics.mean(durations), 1),
        "individual_results": results
    }
    
    # Save JSON
    summary_file = BENCHMARK_PROCESSED / "benchmark_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Save human-readable report
    report_file = BENCHMARK_PROCESSED / "benchmark_report.txt"
    with open(report_file, 'w') as f:
        f.write("="*70 + "\n")
        f.write("YOUTUBE SHORTS FACTORY - BENCHMARK RESULTS\n")
        f.write("="*70 + "\n\n")
        f.write(f"Test Date: {summary['test_date']}\n")
        f.write(f"Total Videos Processed: {summary['total_videos']}\n\n")
        f.write("PERFORMANCE SUMMARY:\n")
        f.write("-"*70 + "\n")
        f.write(f"Mean Processing Time:   {summary['mean_seconds']}s\n")
        f.write(f"Median Processing Time: {summary['median_seconds']}s\n")
        f.write(f"Std Deviation:          {summary['stdev_seconds']}s\n")
        f.write(f"Fastest:                {summary['min_seconds']}s\n")
        f.write(f"Slowest:                {summary['max_seconds']}s\n")
        f.write(f"\nTHROUGHPUT:             {summary['videos_per_hour']} videos/hour\n")
        f.write("\n" + "="*70 + "\n\n")
        f.write("INDIVIDUAL RESULTS:\n")
        f.write("-"*70 + "\n")
        for r in results:
            f.write(f"{r['filename']:40s} {r['duration_seconds']:6.2f}s\n")
    
    print(f"\n✅ Results saved:")
    print(f"   JSON: {summary_file}")
    print(f"   Report: {report_file}")
    
    return summary


def print_summary(summary):
    """Print results to console"""
    print("\n" + "="*70)
    print("BENCHMARK RESULTS")
    print("="*70)
    print(f"\nVideos Processed: {summary['total_videos']}")
    print(f"\nMean Time:        {summary['mean_seconds']}s")
    print(f"Median Time:      {summary['median_seconds']}s")
    print(f"Range:            {summary['min_seconds']}s - {summary['max_seconds']}s")
    print(f"\nTHROUGHPUT:       {summary['videos_per_hour']} videos/hour")
    print("\n" + "="*70 + "\n")


def main():
    print("\n🏃 YouTube Shorts Factory - Benchmark Tool")
    print("="*70 + "\n")
    
    # Check prerequisites
    if not check_docker():
        return
    
    # Get test files
    test_files = get_test_files()
    if not test_files:
        return
    
    print(f"Found {len(test_files)} test videos")
    print("\nStarting benchmark...")
    print("(This will take a few minutes)\n")
    
    # Process each video
    results = []
    for i, video_file in enumerate(test_files, 1):
        print(f"\n[{i}/{len(test_files)}]", end=" ")
        result = process_video(video_file)
        if result:
            results.append(result)
    
    # Save and display results
    if results:
        summary = save_results(results)
        print_summary(summary)
        
        print("\n💡 Next Steps:")
        print("1. Review benchmark_report.txt")
        print("2. Copy summary to docs/benchmarks.md")
        print("3. Use these numbers when publishing your repo\n")
    else:
        print("\n❌ Benchmark failed - no videos processed successfully")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[Cancelled] Benchmark interrupted by user")
    except Exception as e:
        print(f"\n[Error] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
