"""Plan an A/B test: how many people, how many days, and what early peeking does to it."""
from __future__ import annotations

import math
import random
from statistics import NormalDist

Z = NormalDist().inv_cdf


def people_per_group(baseline: float, target: float, alpha: float = 0.05, power: float = 0.8) -> int:
    if not (0 < baseline < 1 and 0 < target < 1) or baseline == target:
        raise ValueError("rates must sit between 0 and 1 and differ")
    mean = (baseline + target) / 2
    a = Z(1 - alpha / 2) * math.sqrt(2 * mean * (1 - mean))
    b = Z(power) * math.sqrt(baseline * (1 - baseline) + target * (1 - target))
    return math.ceil(((a + b) / (baseline - target)) ** 2)


def days(per_group: int, users_per_day: float) -> int:
    return math.ceil(2 * per_group / users_per_day)


def z_score(hit_a: int, n_a: int, hit_b: int, n_b: int) -> float:
    pool = (hit_a + hit_b) / (n_a + n_b)
    se = math.sqrt(pool * (1 - pool) * (1 / n_a + 1 / n_b))
    return 0.0 if se == 0 else (hit_a / n_a - hit_b / n_b) / se


def read_out(hit_a: int, n_a: int, hit_b: int, n_b: int, alpha: float = 0.05) -> dict:
    """Final result: the difference, its range, and whether it is more than luck."""
    a, b = hit_a / n_a, hit_b / n_b
    se = math.sqrt(a * (1 - a) / n_a + b * (1 - b) / n_b)
    gap, z = b - a, Z(1 - alpha / 2)
    p = 2 * (1 - NormalDist().cdf(abs(z_score(hit_a, n_a, hit_b, n_b))))
    return {"today": a, "proposed": b, "change": gap, "low": gap - z * se, "high": gap + z * se, "p": p, "clear": p < alpha}


def false_alarms(rate: float, per_day: int, looks: int, alpha: float = 0.05, trials: int = 2000, seed: int = 11) -> dict:
    """Run tests where nothing changed. How often does someone who checks daily call a winner?"""
    rng, limit, early, end = random.Random(seed), Z(1 - alpha / 2), 0, 0
    half, spread = per_day // 2, math.sqrt(rate * (1 - rate) * (per_day // 2))
    for _ in range(trials):
        a = b = n = 0
        seen = False
        for _ in range(looks):
            n += half
            a += min(max(round(rng.gauss(rate * half, spread)), 0), half)
            b += min(max(round(rng.gauss(rate * half, spread)), 0), half)
            hit = abs(z_score(a, n, b, n)) > limit
            seen |= hit
        early += seen
        end += hit
    return {"daily": early / trials, "end": end / trials}