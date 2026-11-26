"""
smscore — SMS / transfer receipt parsing for Ethiopian & East African mobile money.
Supports Telebirr, CBE (C-Birr), HelloCash, and MPesa-style messages.

Safe, offline, pure Python. No network access to user messages.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


def _norm(text: str) -> str:
    text = unicodedata.normalize('NFKD', text)
    text = text.replace('\u00a0', ' ').replace('\u2019', "'")
    return re.sub(r'\s+', ' ', text).strip()


# --------------------------------------------------------------- patterns --

NUM_AMOUNT = r'([\d,]+(?:\.\d{1,2})?)'
REF = r'[A-Za-z0-9]{6,}'

PROVIDERS = [
    {
        'name': 'Telebirr',
        'keywords': ['telebirr', 'telebir', 'telebr'],
        'credit': re.compile(
            rf'you have received\s+{NUM_AMOUNT}\s*etb.*?(?:from|by)\s+(.+?)\s*(?:on|at|ref|$)', re.I),
        'debit': re.compile(
            rf'you have (?:paid|transferred|sent)\s+{NUM_AMOUNT}\s*etb.*?(?:to|for)\s+(.+?)\s*(?:on|at|ref|$)', re.I),
        'ref': re.compile(rf'(?:ref(?:erence)?|txn|transaction)[:. ]*\s*({REF})', re.I),
        'date': re.compile(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?)', re.I),
        'dst': 'ETB',
    },
    {
        'name': 'CBE',
        'keywords': ['cbe birr', 'c-birr', 'cbebirr', 'birr'],
        'credit': re.compile(
            rf'(?:credited|received)(?:\s+with)?\s+{NUM_AMOUNT}\s*birr.*?(?:from|by)\s+(.+?)\s*(?:on|at|ref|txn|trans|no|$)', re.I),
        'debit': re.compile(
            rf'(?:debited|transferred|paid)(?:\s+with)?\s+{NUM_AMOUNT}\s*birr.*?(?:to|for)\s+(.+?)\s*(?:on|at|ref|txn|trans|no|$)', re.I),
        'ref': re.compile(rf'(?:ref(?:erence)?|txn|transaction|no)[:. ]*\s*({REF})', re.I),
        'date': re.compile(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?)', re.I),
        'dst': 'ETB',
    },
    {
        'name': 'HelloCash',
        'keywords': ['hellocash', 'hello cash'],
        'credit': re.compile(
            rf'you have received\s+{NUM_AMOUNT}\s*(?:etb|birr).*?(?:from|by)\s+(.+?)\s*(?:on|at|ref|$)', re.I),
        'debit': re.compile(
            rf'you have (?:paid|sent|transferred)\s+{NUM_AMOUNT}\s*(?:etb|birr).*?(?:to|for)\s+(.+?)\s*(?:on|at|ref|$)', re.I),
        'ref': re.compile(rf'(?:ref(?:erence)?|txn)[:. ]*\s*({REF})', re.I),
        'date': re.compile(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}(?:\s+\d{1,2}:\d{2})?)', re.I),
        'dst': 'ETB',
    },
    {
        'name': 'MPesa',
        'keywords': ['mpesa', 'm-pesa', 'pesa'],
        'credit': re.compile(
            rf'you have received\s+{NUM_AMOUNT}\s*(?:ksh|kes|tzs|etb).*?(?:from|by)\s+(.+?)\s*(?:on|at|ref|$)', re.I),
        'debit': re.compile(
            rf'you have (?:paid|sent|transferred)\s+{NUM_AMOUNT}\s*(?:ksh|kes|tzs|etb).*?(?:to|for)\s+(.+?)\s*(?:on|at|ref|$)', re.I),
        'ref': re.compile(rf'(?:ref(?:erence)?|txn|transaction)[:. ]*\s*({REF})', re.I),
        'date': re.compile(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}(?:\s+\d{1,2}:\d{2})?)', re.I),
        'dst': 'KSH',
    },
]


@dataclass
class SmsInfo:
    provider: Optional[str] = None
    direction: Optional[str] = None      # credit | debit
    amount: Optional[float] = None
    currency: Optional[str] = None
    counterparty: Optional[str] = None   # sender for credit, receiver for debit
    reference: Optional[str] = None
    date: Optional[str] = None
    raw: str = ''
    confidence: int = 0                  # 0..100
    missing: list = field(default_factory=list)


def parse_sms(text: str) -> SmsInfo:
    t = _norm(text)
    info = SmsInfo(raw=text)
    for p in PROVIDERS:
        if any(k in t.lower() for k in p['keywords']):
            info.provider = p['name']
            info.currency = p['dst']
            break
    if not info.provider:
        info.confidence = 0
        info.missing = ['provider', 'direction', 'amount', 'reference', 'date']
        return info

    m = p['credit'].search(t)
    if m:
        info.direction = 'credit'
        info.amount = _amt(m.group(1))
        info.counterparty = m.group(2).strip().rstrip('.,;:')
    else:
        m = p['debit'].search(t)
        if m:
            info.direction = 'debit'
            info.amount = _amt(m.group(1))
            info.counterparty = m.group(2).strip().rstrip('.,;:')

    m = p['ref'].search(t)
    if m:
        info.reference = m.group(1).strip()
    m = p['date'].search(t)
    if m:
        info.date = m.group(1).strip()

    score = 0
    for check in ('provider', 'direction', 'amount', 'reference', 'date'):
        if getattr(info, check):
            score += 20
    info.confidence = min(100, score)
    if info.confidence < 80:
        info.missing = [f for f in ('provider', 'direction', 'amount', 'reference', 'date')
                        if not getattr(info, f)]
    return info


def _amt(s: str) -> float:
    return float(s.replace(',', ''))


# ------------------------------------------------------------- verification --

def verify_transaction(sms_text: str, expected_amount: Optional[float] = None,
                       expected_reference: Optional[str] = None,
                       expected_counterparty: Optional[str] = None) -> dict:
    """Cross-check a receipt SMS against the order the customer claims to have paid.

    Returns {accepted, matched[], issues[], warnings[], sms}.
    """
    info = parse_sms(sms_text)
    matched, issues, warnings = [], [], []

    if info.direction != 'credit':
        issues.append('Message is not an incoming payment (credit).')
    if info.confidence < 80:
        issues.append(f'Could not fully parse the SMS (missing: {", ".join(info.missing)}). '
                      'This is a common pattern of FAKE receipts.')

    if expected_amount is not None:
        if info.amount is None:
            issues.append('No amount found in SMS to compare.')
        elif abs(info.amount - expected_amount) < 0.01:
            matched.append('amount')
        else:
            issues.append(f'Amount mismatch: SMS {info.amount} vs expected {expected_amount}.')

    if expected_reference:
        if info.reference is None:
            issues.append('No transaction reference found — cannot confirm against order.')
        elif info.reference.strip().upper() == expected_reference.strip().upper():
            matched.append('reference')
        else:
            issues.append(f'Reference mismatch: SMS {info.reference} vs expected {expected_reference}.')

    if expected_counterparty:
        cs = info.counterparty or ''
        if expected_counterparty.lower() in cs.lower() or cs.lower() in expected_counterparty.lower():
            matched.append('counterparty')
        else:
            warnings.append(f'Counterparty "{info.counterparty}" does not match "{expected_counterparty}".')

    if info.reference and info.direction == 'credit' and expected_amount is not None:
        warnings.append('SMS contains a transaction reference — customer could still send a '
                        'screenshot of a REAL payment to a different merchant. Hover the order '
                        'reference against your own ledger.')

    accepted = not issues and len(matched) >= 1
    return {'accepted': bool(accepted), 'matched': matched, 'issues': issues,
            'warnings': warnings, 'sms': info}
