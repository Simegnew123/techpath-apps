# ChapterGen — Auto-Chapter, Timestamp & SEO Description Generator

Lightweight local web tool: paste a transcript (SRT / VTT / `mm:ss text`) →
get YouTube chapters, pinned-comment summary, SEO description/tags, and
LinkedIn/X repost drafts ready to copy-paste.

## Run

```cmd
pip install flask            # + optional: pip install openai-whisper
python app.py                # -> http://127.0.0.1:5001
```

## Features
- SRT / VTT / plain `mm:ss text` transcript parsing
- Equal-duration topic clustering with keyword-based chapter titles
- Extractive summary, SEO tags, social reposts
- Audio/video transcription via Whisper (optional heavy dependency)

## Monetization hooks
- Freemium: count generations in a local SQLite file, gate >5/month
- Desktop packaging: PyInstaller `--onefile` → sell as $29–$39 license
  - Add a license-key check (e.g. signed JWT) before packaging.
