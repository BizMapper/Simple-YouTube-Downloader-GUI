# Simple-YouTube-Downloader-GUI

A simple graphical user interface for downloading YouTube videos, built with Python and CustomTkinter.

## Features

- Download YouTube videos in various qualities (Best, 480p, 360p)
- Extract audio only (MP3)
- Modern dark/light theme toggle
- Multi-language support (English & Arabic)
- Progress tracking with speed and ETA
- Custom save location
- About Us section with developer information

## Requirements

- **Python 3.7+**
- **ffmpeg** - Required for merging video/audio and MP3 extraction
- **JavaScript Runtime** - One of the following (required for YouTube signature solving):
  - [Deno](https://docs.deno.com) (recommended)
  - Node.js
  - Bun
  - QuickJS

## Installation

### 1. Install Python Dependencies

```bash
pip install customtkinter yt_dlp
```

Or if you have a `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 2. Install ffmpeg

**Windows:**
- Download from [ffmpeg.org](https://ffmpeg.org/download.html)
- Add ffmpeg to your system PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg    # Debian/Ubuntu
sudo dnf install ffmpeg    # Fedora
sudo pacman -S ffmpeg      # Arch Linux
```

### 3. Install JavaScript Runtime (Recommended: Deno)

**Windows/macOS/Linux:**
```bash
# Install Deno (recommended)
curl -fsSL https://deno.land/install.sh | sh

# OR install Node.js from https://nodejs.org
# OR install Bun from https://bun.sh
```

## Usage

Run the application:

```bash
python youtube_downloader.py
```

1. Paste a YouTube URL
2. Select your desired format (Best Quality, 480p, 360p, or Audio Only)
3. Optionally change the save location
4. Click "Download"

## New Features

### Theme Toggle
Switch between Dark and Light modes using the theme selector at the top of the window.

### Language Support
Toggle between English and Arabic using the language selector. The entire UI updates dynamically including:
- All labels and buttons
- Dialog messages
- Status messages
- About Us section

### About Us
Click the "About Us" button to view developer information and links to:
- Medo Hamdani: [medohamdani.github.io](https://medohamdani.github.io)
- BizMapper: [bizmapper.github.io](https://bizmapper.github.io)

## Notes

- The application will warn you if ffmpeg or a JS runtime is not found
- Downloads are saved to `~/Downloads` by default
- Playlist downloads are disabled (single videos only)

## Credits

**Developed & Designed by Medo Hamdani | BizMapper**

- Website: [medohamdani.github.io](https://medohamdani.github.io)
- BizMapper: [bizmapper.github.io](https://bizmapper.github.io)