"""Flashcard Genie web app.  Run: python app.py -> http://127.0.0.1:5005"""
from flask import Flask, jsonify, render_template, request, Response

from flashcards import parse_text, to_anki_tsv

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/parse', methods=['POST'])
def api_parse():
    text = request.form.get('text', '')
    f = request.files.get('pdf')
    if f and f.filename.lower().endswith('.pdf'):
        import fitz
        doc = fitz.open(stream=f.read(), filetype='pdf')
        text += '\n\n' + '\n'.join(p.get_text() for p in doc)
    if not text.strip():
        return jsonify({'error': 'Paste study material or upload a PDF.'}), 400
    cards = parse_text(text)
    if not cards:
        return jsonify({'error': 'Could not extract any cards. Use "term: definition" lines.'}), 400
    return jsonify({'cards': [{'front': c[0], 'back': c[1]} for c in cards]})


@app.route('/api/export', methods=['POST'])
def api_export():
    data = request.get_json(force=True)
    cards = [(c['front'], c['back']) for c in data.get('cards', [])]
    tags = data.get('tags', 'assistant')
    if not cards:
        return jsonify({'error': 'No cards to export.'}), 400
    tsv = to_anki_tsv(cards, tags)
    return Response(tsv, mimetype='text/tab-separated-values',
                    headers={'Content-Disposition': 'attachment; filename=cards.txt'})


if __name__ == '__main__':
    import os
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', 5005)), debug=False)
