# SMS / Receipt Verifier — Android app

Auto-reads mobile-money SMS (Telebirr / C-Birr / HelloCash / M-Pesa), verifies
amount + reference against customer orders, prevents fake-screenshot fraud, and
logs sales to Excel.

## Status
- **Core logic (parsing + verification):** ✅ implemented & tested on this machine
  — `python core/demo.py`
- **Android app:** ✅ full source in `app/` — **build it on a machine with Android
  Studio** (SDK not installed here).

## Build (on a machine with Android Studio)

```cmd
cd android
gradle assembleDebug          # or open in Android Studio, run on device/emulator
```

- Release build: `gradle assembleRelease` → sign with your Play Store key.

## Monetization
- Subscription (e.g., 200–500 ETB/month) via Play Billing (`com.android.vending.billing`).
- Activation key: generate per-device SHA-256 of `Settings.Secure.ANDROID_ID`,
  verify against a signed offline license file.
