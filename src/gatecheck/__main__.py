"""gatecheck report | rank | size | funnel | readout | explain"""
from __future__ import annotations

import argparse
import csv
import logging
import sys
from pathlib import Path

from . import fees, report, sample, store, trial


def _pct(text: str) -> float:
    return float(text.rstrip("%")) / 100 if text.endswith("%") else float(text)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="gatecheck", description="Find where new investors get stuck, and test the fix.")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("report", help="work everything out and write the page")
    sub.add_parser("rank", help="show the problems in order")
    s = sub.add_parser("size", help="how many people a test needs")
    s.add_argument("baseline", type=_pct)
    s.add_argument("target", type=_pct)
    s.add_argument("--per-day", type=float, default=200)
    s.add_argument("--power", type=_pct, default=0.8)
    f = sub.add_parser("funnel", help="count where people drop out in an events file")
    f.add_argument("events", type=Path)
    r = sub.add_parser("readout", help="read the final result of a test")
    for name in ("hits_today", "people_today", "hits_proposed", "people_proposed"):
        r.add_argument(name, type=int)
    e = sub.add_parser("explain", help="say why a balance is negative, from a statement with day, what, amount")
    e.add_argument("statement", type=Path)
    sub.add_parser("sample", help="rewrite the made-up events file")
    a = p.parse_args(argv)
    try:
        if a.cmd == "report":
            out = report.write(a.root)
            logging.info("read %s reviews, wrote reports/summary.json, assets/reasons.png and docs/index.html", out["reviews"])
        elif a.cmd == "rank":
            out = report.summary(a.root)
            for i, b in enumerate(out["board"], 1):
                print(f"{i:>2}  {b['name']:<24}{b['reviews']:>4} reviews   score {b['score']:>6}   first in {out['first_place'].get(b['topic'], 0):.0%} of shaken runs")
        elif a.cmd == "size":
            n = trial.people_per_group(a.baseline, a.target, power=a.power)
            print(f"{n:,} people in each group, about {trial.days(n, a.per_day)} days at {a.per_day:g} people a day")
        elif a.cmd == "funnel":
            for v in store.funnel(a.events):
                secs = "no answers" if v["median_seconds"] is None else f"{v['median_seconds']:.1f} s"
                print(f"{v['version']:<9} started {v['started']}, found the reason {v['found_reason']}, answered {v['answered']}, right {v['right_answer']}, median {v['median_taps']:g} taps and {secs}")
        elif a.cmd == "readout":
            x = trial.read_out(a.hits_today, a.people_today, a.hits_proposed, a.people_proposed)
            print(f"today {x['today']:.1%}, proposed {x['proposed']:.1%}, change {x['change'] * 100:+.1f} points ({x['low'] * 100:+.1f} to {x['high'] * 100:+.1f}), p = {x['p']:.3f}: {'clear' if x['clear'] else 'could be luck'}")
        elif a.cmd == "explain":
            with open(a.statement, encoding="utf8", newline="") as fh:
                rows = [{**row, "amount": float(row["amount"])} for row in csv.DictReader(fh)]
            x = fees.explain(rows)
            print(f"Balance Rs {x['balance']:,.2f}. {x['line']}")
        elif a.cmd == "sample":
            sample.write(a.root / "data/sample_events.csv")
    except (ValueError, FileNotFoundError, KeyError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())