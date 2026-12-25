"""Put the problems in order, then check whether the order survives if my guesses are wrong."""
from __future__ import annotations

import random


def score(reach: float, impact: float, confidence: float, effort: float) -> float:
    if effort <= 0:
        raise ValueError("effort must be above zero")
    return reach * impact * confidence / effort


def board(reach: dict[str, int], cfg: dict) -> list[dict]:
    rows = [{"topic": t, "name": o["name"], "reviews": reach[t], "score": round(score(reach[t], o["impact"], o["confidence"], o["effort"]), 2)}
            for t, o in cfg["opportunities"].items()]
    return sorted(rows, key=lambda r: (-r["score"], r["topic"]))


def robust(reach: dict[str, int], cfg: dict) -> dict[str, float]:
    """Move every guess up or down at random and count how often each problem still comes first."""
    c, rng = cfg["robustness"], random.Random(cfg["robustness"]["seed"])
    wins = dict.fromkeys(cfg["opportunities"], 0)
    for _ in range(c["draws"]):
        def shake(v: float) -> float:
            return v * rng.uniform(1 - c["spread"], 1 + c["spread"])
        best = max(wins, key=lambda t: score(reach[t], *(shake(cfg["opportunities"][t][k]) for k in ("impact", "confidence", "effort"))))
        wins[best] += 1
    return {t: n / c["draws"] for t, n in wins.items()}