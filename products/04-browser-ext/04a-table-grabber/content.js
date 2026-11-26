// content.js — scans visible tables and sends data back to the popup.
'use strict';

function visible(el) {
  if (!el) return false;
  const r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0 && window.getComputedStyle(el).visibility !== 'hidden';
}

function cellText(cell) {
  const t = (cell.innerText || cell.textContent || '').trim();
  return t.replace(/\s+/g, ' ');
}

function scrapeTable(table, index) {
  const rows = Array.from(table.querySelectorAll('tr'));
  const data = rows.map(r => Array.from(r.querySelectorAll('th,td')).map(cellText));
  // if the first row has <th> cells, treat as header
  return {
    index,
    header: rows.length ? rows[0].querySelectorAll('th').length > 0 : false,
    rows: data
  };
}

function scan() {
  const tables = Array.from(document.querySelectorAll('table'))
    .filter(visible)
    .map(scrapeTable)
    .filter(t => t.rows.length > 0 && t.rows[0].length > 0);
  return {
    url: location.href,
    title: document.title,
    tables
  };
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg && msg.cmd === 'scan') {
    sendResponse(scan());
  }
});
