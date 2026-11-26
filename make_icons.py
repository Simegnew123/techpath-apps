"""Generate simple placeholder icons for browser extensions."""
import os
from PIL import Image, ImageDraw


def make_icon(path, size, bg, fg):
    img = Image.new('RGB', (size, size), bg)
    dr = ImageDraw.Draw(img)
    dr.rectangle([size//6, size//3, size*5//6, size*2//3], outline=fg, width=max(1, size//14))
    dr.line([size//4, size//3, size//4, size*2//3], fill=fg, width=max(1, size//16))
    img.save(path)
    print('saved', path)


def make_autofill_icon(path, size, bg, fg):
    img = Image.new('RGB', (size, size), bg)
    dr = ImageDraw.Draw(img)
    dr.ellipse([size//5, size//5, size*4//5, size*4//5], outline=fg, width=max(1, size//16))
    dr.line([size//2, size//4, size//2, size//2], fill=fg, width=max(1, size//18))
    dr.line([size//2, size//2, size*3//4, size*3//5], fill=fg, width=max(1, size//18))
    img.save(path)
    print('saved', path)


BASE = os.path.join('products', '04-browser-ext')
for name, fn in [('04a-table-grabber', make_icon), ('04b-autofill', make_autofill_icon)]:
    d = os.path.join(BASE, name, 'icons')
    os.makedirs(d, exist_ok=True)
    for s in (16, 48, 128):
        fn(os.path.join(d, f'icon{s}.png'), s, (46, 163, 107), (255, 255, 255))
