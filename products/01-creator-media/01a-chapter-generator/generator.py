"""
ChapterGen — Auto-Chapter, Timestamp & SEO Description Generator.

Pure-Python core (no heavy ML).
Input : SRT / VTT / plain text with [mm:ss] timestamps, or a transcript.
Output: YouTube chapters, pinned-comment summary, SEO tags,
        LinkedIn/X repost drafts.

Run demo:  python generator.py --demo
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter

STOPWORDS = set("""
a an and are as at be but by for from has he her his i if in is it its
like me my of on or our she so that the their them then there they this
to was we were what when where which who will with you your it's don't
can could would should just really very one two also get got go going
okay yeah gonna want think know right now let us need make made way
""".split())

# ---------------------------------------------------------------- parsing --

def _ts_to_seconds(ts: str) -> float:
    """'00:01:23,456' | '00:01:23.456' | '01:23' | '1:23' -> seconds."""
    ts = ts.strip().replace(',', '.')
    parts = [float(p) for p in ts.split(':')]
    if len(parts) == 3:
        h, m, s = parts
    elif len(parts) == 2:
        h, m, s = 0, parts[0], parts[1]
    else:
        return 0.0
    return h * 3600 + m * 60 + s


def _fmt_clock(sec: float) -> str:
    sec = max(0, int(round(sec)))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def parse_subtitles(text: str) -> list[dict]:
    """Parse SRT / VTT / [mm:ss] transcripts -> [{start,text}]."""
    text = text.replace('\ufeff', '')
    blocks = []
    if '-->' in text:                       # SRT or VTT
        for block in re.split(r'\n\s*\n', text.strip()):
            lines = [l.strip() for l in block.splitlines() if l.strip()]
            tline = next((l for l in lines if '-->' in l), None)
            if not tline:
                continue
            start, _ = tline.split('-->', 1)
            content = ' '.join(l for l in lines
                               if '-->' not in l and not l.isdigit() and not l.upper().startswith('WEBVTT'))
            if content:
                blocks.append({'start': _ts_to_seconds(start), 'text': content})
        return blocks

    # Plain text with [mm:ss] / mm:ss / hh:mm:ss time prefixes
    timed = False
    pat = re.compile(r'^\[?(\d{1,2}):(\d{2})(?::(\d{2}))?\]?\s+(.+)$')
    for line in text.splitlines():
        line = line.strip()
        m = pat.match(line)
        if m:
            if m.group(3) is None:              # two parts = MM:SS
                mm, ss = int(m.group(1)), int(m.group(2))
                h = 0
            else:                                # three parts = H:MM:SS
                h, mm, ss = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
            blocks.append({'start': h * 3600 + mm * 60 + ss,
                           'text': m.group(4).strip(),
                           'timed': True})
            timed = True
        elif blocks and line:               # continuation of previous point
            blocks[-1]['text'] += ' ' + line
    if timed:
        return blocks

    # Time-ordered sentences without timestamps (chapters get no times)
    for i, sent in enumerate(sentences(text)):
        blocks.append({'start': i * 8.0, 'text': sent, 'timed': False})
    return blocks


def sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[.!?])\s+|\n+', text)
    return [p.strip() for p in parts if len(p.strip()) > 2]


def tokenize(text: str) -> list[str]:
    text = unicodedata.normalize('NFKD', text.lower())
    tokens = re.findall(r"[a-z0-9][a-z0-9'\-]*", text)
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]

# --------------------------------------------------------------- chapters --

def make_chapters(blocks: list[dict], max_chapters: int = 12) -> list[dict]:
    """Group subtitles into equal-duration topic windows and title them."""
    if not blocks:
        return []
    total = blocks[-1]['start'] + 12
    desired = min(max_chapters, max(3, round(total / 75.0)))
    win = max(30.0, min(90.0, total / desired))
    clusters, current, last_start = [], [], blocks[0]['start']

    def flush():
        nonlocal current, last_start
        if current:
            clusters.append({'start': last_start,
                             'text': ' '.join(b['text'] for b in current)})
            current = []

    for b in blocks:
        words = sum(len(x['text'].split()) for x in current)
        if current and (b['start'] - last_start > win or words > 160):
            flush()
            last_start = b['start']
        elif not current:
            last_start = b['start']
        current.append(b)
    flush()
    chapters = []
    for c in clusters:
        title = cluster_title(c['text'])
        if chapters and c['start'] - chapters[-1]['start'] < 10:
            chapters[-1]['text'] += ' ' + c['text']
            continue
        chapters.append({'start': round(c['start']), 'title': title, 'text': c['text']})
    return chapters


def _clean_words(tokens: list) -> Counter:
    c = Counter(tokens)
    return Counter({w: n for w, n in c.items()
                    if not w.isdigit() and len(w) > 2})

def cluster_title(text: str) -> str:
    words = _clean_words(tokenize(text))
    best = words.most_common(5)
    phrase = phrase_count(text)
    for ph, n in phrase[:3]:
        if n >= 2 and len(ph.split()) > 1 and all(not p.isdigit() for p in ph.split()):
            return ph[:42].title()
    for w, n in best:
        if n >= 2:
            return w[:42].title()
    if best:
        return best[0][0][:42].title()
    return 'Intro'

def phrase_count(text: str) -> list:
    words = tokenize(text)
    c = Counter(' '.join(p) for p in zip(words, words[1:]))
    return c.most_common(20)

# --------------------------------------------------------------- summary --

def summarize(blocks: list[dict], max_sentences: int = 4) -> str:
    """Extractive summary: top sentences by keyword frequency, in order."""
    if not blocks:
        return ''
    full = ' '.join(b['text'] for b in blocks)
    kws = Counter(tokenize(full))
    scored = []
    for b in blocks:
        for s in sentences(b['text']):
            score = sum(kws.get(t, 0) for t in tokenize(s)) / max(1, len(tokenize(s)) ** 0.5)
            scored.append((score, s))
    picked = []
    for score, s in sorted(scored, key=lambda x: -x[0]):
        if s not in picked and len(' '.join(picked)) < 550:
            picked.append(s)
        if len(picked) >= max_sentences:
            break
    seen, ordered = set(), []
    for _, s in scored:                       # restore chronological order
        if s in picked and s not in seen:
            seen.add(s)
            ordered.append(s)
    return ' '.join(ordered)

# ------------------------------------------------------------------ tags --

def seo_tags(text: str, n: int = 10) -> list[str]:
    words = _clean_words(tokenize(text))
    phrases = phrase_count(text)
    tags = [w for w, _ in words.most_common(n)]
    for ph, _ in phrases:
        if len(tags) >= n:
            break
        if ph not in tags and all(not p.isdigit() for p in ph.split()):
            tags.append(ph)
    return tags[:n]

# --------------------------------------------------------------- socials --

def linkedin_post(title: str, summary: str, chapters: list[dict], tags: list[str]) -> str:
    ch = '\n'.join(f"⏱ {c['start']//60:02d}:{c['start']%60:02d} — {c['title']}"
                   for c in chapters[:6])
    return (f"🎬 New video: {title}\n\n{summary or 'A deep dive into the topic.'}\n\n"
            f"⏱️ What's inside:\n{ch}\n\n"
            f"#️⃣ { ' '.join('#' + t.replace(' ', '') for t in tags[:5]) }\n"
            f"💬 What do you think? Drop a comment below.")


def twitter_post(title: str, chapters: list[dict], tags: list[str]) -> str:
    first = f"{chapters[0]['title']}'" if chapters else 'this one'
    return (f"Just dropped: {title}\n\n"
            f"Chapters: {', '.join(c['title'] for c in chapters[:3])}…\n\n"
            f"Full breakdown in the video ⬇\n"
            f"#️⃣ { ' '.join('#' + t.replace(' ', '') for t in tags[:4]) }")


# ------------------------------------------------------------------ API --

def generate(title: str, transcript: str) -> dict:
    blocks = parse_subtitles(transcript)
    chapters = make_chapters(blocks)
    summary = summarize(blocks)
    tags = seo_tags(' '.join(b['text'] for b in blocks))
    has_times = any(b.get('timed') for b in blocks)
    return {
        'title': title,
        'blocks': len(blocks),
        'chapters': chapters,
        'has_times': has_times,
        'summary': summary,
        'tags': tags,
        'pinned_comment': (f"📌 Chapters:\n" + '\n'.join(
            f"{_fmt_clock(c['start'])} {c['title']}" for c in chapters)),
        'linkedin': linkedin_post(title, summary, chapters, tags),
        'twitter': twitter_post(title, chapters, tags),
        'description': (f"{title}\n\n{summary}\n\nTimestamps:\n" + '\n'.join(
            f"{_fmt_clock(c['start'])} {c['title']}" for c in chapters) +
            "\n\n#️⃣ " + ' '.join('#' + t.replace(' ', '') for t in tags)),
    }

# ------------------------------------------------------------------ demo --

if __name__ == '__main__':
    import sys
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    SAMPLE = """00:00 Intro - why your camera doesn\u2019t matter
00:12 The three pillars of good video: light, sound, story
00:41 Lighting setup with a $30 softbox
01:25 Why audio is 70% of perceived quality
02:10 Budget microphone roundup (under $50)
03:05 Structure your script with hooks every 60 seconds
03:50 Editing rhythm: cut on action, pacing rules
04:35 Color grading essentials in 10 minutes
05:20 Outro & free template giveaway"""
    out = generate("Budget Video Setup That Looks Expensive", SAMPLE)
    print(json.dumps(out, indent=2, ensure_ascii=False))
