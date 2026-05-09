import yt_dlp
import os

def download_playlist(playlist_url, output_path="downloads"):
    """Download entire YouTube playlist"""
    
    # Get absolute path
    full_output_path = os.path.abspath(output_path)
    
    ydl_opts = {
        'outtmpl': f'{full_output_path}/%(playlist_title)s/%(title)s.%(ext)s',
        'ignoreerrors': True,  # Skip unavailable videos
        'quiet': False,        # Show progress
        'no_warnings': False,
        'extract_flat': False,  # Get full video info
        'progress_hooks': [progress_hook],
        # Add these to be more reliable
        'retries': 10,
        'fragment_retries': 10,
        'sleep_interval': 1,  # Be nice to YouTube
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            print("Getting playlist info...")
            # Try to extract info first
            playlist_info = ydl.extract_info(playlist_url, download=False)
            
            # Check if we got valid info
            if not playlist_info:
                print("Error: Could not fetch playlist info")
                return
                
            # Handle different types of playlists
            if 'entries' in playlist_info:
                video_count = len(playlist_info['entries'])
                print(f"✅ Found {video_count} videos in: {playlist_info.get('title', 'Unknown')}")
            elif 'playlist_count' in playlist_info:
                video_count = playlist_info['playlist_count']
                print(f"✅ Found {video_count} videos in: {playlist_info.get('title', 'Unknown')}")
            else:
                print(f"⚠️ Playlist structure: {list(playlist_info.keys())}")
                print("Attempting download anyway...")
            
            print("\nStarting downloads...")
            ydl.download([playlist_url])
            print("\n✅ Download complete!")
            
        except Exception as e:
            print(f"Error: {e}")
            print("\nTroubleshooting tips:")
            print("1. Make sure the playlist URL is correct")
            print("2. Try a different playlist")
            print("3. Add cookies if playlist is private")

def progress_hook(d):
    """Show download progress"""
    if d['status'] == 'downloading':
        # Clean up the progress display
        percent = d.get('_percent_str', '0%').strip()
        speed = d.get('_speed_str', 'N/A')
        downloaded = d.get('_downloaded_str', '0B')
        total = d.get('_total_bytes_str', '?')
        print(f"\r📥 {percent} at {speed} ({downloaded}/{total})", end='')
    elif d['status'] == 'finished':
        print(f"\n✅ Finished: {os.path.basename(d['filename'])}")
    elif d['status'] == 'error':
        print(f"\n❌ Error downloading video")

if __name__ == "__main__":
    # Use a REAL working playlist - I'll give you options below
    # Option 1: Python tutorial playlist (stable, public)
    test_playlist = "https://www.youtube.com/playlist?list=PL-osiE80TeTskrapNbzXhwoFUiLCjGgY7"
    
    # Option 2: Or use a single video to test first
    # test_playlist = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    # Create downloads folder if not exists
    os.makedirs("downloads", exist_ok=True)
    
    print("🎬 YouTube Playlist Downloader")
    print("=" * 50)
    
    download_playlist(test_playlist)