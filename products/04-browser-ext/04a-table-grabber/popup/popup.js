// popup.js — talks to content script, previews, exports.
'use strict';

const $ = s => document.querySelector(s);
let data = { tables: [] };
let selected = 0;

function download(blob, name) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

async function load() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab || !tab.id) return;
  $('#page').textContent = tab.url || '';
  try {
    const res = await chrome.tabs.sendMessage(tab.id, { cmd: 'scan' });
    if (!res) throw new Error('no response');
    data = res;
    renderTableSelect();
  } catch (e) {
    // content script may not be injected (e.g. chrome:// pages)
    try {
      await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['content.js'] });
      const res = await chrome.tabs.sendMessage(tab.id, { cmd: 'scan' });
      data = res || data;
      renderTableSelect();
    } catch (e2) {
      showError('Cannot run on this page (chrome://, web store…). Try a normal website.');
    }
  }
}

function renderTableSelect() {
  const sel = $('#tables');
  sel.innerHTML = '';
  data.tables.forEach((t, i) => {
    const opt = document.createElement('option');
    opt.value = i;
    opt.textContent = `Table ${i + 1} — ${t.rows.length} rows × ${t.rows[0] ? t.rows[0].length : 0} cols`;
    sel.appendChild(opt);
  });
  if (!data.tables.length) {
    $('#preview').innerHTML = '<span style="color:var(--dim)">No visible tables found on this page.</span>';
    $('#xlsx').disabled = $('#csv').disabled = true;
    return;
  }
  $('#xlsx').disabled = $('#csv').disabled = false;
  sel.onchange = () => { selected = +sel.value; renderPreview(); };
  renderPreview();
}

function renderPreview() {
  const t = data.tables[selected];
  const rows = t.rows.slice(0, 6);
  const depth = Math.min(5, t.rows[0] ? t.rows[0].length : 0);
  let html = '<table><tr>';
  for (let c = 0; c < depth; c++) html += `<th>${escapeHtml(rows[0][c] || `col${c + 1}`)}</th>`;
  html += '</tr>';
  for (let r = 1; r < rows.length; r++) {
    html += '<tr>';
    for (let c = 0; c < depth; c++) html += `<td>${escapeHtml(rows[r][c] || '')}</td>`;
    html += '</tr>';
  }
  $('#preview').innerHTML = html;
}

$('#xlsx').onclick = () => {
  const t = data.tables[selected];
  download(exportXlsx(t.rows), `table${selected + 1}_${Date.now()}.xlsx`);
};
$('#csv').onclick = () => {
  const t = data.tables[selected];
  download(exportCsv(t.rows), `table${selected + 1}_${Date.now()}.csv`);
};

function escapeHtml(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function showError(m) {
  const e = $('#err');
  e.textContent = m;
  e.style.display = 'block';
}

load();
