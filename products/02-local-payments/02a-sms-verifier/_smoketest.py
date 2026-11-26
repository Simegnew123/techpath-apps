"""02a smoker — quick regression for parser/verify."""
import sys
sys.path.insert(0, 'core')
from parser import parse_sms, verify_transaction

SAMPLES = [
    ('Telebirr', 'Telebr: You have received 250.00 ETB from Abebe Kebede on 03/12/2025 at 14:22. Ref: TRX9F2K1M.'),
    ('CBE', 'CBE Birr: Your account has been credited with 1,200.00 Birr from Bekele Haile. Txn: CB8372HJK1. 03/12/2025 10:15.'),
    ('HelloCash', 'HelloCash: You have received 75.00 ETB from Meseret Ayele. Ref: HC88321.'),
    ('MPesa', 'MPesa: You have received 500.00 KSh from John Kamau on 03/12/2025 at 09:00. Ref: MPX889900.'),
    ('FAKE', 'Congratulations! You have received 10000 ETB from Telebirr. Send 100 ETB fee to +25191134455 to claim your prize!'),
]

for name, text in SAMPLES:
    r = parse_sms(text)
    print(f'{name}: provider={r.provider} dir={r.direction} amt={r.amount} ref={r.reference} conf={r.confidence}')

ok = verify_transaction(SAMPLES[0][1], expected_amount=250.0, expected_reference='TRX9F2K1M')
print('verify genuine:', ok['accepted'], ok['matched'])
bad = verify_transaction(SAMPLES[4][1], expected_amount=250.0)
print('verify fake:', bad['accepted'], bad['issues'][:1])
assert ok['accepted'] is True
assert bad['accepted'] is False
print('SMOKE OK')
