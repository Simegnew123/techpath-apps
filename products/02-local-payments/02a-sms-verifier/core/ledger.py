"""
ledger — SQLite store + Excel export of verified payments.
"""
from __future__ import annotations

import csv
import os
import sqlite3
import tempfile
from datetime import datetime
from typing import Optional, Sequence

from openpyxl import Workbook


class Ledger:
    def __init__(self, path: Optional[str] = None):
        self.path = path or os.path.join(tempfile.gettempdir(), 'smsledger.db')
        self.con = sqlite3.connect(self.path)
        self.con.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL, provider TEXT, direction TEXT,
                amount REAL, currency TEXT, counterparty TEXT,
                reference TEXT, matched_order TEXT, status TEXT
            )''')
        self.con.commit()

    def add(self, info, matched_order: str = '', status: str = 'ok'):
        self.con.execute(
            'INSERT INTO payments (ts, provider, direction, amount, currency, counterparty, reference, matched_order, status) '
            'VALUES (?,?,?,?,?,?,?,?,?)',
            (datetime.now().isoformat(timespec='seconds'), info.provider, info.direction,
             info.amount, info.currency, info.counterparty, info.reference,
             matched_order, status))
        self.con.commit()

    def all(self) -> Sequence[sqlite3.Row]:
        return self.con.execute('SELECT * FROM payments ORDER BY id DESC').fetchall()

    def export_csv(self, path: str):
        with open(path, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['#', 'Time', 'Provider', 'Direction', 'Amount', 'Currency',
                        'Counterparty', 'Reference', 'Order', 'Status'])
            for r in self.all():
                w.writerow(r)

    def export_excel(self, path: str):
        wb = Workbook()
        ws = wb.active
        ws.title = 'Daily Sales'
        ws.append(['#', 'Time', 'Provider', 'Direction', 'Amount', 'Currency',
                   'Counterparty', 'Reference', 'Order', 'Status'])
        for r in self.all():
            ws.append(list(r))
        # style header
        for cell in ws[1]:
            cell.font = cell.font.copy(bold=True)
        for col, w in zip('ABCDEFGHIJ', [6, 22, 12, 12, 12, 10, 22, 22, 16, 10]):
            ws.column_dimensions[col].width = w
        wb.save(path)
