"""
flashcards.py — Flashcard & quiz converter core.

Parses raw study material into Q/A cards:
  - explicit lines (term: definition / term = def / term | def / tab-separated)
  - fallback: paragraphs -> Q/A cards (up to max_para chars)
Exports Anki-friendly TSV and supports SM-2 client quiz.

Demo:  python flashcards.py --demo
"""
from __future__ import annotations

import re
from typing import List, Tuple

Card = Tuple[str, str]  # (front, back)


def parse_text(text: str, max_para: int = 500) -> List[Card]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    cards: List[Card] = []
    leftovers: List[str] = []

    separators = re.compile(r'\s*[:=->|]\s*')
    tab_split = re.compile(r'\t+')
    for ln in lines:
        m = tab_split.split(ln)
        if len(m) >= 2:
            cards.append((m[0].strip(), ' '.join(x.strip() for x in m[1:])))
            continue
        m = separators.split(ln, maxsplit=2)
        if len(m) >= 2 and len(m[0]) <= 140 and len(m[1]) <= 1000:
            cards.append((m[0].strip(), m[1].strip()))
        else:
            leftovers.append(ln)

    if not cards:
        # fallback: chunk paragraphs into Q/A
        for para in re.split(r'\n\s*\n', text.strip()):
            para = para.strip()
            if not para:
                continue
            words = para.split()
            if len(words) < 8:
                leftovers.append(para)
                continue
            cut = max(1, len(words) // 2)
            q = ' '.join(words[:cut]).rstrip('.,;:') + ' …'
            a = ' '.join(words[cut:])
            cards.append((q, a))
    return cards


def to_anki_tsv(cards: List[Card], tags: str = 'assistant') -> str:
    """Anki friendly: front[TAB]back[TAB]tags"""
    rows = [f'{front}\t{back}\t{tags}' for front, back in cards]
    return '\n'.join(rows)


if __name__ == '__demo__':
    import sys
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sample = """Photosynthesis: process plants use to convert sunlight into glucose.
TCP vs UDP: TCP reliable ordered, UDP fast no guarantees.
Ethiopia: landlocked country in the Horn of Africa."""
    cs = parse_text(sample)
    for f, b in cs:
        print(f'Q: {f}\nA: {b}\n')
    print(to_anki_tsv(cs))
