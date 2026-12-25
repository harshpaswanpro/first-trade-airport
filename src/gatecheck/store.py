"""Load the files into DuckDB and refuse rows that break the rules."""
from __future__ import annotations

import csv
from importlib import resources
from pathlib import Path

import duckdb

TOPICS = ("surprise", "failures", "redesign", "charges", "gaps", "money", "referral", "support", "account", "popups")
EVENTS = {"start": {""}, "screen": {"home", "funds", "ledger", "entry", "why"}, "tap": None, "answer": {"right", "wrong"}}


def _rows(path: Path) -> list[dict]:
    with open(path, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def check_reviews(rows: list[dict]) -> None:
    for i, r in enumerate(rows, 1):
        if int(r["id"]) != i:
            raise ValueError(f"row {i}: ids must run 1, 2, 3 and so on, found {r['id']}")
        if r["topic"] not in (*TOPICS, "none", "happy"):
            raise ValueError(f"review {i}: unknown topic {r['topic']!r}")
        if r["stars"] not in ("1", "2", "3"):
            raise ValueError(f"review {i}: this file is for one to three stars, found {r['stars']}")
        if any(r[k] not in ("0", "1") for k in ("unused", "leaving", "wrote_before", "reply_asks_details")):
            raise ValueError(f"review {i}: yes/no columns must be 0 or 1")


def check_events(rows: list[dict]) -> None:
    last: dict[str, int] = {}
    for i, r in enumerate(rows, 2):
        ok = EVENTS.get(r["event"], ())
        if ok == () or r["version"] not in ("today", "proposed"):
            raise ValueError(f"line {i}: unknown event {r['event']!r} or version {r['version']!r}")
        if ok is not None and r["detail"] not in ok:
            raise ValueError(f"line {i}: {r['event']} cannot carry {r['detail']!r}")
        ms = int(r["ms"])
        if ms < last.get(r["run"], 0):
            raise ValueError(f"line {i}: time runs backwards inside run {r['run']}")
        last[r["run"]] = ms


def connect(root: Path) -> duckdb.DuckDBPyConnection:
    check_reviews(_rows(root / "data/reviews.csv"))
    db = duckdb.connect()
    for table, file in (("reviews", "reviews"), ("stars", "stars_by_day"), ("market", "market")):
        db.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv(?, header = true, nullstr = '')", [str(root / f"data/{file}.csv")])
    return db


def run(db: duckdb.DuckDBPyConnection, name: str) -> list[dict]:
    cur = db.execute(resources.files("gatecheck").joinpath(f"sql/{name}.sql").read_text(encoding="utf8"))
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r, strict=True)) for r in cur.fetchall()]


def funnel(path: Path) -> list[dict]:
    """Read an events file, for example one saved from the kiosk, and count where people drop out."""
    rows = _rows(path)
    check_events(rows)
    db = duckdb.connect()
    db.execute("CREATE TABLE events (run VARCHAR, version VARCHAR, ms INTEGER, event VARCHAR, detail VARCHAR)")
    if rows:
        db.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?)", [[r["run"], r["version"], int(r["ms"]), r["event"], r["detail"]] for r in rows])
    return run(db, "funnel")