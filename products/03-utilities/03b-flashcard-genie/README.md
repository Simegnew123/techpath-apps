# Flashcard Genie — Study Deck & Quiz Converter

Turn messy lecture notes or PDFs into flashcards. Export Anki decks (TSV) and
run a self-scored quiz in the browser — all local, no signup.

## Run
```cmd
pip install flask pymupdf
python app.py        # -> http://127.0.0.1:5005
```

## Features
- Paste text or upload PDF — parser reads `term: definition` lines (also `=`,
  `->`, tab-separated); paragraphs auto-split into Q/A decks when no explicit
  terms exist
- Export Anki-compatible TSV (front/back/tags)
- Self-scored quiz with shuffled deck order
- ~40 lines of core logic → trivially portable to a mobile app

## Monetization
- Free: 100 cards/deck · Pro: unlimited + cloud sync + image cards
- Bundle with a study-plan mobile app (Amharic English exam prep)
