#!/usr/bin/env python3
"""
List Flagged Videos - Show quality-flagged content

Usage:
  python tools/list_flagged.py              # Show all flagged
  python tools/list_flagged.py --threshold 5 # Score < 5 only
  python tools/list_flagged.py --stats       # Statistics

What it shows:
- Videos with quality issues
- Quality scores breakdown
- Specific flags (low brightness, no motion, etc.)
- Recommendations
"""

import json
import os
import sys
from pathlib import Path


# Configuration
METADATA_DIR = Path(r"D:\shorts-factory\metadata")


def load_metadata_with_quality():
    """Load metadata files that have quality scores"""
    if not METADATA_DIR.exists():
        print(f"[Warning] Metadata directory not found: {METADATA_DIR}")
        return []
    
    records = []
    for meta_file in METADATA_DIR.glob("*.json"):
        try:
            with open(meta_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Only include if has quality metrics
                if 'quality_score' in data or 'quality_flags' in data:
                    records.append(data)
        except Exception as e:
            continue
    
    return records


def print_flagged_list(records, threshold=None):
    """Print list of flagged videos"""
    
    # Filter by threshold if specified
    if threshold is not None:
        records = [r for r in records if r.get('quality_score', 10) < threshold]
    
    # Filter for videos with flags
    flagged = [r for r in records if r.get('quality_flags', [])]
    
    if not flagged:
        print("\n✅ No flagged videos found!")
        if threshold:
            print(f"   (All videos have quality score >= {threshold})")
        return
    
    print("\n" + "="*100)
    print(" FLAGGED VIDEOS - QUALITY ISSUES")
    print("="*100 + "\n")
    
    print(f"{'ID':<12} {'Score':<7} {'Flags':<40} {'Recommendation':<30}")
    print("-"*100)
    
    # Sort by quality score (lowest first)
    sorted_records = sorted(flagged, key=lambda x: x.get('quality_score', 10))
    
    for record in sorted_records:
        video_id = record.get('id', 'unknown')[:12]
        score = record.get('quality_score', 'N/A')
        score_str = f"{score:.1f}/10" if isinstance(score, (int, float)) else str(score)
        
        flags = record.get('quality_flags', [])
        flags_str = ', '.join(flags[:3]) if flags else 'None'
        if len(flags) > 3:
            flags_str += '...'
        
        recommendation = record.get('quality_recommendation', 'Unknown')
        
        print(f"{video_id:<12} {score_str:<7} {flags_str:<40} {recommendation:<30}")
    
    print("\n" + "="*100)
    print(f"\nTotal flagged: {len(flagged)}")
    print(f"\n💡 TIP: Review these videos manually before uploading\n")


def print_stats(records):
    """Print quality statistics"""
    total = len(records)
    
    if total == 0:
        print("\nNo videos with quality analysis found.")
        return
    
    # Count by score range
    excellent = sum(1 for r in records if r.get('quality_score', 0) >= 8)
    good = sum(1 for r in records if 6 <= r.get('quality_score', 0) < 8)
    fair = sum(1 for r in records if 4 <= r.get('quality_score', 0) < 6)
    poor = sum(1 for r in records if r.get('quality_score', 0) < 4)
    
    # Count by flag type
    flag_counts = {}
    for record in records:
        for flag in record.get('quality_flags', []):
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
    
    print("\n" + "="*60)
    print(" QUALITY STATISTICS")
    print("="*60)
    print(f"\nTotal Videos Analyzed: {total}")
    
    print(f"\nQuality Distribution:")
    print(f"  ✅ Excellent (8-10): {excellent} ({excellent/total*100:.1f}%)")
    print(f"  👍 Good (6-8):       {good} ({good/total*100:.1f}%)")
    print(f"  ⚠️  Fair (4-6):       {fair} ({fair/total*100:.1f}%)")
    print(f"  ❌ Poor (<4):        {poor} ({poor/total*100:.1f}%)")
    
    if flag_counts:
        print(f"\nCommon Issues:")
        for flag, count in sorted(flag_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  - {flag}: {count} videos")
    
    # Average scores
    avg_score = sum(r.get('quality_score', 0) for r in records) / total
    print(f"\nAverage Quality Score: {avg_score:.1f}/10")
    
    print("\n" + "="*60 + "\n")


def main():
    # Parse args
    show_stats = '--stats' in sys.argv
    threshold = None
    
    for i, arg in enumerate(sys.argv):
        if arg == '--threshold' and i + 1 < len(sys.argv):
            try:
                threshold = float(sys.argv[i + 1])
            except ValueError:
                print(f"Invalid threshold: {sys.argv[i + 1]}")
    
    # Load records
    records = load_metadata_with_quality()
    
    if show_stats:
        print_stats(records)
    else:
        print_flagged_list(records, threshold)
        
        print("\n📊 For statistics:")
        print("   python tools/list_flagged.py --stats")
        print("\n🔍 Filter by threshold:")
        print("   python tools/list_flagged.py --threshold 5\n")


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
