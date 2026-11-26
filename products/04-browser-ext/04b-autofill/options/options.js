// options.js — manage profiles & tokens in chrome.storage.local.
'use strict';

const $ = s => document.querySelector(s);

async function load() {
  const { profiles = {}, tokens = {} } = await chrome.storage.local.get(['profiles', 'tokens']);
  renderProfiles(profiles);
  renderTokens(tokens);
}

function renderProfiles(profiles) {
  const box = document.getElementById('profiles');
  box.innerHTML = '';
  Object.entries(profiles).forEach(([name, fields]) => {
    const entry = document.createElement('div'); entry.className = 'entry';
    entry.innerHTML = `<div class="head">Profile name</div>
                       <input class="pname" value="${esc(name)}">
                       <div class="head">Field values (one per line, format: fieldname = value)</div>
                       <textarea class="pfields">${esc(Object.entries(fields).map(([k, v]) => `${k} = ${v}`).join('\n'))}</textarea>
                       <button onclick="saveProfile(this)">Save</button>
                       <button class="gray" onclick="deleteProfile(this)">Delete</button>`;
    box.appendChild(entry);
  });
}

function renderTokens(tokens) {
  const box = document.getElementById('tokens');
  box.innerHTML = '';
  Object.entries(tokens).forEach(([name, value]) => {
    const entry = document.createElement('div'); entry.className = 'entry';
    entry.innerHTML = `<div class="head">Token name (without {{ }})</div>
                       <input class="tname" value="${esc(name)}">
                       <div class="head">Expanded value</div>
                       <input class="tvalue" value="${esc(value)}">
                       <button onclick="saveTokens()">Save all</button>`;
    box.appendChild(entry);
  });
}

function addProfile() {
  const box = document.getElementById('profiles');
  const entry = document.createElement('div'); entry.className = 'entry';
  entry.innerHTML = `<div class="head">Profile name</div>
                     <input class="pname" value="new profile">
                     <div class="head">Field values (one per line, format: fieldname = value)</div>
                     <textarea class="pfields"></textarea>
                     <button onclick="saveProfile(this)">Save</button>
                     <button class="gray" onclick="deleteProfile(this)">Delete</button>`;
  box.appendChild(entry);
}

async function saveProfile(btn) {
  const entry = btn.closest('.entry');
  const name = entry.querySelector('.pname').value.trim();
  if (!name) return alert('Profile name required');
  const fields = {};
  (entry.querySelector('.pfields').value || '').split('\n').forEach(line => {
    const eq = line.indexOf('=');
    if (eq > 0) fields[line.slice(0, eq).trim()] = line.slice(eq + 1).trim();
  });
  const { profiles = {} } = await chrome.storage.local.get('profiles');
  profiles[name] = fields;
  await chrome.storage.local.set({ profiles });
  renderProfiles(profiles);
}

async function deleteProfile(btn) {
  const entry = btn.closest('.entry');
  const name = entry.querySelector('.pname').value.trim();
  const { profiles = {} } = await chrome.storage.local.get('profiles');
  delete profiles[name];
  await chrome.storage.local.set({ profiles });
  renderProfiles(profiles);
}

function addToken() {
  const box = document.getElementById('tokens');
  const entry = document.createElement('div'); entry.className = 'entry';
  entry.innerHTML = `<div class="head">Token name</div>
                     <input class="tname" value="token">
                     <div class="head">Expanded value</div>
                     <input class="tvalue" value="">
                     <button onclick="saveTokens()">Save all</button>`;
  box.appendChild(entry);
}

async function saveTokens() {
  const tokens = {};
  document.querySelectorAll('#tokens .entry').forEach(e => {
    const name = e.querySelector('.tname').value.trim();
    if (name) tokens[name] = e.querySelector('.tvalue').value;
  });
  await chrome.storage.local.set({ tokens });
  renderTokens(tokens);
}

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

load();
