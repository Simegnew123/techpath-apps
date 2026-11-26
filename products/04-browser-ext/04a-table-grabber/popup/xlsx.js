// xlsx.js — minimal offline .xlsx writer (ZIP store-only, no dependencies).
'use strict';

const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
    t[n] = c >>> 0;
  }
  return t;
})();

function crc32(buf) {
  let crc = 0xFFFFFFFF;
  for (let i = 0; i < buf.length; i++) crc = CRC_TABLE[(crc ^ buf[i]) & 0xFF] ^ (crc >>> 8);
  return (crc ^ 0xFFFFFFFF) >>> 0;
}

function utf8(str) {
  return new TextEncoder().encode(str);
}

function u16(n) { return new Uint8Array([n & 0xFF, (n >>> 8) & 0xFF]); }
function u32(n) { return new Uint8Array([n & 0xFF, (n >>> 8) & 0xFF, (n >>> 16) & 0xFF, (n >>> 24) & 0xFF]); }

function concat(arrays) {
  const total = arrays.reduce((s, a) => s + a.length, 0);
  const out = new Uint8Array(total);
  let off = 0;
  for (const a of arrays) { out.set(a, off); off += a.length; }
  return out;
}

function buildZip(entries) {
  // entries: {name, data: Uint8Array}
  const locals = [], centrals = [];
  let offset = 0;
  for (const { name, data } of entries) {
    const n = utf8(name);
    const crc = crc32(data);
    const local = concat([
      // signature(4) + version(2) + flags(2) + method(2) + time(2) + date(2)
      // + crc(4) + comp(4) + uncomp(4) + nameLen(2) + extraLen(2) = 30 bytes
      u32(0x04034B50), u16(20), u16(0x0800), u16(0),
      u16(0), u16(0), u32(crc), u32(data.length), u32(data.length),
      u16(n.length), u16(0), n, data
    ]);
    locals.push({ local, crc, n, size: data.length, offset });
    offset += local.length;
  }
  let centralOffset = offset;
  for (const { local, crc, n, size, offset: lOff } of locals) {
    // signature(4) + made(2) + needed(2) + flags(2) + method(2) + time(2) + date(2)
    // + crc(4) + comp(4) + uncomp(4) + nameLen(2) + extra(2) + comment(2)
    // + disk(2) + internal(2) + external(4) + offset(4) = 46 bytes before name
    centrals.push(concat([
      u32(0x02014B50), u16(20), u16(20), u16(0x0800), u16(0),
      u16(0), u16(0), u32(crc), u32(size), u32(size),
      u16(n.length), u16(0), u16(0), u16(0), u16(0), u32(0), u32(lOff), n
    ]));
  }
  const central = concat(centrals.map(c => c));
  const eocd = concat([
    u32(0x06054B50), u16(0), u16(0), u16(entries.length), u16(entries.length),
    u32(central.length), u32(centralOffset), u16(0)
  ]);
  return concat([...locals.map(l => l.local), central, eocd]);
}

function escXml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/\u0000/g, '');
}

function colName(i) {
  let s = '';
  do { s = String.fromCharCode(65 + (i % 26)) + s; i = Math.floor(i / 26) - 1; } while (i >= 0);
  return s;
}

function sheetXml(rows) {
  let xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    + '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    + '<sheetData>';
  rows.forEach((row, ri) => {
    xml += `<row r="${ri + 1}">`;
    row.forEach((val, ci) => {
      const ref = `${colName(ci)}${ri + 1}`;
      if (val === undefined || val === null || val === '') return;
      const num = typeof val === 'number' || (typeof val === 'string' && val.trim() !== '' && isFinite(val) && !/^[0-9]+[a-zA-Z]/.test(val) && /^-?[\d.]+$/.test(val.trim()));
      if (num && typeof val === 'number') {
        xml += `<c r="${ref}" t="n"><v>${val}</v></c>`;
      } else if (num && typeof val === 'string') {
        xml += `<c r="${ref}" t="n"><v>${parseFloat(val)}</v></c>`;
      } else {
        xml += `<c r="${ref}" t="inlineStr"><is><t xml:space="preserve">${escXml(String(val))}</t></is></c>`;
      }
    });
    xml += '</row>';
  });
  return xml + '</sheetData></worksheet>';
}

function exportXlsx(rows, sheetName = 'Sheet1') {
  const files = {
    '[Content_Types].xml':
      '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      + '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      + '<Default Extension="xml" ContentType="application/xml"/>'
      + '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
      + '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
    '_rels/.rels':
      '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
      + '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
    'xl/workbook.xml':
      '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      + '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
      + `<sheets><sheet name="${escXml(sheetName)}" sheetId="1" r:id="rId1"/></sheets></workbook>`,
    'xl/_rels/workbook.xml.rels':
      '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
      + '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
    'xl/worksheets/sheet1.xml': sheetXml(rows)
  };
  const zip = buildZip(Object.entries(files).map(([name, content]) => ({ name, data: utf8(content) })));
  return new Blob([zip], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
}

function exportCsv(rows) {
  const lines = rows.map(row =>
    row.map(v => {
      const s = String(v ?? '');
      return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    }).join(',')
  ).join('\r\n');
  // BOM so Excel opens UTF-8 correctly
  return new Blob(['\uFEFF' + lines], { type: 'text/csv;charset=utf-8' });
}
