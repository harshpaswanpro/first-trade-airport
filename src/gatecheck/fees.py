"""Say in plain words why a balance is negative. The prototype uses the same sums."""
from __future__ import annotations


def with_gst(amount: float, gst: float) -> float:
    return round(amount * (1 + gst), 2)


def explain(entries: list[dict]) -> dict:
    """entries: [{day, what, amount}] with money out as a minus. Returns the balance and the reasons, biggest first."""
    if not entries:
        return {"balance": 0.0, "reasons": [], "line": "Nothing has been charged."}
    total: dict[str, list[float]] = {}
    for e in entries:
        total.setdefault(e["what"], []).append(e["amount"])
    reasons = sorted(({"what": w, "times": len(v), "amount": round(sum(v), 2)} for w, v in total.items() if sum(v) < 0), key=lambda r: r["amount"])
    balance = round(sum(e["amount"] for e in entries), 2)
    if balance >= 0 or not reasons:
        return {"balance": balance, "reasons": reasons, "line": "Your balance is not negative."}
    r = reasons[0]
    times = "once" if r["times"] == 1 else "twice" if r["times"] == 2 else f"{r['times']} times"
    return {"balance": balance, "reasons": reasons, "line": f"{r['what']} was charged {times}, Rs {abs(r['amount']):,.0f} in all."}


def may_be_free(only_account: bool, holdings: float) -> str:
    """SEBI circular of 28 June 2024: a basic demat account pays no yearly fee up to Rs 4 lakh and Rs 100 up to Rs 10 lakh."""
    if holdings < 0:
        raise ValueError("holdings cannot be negative")
    if not only_account or holdings > 1_000_000:
        return "regular"
    return "nil" if holdings <= 400_000 else "Rs 100"