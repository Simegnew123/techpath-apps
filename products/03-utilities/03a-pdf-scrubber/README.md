# PDF Scrubber — Document Privacy Redaction

Local-first tool that finds and permanently removes sensitive data (phone,
email, SSN, bank/card numbers, custom regex) from PDFs before sharing.

## Run
```cmd
pip install flask pymupdf
python app.py        # -> http://127.0.0.1:5004
```

## How it works
- `scrubber.py` scans text layers with regex patterns (page + snippet + count)
- `redact()` uses MuPDF `add_redact_annot` + `apply_redactions` so the text is
  destroyed from the content stream — not just covered — before export
- Nothing leaves your machine; no cloud upload

## Monetization
- Free tier: 3 docs/day · Pro: unlimited + batch folder scan
- Business: PDF/Word report scrubbing for legal & admin offices
