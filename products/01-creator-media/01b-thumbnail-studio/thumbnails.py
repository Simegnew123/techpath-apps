"""
ThumbnailLab — fast offline batch thumbnail & watermark studio.

Core image processing (Pillow). No heavy software needed.
Presets: YouTube 1280x720, TikTok 1080x1920, Instagram 1080x1080,
         Telegram 1280x720, Square 512x512.

Run demo:    python thumbnails.py --demo   (processes sample/ folder)
Run server:  python app.py -> 127.0.0.1:5002
"""
from __future__ import annotations

import io
import os
import re
from dataclasses import dataclass, field
from typing import Optional

from PIL import Image, ImageDraw, ImageFont, ImageOps

PRESETS = {
    'youtube': (1280, 720, 'YouTube'),
    'tiktok': (1080, 1920, 'TikTok'),
    'instagram': (1080, 1080, 'Instagram'),
    'telegram': (1280, 720, 'Telegram'),
    'square': (512, 512, 'Square'),
}


@dataclass
class ThumbSpec:
    preset: str = 'youtube'
    mode: str = 'cover'            # cover | contain
    bg: str = '#101418'            # background for contain
    border: int = 0                # px border
    border_color: str = '#ffffff'
    title: str = ''                # overlay headline
    subtitle: str = ''             # smaller overlay line
    font_title: int = 64
    font_sub: int = 36
    watermark: Optional[str] = None   # path to PNG (alpha)
    wm_scale: float = 0.18
    wm_pos: str = 'bottom-right'   # bottom-right | top-left | center
    quality: int = 90


def _font(size: int):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def process_one(img_bytes: bytes, spec: ThumbSpec) -> bytes:
    """Resize + style + overlay text/watermark -> JPEG bytes."""
    im = Image.open(io.BytesIO(img_bytes)).convert('RGB')
    W, H, label = PRESETS[spec.preset]

    if spec.mode == 'contain':
        out = Image.new('RGB', (W, H), spec.bg)
        im.thumbnail((W - spec.border * 2, H - spec.border * 2))
        out.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    else:  # cover crop
        out = ImageOps.fit(im, (W, H), Image.LANCZOS)

    if spec.border:
        out = ImageOps.expand(out, border=spec.border, fill=spec.border_color)
        out = out.crop((0, 0, W, H))

    draw = ImageDraw.Draw(out)
    # fade band for text readability (full-size overlay, gradient in bottom third)
    fade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(fade)
    band_h = max(40, int(H * 0.34))
    for y in range(band_h):
        alpha = int(190 * (1 - y / band_h))
        d2.line([(0, H - band_h + y), (W, H - band_h + y)], fill=(0, 0, 0, alpha))
    out = Image.alpha_composite(out.convert('RGBA'), fade).convert('RGB')
    draw = ImageDraw.Draw(out)

    # headline text
    if spec.title:
        f = _font(spec.font_title)
        lines = _wrap(draw, spec.title, f, W - 120)[:2]
        y = H - (spec.font_title + 18) * len(lines) - 20
        for ln in lines:
            draw.text((60, y), ln, font=f, fill='white',
                      stroke_width=3, stroke_fill='black')
            y += spec.font_title + 18
    if spec.subtitle:
        f = _font(spec.font_sub)
        lines = _wrap(draw, spec.subtitle, f, W - 120)[:2]
        y = max(20, y + 6)
        for ln in lines:
            draw.text((60, y), ln, font=f, fill='#e8e8e8',
                      stroke_width=2, stroke_fill='black')
            y += spec.font_sub + 8

    # watermark
    if spec.watermark and os.path.exists(spec.watermark):
        wm = Image.open(spec.watermark).convert('RGBA')
        wm.thumbnail((int(W * spec.wm_scale), int(H * spec.wm_scale)))
        pad = 24
        if spec.wm_pos == 'bottom-right':
            pos = (W - wm.width - pad, H - wm.height - pad)
        elif spec.wm_pos == 'top-left':
            pos = (pad, pad)
        else:
            pos = ((W - wm.width) // 2, (H - wm.height) // 2)
        out.paste(wm, pos, wm)

    buf = io.BytesIO()
    out.save(buf, 'JPEG', quality=spec.quality)
    return buf.getvalue()


def slug(name: str) -> str:
    base = re.sub(r'\W+', '-', os.path.splitext(name)[0]).strip('-').lower()
    return base or 'img'


if __name__ == '__demo__':
    pass  # demo logic lives in _demo.py to keep this importable
