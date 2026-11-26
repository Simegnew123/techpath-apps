# Thumbnail Studio — Batch Thumbnail Generator

Generate brand-consistent attention-grabbing thumbnails for YouTube,
TikTok, Instagram, Telegram, and more — in batch.

## Run
```cmd
pip install flask pillow
python app.py        # -> http://127.0.0.1:5002
```

## Features
- Presets: youtube 1280×720, tiktok 1080×1920, instagram 1080×1080,
  telegram 1280×720, square 512×512
- cover / contain image fit modes
- Optional watermark overlay (temp file handling on upload)
- Multiple outputs zipped and downloaded together
- Title text, background color choices in the web UI

## Monetization
- Freemium: free with watermark, Pro removes watermark
- Commercial: bundled with video-publishing service (Creator Toolbox)
