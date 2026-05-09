"""
Merge separate video and audio files downloaded by yt-dlp
Handles format codes like .f248, .f251, etc.
"""

import os
import subprocess
import re
import shutil
from pathlib import Path

# Global variable to store ffmpeg path
FFMPEG_PATH = None

def find_ffmpeg():
    """Find FFmpeg executable in PATH or common installation directories"""
    global FFMPEG_PATH
    
    if FFMPEG_PATH:
        return FFMPEG_PATH
    
    # Try to find in PATH first
    ffmpeg = shutil.which('ffmpeg')
    if ffmpeg:
        FFMPEG_PATH = ffmpeg
        return FFMPEG_PATH
    
    # Check common Windows installation paths
    common_paths = [
        r"C:\Program Files\FFmpeg\bin\ffmpeg.exe",
        r"C:\Program Files (x86)\FFmpeg\bin\ffmpeg.exe",
        r"C:\Users\{}\AppData\Local\Programs\FFmpeg\bin\ffmpeg.exe".format(os.getenv('USERNAME')),
        r"C:\ffmpeg\bin\ffmpeg.exe",
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            FFMPEG_PATH = path
            return FFMPEG_PATH
    
    return None

def extract_title(filename):
    """Extract title from filename, removing format codes"""
    # Remove format codes like .f248, .f251
    title = re.sub(r'\.f\d+$', '', filename)
    return title

def find_pairs(folder):
    """Find .webm and .mp4 pairs that need to be merged"""
    webm_files = list(Path(folder).rglob("*.webm"))
    mp4_files = list(Path(folder).rglob("*.mp4"))
    
    pairs = []
    used_mp4s = set()
    
    for webm in webm_files:
        webm_title = extract_title(webm.stem)
        
        # Look for matching mp4 in same folder
        for mp4 in mp4_files:
            if mp4 in used_mp4s:
                continue
            mp4_title = extract_title(mp4.stem)
            
            # Same title and same folder = a pair
            if mp4_title == webm_title and mp4.parent == webm.parent:
                pairs.append((webm, mp4))
                used_mp4s.add(mp4)
                break
    
    return pairs

def merge_video_audio(video_file, audio_file, output_file):
    """Merge video and audio using FFmpeg"""
    ffmpeg_path = find_ffmpeg()
    if not ffmpeg_path:
        return False
    
    try:
        cmd = [
            ffmpeg_path,
            '-i', str(video_file),
            '-i', str(audio_file),
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-shortest',
            '-loglevel', 'error',
            str(output_file),
            '-y'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            # Print error details if merge failed
            if result.stderr:
                print(f"  [Error: {result.stderr[:100]}]")
        return result.returncode == 0
        
    except FileNotFoundError as e:
        print(f"  [FFmpeg not found: {e}]")
        return False
    except Exception as e:
        print(f"  [Error: {e}]")
        return False

def main():
    downloads_folder = "downloads"
    
    if not os.path.exists(downloads_folder):
        print(f"Error: {downloads_folder} folder not found!")
        return
    
    # Check if FFmpeg is available
    ffmpeg_path = find_ffmpeg()
    if not ffmpeg_path:
        print("=" * 70)
        print("Error: FFmpeg not found!")
        print("=" * 70)
        print("\nFFmpeg is required to merge videos. Please install it:")
        print("  1. winget install FFmpeg")
        print("  2. choco install ffmpeg")
        print("  3. Download from https://ffmpeg.org/download.html")
        print("\nAfter installing, run this script again.")
        print("=" * 70)
        return
    
    print("=" * 70)
    print("YouTube Video & Audio Merger")
    print(f"[Using FFmpeg: {ffmpeg_path}]")
    print("=" * 70)
    
    pairs = find_pairs(downloads_folder)
    
    # Check what we found
    webm_count = len(list(Path(downloads_folder).rglob("*.webm")))
    mp4_count = len(list(Path(downloads_folder).rglob("*.mp4")))
    
    print(f"\nFound: {webm_count} .webm files, {mp4_count} .mp4 files")
    print(f"Matched pairs: {len(pairs)}")
    
    if not pairs:
        print("\nNo matching pairs found.")
        print("This could happen if:")
        print("  - No .webm + .mp4 pairs exist")
        print("  - Files are in different folders")
        print("  - File naming patterns don't match")
        return
    
    print(f"\nPreparing to merge {len(pairs)} pairs...")
    print("=" * 70)
    
    successful = 0
    failed = 0
    skipped = 0
    
    for idx, (video_file, audio_file) in enumerate(pairs, 1):
        # Create clean output filename
        clean_title = extract_title(video_file.stem)
        output_file = video_file.parent / f"{clean_title}.mp4"
        
        # Skip if already exists
        if output_file.exists():
            print(f"{idx}. SKIP: {clean_title}.mp4 (already exists)")
            skipped += 1
            continue
        
        print(f"{idx}. Merging: {clean_title}...", end=" ")
        
        if merge_video_audio(video_file, audio_file, output_file):
            print("OK")
            successful += 1
        else:
            print("FAILED")
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"Results: {successful} merged, {failed} failed, {skipped} skipped")
    print("=" * 70)
    
    if successful > 0:
        print(f"\nSuccess! {successful} videos have been merged.")
        print("\nYour merged .mp4 files are in the downloads folder.")
        print("\nTo save space, you can delete the original split files:")
        print("  .webm files (video-only)")
        print("  .mp4 files with matching names (audio-only)")
    
    if failed > 0:
        print(f"\nError: {failed} videos failed to merge.")
        print("FFmpeg may not be installed. Install it with:")
        print("  1. winget install FFmpeg")
        print("  2. choco install ffmpeg")
        print("  3. Download from https://ffmpeg.org/download.html")
        print("\nAfter installing, restart and try again.")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
