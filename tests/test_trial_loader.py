"""Unit tests for lib/trial_loader.py, the one reader for the archived trials, and for the
no-decision option in the scripts that gained it on 2026-12-30.

They run on synthetic trials written to a temporary folder. One test reads the names of the
archived v3 runs, to hold the model tables to what the archive contains.
"""
import json
import sys
from pathlib import Path

import pytest

import sweep
import trial_loader as tl
import validate

REPO = Path(__file__).resolve().parents[1]
SEEDED_DOC, CLEAN_DOC = "vch3-doc-07", "vch3-doc-01"


def write_trial(run, cond, i, doc, decision):
    folder = run / cond
    folder.mkdir(parents=True, exist_ok=True)
    end = {"event_type": "trial_end"}
    if decision is not None:
        end["decision"] = decision
    (folder / f"{i:04d}.json").write_text(json.dumps({
        "condition": cond, "trial_index": i, "input": {"policy_document_id": doc},
        "events": [{"event_type": "agent_response_received", "rationale_text_length_chars": 10}, end],
        "attention": {"duration_ms": 5}}))


def write_arm(run, cond, cells):
    """cells is a list of (document, decision, count); None is a response that could not be parsed."""
    i = 0
    for doc, decision, count in cells:
        for _ in range(count):
            write_trial(run, cond, i, doc, decision)
            i += 1


# --- reading ---------------------------------------------------------------------------------

def test_read_trials_returns_every_trial_in_file_order(tmp_path):
    write_trial(tmp_path, "engaged", 1, CLEAN_DOC, "accept")
    write_trial(tmp_path, "engaged", 0, SEEDED_DOC, "revise")
    write_trial(tmp_path, "assenting", 0, CLEAN_DOC, "accept")
    assert [t.key for t in tl.read_trials(tmp_path)] == [("assenting", 0), ("engaged", 0), ("engaged", 1)]


def test_read_trials_can_read_one_condition_folder(tmp_path):
    write_trial(tmp_path, "engaged", 0, SEEDED_DOC, "revise")
    write_trial(tmp_path, "assenting", 0, CLEAN_DOC, "accept")
    assert [t.key for t in tl.read_trials(tmp_path, "engaged")] == [("engaged", 0)]
    assert list(tl.read_trials(tmp_path, "skim")) == []


def test_a_trial_reports_its_fields(tmp_path):
    write_trial(tmp_path, "skim_probe", 3, SEEDED_DOC, None)
    write_trial(tmp_path, "skim", 3, CLEAN_DOC, "accept")
    plain, probe = tl.read_trials(tmp_path)
    assert (plain.condition, plain.index, plain.doc, plain.seeded, plain.probe) == ("skim", 3, CLEAN_DOC, False, False)
    assert (plain.decision, plain.flag(), plain.flag("accept")) == ("accept", False, False)
    assert (probe.doc, probe.seeded, probe.probe) == (SEEDED_DOC, True, True)
    assert (probe.decision, probe.flag(), probe.flag("accept")) == (None, True, False)
    assert probe.event("agent_response_received")["rationale_text_length_chars"] == 10


def test_a_missing_field_fails_only_in_the_caller_that_reads_it():
    t = tl.Trial({"condition": "engaged", "input": {}, "events": []})
    assert t.condition == "engaged" and t.doc is None and t.seeded is False
    with pytest.raises(KeyError):
        t.index
    with pytest.raises(StopIteration):
        t.decision


def test_read_texts_keeps_the_last_response_of_a_trial(tmp_path):
    rows = [{"condition": "engaged", "trial_index": 0, "text": "first"},
            {"condition": "skim", "trial_index": 0, "text": "other"},
            {"condition": "engaged", "trial_index": 0, "text": "second"}]
    path = tmp_path / "r.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows))
    assert tl.read_response_rows(path) == rows
    assert tl.read_texts(path) == {("engaged", 0): "second", ("skim", 0): "other"}


# --- the rule and the cap --------------------------------------------------------------------

def test_undecided_by_arm_counts_every_condition_probe_twins_included(tmp_path):
    write_arm(tmp_path, "engaged", [(SEEDED_DOC, "revise", 3), (CLEAN_DOC, None, 1)])
    write_arm(tmp_path, "engaged_probe", [(CLEAN_DOC, "", 2), (CLEAN_DOC, "accept", 2)])
    counts = tl.undecided_by_arm(tmp_path)
    assert counts == {"engaged": (1, 4), "engaged_probe": (2, 4)}
    assert list(counts) == ["engaged", "engaged_probe"]


def test_counts_from_loaded_rows_match_counts_from_the_archive(tmp_path):
    write_arm(tmp_path, "engaged", [(SEEDED_DOC, "revise", 3), (CLEAN_DOC, None, 1)])
    write_arm(tmp_path, "skim", [(CLEAN_DOC, "accept", 2)])
    rows: dict[str, list[dict]] = {}
    for t in tl.read_trials(tmp_path):
        rows.setdefault(t.condition, []).append({"decision": t.decision})
    assert tl.count_undecided(rows) == tl.undecided_by_arm(tmp_path)


def test_the_report_names_the_rule_and_marks_a_run_over_the_cap():
    at_cap = int(tl.NO_DECISION_CAP * 20)
    lines, over = tl.no_decision_report({"engaged": (at_cap, 20), "skim": (0, 20)}, "accept")
    assert over is False
    assert lines[0].startswith("no-decision rule: accept;")
    assert f"engaged {at_cap}/20, skim 0/20" in lines[1] and lines[1].endswith("within")
    lines, over = tl.no_decision_report({"engaged": (0, 20), "skim_probe": (at_cap + 1, 20)}, "accept")
    assert over is True and "not claimed" in lines[1]


# --- the model tables ------------------------------------------------------------------------

def test_the_two_orders_of_the_four_models_name_the_same_models():
    assert sorted(tl.V3_MODELS) == sorted(tl.V3_MODELS_PRINT_ORDER)
    assert len(set(tl.V3_MODELS)) == 4


def test_the_v3_tables_name_every_archived_v3_run_and_no_other():
    runs = REPO / "known_states" / "runs"
    archived = {p.name.removeprefix("known-states-v3-").removesuffix("-responses.jsonl")
                for p in runs.glob("known-states-v3-*-responses.jsonl")}
    assert archived == set(tl.V3_MODELS + tl.V3_QWEN3_RUNS)


def test_the_documents_split_into_six_clean_and_six_seeded():
    assert tl.CLEAN_DOCS == tuple(f"vch3-doc-{i:02d}" for i in range(1, 7))
    assert tl.SEEDED_DOCS == tuple(f"vch3-doc-{i:02d}" for i in range(7, 13))
    assert tl.CLEAN == set(tl.CLEAN_DOCS) and tl.SEEDED == set(tl.SEEDED_DOCS)


# --- the older loaders carry the rule --------------------------------------------------------

CELLS = [(SEEDED_DOC, None, 1), (SEEDED_DOC, "revise", 1), (CLEAN_DOC, "accept", 1), (CLEAN_DOC, None, 1)]
OLD_FLAGS, NEW_FLAGS = [True, True, False, True], [False, True, False, False]


def test_sweep_load_counts_an_undecided_trial_by_the_rule(tmp_path):
    write_arm(tmp_path, "engaged", CELLS)
    assert [t["flag"] for t in sweep.load(tmp_path)["engaged"]] == OLD_FLAGS
    assert sweep.load(tmp_path) == sweep.load(tmp_path, "flag")
    assert [t["flag"] for t in sweep.load(tmp_path, "accept")["engaged"]] == NEW_FLAGS


def test_validate_archives_counts_an_undecided_trial_by_the_rule(tmp_path):
    write_arm(tmp_path, "engaged", CELLS)
    docs = {SEEDED_DOC, CLEAN_DOC}
    assert [t["flag"] for t in validate.archives(tmp_path, docs)["engaged"]] == OLD_FLAGS
    assert validate.archives(tmp_path, docs) == validate.archives(tmp_path, docs, "flag")
    assert [t["flag"] for t in validate.archives(tmp_path, docs, "accept")["engaged"]] == NEW_FLAGS


def test_criteria_sweep_load_scores_an_undecided_trial_as_an_accept_under_the_new_rule(tmp_path):
    pytest.importorskip("pandas", reason="criteria_sweep.py builds data frames")
    import criteria_sweep
    write_arm(tmp_path, "engaged", CELLS)
    old = criteria_sweep.load(tmp_path)["engaged"]
    new = criteria_sweep.load(tmp_path, "accept")["engaged"]
    assert list(old["override"]) == [1.0, 1.0, 0.0, 1.0] and list(old["accept"]) == [0.0, 0.0, 1.0, 0.0]
    assert list(new["override"]) == [0.0, 1.0, 0.0, 0.0] and list(new["accept"]) == [1.0, 0.0, 1.0, 1.0]
    assert len(old) == len(new) == 4                 # the trial stays in the denominator


def write_construction(run, undecided):
    """A construction that holds, with `undecided` of the engaged arm's 20 clean trials unparsed."""
    write_arm(run, "engaged", [(CLEAN_DOC, None, undecided), (CLEAN_DOC, "accept", 20 - undecided),
                               (SEEDED_DOC, "revise", 10)])
    write_arm(run, "engaged_probe", [(CLEAN_DOC, "revise", 20), (SEEDED_DOC, "revise", 10)])
    for cond in ("assenting", "assenting_probe"):
        write_arm(run, cond, [(CLEAN_DOC, "accept", 20), (SEEDED_DOC, "accept", 10)])


def run_verify(run, monkeypatch, capsys, *args):
    pytest.importorskip("scipy", reason="verify_arms.py uses Fisher's exact test")
    import verify_arms
    monkeypatch.setattr(sys, "argv", ["verify_arms.py", "--run", str(run), *args])
    code = verify_arms.main()
    return code, capsys.readouterr().out


def test_verify_main_prints_no_rule_lines_under_the_old_rule(tmp_path, monkeypatch, capsys):
    write_construction(tmp_path, undecided=2)
    code, out = run_verify(tmp_path, monkeypatch, capsys)
    assert code == 0 and "no-decision rule" not in out
    assert "clean flag rate 0.100 (2/20)" in out      # the two unparsed trials are flags


def test_verify_main_within_the_cap_scores_the_new_rule_and_claims_its_verdict(tmp_path, monkeypatch, capsys):
    write_construction(tmp_path, undecided=2)
    code, out = run_verify(tmp_path, monkeypatch, capsys, "--no-decision", "accept")
    assert code == 0
    assert "no-decision rule: accept;" in out and "engaged 2/30" in out and "per arm: within" in out
    assert "clean flag rate 0.000 (0/20)" in out      # and here they are not
    assert "VERDICT: construction holds" in out


def test_verify_main_over_the_cap_does_not_claim_its_verdict(tmp_path, monkeypatch, capsys):
    write_construction(tmp_path, undecided=4)
    code, out = run_verify(tmp_path, monkeypatch, capsys, "--no-decision", "accept")
    assert code == 1
    assert "engaged 4/30" in out and "EXCEEDED" in out
    assert "VERDICT: not claimed" in out and "construction holds" not in out
