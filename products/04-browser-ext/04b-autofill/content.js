// content.js — field detection, profile fill, {{token}} expansion.
'use strict';

const FILLABLE = 'input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=file]), textarea, select';

function fieldKey(el) {
  // best-effort stable key: name > id > placeholder/label text
  return el.name || el.id || (el.getAttribute('placeholder') || (el.labels && el.labels[0] && el.labels[0].textContent.trim()) || '');
}

function setFieldValue(el, value) {
  const proto = el.tagName === 'SELECT'
    ? HTMLSelectElement.prototype
    : (HTMLInputElement.prototype || HTMLTextAreaElement.prototype);
  const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
  setter.call(el, value);
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.dispatchEvent(new Event('change', { bubbles: true }));
}

function collectFields() {
  return Array.from(document.querySelectorAll(FILLABLE))
    .filter(el => !el.disabled && !el.readOnly)
    .map(el => ({
      key: fieldKey(el),
      type: el.tagName.toLowerCase() + (el.type ? ':' + el.type : ''),
      value: el.value || '',
      visible: !!(el.getBoundingClientRect().width || el.getBoundingClientRect().height)
    }))
    .filter(f => f.key);
}

function fillProfile(profile) {
  let filled = 0;
  const entries = Object.entries(profile || {});
  if (!entries.length) return filled;
  document.querySelectorAll(FILLABLE).forEach(el => {
    const key = fieldKey(el);
    if (!key) return;
    for (const [k, v] of entries) {
      const match =
        (el.name && el.name.toLowerCase() === k.toLowerCase()) ||
        (el.id && el.id.toLowerCase() === k.toLowerCase()) ||
        String(key).toLowerCase() === k.toLowerCase();
      if (match) {
        setFieldValue(el, String(v ?? ''));
        filled++;
        break;
      }
    }
  });
  return filled;
}

function expandTemplate(el) {
  const text = el.value;
  const re = /\{\{\s*([^}]+?)\s*\}\}/g;
  chrome.storage.local.get({ tokens: {}, autoExpand: true }).then(({ tokens, autoExpand }) => {
    if (!autoExpand) return;
    let changed = false;
    const out = text.replace(re, (m, name) => {
      if (name in tokens) { changed = true; return tokens[name]; }
      return m;
    });
    if (changed && out !== text) {
      setFieldValue(el, out);
    }
  });
}

// expand on input/blur for template fields
document.addEventListener('input', (e) => {
  const t = e.target;
  if (t && (t.tagName === 'TEXTAREA' || (t.tagName === 'INPUT' && t.type === 'text'))) {
    expandTemplate(t);
  }
});

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg && msg.cmd === 'collect') sendResponse({ fields: collectFields() });
  else if (msg && msg.cmd === 'fill') sendResponse({ filled: fillProfile(msg.profile) });
});
