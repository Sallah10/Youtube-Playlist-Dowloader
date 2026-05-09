# YouTube Playlist Downloader Pro

A modern, feature-rich desktop application for downloading entire YouTube playlists and videos with support for multiple quality options, real-time progress tracking, and a beautiful user interface.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage Guide](#usage-guide)
- [FFmpeg Setup](#ffmpeg-setup)
- [Troubleshooting](#troubleshooting)
- [Project Structure](#project-structure)
- [Technical Details](#technical-details)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

YouTube Playlist Downloader Pro is a full-stack web application built with Flask and Socket.IO that allows you to easily download YouTube playlists and individual videos. The application features:

- A modern, responsive web interface with dark mode support
- Real-time progress tracking for downloads
- Multiple quality options (Best, 1080p, 720p, 480p, Audio Only, MP3)
- Support for both individual videos and entire playlists
- Intelligent video merging when FFmpeg is available
- Download history tracking
- Cross-platform compatibility (Windows, macOS, Linux)

The application uses `yt-dlp` (a maintained fork of youtube-dl) as the backend downloader, ensuring reliable and up-to-date YouTube compatibility.

---

## Features

### Core Features

- **Playlist Downloads**: Download entire YouTube playlists with a single URL
- **Individual Video Downloads**: Download single YouTube videos
- **Multiple Quality Options**: Choose from best, 1080p, 720p, 480p, audio-only, or MP3
- **Real-Time Progress**: Live progress bars showing download percentage, speed, and ETA
- **Download History**: View all previously downloaded content
- **Dark Mode Support**: Eye-friendly dark theme toggle

### Advanced Features

- **FFmpeg Integration**: Automatically merges video and audio streams for optimal file quality when FFmpeg is installed
- **Smart Quality Selection**: Adapts available formats based on FFmpeg availability
- **Format Flexibility**: Supports MP4, WebM, and audio formats
- **Video Merging Tool**: Batch merge separately downloaded video and audio files
- **Disk Space Monitoring**: Display available disk space before downloading
- **Error Handling**: Graceful handling of unavailable videos and network errors

### Security Features

- **URL Validation**: Ensures only legitimate YouTube URLs are processed
- **Sandboxed Downloads**: Downloads are isolated in a dedicated directory structure
- **CORS Protection**: Restricted to localhost by default
- **Input Sanitization**: All user inputs are validated and sanitized

---

## Prerequisites

Before you begin, ensure you have the following installed:

### Required

- **Python 3.8 or higher**: [Download Python](https://www.python.org/downloads/)
- **Git** (for cloning the repository): [Download Git](https://git-scm.com/download)

### Optional (Highly Recommended)

- **FFmpeg**: Required for automatic audio-video merging and best quality downloads
  - Without FFmpeg: Works, but may download videos and audio as separate files
  - With FFmpeg: Downloads are automatically combined into single files

### System Requirements

- **Windows, macOS, or Linux**
- **Minimum 500MB free disk space** (depending on download quantity)
- **Stable internet connection**

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/Sallah10/Youtube-Playlist-Dowloader.git
cd "Youtube Playlist Dowloader"
```

### Step 2: Set Up Python Virtual Environment

Create and activate a virtual environment (highly recommended):

**Windows (PowerShell):**

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```bash
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

The application uses environment variables for secure configuration:

**Option A: Automatic Setup (Recommended)**

```bash
cd backend
python ..\setup_env.py
```

This generates a secure `.env` file with a random SECRET_KEY.

**Option B: Manual Setup**

1. Copy `.env.example` to `.env`:

```bash
copy .env.example .env
```

2. Edit `.env` and replace the placeholder with a secure key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

3. Paste the generated key into `.env`:

```
SECRET_KEY=your-generated-key-here
```

**What is SECRET_KEY?**

The SECRET_KEY is used by Flask to:

- Sign and secure session cookies
- Protect against CSRF (Cross-Site Request Forgery) attacks
- Encrypt sensitive application data

Never commit `.env` to version control - it's in `.gitignore` for your protection.

### Step 5: Install FFmpeg (Optional but Recommended)

See the [FFmpeg Setup](#ffmpeg-setup) section below for detailed instructions.

### Step 6: Run the Application

```bash
cd backend
python app.py
```

You should see output similar to:

```
==================================================
YouTube Downloader Pro starting...
==================================================
Local URL: http://localhost:5000
Downloads folder: /path/to/downloads
FFmpeg: Installed (Video merging enabled)
==================================================
```

### Step 7: Open in Browser

Open your web browser and navigate to:

```
http://localhost:5000
```

---

## Configuration

### Application Settings

The application reads configuration from the `.env` file:

**Required Variables:**

- `SECRET_KEY`: A secure random key for Flask session management
  - Generate with: `python -c "import secrets; print(secrets.token_hex(32))"`
  - Length: Minimum 16 characters (32 recommended)
  - Keep secret and never commit to version control

**Optional Variables:**

- `DOWNLOAD_PATH`: Custom download directory (default: `downloads`)
- `FLASK_ENV`: Set to `production` for production deployment (default: `development`)

**Example `.env` file:**

```
SECRET_KEY=b8f3a9c2d1e4f6a8c9b2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3
DOWNLOAD_PATH=downloads
FLASK_ENV=development
```

### Environment Variable Security

**Development**: Your generated SECRET_KEY is fine.

**Production Deployment**:

- Generate a new, unique SECRET_KEY for each deployment
- Use strong, random values (32+ characters)
- Rotate keys periodically
- Never share the `.env` file
- Use secure storage (e.g., AWS Secrets Manager, Heroku Config Vars)

### Download Directory

By default, downloads are saved to the `backend/downloads/` directory. To change this:

1. Modify the `download_path` parameter in the download request
2. Ensure the directory has appropriate write permissions
3. Check available disk space before large downloads

### Quality Presets

Available quality options are defined in [backend/app.py](backend/app.py) in the `quality_map`:

- **best**: Best available quality with audio
- **1080p**: Maximum 1080p resolution
- **720p**: Maximum 720p resolution (recommended for balance)
- **480p**: Lower resolution, smaller file size
- **audio**: Audio-only extraction (useful for music)
- **mp3**: Audio extracted as MP3 format

---

## Usage Guide

### Downloading a Playlist

1. **Paste the URL**: Copy your YouTube playlist URL and paste it into the input field
2. **Select Quality**: Choose your preferred quality option (720p recommended)
3. **Start Download**: Click the download button to begin
4. **Monitor Progress**: Watch real-time progress updates including speed and ETA
5. **View Results**: Downloaded videos appear in organized folders by playlist name

### Downloading a Single Video

The process is identical to playlist downloads - the application automatically detects whether the URL is a single video or playlist.

**Valid URL formats:**

- Playlists: `https://www.youtube.com/playlist?list=PLxxxxx`
- Videos: `https://www.youtube.com/watch?v=xxxxx`
- Short links: `https://youtu.be/xxxxx`

### Managing Downloads

#### View Download History

The download history shows all previously completed downloads. Each entry displays:

- Download timestamp
- Playlist/video name
- Number of videos (for playlists)
- Download status

#### Delete Downloaded Files

Navigate to the `backend/downloads/` directory and delete folders as needed. This does not affect the application.

#### Pause/Resume

**Note**: Current version supports cancel-on-failure. Full pause/resume functionality is under development.

---

## FFmpeg Setup

FFmpeg is required for:

- Merging separately downloaded video and audio streams
- Best quality downloads
- Format conversion features

### Why FFmpeg Matters

When FFmpeg is **installed**:

- Faster downloads (parallel video + audio)
- Automatic merging into single MP4 files
- Better quality options

When FFmpeg is **not installed**:

- Videos and audio download separately as `.webm` and `.mp4` files
- You can use the `merge_videos.py` script to combine them manually
- Fewer quality options available

### Installation Instructions

#### Windows (Recommended Method: Windows Package Manager)

If you have Windows 11 or Windows 10 with the Package Manager:

```bash
winget install FFmpeg
```

Verify installation:

```bash
ffmpeg -version
```

#### Windows (Alternative: Chocolatey)

If you have Chocolatey installed:

```bash
choco install ffmpeg
```

#### Windows (Manual Installation)

1. Visit [FFmpeg Official Downloads](https://ffmpeg.org/download.html)
2. Download the Windows build
3. Extract to a folder, for example: `C:\ffmpeg`
4. Add to Windows PATH:
   - Press `Win + X` and select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", select "Path" and click "Edit"
   - Click "New" and add your FFmpeg path: `C:\ffmpeg\bin`
   - Click "OK" and restart PowerShell/Command Prompt
5. Verify with: `ffmpeg -version`

#### macOS

Using Homebrew (recommended):

```bash
brew install ffmpeg
```

If you don't have Homebrew:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install ffmpeg
```

#### Linux

Debian/Ubuntu:

```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

Fedora:

```bash
sudo dnf install ffmpeg
```

Arch:

```bash
sudo pacman -S ffmpeg
```

### Verifying FFmpeg Installation

After installation, restart the application. On the web interface, check if FFmpeg status shows as "Installed". You should also see a message in the console:

```
FFmpeg: Installed
```

If it still shows "NOT INSTALLED", try restarting your terminal/PowerShell completely.

### Merging Existing Files

If you downloaded videos before installing FFmpeg and they exist as separate files:

**Automatic Merging:**

```bash
cd backend
python merge_videos.py
```

This script will:

- Find all `.webm` and `.mp4` pairs in the downloads folder
- Automatically merge them using FFmpeg
- Create combined MP4 files
- Keep original files (you can delete them manually)

---

## Troubleshooting

### Application Won't Start

**Error**: `ModuleNotFoundError: No module named 'flask'`

**Solution**: Install dependencies:

```bash
pip install -r requirements.txt
```

**Error**: `Address already in use`

**Solution**: Port 5000 is already in use. Either:

- Close the application using that port
- Change the port in [backend/app.py](backend/app.py):
  ```python
  socketio.run(app, debug=True, port=5001)
  ```

### YouTube URL Not Recognized

**Issue**: "Invalid YouTube URL" error

**Solution**:

- Ensure URL is a valid YouTube link (youtube.com or youtu.be)
- Check for extra spaces or characters
- Use the full URL (copy from browser address bar)

### Downloads Stuck or Slow

**Issue**: Downloads seem frozen or very slow

**Solution**:

- Check internet connection speed
- Try a different quality option (lower)
- YouTube may be rate-limiting - wait a few minutes and retry
- Check if FFmpeg is installed (can improve speeds)

### FFmpeg Not Found

**Issue**: "FFmpeg not installed" message

**Solution**:

1. Install FFmpeg using instructions above
2. Restart your terminal/PowerShell completely
3. Restart the Flask application
4. Refresh the web browser

### Video Files Downloaded Separately

**Issue**: Getting `.webm` and `.mp4` files instead of single `.mp4`

**Solution**:

- This happens when FFmpeg is not installed
- Install FFmpeg (see [FFmpeg Setup](#ffmpeg-setup))
- Use `python merge_videos.py` to combine existing files
- Restart the application and download again

### OutOfMemory Errors

**Issue**: "MemoryError" or "Out of memory"

**Solution**:

- Close other applications
- Lower the quality setting
- Download smaller playlists
- Increase available disk space

### Browser Can't Connect to Server

**Issue**: "Connection refused" or "ERR_CONNECTION_REFUSED"

**Solution**:

- Ensure Flask application is running in terminal
- Check if running on correct port (default 5000)
- Try `http://127.0.0.1:5000` instead of `localhost:5000`
- Check firewall settings
- Try a different browser

---

## Project Structure

```
Youtube-Playlist-Downloader/
├── backend/
│   ├── app.py                    # Main Flask application and WebSocket handlers
│   ├── playlist_downloader.py    # Core playlist download logic
│   ├── merge_videos.py           # FFmpeg video/audio merging utility
│   └── downloads/                # Downloaded content (ignored by Git)
├── frontend/
│   ├── index.html                # Main web interface
│   └── static/                   # CSS and JavaScript assets
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── README.md                     # This file
├── FFMPEG_GUIDE.md              # Detailed FFmpeg setup guide
└── merge_videos.bat             # Windows batch script for merging (optional)
```

### Key Files

- **[backend/app.py](backend/app.py)**: Main Flask application with Socket.IO real-time communication
- **[backend/playlist_downloader.py](backend/playlist_downloader.py)**: Core downloading logic
- **[backend/merge_videos.py](backend/merge_videos.py)**: FFmpeg integration for merging video/audio
- **[frontend/index.html](frontend/index.html)**: Beautiful responsive web interface with dark mode

---

## Technical Details

### Backend Architecture

The backend is built with Flask and uses Socket.IO for real-time communication:

- **Flask**: Lightweight WSGI web framework
- **Socket.IO**: Enables real-time bidirectional communication
- **yt-dlp**: YouTube content downloader (maintained fork of youtube-dl)
- **Threading**: Handles concurrent downloads without blocking UI

### Download Process

1. URL validation (ensures it's a legitimate YouTube URL)
2. Playlist/video detection and info extraction
3. Quality format selection based on user choice
4. Video/audio stream download (parallel if FFmpeg available)
5. Automatic merging with FFmpeg (if available)
6. Real-time progress updates via Socket.IO
7. File organization by playlist/video name

### Frontend Features

- **Responsive Design**: Works on desktop, tablet, and mobile browsers
- **Dark Mode**: Automatic or manual theme switching
- **Real-Time Updates**: Progress bars, speeds, and ETAs update in real-time
- **Local Storage**: Remembers user preferences and theme selection
- **Modern CSS**: Uses CSS Grid and Flexbox for layouts

---

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Areas for Contribution

- Pause/resume functionality
- Multi-language support
- Advanced filtering options
- Performance optimizations
- Bug fixes and security improvements
- Documentation improvements

---

## Roadmap

Planned features for future releases:

- Pause and resume downloads
- Download queue management
- Playlist filtering (download specific videos only)
- Subtitle downloads
- Format conversion options
- Configuration UI
- Scheduled downloads
- API endpoint documentation

---

## Is It Ready for Public Release?

**Current Status**: Functional MVP (Minimum Viable Product)

### What's Working Well

- Core download functionality is solid
- Real-time progress tracking works reliably
- Beautiful, responsive UI
- Good error handling
- FFmpeg integration is seamless
- Cross-platform compatible

### Before Public Release, Consider

1. **Add a LICENSE file**: Choose MIT, GPL, or Apache 2.0 (Git add recommended)
2. **Security hardening**:
   - Change the SECRET_KEY in production
   - Consider rate limiting for public use
3. **Testing**: Add unit tests for edge cases
4. **Documentation**: You now have a comprehensive README
5. **Version management**: Add version tagging to releases
6. **Code comments**: Add more inline comments for maintainability
7. **CI/CD**: Consider GitHub Actions for automated testing
8. **Issue templates**: Create templates for bug reports and feature requests

### Recommendations for Making It Public

1. Create a `LICENSE` file (MIT is popular for open-source projects)
2. Add CONTRIBUTING.md for contributor guidelines
3. Set up GitHub Issues with templates
4. Add GitHub Actions workflow for linting/testing
5. Create a CHANGELOG.md for version tracking
6. Tag releases on GitHub
7. Add badges to README (build status, license, etc.)
8. Consider adding screenshots or demo video link

---

## License

This project is open-source. Please add a LICENSE file (MIT recommended) before publishing to GitHub.

---

## Support

For issues, questions, or suggestions:

1. Check the [Troubleshooting](#troubleshooting) section
2. Review existing GitHub Issues
3. Create a new GitHub Issue with detailed description
4. Include error messages, OS, and Python version

---

## Disclaimer

This tool is for personal use only. Respect YouTube's Terms of Service and copyright laws. Only download content you own the rights to or have permission to download. The authors are not responsible for misuse of this application.

---

## Acknowledgments

- **yt-dlp**: Amazing community-maintained YouTube downloader
- **Flask**: Lightweight Python web framework
- **Socket.IO**: Real-time communication library
- **All contributors** and users who provide feedback

---

**Happy Downloading!**

_Last Updated: May 2026_
