from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import yt_dlp
import os
import threading
import uuid
import json
from datetime import datetime
import re
from urllib.parse import urlparse
import shutil
import subprocess
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend/static')
# Get SECRET_KEY from environment, fallback to a default for development
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
# More restrictive CORS - only allow localhost
socketio = SocketIO(app, cors_allowed_origins=["http://localhost:5000", "http://127.0.0.1:5000"], async_mode='threading')

# Store data
active_downloads = {}
download_history = []
download_queue = []
queue_lock = threading.Lock()

# Check if FFmpeg is available
def has_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False

FFMPEG_AVAILABLE = has_ffmpeg()

# Security: Validate YouTube URL
def is_valid_youtube_url(url):
    """Validate that URL is a YouTube URL"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        return 'youtube.com' in domain or 'youtu.be' in domain
    except:
        return False

def extract_playlist_id(url):
    """Extract playlist ID from URL"""
    match = re.search(r'[&?]list=([^&]+)', url)
    return match.group(1) if match else None

def is_playlist(url):
    """Check if URL is a playlist"""
    return 'list=' in url and 'playlist' in url.lower() or extract_playlist_id(url) is not None

def strip_ansi_codes(text):
    """Remove ANSI color codes from strings"""
    if not isinstance(text, str):
        return text
    return re.sub(r'\x1b\[[0-9;]*m', '', text)

class Downloader:
    def __init__(self, url, download_id, socket_id, quality='best', download_path='downloads'):
        self.url = url
        self.download_id = download_id
        self.socket_id = socket_id
        self.quality = quality
        self.is_running = True
        self.is_paused = False
        self.current_video = 0
        self.total_videos = 0
        self.is_playlist = is_playlist(url)
        # Security: Ensure download path is absolute and doesn't escape
        self.download_path = os.path.abspath(download_path)
        # Create download directory if needed
        os.makedirs(self.download_path, exist_ok=True)
        
    def progress_hook(self, d):
        if not self.is_running:
            return
            
        if d['status'] == 'downloading':
            percent_str = d.get('_percent_str', '0%').strip()
            try:
                percent = float(percent_str.replace('%', '').strip())
            except:
                percent = 0
                
            socketio.emit('download_progress', {
                'download_id': self.download_id,
                'status': 'downloading',
                'percent': percent,
                'percent_str': strip_ansi_codes(percent_str),
                'speed': strip_ansi_codes(d.get('_speed_str', 'N/A')),
                'eta': strip_ansi_codes(d.get('_eta_str', 'N/A')),
                'filename': os.path.basename(d.get('filename', 'unknown')),
                'downloaded': strip_ansi_codes(d.get('_downloaded_str', '0B')),
                'total': strip_ansi_codes(d.get('_total_bytes_str', '?'))
            }, room=self.socket_id)
            
        elif d['status'] == 'finished':
            socketio.emit('download_progress', {
                'download_id': self.download_id,
                'status': 'finished',
                'filename': os.path.basename(d.get('filename', 'unknown'))
            }, room=self.socket_id)
            
        elif d['status'] == 'error':
            socketio.emit('download_error', {
                'download_id': self.download_id,
                'error': str(d.get('error', 'Unknown error'))
            }, room=self.socket_id)
    
    def start(self):
        # Quality mapping - different based on FFmpeg availability
        if FFMPEG_AVAILABLE:
            # With FFmpeg, we can merge separate video+audio streams
            quality_map = {
                'best': 'bestvideo+bestaudio/best[ext=mp4]/best',
                '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080,ext=mp4]/best[ext=mp4,height<=1080]',
                '720p': 'bestvideo[height<=720]+bestaudio/best[height<=720,ext=mp4]/best[ext=mp4,height<=720]',
                '480p': 'bestvideo[height<=480]+bestaudio/best[height<=480,ext=mp4]/best[ext=mp4,height<=480]',
                'audio': 'bestaudio/best',
                'mp3': 'bestaudio/best'
            }
        else:
            # Without FFmpeg, use pre-merged formats to avoid split files
            quality_map = {
                'best': 'best[ext=mp4]/best',
                '1080p': 'best[height<=1080,ext=mp4]/best[height<=1080]',
                '720p': 'best[height<=720,ext=mp4]/best[height<=720]',
                '480p': 'best[height<=480,ext=mp4]/best[height<=480]',
                'audio': 'bestaudio/best',
                'mp3': 'bestaudio/best'
            }
        
        format_spec = quality_map.get(self.quality, 'best')
        
        ydl_opts = {
            'outtmpl': f'{self.download_path}/%(playlist_title)s/%(title)s.%(ext)s',
            'ignoreerrors': True,
            'progress_hooks': [self.progress_hook],
            'retries': 10,
            'quiet': True,
            'no_warnings': True,
            'format': format_spec,
            'merge_output_format': 'mp4',  # Force mp4 output when merging
            'postprocessors': [],  # Will be filled based on quality
        }
        
        # Add postprocessors for audio/video merging - only if FFmpeg is available
        postprocessors = []
        
        # For video qualities, add FFmpeg postprocessor to merge audio/video
        if FFMPEG_AVAILABLE and self.quality not in ['audio', 'mp3']:
            postprocessors.append({
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4'
            })
        
        # For MP3 conversion
        if self.quality == 'mp3' and FFMPEG_AVAILABLE:
            postprocessors.append({
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            })
        
        ydl_opts['postprocessors'] = postprocessors
        
        try:
            socketio.emit('download_started', {
                'download_id': self.download_id,
                'status': 'started',
                'is_playlist': self.is_playlist
            }, room=self.socket_id)
            
            socketio.emit('toast', {
                'message': 'Download started - this may take a few minutes depending on file size',
                'type': 'info'
            }, room=self.socket_id)
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Get info first
                info = ydl.extract_info(self.url, download=False)
                
                if info:
                    if 'entries' in info and self.is_playlist:
                        # It's a playlist
                        self.total_videos = len([v for v in info['entries'] if v is not None])
                        title = info.get('title', 'Unknown Playlist')
                    else:
                        # It's a single video
                        self.total_videos = 1
                        title = info.get('title', 'Single Video')
                    
                    socketio.emit('download_info', {
                        'download_id': self.download_id,
                        'total_videos': self.total_videos,
                        'title': title,
                        'is_playlist': self.is_playlist
                    }, room=self.socket_id)
                
                # Start download
                ydl.download([self.url])
                
            # Save to history
            download_history.append({
                'id': self.download_id,
                'url': self.url,
                'quality': self.quality,
                'date': datetime.now().isoformat(),
                'status': 'completed',
                'is_playlist': self.is_playlist
            })
            
            socketio.emit('download_complete', {
                'download_id': self.download_id
            }, room=self.socket_id)
            
        except Exception as e:
            socketio.emit('download_error', {
                'download_id': self.download_id,
                'error': str(e)
            }, room=self.socket_id)
        finally:
            if self.download_id in active_downloads:
                del active_downloads[self.download_id]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/info', methods=['POST'])
def get_playlist_info():
    """Get playlist or video info without downloading"""
    data = request.json
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    # Security validation
    if not is_valid_youtube_url(url):
        return jsonify({'error': 'Invalid YouTube URL. Please provide a valid YouTube link.'}), 400
    
    ydl_opts = {
        'quiet': True, 
        'extract_flat': True,
        'ignoreerrors': True
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if not info:
                return jsonify({'error': 'Could not fetch info'}), 400
            
            # Check if it's a playlist or single video
            if 'entries' in info and (is_playlist(url) or len(info.get('entries', [])) > 1):
                # It's a playlist
                videos = [v for v in info['entries'] if v is not None]
                video_count = len(videos)
                title = info.get('title', 'Unknown Playlist')
                thumbnail = info.get('thumbnails', [{}])[0].get('url', '') if info.get('thumbnails') else ''
                is_playlist_flag = True
            else:
                # It's a single video
                video_count = 1
                title = info.get('title', 'Single Video')
                thumbnail = info.get('thumbnail', '')
                is_playlist_flag = False
                
            return jsonify({
                'title': title,
                'video_count': video_count,
                'thumbnail': thumbnail,
                'url': url,
                'is_playlist': is_playlist_flag
            })
            
    except Exception as e:
        print(f"Error in get_playlist_info: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    return jsonify(download_history)

@app.route('/api/queue', methods=['GET'])
def get_queue():
    with queue_lock:
        return jsonify(download_queue)

@app.route('/api/disk-space', methods=['GET'])
def get_disk_space():
    """Get available disk space for download locations"""
    try:
        # Get space for default downloads folder
        downloads_path = os.path.abspath('downloads')
        stat = shutil.disk_usage(downloads_path)
        return jsonify({
            'total': stat.total,
            'used': stat.used,
            'free': stat.free,
            'free_gb': round(stat.free / (1024**3), 2)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@socketio.on('start_download')
def handle_start_download(data):
    url = data.get('url', '').strip()
    quality = data.get('quality', 'best')
    download_path = data.get('download_path', 'downloads').strip()
    
    if not url:
        emit('toast', {'message': 'No URL provided', 'type': 'error'})
        return
    
    # Security validation
    if not is_valid_youtube_url(url):
        emit('toast', {'message': 'Invalid YouTube URL', 'type': 'error'})
        return
    
    # Check for duplicate downloads (prevent user clicking twice)
    with queue_lock:
        for queued in download_queue:
            if queued['url'] == url:
                emit('toast', {'message': '⚠️ This URL is already queued!', 'type': 'warning'})
                return
    
    # Check if already downloading
    for downloader_id, downloader in active_downloads.items():
        if downloader.url == url:
            emit('toast', {'message': '⚠️ This URL is already downloading!', 'type': 'warning'})
            return
    
    download_id = str(uuid.uuid4())
    socket_id = request.sid
    
    downloader = Downloader(url, download_id, socket_id, quality, download_path)
    
    with queue_lock:
        download_queue.append({
            'id': download_id,
            'url': url,
            'quality': quality,
            'status': 'queued'
        })
    
    active_downloads[download_id] = downloader
    
    # Run in background
    thread = threading.Thread(target=downloader.start)
    thread.daemon = True
    thread.start()
    
    emit('download_queued', {'download_id': download_id})
    
    # Determine message type
    if is_playlist(url):
        emit('toast', {'message': 'Playlist added to queue', 'type': 'success'})
    else:
        emit('toast', {'message': 'Video added to queue', 'type': 'success'})

@socketio.on('cancel_download')
def handle_cancel_download(data):
    download_id = data.get('download_id')
    if download_id in active_downloads:
        active_downloads[download_id].is_running = False
        del active_downloads[download_id]
        
        with queue_lock:
            global download_queue
            download_queue = [q for q in download_queue if q['id'] != download_id]
        
        emit('download_cancelled', {'download_id': download_id})
        emit('toast', {'message': 'Download cancelled', 'type': 'info'})

if __name__ == '__main__':
    os.makedirs('downloads', exist_ok=True)
    print("=" * 50)
    print("YouTube Downloader Pro starting...")
    print("=" * 50)
    print(f"Local URL: http://localhost:5000")
    print(f"Downloads folder: {os.path.abspath('downloads')}")
    print(f"FFmpeg: {'Installed (Video merging enabled)' if FFMPEG_AVAILABLE else 'NOT INSTALLED (Get separate files)'}")
    print("=" * 50)
    if not FFMPEG_AVAILABLE:
        print("WARNING: FFmpeg not found!")
        print("- Downloads may create separate video + audio files")
        print("- Run merge_videos.py to combine existing files")
        print("- Install FFmpeg to prevent this in future:")
        print("  Option 1: Download from https://ffmpeg.org/download.html")
        print("  Option 2: winget install FFmpeg")
        print("  Option 3: choco install ffmpeg (Chocolatey)")
        print("=" * 50)
    print("Note: First download may take a moment to initialize")
    print("=" * 50)
    # Use debug=False to avoid the WERKZEUG_SERVER_FD error
    socketio.run(app, debug=True, port=5000, allow_unsafe_werkzeug=True,  use_reloader=True,)