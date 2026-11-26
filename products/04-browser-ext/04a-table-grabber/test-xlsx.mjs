// test-xlsx.mjs — verify xlsx.js output can be parsed by openpyxl (via node write + python check)
import { readFileSync, writeFileSync } from 'fs';
import vm from 'vm';

const code = readFileSync('popup/xlsx.js', 'utf8');
vm.runInThisContext(code);

const rows = [
  ['Name', 'Qty', 'Price', 'Note'],
  ['Coffee', 2, 45.5, 'hot'],
  ['Tea', 1, 0, 'በጣም ጥሩ'],   // unicode
];
const blob = exportXlsx(rows, 'Sales');
const buf = Buffer.from(await blob.arrayBuffer());
writeFileSync('_test_out.xlsx', buf);
console.log('wrote _test_out.xlsx', buf.length, 'bytes');

const csv = exportCsv(rows);
writeFileSync('_test_out.csv', Buffer.from(await csv.arrayBuffer()));
console.log('wrote _test_out.csv, sample:', await csv.text());
