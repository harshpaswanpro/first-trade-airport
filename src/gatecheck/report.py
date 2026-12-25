"""Work everything out once and write the results, the chart and the page."""
from __future__ import annotations

import json
from importlib import resources
from pathlib import Path

import yaml

from . import rank, store, trial


def load(root: Path) -> dict:
    return yaml.safe_load((root / "config.yml").read_text(encoding="utf8"))


def summary(root: Path) -> dict:
    cfg, db = load(root), store.connect(root)
    topics = store.run(db, "topics")
    reach = {t["topic"]: t["reviews"] for t in topics}
    calm = {t["topic"]: t["without_outage_day"] for t in topics}
    x = cfg["experiment"]
    n = trial.people_per_group(x["baseline"], x["target"], x["alpha"], x["power"])
    total, low = db.execute("SELECT sum(one + two + three + four + five), sum(one + two + three) FROM stars").fetchone()
    unhappy, praise, none = db.execute("SELECT count(*), count(*) FILTER (topic = 'happy'), count(*) FILTER (topic = 'none') FROM reviews").fetchone()
    if low != unhappy:
        raise ValueError(f"reviews.csv has {unhappy} rows but stars_by_day.csv counts {low}")
    first, last = db.execute("SELECT min(day), max(day) FROM stars").fetchone()
    market = [{"year": y, "active": a, "complaints": c, "per_lakh": round(c / a * 1e5, 1), "part_year": bool(q)}
              for y, a, c, q in db.execute("SELECT year, nse_active_clients, nse_complaints, part_year FROM market ORDER BY year").fetchall()]
    return {
        "first": str(first), "last": str(last), "reviews": int(total), "unhappy": unhappy, "no_reason": none, "praise": praise,
        "with_reason": unhappy - none - praise, "topics": [{k: int(v) if k != "topic" else v for k, v in t.items()} for t in topics],
        "replies": [{k: v if k == "surprise" else int(v) for k, v in r.items()} for r in store.run(db, "replies")],
        "spikes": [{"day": str(d["day"]), "one": d["one"], "reviews": d["reviews"], "usual": d["usual"]} for d in store.run(db, "days")],
        "board": rank.board(reach, cfg), "board_without_outage": [r["topic"] for r in rank.board(calm, cfg)],
        "draws": cfg["robustness"]["draws"], "first_place": {t: round(v, 3) for t, v in rank.robust(reach, cfg).items() if v},
        "market": market,
        "test": {**x, "per_group": n, "days": trial.days(n, x["users_per_day"]),
                 "peeking": trial.false_alarms(x["baseline"], x["users_per_day"], x["peek_days"], x["alpha"])},
    }


def page(s: dict, cfg: dict) -> str:
    html = resources.files("gatecheck").joinpath("site.html").read_text(encoding="utf8")
    data = json.dumps({"s": s, "opp": cfg["opportunities"], "fees": cfg["fees"]}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*DATA*/null" not in html:
        raise ValueError("the page has no place for the data")
    return html.replace("/*DATA*/null", data)


def write(root: Path) -> dict:
    from .chart import draw
    s = summary(root)
    for d in ("reports", "docs", "assets"):
        (root / d).mkdir(exist_ok=True)
    (root / "reports/summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf8", newline="\n")
    (root / "docs/index.html").write_text(page(s, load(root)), encoding="utf8", newline="\n")
    draw(s, root / "assets/reasons.png")
    return s