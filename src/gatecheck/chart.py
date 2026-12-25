"""One picture for the README."""
from __future__ import annotations

from pathlib import Path


def draw(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = {b["topic"]: b["name"] for b in s["board"]}
    rows = s["topics"][::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
    y = range(len(rows))
    out = [t["reviews"] - t["without_outage_day"] for t in rows]
    calm = [t["without_outage_day"] for t in rows]
    ax.barh(y, calm, height=0.62, color=["#5b2ea6" if t["topic"] == "surprise" else "#b9b3c9" for t in rows])
    day = [i for i in y if out[i]]
    ax.barh(day, [out[i] for i in day], left=[calm[i] + 0.25 for i in day], height=0.62, color="#e9e6f0", edgecolor="#8b85a0", linewidth=0.8, hatch="///")
    for i, t in enumerate(rows):
        ax.text(t["reviews"] + 0.8, i, str(t["reviews"]), va="center", fontsize=10.5, color="#2a2438")
    ax.set_yticks(list(y), [names[t["topic"]] for t in rows], fontsize=10.5, color="#2a2438")
    ax.set_title(f"What {s['with_reason']} unhappy reviewers wrote about", loc="left", fontsize=13.5, fontweight="bold", color="#2a2438", pad=22)
    ax.text(0, 1.02, "Google Play, 15 October to 24 December 2026. Hatched part: 28 October alone.", transform=ax.transAxes, fontsize=9.5, color="#5d566f")
    ax.set_xticks([])
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)