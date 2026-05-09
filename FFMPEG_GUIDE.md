# How to Merge Existing Video + Audio Files

## The Problem
If FFmpeg is not installed, yt-dlp downloads videos as **separate files**:
- `VideoName.webm` (video only, no audio)
- `VideoName.mp4` (audio only, no video)

## Quick Solution: Run the Merge Script

### Option 1: Python Script (Recommended)
```bash
cd backend
python merge_videos.py
```

This will:
1. Find all .webm + .mp4 pairs in the `downloads` folder
2. Merge them into single `.mp4` files
3. Keep the original files (you can delete them manually)

### Option 2: Windows Command (Using FFmpeg directly)
If you only have a few files, you can merge them manually:

```bash
ffmpeg -i video.webm -i audio.mp4 -c:v copy -c:a aac -shortest output.mp4
```

Then delete the original .webm and .mp4 files.

---

## Permanent Fix: Install FFmpeg

### Windows - Easy Methods

**Method 1: Windows Package Manager (Easiest)**
```bash
winget install FFmpeg
```

**Method 2: Chocolatey (if you have it)**
```bash
choco install ffmpeg
```

**Method 3: Manual Download**
1. Go to https://ffmpeg.org/download.html
2. Download the Windows build
3. Extract to a folder (e.g., `C:\ffmpeg`)
4. Add to Windows PATH:
   - Right-click "This PC" → Properties
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", find "Path" and click Edit
   - Click "New" and add your FFmpeg folder (e.g., `C:\ffmpeg\bin`)
   - Click OK and restart PowerShell

**Verify installation:**
```bash
ffmpeg -version
```

---

## After Installing FFmpeg

1. Restart your YouTube Downloader app
2. It will detect FFmpeg automatically
3. Future downloads will be **single combined files** (no more separate video + audio)
4. Run `merge_videos.py` once more to clean up existing split files

---

## File Structure After Merging

```
downloads/
  Python Programming Tutorials/
    Lesson 1.mp4          (merged - video + audio)
    Lesson 2.mp4          (merged - video + audio)
    Lesson 2.webm         (original video file - can delete)
    Lesson 2.mp4          (original audio file - can delete)
```

---

## Need Help?

Check the app startup message. It will show:
- `FFmpeg: Installed` - Everything is good
- `FFmpeg: NOT INSTALLED` - You need to install FFmpeg

The `merge_videos.py` script will also tell you which videos were merged successfully.
