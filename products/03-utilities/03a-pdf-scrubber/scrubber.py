"""
scrubber.py — PDF privacy scrubber core.

Scans PDF text for sensitive patterns (phone, email, ID/SSN, bank account,
custom regex), reports matches, and applies real black-bar redaction.
Uses PyMuPDF (fitz) so text is unrecoverable after redaction (not just overlay).

Demo:  python scrubber.py --demo
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from typing import List, Optional

import fitz  # PyMuPDF


@dataclass
class Match:
    page: int
    pattern: str
    text: str
    count: int = 0


PATTERNS = {
    'phone': r'(?<![\d])(?:\+?\d{1,3}[\s\-]?)?\(?\d{3}\)?[\s\-]\d{3}[\s\-]\d{4}(?!\d)',
    'email': r'[\w.+-]+@[\w-]+\.[\w.-]+',
    'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
    'card': r'\b(?:\d[ -]?){13,19}\b',
    'bank': r'\b\d{8,18}\b(?: IBAN)?',
    'id': r'\b[A-Z]{2}\d{5,10}\b',
}


def scan(pdf_bytes: bytes, custom: Optional[str] = None) -> List[Match]:
    """Return match groups per page (deduplicated by text snippet)."""
    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    rules = dict(PATTERNS)
    if custom and custom.strip():
        rules['custom'] = custom.strip()

    found: List[Match] = []
    for pno, page in enumerate(doc, start=1):
        text = page.get_text('text')
        for name, rx in rules.items():
            try:
                prog = re.compile(rx, re.IGNORECASE)
            except re.error:
                continue
            raw = prog.findall(text)
            if not raw:
                continue
            # group by unique snippet, count occurrences
            counts = {}
            for snippet in raw:
                s = snippet if isinstance(snippet, str) else snippet[0]
                counts[s[:48]] = counts.get(s[:48], 0) + 1
            for snippet, count in counts.items():
                found.append(Match(page=pno, pattern=name, text=snippet, count=count))
    doc.close()
    return found


def redact(pdf_bytes: bytes, match_texts: List[str], custom: Optional[str] = None) -> bytes:
    """Redact all occurrences of given snippets (or pattern matches if snippets empty)."""
    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    rules = dict(PATTERNS)
    if custom and custom.strip():
        rules['custom'] = custom.strip()

    for page in doc:
        for name, rx in rules.items():
            try:
                prog = re.compile(rx, re.IGNORECASE)
            except re.error:
                continue
            text = page.get_text('text')
            for m in prog.finditer(text):
                snippet = m.group(0)
                if match_texts and not any(snippet.startswith(mt) or mt in snippet for mt in match_texts):
                    continue
                for rect in page.search_for(snippet):
                    page.add_redact_annot(rect, fill=(0, 0, 0))
        page.apply_redactions()

    buf = io.BytesIO()
    doc.save(buf)
    doc.close()
    return buf.getvalue()


def build_demo_pdf() -> bytes:
    """Small PDF with sample sensitive data for demoing."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), 'Contact: +1 (555) 123-4567', fontsize=12)
    page.insert_text((72, 92), 'Email: john.doe@example.com', fontsize=12)
    page.insert_text((72, 112), 'SSN: 123-45-6789  Account: 9807654321', fontsize=12)
    page.insert_text((72, 132), 'Safe line, no secrets here.', fontsize=12)
    buf = io.BytesIO()
    doc.save(buf)
    doc.close()
    return buf.getvalue()


if __name__ == '__demo__':
    import sys
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    data = build_demo_pdf()
    for m in scan(data):
        print(f'page {m.page} [{m.pattern}] x{m.count}: {m.text}')
