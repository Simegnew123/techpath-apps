"""ChapterGen web app.  Run:  python app.py  ->  http://127.0.0.1:5001"""
import io
import os
import re

from flask import Flask, render_template, request, jsonify

from generator import generate, parse_subtitles

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200 MB


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def api_generate():
    title = (request.form.get('title') or 'Untitled video').strip()
    transcript = request.form.get('transcript') or ''

    if 'file' in request.files and request.files['file'].filename:
        f = request.files['file']
        raw = f.read()
        name = f.filename.lower()
        try:
            if name.endswith(('.srt', '.vtt', '.txt')):
                transcript = raw.decode('utf-8', errors='replace')
            else:
                # audio/video -> optional Whisper transcription
                return jsonify({
                    'error':
                    'Audio/video transcription requires OpenAI Whisper. '
                    'Install it with:  pip install openai-whisper\n'
                    'Then retry. (SRT/VTT/TXT files work without Whisper.)'
                }), 400
        except Exception as e:                       # pragma: no cover
            return jsonify({'error': f'File read failed: {e}'}), 400

    if not transcript.strip():
        return jsonify({'error': 'Paste a transcript or upload a file.'}), 400
    if not any(b.get('timed') for b in parse_subtitles(transcript)):
        return jsonify({
            'error': 'No timestamps found. Use [mm:ss] markers, a "mm:ss text" '
                     'list, or an SRT/VTT file.'
        }), 400

    try:
        return jsonify(generate(title, transcript))
    except Exception as e:                            # pragma: no cover
        return jsonify({'error': str(e)}), 500


# --------------------------------------------------- audio/video transcription
def _whisper_transcribe(path: str) -> str:
    import whisper                       # optional heavy dependency
    model = whisper.load_model('base')
    result = model.transcribe(path)
    return result['text']


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='127.0.0.1', port=port, debug=False)
