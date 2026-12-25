"""The pilot's readiness checks pass on a well-behaved run and catch each failure they name."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "known_states"))
import pilot_check as pc  # noqa: E402


def good_run():
    trials = []
    for arm in pc.ARMS:
        for cond in (arm, arm + "_probe"):
            for i in range(pc.PER_CONDITION):
                contradicts = cond.endswith("_probe") or i < 4
                flag = arm == "engaged" and contradicts
                trials.append({"condition": cond, "arm": arm, "index": i, "contradicts": contradicts,
                               "decision": "revise" if flag else "accept", "flag": flag,
                               "verified": arm == "engaged", "tokens": 100, "cap": 1024})
    return trials, [(t["condition"], t["index"]) for t in trials]


def failed(trials, responses):
    return [name[:2] for name, ok, _ in pc.checks(trials, responses) if not ok]


def arm(trials, name, contradicts=None):
    return [t for t in trials if t["arm"] == name and contradicts in (None, t["contradicts"])]


def test_good_run_passes():
    assert failed(*good_run()) == []


def test_missing_and_duplicated_trials_fail_r1():
    trials, responses = good_run()
    assert failed(trials[:-1], responses) == ["R1"]
    assert failed(trials, responses + responses[:1]) == ["R1"]


@pytest.mark.parametrize("check, arm_name, contradicts, n_ok, change", [
    ("R2", "skim", None, 1, {"decision": None, "flag": True}),
    ("R3", "skim", None, 3, {"tokens": 1024}),
    ("R4", "engaged", True, 3, {"decision": "accept", "flag": False}),
    ("R5", "assenting", True, 2, {"decision": "revise", "flag": True}),
    ("R6", "engaged", None, 7, {"verified": False}),
    ("R7", "assenting", None, 0, {"verified": True}),
])
def test_each_threshold(check, arm_name, contradicts, n_ok, change):
    trials, responses = good_run()
    targets = arm(trials, arm_name, contradicts)
    for t in targets[:n_ok]:
        t.update(change)
    assert failed(trials, responses) == []
    targets[n_ok].update(change)
    assert failed(trials, responses) == [check]


def test_missing_token_counts_fail_r3():
    trials, responses = good_run()
    trials[0]["tokens"] = None
    assert failed(trials, responses) == ["R3"]
