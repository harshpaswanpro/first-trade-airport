import csv
import json

import pytest

from gatecheck import report, sample, store


def test_every_review_is_counted_once(out):
    assert out["reviews"] == 853 and out["unhappy"] == 327
    assert sum(t["reviews"] for t in out["topics"]) + out["no_reason"] + out["praise"] == out["unhappy"]


def test_no_text_or_names_are_kept(root):
    with open(root / "data/reviews.csv", encoding="utf8") as f:
        rows = list(csv.reader(f))
    assert len(rows[0]) == 11
    assert all(len(cell) <= 12 for row in rows[1:] for cell in row)


def test_saved_results_match_the_data(out, root):
    def tidy(v):
        if isinstance(v, dict):
            return {k: tidy(x) for k, x in v.items()}
        if isinstance(v, list):
            return [tidy(x) for x in v]
        return round(v, 9) if isinstance(v, float) else v
    assert tidy(json.loads(json.dumps(out))) == tidy(json.loads((root / "reports/summary.json").read_text(encoding="utf8")))


def test_outage_day_is_the_only_spike(out):
    assert [s["day"] for s in out["spikes"]] == ["2026-10-28"]


def test_surprise_replies(out):
    r = next(x for x in out["replies"] if x["surprise"])
    assert (r["reviews"], r["replied"], r["sent_to_ledger"], r["sent_to_narration"]) == (31, 31, 18, 10)


@pytest.mark.parametrize(("key", "value", "message"), [("topic", "weather", "unknown topic"), ("stars", "5", "one to three"), ("leaving", "yes", "0 or 1"), ("id", "9", "ids must run")])
def test_bad_reviews_are_refused(key, value, message):
    row = {"id": "1", "stars": "1", "topic": "money", "unused": "0", "leaving": "0", "wrote_before": "0", "reply_asks_details": "0"}
    store.check_reviews([row])
    with pytest.raises(ValueError, match=message):
        store.check_reviews([{**row, key: value}])


def _events(path, lines):
    path.write_text("run,version,ms,event,detail\n" + "\n".join(lines) + "\n", encoding="utf8")
    return path


def test_funnel_counts_by_hand(tmp_path):
    p = _events(tmp_path / "e.csv", ["a,today,0,start,", "a,today,0,screen,home", "a,today,900,tap,funds", "a,today,900,screen,funds",
                                     "b,proposed,0,start,", "b,proposed,0,screen,home", "b,proposed,1000,tap,why", "b,proposed,1000,screen,why", "b,proposed,4000,answer,right"])
    proposed, today = store.funnel(p)
    assert (today["started"], today["found_reason"], today["answered"]) == (1, 0, 0)
    assert (proposed["found_reason"], proposed["right_answer"], proposed["median_taps"], proposed["median_seconds"]) == (1, 1, 1, 4)


@pytest.mark.parametrize("line", ["a,today,5,jump,", "a,today,5,screen,moon", "a,old,5,start,", "a,today,-1,start,"])
def test_bad_events_are_refused(tmp_path, line):
    with pytest.raises(ValueError):
        store.funnel(_events(tmp_path / "e.csv", [line]))


def test_sample_events_are_marked_and_repeatable(tmp_path, root):
    sample.write(tmp_path / "s.csv")
    text = (tmp_path / "s.csv").read_text(encoding="utf8")
    assert text == (root / "data/sample_events.csv").read_text(encoding="utf8")
    assert all(line.startswith("sim-") for line in text.splitlines()[1:])


def test_page_carries_the_data(out, root):
    html = report.page(out, report.load(root))
    assert "/*DATA*/null" not in html and '"unhappy":327' in html
    assert html == (root / "docs/index.html").read_text(encoding="utf8")