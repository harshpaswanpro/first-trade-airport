import pytest

from gatecheck import fees, rank, report, trial
from gatecheck.__main__ import main


def test_score_by_hand():
    assert rank.score(31, 4, 0.8, 4) == pytest.approx(24.8)
    with pytest.raises(ValueError):
        rank.score(1, 1, 1, 0)


def test_surprise_leads_with_and_without_the_outage(out):
    assert out["board"][0]["topic"] == "surprise" == out["board_without_outage"][0]
    assert sum(out["first_place"].values()) == pytest.approx(1, abs=0.01)
    assert out["first_place"]["surprise"] > 0.6


def test_no_shaking_means_no_doubt(root, out):
    cfg = report.load(root)
    cfg["robustness"] = {"draws": 20, "spread": 0, "seed": 1}
    assert rank.robust({t["topic"]: t["reviews"] for t in out["topics"]}, cfg)["surprise"] == 1


def test_people_needed_matches_the_textbook():
    assert trial.people_per_group(0.20, 0.15) == 906
    assert trial.people_per_group(0.5, 0.6) == 388
    assert trial.days(906, 200) == 10
    assert trial.people_per_group(0.2, 0.15, power=0.9) > 906
    for a, b in ((0.2, 0.2), (0, 0.1), (0.5, 1)):
        with pytest.raises(ValueError):
            trial.people_per_group(a, b)


def test_read_out():
    clear, luck = trial.read_out(200, 1000, 150, 1000), trial.read_out(200, 1000, 195, 1000)
    assert clear["clear"] and clear["high"] < 0
    assert not luck["clear"] and luck["low"] < 0 < luck["high"]


def test_peeking_raises_false_alarms(out):
    p = out["test"]["peeking"]
    assert 0.03 < p["end"] < 0.07 and p["daily"] > 2 * p["end"]


def test_planned_size_finds_a_real_change_about_80_percent_of_the_time():
    import random
    rng, hits = random.Random(3), 0
    for _ in range(300):
        a, b = (sum(rng.random() < r for _ in range(906)) for r in (0.20, 0.15))
        hits += trial.read_out(a, 906, b, 906)["clear"]
    assert 0.72 < hits / 300 < 0.88


def test_reason_in_plain_words():
    x = fees.explain([{"what": "Yearly account fee", "amount": -354.0}, {"what": "Yearly account fee", "amount": -354.0}, {"what": "Money added", "amount": 100.0}])
    assert x["balance"] == -608 and x["line"] == "Yearly account fee was charged twice, Rs 708 in all."
    assert fees.explain([{"what": "Money added", "amount": 5.0}])["line"] == "Your balance is not negative."
    assert fees.explain([])["balance"] == 0
    assert fees.with_gst(300, 0.18) == 354


@pytest.mark.parametrize(("only", "held", "answer"), [(True, 0, "nil"), (True, 400_000, "nil"), (True, 400_001, "Rs 100"), (True, 1_000_001, "regular"), (False, 10, "regular")])
def test_basic_account_limits(only, held, answer):
    assert fees.may_be_free(only, held) == answer


def test_commands(root, capsys):
    assert main(["--root", str(root), "rank"]) == 0
    assert main(["size", "20%", "15%"]) == 0
    assert "906 people" in capsys.readouterr().out
    assert main(["funnel", str(root / "data/sample_events.csv")]) == 0
    assert main(["explain", str(root / "data/sample_statement.csv")]) == 0
    assert main(["size", "20%", "20%"]) == 1
    assert main(["funnel", "nowhere.csv"]) == 1