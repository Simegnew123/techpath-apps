"""ReceiptGen web app.  Run: python app.py -> http://127.0.0.1:5003"""
import os
from datetime import date, timedelta

from flask import Flask, render_template, request, send_file

from invoice import build_pdf

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def api_generate():
    f = request.form
    try:
        items = []
        for desc, qty, price in zip(
                f.getlist('desc'), f.getlist('qty'), f.getlist('price')):
            if not desc.strip():
                continue
            items.append({'description': desc.strip(),
                          'qty': float(qty or 1), 'price': float(price or 0)})
        if not items:
            return {'error': 'Add at least one item.'}, 400

        doc_type = f.get('type', 'invoice')
        pdf = build_pdf(
            doc_type=doc_type,
            business={'name': f.get('biz_name', ''), 'address': f.get('biz_addr', ''),
                      'phone': f.get('biz_phone', ''), 'tin': f.get('biz_tin', '')},
            customer={'name': f.get('cust_name', ''), 'company': f.get('cust_company', ''),
                      'address': f.get('cust_addr', ''), 'date': f.get('date', ''),
                      'due': f.get('due', '')},
            items=items,
            lang=f.get('lang', 'en'),
            vat_rate=float(f.get('vat', 0.15)),
            currency=f.get('currency', 'ETB') or 'ETB',
            invoice_no=f.get('no', ''),
            notes=f.get('notes', ''))
        return send_file(
            __import__('io').BytesIO(pdf),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{doc_type}-{f.get('no') or 'draft'}.pdf")
    except Exception as e:
        return {'error': str(e)}, 400


@app.route('/today')
def today():
    return {'today': date.today().isoformat(),
            'due': (date.today() + timedelta(days=14)).isoformat()}


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    app.run(host='127.0.0.1', port=port, debug=False)
