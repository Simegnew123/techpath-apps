# AutoFill — Form Filler & Template Expander

Chrome extension (Manifest V3) that fills forms from saved profiles and
expands `{{token}}` snippets inside textareas. All data lives in
`chrome.storage.local` — never synced to a server.

## Load the extension (dev mode)
1. Open `chrome://extensions`
2. Enable **Developer mode** (top-right)
3. Click **Load unpacked** → select this folder (`04b-autofill`)
4. Click the icon on a form page:
   - **Learning.** → profiles dropdown
   - **Fill current page.** applies the selected profile by matching
     field name/id/placeholder (case-insensitive)
5. While typing in a textarea, `{{firstName}} {{lastName}}` expands
   automatically from the tokens table (Settings page)

## Files
- `manifest.json` — MV3, storage + activeTab + scripting permissions
- `content.js` — field detection, profile fill, token expansion
- `popup/` — quick fill, learn, save profile
- `options/` — manage profiles and tokens

## Monetization
- Free: 3 profiles · Pro: unlimited profiles + template library ($3.99/yr)
- Team/agency tier for customer-service teams (support ticket templates)
