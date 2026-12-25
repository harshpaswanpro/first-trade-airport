"""Made-up kiosk sessions, only to show and test the funnel. They are not user research."""
from __future__ import annotations

import csv
import random
from pathlib import Path


def write(path: Path, runs: int = 40, seed: int = 5) -> None:
    rng, rows = random.Random(seed), []
    for i in range(1, runs + 1):
        version = "today" if i % 2 else "proposed"
        run, ms = f"sim-{i:02d}", 0
        rows.append([run, version, 0, "start", ""])
        path_ = ["home", "funds", "ledger", "entry"] if version == "today" else ["home", "why"]
        keep = 0.86 if version == "today" else 0.94
        for s in path_:
            if s != "home":
                if rng.random() > keep:
                    break
                ms += rng.randint(1500, 9000)
                rows.append([run, version, ms, "tap", s])
            rows.append([run, version, ms, "screen", s])
        else:
            ms += rng.randint(2000, 8000)
            rows.append([run, version, ms, "answer", "right" if rng.random() < (0.7 if version == "today" else 0.9) else "wrong"])
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["run", "version", "ms", "event", "detail"])
        w.writerows(rows)