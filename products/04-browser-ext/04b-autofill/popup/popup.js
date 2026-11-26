// popup.js
'use strict';

const $ = s => document.querySelector(s);
let currentFields = [];

function status(msg) {
  const el = $('#status');
  el.textContent = msg;
  el.style.display = 'block';
}

async function sendToTab(msg) {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab || !tab.id) throw new Error('no tab');
  try {
    return await chrome.tabs.sendMessage(tab.id, msg);
  } catch (e) {
    await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['content.js'] });
    return await chrome.tabs.sendMessage(tab.id, msg);
  }
}

async function loadProfiles() {
  const { profiles = {} } = await chrome.storage.local.get('profiles');
  const sel = $('#profile');
  sel.innerHTML = '';
  const names = Object.keys(profiles);
  if (!names.length) {
    const opt = document.createElement('option');
    opt.textContent = '— no profiles yet —';
    sel.appendChild(opt);
  } else {
    names.forEach(n => {
      const opt = document.createElement('option');
      opt.value = n;
      opt.textContent = n;
      sel.appendChild(opt);
    });
  }
}

$('#fill').onclick = async () => {
  const name = $('#profile').value;
  if (!name) return status('Pick a profile first.');
  const { profiles = {} } = await chrome.storage.local.get('profiles');
  const profile = profiles[name] || {};
  try {
    const res = await sendToTab({ cmd: 'fill', profile });
    status(`Filled ${res.filled} field(s) with "${name}".`);
  } catch (e) {
    status('Cannot run on this page.');
  }
};

$('#learn').onclick = async () => {
  try {
    const res = await sendToTab({ cmd: 'collect' });
    currentFields = res.fields || [];
    const box = $('#fields');
    box.innerHTML = '';
    currentFields.filter(f => f.visible).forEach(f => {
      const row = document.createElement('div'); row.className = 'f';
      row.innerHTML = `<span class="k" title="${esc(f.key)}">${esc(f.key)}</span>
                       <input class="val" placeholder="${esc(f.type)}" value="${esc(f.value || '')}">`;
      box.appendChild(row);
    });
    box.style.display = currentFields.length ? 'block' : 'none';
    status(currentFields.length ? `${currentFields.length} field(s) found. Edit values, then Save.` : 'No fillable fields on this page.');
  } catch (e) {
    status('Cannot run on this page.');
  }
};

$('#save').onclick = async () => {
  const name = prompt('Profile name:', 'default');
  if (!name) return;
  const profile = {};
  document.querySelectorAll('#fields .f').forEach(row => {
    const key = row.querySelector('.k').textContent;
    const val = row.querySelector('.val').value;
    if (key) profile[key] = val;
  });
  if (!Object.keys(profile).length) {
    // fallback: capture current values from the page directly
    try {
      const res = await sendToTab({ cmd: 'collect' });
      (res.fields || []).forEach(f => { if (f.key) profile[f.key] = f.value; });
    } catch (e) { /* ignore */ }
  }
  const { profiles = {} } = await chrome.storage.local.get('profiles');
  profiles[name] = profile;
  await chrome.storage.local.set({ profiles });
  status(`Saved "${name}" (${Object.keys(profile).length} fields).`);
  loadProfiles();
};

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

loadProfiles();
