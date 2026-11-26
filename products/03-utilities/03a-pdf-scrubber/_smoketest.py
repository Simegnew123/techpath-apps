from io import BytesIO
from app import app
from scrubber import build_demo_pdf

c = app.test_client()
print('GET / ->', c.get('/').status_code)

pdf = build_demo_pdf()
r = c.post('/api/scan', data={'pdf': (BytesIO(pdf), 'demo.pdf')}, content_type='multipart/form-data')
print('scan ->', r.status_code, r.get_json())

r = c.post('/api/scan', data={'pdf': (BytesIO(b'not a pdf'), 'x.txt')}, content_type='multipart/form-data')
print('bad ext ->', r.status_code)

r = c.post('/api/redact', data={'pdf': (BytesIO(pdf), 'demo.pdf'), 'sel': ['123-45-6789']}, content_type='multipart/form-data')
print('redact ->', r.status_code, r.headers.get('Content-Type'), len(r.data), 'bytes')
