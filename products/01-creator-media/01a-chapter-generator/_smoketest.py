from app import app
import json

c = app.test_client()
r = c.get('/')
print('GET / ->', r.status_code)

r = c.post('/api/generate', data={
    'title': 'Test',
    'transcript': '00:00 Intro hi\n00:10 Second part here\n00:20 Third part here'
})
print('POST ->', r.status_code)
d = json.loads(r.data)
print('chapters:', [(x['title'], x['start']) for x in d['chapters']])
print('tags:', d['tags'][:5])

r = c.post('/api/generate', data={'transcript': 'no timestamps here'})
print('bad POST ->', r.status_code, r.get_json()['error'][:50])
