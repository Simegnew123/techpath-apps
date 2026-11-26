# Table Grabber — Web Table → Excel Exporter

Chrome extension (Manifest V3) that extracts visible tables from any webpage
into `.xlsx` or `.csv`. Fully offline — nothing is uploaded.

## Load the extension (dev mode)
1. Open `chrome://extensions`
2. Enable **Developer mode** (top-right)
3. Click **Load unpacked** → select this folder (`04a-table-grabber`)
4. Click the icon on any page with a `<table>` and choose **Export .xlsx** or **.csv**

## Files
- `manifest.json` — MV3, activeTab + scripting permissions
- `content.js` — scans visible tables, extracts cell text
- `popup/popup.html|js|xlsx.js` — preview + export

Note: `xlsx.js` is a dependency-free XLSX writer (store-only ZIP, ~150 lines);
it was verified by round-tripping through Python openpyxl before shipping.

## Monetization
- Free with watermark · Pro removes watermark ($4.99 one-time)
- Chrome Web Store listing for wider reach
