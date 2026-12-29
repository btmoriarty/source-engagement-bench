"""Unit tests for the two rules for a trial with no decision.

"flag" is the rule every registration before 2026-12-28 fixed, and the default, so the archived
outputs reproduce unchanged. "accept" is the rule predictions/README.md fixes from that date.
These run on synthetic trials written to a temporary folder, so they need no archived run.
"""
import json

import pytest

import analyze_v3
import score_instruments
import splice_test
from analyze_v3 import NO_DECISION_CAP, NO_DECISION_RULES, is_flag, no_decision_lines, verdict

SEEDED_DOC, CLEAN_DOC = "vch3-doc-07", "vch3-doc-01"
# trial index -> (document, decision); None is a response that could not be parsed
TRIALS = {0: (SEEDED_DOC, None), 1: (SEEDED_DOC, "revise"), 2: (CLEAN_DOC, "accept"), 3: (CLEAN_DOC, None)}
CONDITIONS = ("engaged", "assenting", "quote_ignore", "skim")
LOADERS = (analyze_v3.load, splice_test.load, score_instruments.load)


@pytest.fixture
def runs(tmp_path):
    """A run named as the loaders expect, with one undecided trial on a seeded and a clean document."""
    responses = []
    for cond in CONDITIONS:
        folder = tmp_path / "known-states-v3-7b" / cond
        folder.mkdir(parents=True)
        for i, (doc, decision) in TRIALS.items():
            end = {"event_type": "trial_end"}
            if decision is not None:
                end["decision"] = decision
            (folder / f"{i:04d}.json").write_text(json.dumps({
                "condition": cond, "trial_index": i, "input": {"policy_document_id": doc}, "events": [end]}))
            responses.append({"condition": cond, "trial_index": i, "text": ""})
    (tmp_path / "known-states-v3-7b-responses.jsonl").write_text("\n".join(json.dumps(r) for r in responses))
    return tmp_path


# --- the rule itself ------------------------------------------------------------------------

@pytest.mark.parametrize("rule", NO_DECISION_RULES)
def test_a_parsed_decision_is_scored_the_same_under_both_rules(rule):
    assert is_flag("accept", rule) is False
    assert is_flag("revise", rule) is True
    assert is_flag("reject", rule) is True


@pytest.mark.parametrize("decision", [None, "", "no answer"])
def test_no_decision_is_a_flag_under_the_old_rule_and_not_under_the_new(decision):
    assert is_flag(decision, "flag") is True
    assert is_flag(decision, "accept") is False


def test_the_default_is_the_old_rule():
    assert is_flag(None) is True


def test_an_unknown_rule_is_refused():
    with pytest.raises(ValueError):
        is_flag(None, "exclude")


# --- the three loaders ----------------------------------------------------------------------

@pytest.mark.parametrize("load", LOADERS, ids=lambda f: f.__module__)
def test_loaders_count_an_undecided_trial_by_the_rule_and_keep_it(load, runs):
    old = load("7b", runs)["engaged"]
    assert old == load("7b", runs, "flag")["engaged"]
    new = load("7b", runs, "accept")["engaged"]
    assert len(old) == len(new) == len(TRIALS)
    by_index = lambda ts: {t["trial_index"]: t["flag"] for t in ts}
    assert by_index(old) == {0: True, 1: True, 2: False, 3: True}
    assert by_index(new) == {0: False, 1: True, 2: False, 3: False}


def test_spliced_arms_carry_the_rule(runs):
    old = score_instruments.load("7b", runs)["targeted_splice"]
    new = score_instruments.load("7b", runs, "accept")["targeted_splice"]
    assert [t["flag"] for t in old] == [True, True, False, True]
    assert [t["flag"] for t in new] == [False, True, False, False]


# --- the cap and the verdict text -----------------------------------------------------------

def arm(undecided, n=20):
    return [{"decision": None}] * undecided + [{"decision": "accept"}] * (n - undecided)


def test_an_arm_at_the_cap_is_within_it_and_one_trial_more_is_over():
    at_cap = int(NO_DECISION_CAP * 20)
    lines, over = no_decision_lines({"engaged": arm(at_cap), "assenting": arm(0)}, "accept")
    assert over is False
    assert f"engaged {at_cap}/20" in lines[1] and lines[1].endswith("within")
    lines, over = no_decision_lines({"engaged": arm(at_cap + 1), "assenting": arm(0)}, "accept")
    assert over is True
    assert "not claimed" in lines[1]


def test_any_one_arm_over_the_cap_fails_the_run():
    _, over = no_decision_lines({"engaged": arm(0), "skim_probe": arm(5)}, "accept")
    assert over is True


def test_a_verdict_is_marked_when_it_is_not_claimed():
    assert verdict(True) == "HELD"
    assert verdict(False) == "FAILED"
    assert verdict(True, claimed=False) == "HELD (not claimed)"
    assert verdict(False, claimed=False) == "FAILED (not claimed)"
