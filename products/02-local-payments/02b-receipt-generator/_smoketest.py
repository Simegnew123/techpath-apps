from app import app
import fitz  # pymupdf

c = app.test_client()
r = c.get('/today')
print('today:', r.get_json())

data = {
    'type': 'invoice', 'no': 'INV-0007',
    'biz_name': 'Techpath Academy', 'biz_phone': '+251911234567',
    'biz_tin': 'TIN-99821', 'biz_addr': 'Bole, Addis Ababa',
    'cust_name': 'Simegnew A.', 'cust_company': 'Test Co', 'cust_addr': 'CMC',
    'date': '2026-11-26', 'due': '2026-12-10',
    'lang': 'en', 'vat': '0.15', 'currency': 'ETB', 'notes': 'Payment via Telebirr',
    'desc': ['Python course', 'Mentoring'], 'qty': ['1', '2'], 'price': ['1500', '400'],
}
r = c.post('/api/generate', data=data)
print('EN POST ->', r.status_code, r.headers.get('Content-Type'))
if r.status_code == 200:
    doc = fitz.open(stream=r.data, filetype='pdf')
    print('EN pdf pages:', len(doc), 'text sample:', doc[0].get_text()[:80].replace('\n', ' | '))

data['lang'] = 'am'
data['biz_name'] = 'ቴክፓዝ አካዳሚ'
data['cust_name'] = 'ስመኝው'
data['desc'] = ['የፓይተን ኮርስ', 'ሜንቶሪንግ']
r = c.post('/api/generate', data=data)
print('AM POST ->', r.status_code)
if r.status_code == 200:
    doc = fitz.open(stream=r.data, filetype='pdf')
    print('AM pdf pages:', len(doc), 'text sample:', doc[0].get_text()[:80].replace('\n', ' | '))

r = c.post('/api/generate', data={'type': 'invoice', 'biz_name': 'x'})
print('empty items ->', r.status_code, r.get_json())
