"""
Demo: run parsing + verification against realistic Ethiopian mobile-money SMS.
    python core/demo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from parser import parse_sms, verify_transaction
from ledger import Ledger

SAMPLES = [
    "Telebirr: You have received 250.00 ETB from Abebe Kebede on 12/03/2025 at 14:22. "
    "Ref: TRX9F2K1M.",                          # legit Telebirr credit
    "Telebirr: You have received 500 ETB by Sara Tesfaye Ref: 8HJ2K9LQ on 05/11/2025 at 09:01.",
    "CBE Birr: Your account has been credited with 1,200.00 Birr from Bekele Haile. "
    "Txn: CB8372HJK1. 12/03/2025 10:15.",
    "HelloCash: You have received 75.00 ETB from Meseret Ayele. Ref: HC88321.",
    "Congratulations! You have received 10000 ETB from Lottery. Send 100 ETB fee to "
    "+2519112233445 to claim your prize!",     # fake/scam
    "M-Pesa: You have received 2,000.00 KSH from John Kamau. Ref: MJK7D2L0.",        # Kenya
]


def main():
    import sys
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if os.path.exists('demo_ledger.db'):
        os.remove('demo_ledger.db')
    led = Ledger('demo_ledger.db')
    print('=' * 72)
    print('PARSING')
    print('=' * 72)
    for s in SAMPLES:
        info = parse_sms(s)
        print(f"[{info.provider or '?':9}] {info.direction or '?':6} "
              f"{info.amount or 0:>10} {info.currency or ''}  ref={info.reference}  "
              f"from={info.counterparty or '?'}  conf={info.confidence}")
        if info.missing:
            print('      missing ->', ', '.join(info.missing))

    print('=' * 72)
    print('VERIFICATION  (customer claims: 250 ETB, ref TRX9F2K1M)')
    print('=' * 72)
    for s in SAMPLES:
        r = verify_transaction(s, expected_amount=250.0, expected_reference='TRX9F2K1M')
        status = 'ACCEPT ✓' if r['accepted'] else 'REJECT ✗'
        print(f"{status:9} matched={r['matched']}")
        for i in r['issues']:
            print('         issue:', i)
        for w in r['warnings']:
            print('         warn :', w)

    print('=' * 72)
    print('LEDGER EXPORT')
    print('=' * 72)
    for s in SAMPLES[:4]:
        led.add(parse_sms(s), matched_order='ORD-0412')
    csv_path = 'demo_ledger.csv'
    xlsx_path = 'demo_ledger.xlsx'
    led.export_csv(csv_path)
    led.export_excel(xlsx_path)
    print('wrote', csv_path, 'and', xlsx_path)
    for row in led.all():
        print(row)


if __name__ == '__main__':
    main()
