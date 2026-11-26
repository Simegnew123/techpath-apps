"""ThumbnailLab web app.  Run: python app.py -> http://127.0.0.1:5002"""
import io
import os
import tempfile
import zipfile

from flask import Flask, render_template, request, send_file

from thumbnails import PRESETS, ThumbSpec, process_one, slug

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024


@app.route('/')
def index():
    return render_template('index.html', presets=[(k, v[2]) for k, v in PRESETS.items()])


@app.route('/api/process', methods=['POST'])
def api_process():
    files = request.files.getlist('images')
    if not files:
        return {'error': 'No images uploaded'}, 400

    wm_path = None
    wm_file = request.files.get('watermark')
    if wm_file and wm_file.filename:
        fd, wm_path = tempfile.mkstemp(suffix='.png')
        os.close(fd)
        wm_file.save(wm_path)

    spec = ThumbSpec(
        preset=request.form.get('preset', 'youtube'),
        mode=request.form.get('mode', 'cover'),
        bg=request.form.get('bg', '#101418'),
        border=int(request.form.get('border', 0)),
        border_color=request.form.get('border_color', '#ffffff'),
        title=request.form.get('title', '').strip(),
        subtitle=request.form.get('subtitle', '').strip(),
        font_title=int(request.form.get('font_title', 64)),
        font_sub=int(request.form.get('font_sub', 36)),
        watermark=wm_path,
        wm_pos=request.form.get('wm_pos', 'bottom-right'),
        quality=int(request.form.get('quality', 90)),
    )
    if spec.preset not in PRESETS:
        return {'error': 'Unknown preset'}, 400

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            data = f.read()
            if not data:
                continue
            try:
                out = process_one(data, spec)
            except Exception as e:
                return {'error': f'{f.filename}: {e}'}, 400
            z.writestr(f'{slug(f.filename)}-{spec.preset}.jpg', out)

    if wm_path:
        os.remove(wm_path)
    buf.seek(0)
    return send_file(buf, mimetype='application/zip',
                     as_attachment=True,
                     download_name=f'thumbnails-{spec.preset}.zip')


if __name__ == '__main__':
    import os
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', 5002)), debug=False)
