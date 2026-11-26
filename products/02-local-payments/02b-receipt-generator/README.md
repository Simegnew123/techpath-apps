# ReceiptGen — Invoice / Quote / Receipt (Amharic + English)

Local web tool for small shops, clinics, repair shops: generate branded PDF
invoices/receipts/quotes in English or Amharic and share via Telegram/WhatsApp.

## Run
```cmd
pip install flask reportlab pymupdf
python app.py        # -> http://127.0.0.1:5003
```

## Features
- EN ⇄ AM toggle (Amharic via Windows Ebrima font — ships with Windows 10)
- Invoice / quote / receipt types, TIN added for Ethiopian invoices
- VAT 0–15%, currency, customer details, notes
- Clean two-tone table layout, brand-green header

## Monetization
- Wrap as Android app (WebView) or desktop exe
- Subscription: 200–500 ETB/month per shop
- Pro: encrypted PDF, custom logo upload, batch numbering
