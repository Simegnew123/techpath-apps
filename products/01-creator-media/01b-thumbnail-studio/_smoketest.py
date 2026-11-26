import io
import zipfile

from PIL import Image
from thumbnails import ThumbSpec, process_one

# make a 1920x1080 sample
im = Image.new('RGB', (1920, 1080), (200, 60, 60))
buf = io.BytesIO()
im.save(buf, 'PNG')
data = buf.getvalue()

spec = ThumbSpec(preset='youtube', title='10 HACKS for video', subtitle='free template inside',
                 watermark=None)
out = process_one(data, spec)
print('youtube out bytes:', len(out))

# verify it's a valid JPEG of 1280x720
chk = Image.open(io.BytesIO(out))
print('size:', chk.size, 'format:', chk.format)

# watermark path test with a small png
wm = Image.new('RGBA', (100, 60), (0, 0, 0, 0))
wmb = io.BytesIO(); wm.save(wmb, 'PNG')
import tempfile, os
fd, path = tempfile.mkstemp(suffix='.png'); os.close(fd)
open(path, 'wb').write(wmb.getvalue())
spec2 = ThumbSpec(preset='tiktok', mode='contain', watermark=path)
out2 = process_one(data, spec2)
print('tiktok with wm bytes:', len(out2), 'size:', Image.open(io.BytesIO(out2)).size)
os.remove(path)

# zip smoke test
import zipfile
zb = io.BytesIO()
with zipfile.ZipFile(zb, 'w') as z:
    z.writestr('a.jpg', out)
    z.writestr('b.jpg', out2)
zb.seek(0)
zf = zipfile.ZipFile(zb)
print('zip entries:', zf.namelist())
print('OK')
