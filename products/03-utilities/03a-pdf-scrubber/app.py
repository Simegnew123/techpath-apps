"""PDF Scrubber web app.  Run: python app.py -> http://127.0.0.1:5004"""
import io

from flask import Flask, jsonify, render_template, request, send_file

from scrubber import PATTERNS, redact, scan

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024


@app.route('/')
def index():
    return render_template('index.html', patterns=list(PATTERNS))


@app.route('/api/scan', methods=['POST'])
def api_scan():
    f = request.files.get('pdf')
    if not f or not f.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Upload a PDF file.'}), 400
    try:
        data = f.read()
        matches = scan(data, request.form.get('custom'))
        return jsonify({
            'matches': [{'page': m.page, 'pattern': m.pattern,
                         'text': m.text, 'count': m.count} for m in matches],
            'total': sum(m.count for m in matches),
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/redact', methods=['POST'])
def api_redact():
    f = request.files.get('pdf')
    if not f or not f.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Upload a PDF file.'}), 400
    try:
        data = f.read()
        selected = request.form.getlist('sel')
        custom = request.form.get('custom')
        out = redact(data, selected, custom)
        return send_file(io.BytesIO(out), mimetype='application/pdf',
                         as_attachment=True,
                         download_name=f'cleaned_{f.filename}')
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    import os
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', 5004)), debug=False)
