from io import BytesIO
from app import app
from flashcards import parse_text, to_anki_tsv

c = app.test_client()
print('GET / ->', c.get('/').status_code)

r = c.post('/api/parse', data={'text': 'Photosynthesis: plants convert sunlight to glucose.\nTCP vs UDP: reliable vs fast.\nEthiopia: Horn of Africa country.'})
print('parse ->', r.status_code, [x['front'] for x in r.get_json()['cards']])

# fallback para splitting
r = c.post('/api/parse', data={'text': 'The mitochondria is the powerhouse of the cell and produces ATP through cellular respiration. This process is critical for energy production in nearly all eukaryotic organisms.'})
print('para fallback ->', r.status_code, r.get_json()['cards'][0]['front'][:40])

# empty
r = c.post('/api/parse', data={'text': ''})
print('empty ->', r.status_code, r.get_json())

# export
r = c.post('/api/export', json={'cards': [{'front': 'A', 'back': 'B'}]})
print('export ->', r.status_code, repr(r.get_data(as_text=True)))
