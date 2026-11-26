# Techpath Academy — Product Incubator

8 ready-to-ship apps across 4 product lines, built for personal use, sale
to clients, or promotion of the future company brand.

```
products/
├── 01-creator-media/
│   ├── 01a-chapter-generator/   Auto chapter/timestamp/SEO generator   (Flask, 5001)
│   └── 01b-thumbnail-studio/    Batch thumbnail generator              (Flask, 5002)
├── 02-local-payments/
│   ├── 02a-sms-verifier/        SMS/transfer receipt verifier          (Python core + Android Kotlin MVP)
│   └── 02b-receipt-generator/   Amharic + English invoice/receipt PDF  (Flask, 5003)
├── 03-utilities/
│   ├── 03a-pdf-scrubber/        Privacy redaction tool (real PDF scrub)(Flask, 5004)
│   └── 03b-flashcard-genie/     Notes/PDF → Anki deck + quiz           (Flask, 5005)
└── 04-browser-ext/
    ├── 04a-table-grabber/       Web table → .xlsx/.csv exporter        (Chrome MV3)
    └── 04b-autofill/            Form filler + {{token}} expander       (Chrome MV3)
```

## Quick start

Python apps (01x, 02b, 03x) — all ports are distinct, run simultaneously:
```cmd
cd products\<app-dir>
python -m pip install flask pillow pymupdf reportlab openpyxl
python app.py
```

Chrome extensions (04x):
1. `chrome://extensions` → Developer mode → **Load unpacked**
2. Select `04a-table-grabber` or `04b-autofill`

Android (02a): build the `android/` folder in Android Studio (minSdk 26).
The core parsing/validation logic is mirrored in Python and fully tested —
build instructions are in its README.

## Design decisions
- **Single repo layout** — one folder per app, easy to zip, sell, or demo
- **Works offline** — no external services at runtime (privacy-first selling point)
- **Windows-friendly** — Amharic text uses the built-in Ebrima font (no font download needed)
- **Dependency-light** — each app has 1–3 libraries; the browser XLSX writer is
  a zero-dependency ~150-line implementation verified against openpyxl

## Monetization ideas
| App | Model |
|-----|-------|
| 01a Chapter Generator | Freemium (count-based), one-time license $29–39 |
| 01b Thumbnail Studio | Freemium, watermark removal |
| 02a SMS Verifier | Subscription 200–500 ETB/mo (Play Billing) |
| 02b Receipt Generator | Subscription per shop (200–500 ETB/mo) |
| 03a PDF Scrubber | Free tier 3 docs/day, Pro unlimited |
| 03b Flashcard Genie | Freemium deck limits |
| 04a Table Grabber | Free w/ watermark, Pro $4.99 |
| 04b AutoFill | Free 3 profiles, Pro unlimited |

## Test status
- ✅ 01a Chapter Generator — GET/POST tested (200s, 400 on bad input)
- ✅ 01b Thumbnail Studio — output verified (1280×720, 1080×1920, zip)
- ✅ 02a SMS Verifier — parser confidence tested (Telebr 100, fake 0)
- ✅ 02b Receipt Generator — EN + AM PDF output verified
- ✅ 03a PDF Scrubber — redaction verified (text unrecoverable after scrub)
- ✅ 03b Flashcard Genie — parse/export verified
- ✅ 04a Table Grabber — XLSX writer round-trip verified via openpyxl
- ✅ 04b AutoFill — file syntax check passed (needs manual browser test)
