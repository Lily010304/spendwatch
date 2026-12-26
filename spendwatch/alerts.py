"""Unusual-transaction alerts. A transaction is a dict: ts (datetime), amount, category, country, merchant.

Each rule returns a plain-language reason; a transaction is flagged when at least one fires.
"""
import statistics
from datetime import timedelta

def _mad(vals):
    m = statistics.median(vals); return m, statistics.median(abs(v - m) for v in vals) * 1.4826

def check(history, tx, window_min=10, burst=4, k=6.0, min_hist=8):
    """history: this customer's earlier transactions (oldest first). Returns a list of reasons."""
    why = []
    same = [h["amount"] for h in history if h["category"] == tx["category"]]
    if len(same) >= min_hist:
        med, mad = _mad(same); mad = max(mad, 0.1 * med, 1e-6)
        if tx["amount"] > med + k * mad:
            why.append(f"amount {tx['amount']:.2f} is far above the usual {tx['category']} spend (typical {med:.2f})")
    if history and tx["country"] not in {h["country"] for h in history}:
        why.append(f"first transaction ever in {tx['country']}")
    recent = [h for h in history if tx["ts"] - h["ts"] <= timedelta(minutes=window_min)]
    if len(recent) + 1 >= burst:
        why.append(f"{len(recent) + 1} transactions within {window_min} minutes")
    night = lambda h: 1 <= h["ts"].hour < 5
    if night(tx) and len(history) >= 20 and not any(night(h) for h in history):
        why.append("night-time spend, and this customer has never spent between 01:00 and 05:00")
    return why
