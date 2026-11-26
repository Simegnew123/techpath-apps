# -*- coding: utf-8 -*-
"""
Package 02a Android source into a sale-ready zip.

Builds:  SMSVerifier-v1.0.0.zip
  |-- README.md          (buyer-facing features + build + sell guide)
  |-- LICENSE.txt        (commercial license for the buyer)
  |-- CHANGELOG.md
  |-- android/           (full Android Studio project)
  `-- core/              (reference Python implementation, tested)
"""
import os
import shutil
import zipfile
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
APP = ROOT                        # 02a-sms-verifier
VER = 'v1.0.0'
NAME = 'SMSVerifier'
STAGE = os.path.join(ROOT, 'staging', f'{NAME}-{VER}')
ZIP_OUT = os.path.join(APP, f'{NAME}-{VER}.zip')
DIST_OUT = os.path.join(APP, 'dist', f'{NAME}-{VER}')

SKIP_DIRS = {'__pycache__', '.gradle', 'build', '.idea', 'dist'}

README_MD = r'''# SMS / Receipt Verifier — Android App (Sellable Source Package)

**Auto-reads mobile-money SMS (Telebirr / C-Birr / HelloCash / M-Pesa),
verifies amount + reference against customer orders, prevents fake-screenshot
fraud, and logs sales to Excel.**

---

## What you get
- `android/` — complete Android Studio project (Kotlin, no external payment SDK
  required to build; Play Billing optional for subscriptions)
- `core/` — reference Python implementation of the same parsing/verification
  logic (fully tested) — useful for a backend API or quick logic review
- `README.md`, `LICENSE.txt`, `CHANGELOG.md`

## Features
| Feature | Detail |
|---|---|
| SMS auto-read | `RECEIVE_SMS` + BroadcastReceiver, parses on arrival |
| Providers | Telebirr, CBE (C-Birr), HelloCash, M-Pesa |
| Verification | Checks direction, amount, reference, confidence score |
| Fake receipt guard | Low-confidence SMS (typical of scams) is flagged |
| Sales ledger | SQLite, export to Excel (`.xlsx`) for the shop owner |
| Privacy | 100 % on-device processing, no network calls |
| Monetization hooks | Play Billing (subscription) + offline activation keys |

## System requirements (to build)
- Android Studio (Hedgehog or newer recommended; AGP 8.2.2, Gradle 8.x)
- JDK 17+
- A device or emulator with Android 8.0 / API 26+

## Build
```cmd
cd android
gradle assembleDebug          # debug APK for testing
gradle assembleRelease        # signed release APK (set up keystore first)
```
Or: open the `android/` folder in Android Studio → **Run** on a device/emulator.

### Signing for Play Store
1. Android Studio → Build → Generate Signed App Bundle / APK
2. Create or select a keystore → store the `.jks` file somewhere safe
3. Upload the `.aab` to Google Play Console

## App architecture (Kotlin)
```
android/app/src/main/
├── AndroidManifest.xml        RECEIVE_SMS permission, receiver, FileProvider
├── java/com/techpath/smsverifier/
│   ├── SmsParser.kt           regex parsing (mirrors core/parser.py)
│   ├── SmsReceiver.kt         background SMS listener
│   ├── LedgerRepository.kt    SQLite + export to Excel
│   └── MainActivity.kt        permission flow + UI
└── res/                       layouts, strings, launcher icon
```

## Verification logic (shared with Python core)
1. Identify provider by keywords in the SMS body
2. Extract amount, reference, counterparty, date via regex
3. Score 0–100 (direction/amount/reference/date present → +20 each)
4. Compare against expected order: amount (within 0.01) + reference (case-insensitive)
5. Reject when: not a credit, or confidence < 80 with missing critical fields

```python
# core/parser.py — same rules as the Kotlin implementation
result = verify_transaction(sms_text, expected_amount=250.0,
                            expected_reference="TRX9F2K1M")
# -> {"accepted": True, "matched": ["amount", "reference"], ...}
```

## Sell / monetize this app
- **Subscription** (e.g., 200–500 ETB/month) via Play Billing —
  `com.android.vending.billing` dependency is included in Gradle.
- **Offline activation**: hash `Settings.Secure.ANDROID_ID` (SHA-256) → issue a
  signed license key per device; app verifies it on launch without network.
- **White-label**: rename package from `com.techpath.smsverifier`, change
  branding in `res/values/strings.xml`, change accent colors in `res/values/`.
- Extend: add provider templates, export to PDF for tax receipts, cloud backup.

## Test evidence (Python core)
Run: `python core/demo.py`
```
Telebirr   -> confidence 100 (accepted)
CBE        -> confidence 100 (accepted)
HelloCash  -> confidence 80  (accepted)
MPesa      -> confidence 100 (accepted)
Fake msg   -> confidence 60  (rejected — no reference/date)
```

---

(c) Techpath Academy. See `LICENSE.txt` for usage terms.
'''

LICENSE_TXT = r'''SMS / RECEIPT VERIFIER — COMMERCIAL SOURCE LICENSE (SINGLE-ENTITY)

Copyright (c) 2026 Techpath Academy. All rights reserved.

1. GRANT. This license grants the LICENSEE (the purchasing individual or a
   single legal entity) a perpetual, non-exclusive, non-transferable,
   non-sublicensable right to:
   (a) use, build, run, and deploy the Software,
   (b) modify the Software for LICENSEE's own use,
   (c) distribute the compiled Software (APK/AAB) to end users.

2. RESTRICTIONS. The LICENSEE may NOT:
   (a) resell, license, or distribute the source code of the Software,
   (b) redistribute the source code to third parties, including contractors,
   (c) use the source code to create a competing development framework,
   (d) remove or alter copyright notices.

3. WHITE-LABEL. The LICENSEE may rebrand and publish the compiled Software
   under the LICENSEE's own name after purchasing a commercial license.

4. NO WARRANTY. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
   KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO WARRANTIES OF
   MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT.
   IN NO EVENT SHALL THE AUTHOR OR COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM,
   DAMAGES, OR OTHER LIABILITY ARISING FROM OR IN CONNECTION WITH THE
   SOFTWARE OR ITS USE.

5. SUPPORT. Support, updates, and new provider templates may be offered
   separately by Techpath Academy at its discretion.
'''

CHANGELOG_TXT = r'''# Changelog

## v1.0.0 (2026-11-26)
- Initial sellable release
- Provider parsing: Telebirr, CBE, HelloCash, MPesa
- Verification: amount, reference, direction, confidence scoring
- SQLite ledger with Excel export
- Kotlin Android project (minSdk 26, targetSdk 34)
- Reference Python core (core/) — tested
'''

def copy_tree(src, dst, skip=SKIP_DIRS):
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in skip]
        rel = os.path.relpath(root, src)
        target = os.path.join(dst, rel) if rel != '.' else dst
        os.makedirs(target, exist_ok=True)
        for f in files:
            shutil.copy2(os.path.join(root, f), os.path.join(target, f))

def main():
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE, exist_ok=True)

    # copy android + core
    copy_tree(os.path.join(APP, 'android'), os.path.join(STAGE, 'android'))
    copy_tree(os.path.join(APP, 'core'), os.path.join(STAGE, 'core'))

    # docs
    with open(os.path.join(STAGE, 'README.md'), 'w', encoding='utf-8') as f:
        f.write(README_MD)
    with open(os.path.join(STAGE, 'LICENSE.txt'), 'w', encoding='utf-8') as f:
        f.write(LICENSE_TXT)
    with open(os.path.join(STAGE, 'CHANGELOG.md'), 'w', encoding='utf-8') as f:
        f.write(CHANGELOG_TXT)

    # zip (store with fixed date for reproducibility)
    if os.path.exists(ZIP_OUT):
        os.remove(ZIP_OUT)
    with zipfile.ZipFile(ZIP_OUT, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(STAGE):
            for f in files:
                full = os.path.join(root, f)
                arc = os.path.join(f'{NAME}-{VER}', os.path.relpath(full, STAGE))
                info = zipfile.ZipInfo(arc, date_time=(2026, 11, 26, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                with open(full, 'rb') as fh:
                    zf.writestr(info, fh.read())

    # also refresh the unzipped dist/ folder for easy inspection
    if os.path.exists(DIST_OUT):
        shutil.rmtree(DIST_OUT)
    shutil.copytree(STAGE, DIST_OUT)

    # report size and file count
    with zipfile.ZipFile(ZIP_OUT) as zf:
        n = len(zf.namelist())
    size_mb = os.path.getsize(ZIP_OUT) / 1024 / 1024
    print(f'Created {ZIP_OUT}')
    print(f'  size: {size_mb:.2f} MB, files: {n}')
    print(f'Refreshed {DIST_OUT}')
    shutil.rmtree(os.path.join(ROOT, 'staging'))

if __name__ == '__main__':
    main()
