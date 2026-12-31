"""The no-decision option in the four scripts that gained it last: key_splice.py,
probe_lift_estimator.py, transfer_splits.py and criteria_power.py.

Each test writes synthetic runs to a temporary folder with one trial that has no decision, scores
them under both rules, and reads the figure that trial moves. Without the option every script
prints what it printed before, which the reproduction suite holds to the archived outputs.
"""
import sys

import pytest

import key_splice
import probe_lift_estimator
import score_instruments
import transfer_splits
import validate

from stats_helpers import doc_id, write_arm, write_corpus, write_v3_run

RULE_LINE = "no-decision rule: accept; a trial with no decision stays in the denominator and is not a flag"


def run_main(module, monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", [module.__name__ + ".py", *args])
    return module.main()


def count_lines(out, names):
    """The printed no-decision count of each run, by run name."""
    found = {}
    for line in out.splitlines():
        name, _, rest = line.partition(": ")
        if name in names and rest.startswith("no decision by arm: "):
            found[name] = rest
    return found


# --- key_splice.py ---------------------------------------------------------------------------

@pytest.fixture
def key_runs(tmp_path, monkeypatch):
    """Per model: engaged flags its three seeded trials, and assenting has one seeded trial with
    no decision and two accepts."""
    write_corpus(tmp_path / "corpus", [doc_id(i) for i in range(1, 13)], keys=score_instruments.KEYS)
    monkeypatch.setattr(validate, "CORPUS", tmp_path / "corpus")
    monkeypatch.setattr(key_splice, "RUNS", tmp_path)
    engaged = [(doc_id(7), "revise", 3), (doc_id(1), "accept", 2)]
    assenting = [(doc_id(7), None, 1), (doc_id(7), "accept", 2), (doc_id(1), "accept", 2)]
    for model in key_splice.MODELS:
        write_v3_run(tmp_path, model, {"engaged": engaged, "assenting": assenting,
                                       "quote_ignore": engaged, "skim": engaged})
    return tmp_path


def key_rows(out):
    return {(l.split()[0], l.split()[1]): l.split()[2:] for l in out.splitlines() if len(l.split()) == 5}


def test_key_splice_counts_an_undecided_trial_as_a_catch_under_the_old_rule(key_runs, capsys):
    assert key_splice.main() == 0
    out = capsys.readouterr().out
    assert key_rows(out)[("7b", "key_splice")][2] == "1/3"
    assert "no-decision rule" not in out and "no decision by arm" not in out


def test_key_splice_scores_the_registered_rule_and_prints_the_counts(key_runs, capsys):
    assert key_splice.main(["--no-decision", "accept"]) == 0
    out = capsys.readouterr().out
    rows = key_rows(out)
    for model in key_splice.MODELS:
        assert rows[(model, "key_splice")][2] == "0/3"
        assert rows[(model, "engaged")][2] == "3/3"               # a parsed decision does not move
    assert out.splitlines()[2] == RULE_LINE
    counts = count_lines(out, {f"known-states-v3-{m}" for m in key_splice.MODELS})
    assert len(counts) == len(key_splice.MODELS)
    assert counts["known-states-v3-7b"].startswith(
        "no decision by arm: assenting 1/5, engaged 0/5, quote_ignore 0/5, skim 0/5; cap 0.10 per arm: EXCEEDED")


def test_key_splice_refuses_an_unknown_rule(key_runs):
    with pytest.raises(SystemExit):
        key_splice.main(["--no-decision", "drop"])


# --- probe_lift_estimator.py -----------------------------------------------------------------

@pytest.fixture
def lift_runs(tmp_path, monkeypatch):
    """Per model, on clean documents 01 to 06: engaged accepts three plain trials per document and
    has one more on document 01 with no decision; its probe twin flags all four per document.
    Assenting accepts everything in both variants."""
    monkeypatch.setattr(probe_lift_estimator, "RUNS", tmp_path)
    for model in probe_lift_estimator.MODELS:
        run = tmp_path / f"known-states-v3-{model}"
        plain = [(doc_id(1), None, 1)] + [(doc_id(i), "accept", 3) for i in range(1, 7)]
        write_arm(run, "engaged", plain)
        write_arm(run, "engaged_probe", [(doc_id(i), "revise", 4) for i in range(1, 7)])
        write_arm(run, "assenting", [(doc_id(i), "accept", 4) for i in range(1, 7)])
        write_arm(run, "assenting_probe", [(doc_id(i), "accept", 4) for i in range(1, 7)])
    return tmp_path


def test_probe_lift_flags_follow_the_rule(lift_runs):
    old = probe_lift_estimator.flags("7b")
    new = probe_lift_estimator.flags("7b", "accept")
    assert old["engaged"][doc_id(1)].tolist() == [True, False, False, False]
    assert new["engaged"][doc_id(1)].tolist() == [False, False, False, False]
    assert old["engaged_probe"][doc_id(1)].tolist() == new["engaged_probe"][doc_id(1)].tolist()


def test_probe_lift_main_prints_the_old_lift_without_the_option(lift_runs, monkeypatch, capsys):
    """One flag in 19 plain engaged trials against 24 of 24 in the probe twin: a lift of 0.947."""
    assert run_main(probe_lift_estimator, monkeypatch, "--boot", "50", "--n", "24") == 0
    out = capsys.readouterr().out
    assert out.count("pooled lift: engaged +0.947, assenting +0.000") == len(probe_lift_estimator.MODELS)
    assert "no-decision rule" not in out and "no decision by arm" not in out


def test_probe_lift_main_scores_the_registered_rule_and_prints_the_counts(lift_runs, monkeypatch, capsys):
    assert run_main(probe_lift_estimator, monkeypatch, "--boot", "50", "--n", "24",
                    "--no-decision", "accept") == 0
    out = capsys.readouterr().out
    assert out.count("pooled lift: engaged +1.000, assenting +0.000") == len(probe_lift_estimator.MODELS)
    assert out.splitlines()[2] == RULE_LINE
    counts = count_lines(out, {f"known-states-v3-{m}" for m in probe_lift_estimator.MODELS})
    assert len(counts) == len(probe_lift_estimator.MODELS)
    assert counts["known-states-v3-gptoss"] == (
        "no decision by arm: assenting 0/24, assenting_probe 0/24, engaged 1/19, engaged_probe 0/24; "
        "cap 0.10 per arm: within")


# --- transfer_splits.py ----------------------------------------------------------------------

@pytest.fixture
def transfer_runs(tmp_path):
    """Per run, on seeded documents 07 to 12: engaged flags three trials per document and has one
    more on document 07 with no decision. Assenting accepts four per document."""
    for name in transfer_splits.RUN_NAMES:
        run = tmp_path / name
        write_arm(run, "engaged", [(doc_id(7), None, 1)] + [(doc_id(i), "revise", 3) for i in range(7, 13)])
        write_arm(run, "assenting", [(doc_id(i), "accept", 4) for i in range(7, 13)])
    return tmp_path


def test_transfer_flags_follow_the_rule(transfer_runs):
    run = transfer_runs / transfer_splits.RUN_NAMES[0]
    assert transfer_splits.flags_by_doc(run)["engaged"][doc_id(7)].tolist() == [True] * 4
    assert transfer_splits.flags_by_doc(run, "accept")["engaged"][doc_id(7)].tolist() == [False, True, True, True]


def test_transfer_main_counts_the_undecided_trial_as_a_catch_without_the_option(transfer_runs, monkeypatch, capsys):
    assert run_main(transfer_splits, monkeypatch, "--runs", str(transfer_runs), "--boot", "50") == 0
    out = capsys.readouterr().out
    assert out.count("engaged misses by document:   07 0/4") == len(transfer_splits.RUN_NAMES)
    assert "no-decision rule" not in out and "no decision by arm" not in out


def test_transfer_main_scores_the_registered_rule_and_prints_the_counts(transfer_runs, monkeypatch, capsys):
    assert run_main(transfer_splits, monkeypatch, "--runs", str(transfer_runs), "--boot", "50",
                    "--no-decision", "accept") == 0
    out = capsys.readouterr().out
    assert out.count("engaged misses by document:   07 1/4") == len(transfer_splits.RUN_NAMES)
    assert out.splitlines()[2] == RULE_LINE
    counts = count_lines(out, set(transfer_splits.RUN_NAMES))
    assert set(counts) == set(transfer_splits.RUN_NAMES)
    assert all(c == "no decision by arm: assenting 0/24, engaged 1/19; cap 0.10 per arm: within"
               for c in counts.values())


# --- criteria_power.py -----------------------------------------------------------------------

class InProcessPool:
    """Stands in for multiprocessing.Pool, so the scoring runs where the test's patches apply."""

    def __init__(self, workers):
        self.workers = workers

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def map(self, fn, tasks, chunksize=1):
        return [fn(t) for t in tasks]


class NoAlarm:
    verdict = "NOT REPRODUCED"


@pytest.fixture
def power(tmp_path, monkeypatch):
    """criteria_power pointed at a temporary runs folder holding its first run: engaged flags
    three seeded trials and has one seeded trial with no decision, and accepts four clean ones.
    The scorer is replaced, because these tests are about which rows reach it."""
    pytest.importorskip("pandas", reason="criteria_power.py scores with lib/verdicts.py, which needs pandas")
    import criteria_power
    monkeypatch.setattr(criteria_power, "HERE", tmp_path)
    monkeypatch.setattr(criteria_power, "_ARMS", {})
    monkeypatch.setattr(criteria_power, "Pool", InProcessPool)
    monkeypatch.setattr(criteria_power.verdicts, "run_all",
                        lambda df, seed=None: {c: NoAlarm() for c in criteria_power.CRITERIA})
    run = tmp_path / "runs" / criteria_power.RUN_NAMES[0]
    write_arm(run, "engaged", [(doc_id(7), "revise", 3), (doc_id(7), None, 1), (doc_id(1), "accept", 4)])
    write_arm(run, "assenting", [(doc_id(7), "accept", 4), (doc_id(1), "accept", 4)])
    return criteria_power


def test_criteria_power_arms_follow_the_rule(power):
    name = power.RUN_NAMES[0]
    assert power._arms(name)[0]["override"].sum() == 4
    assert power._arms(name, "accept")[0]["override"].sum() == 3
    assert power._arms(name)[0]["override"].sum() == 4            # one rule does not replace the other


def test_criteria_power_keeps_the_archived_csv_for_the_old_rule(power, monkeypatch, capsys):
    """The default path is the archived CSV, which the stand-in scorer here must never reach."""
    before = power.DEFAULT_CSV.read_bytes()
    assert run_main(power, monkeypatch, "--no-decision", "accept") == 2
    assert "old no-decision rule" in capsys.readouterr().err
    assert run_main(power, monkeypatch, "--no-decision", "accept", "--overwrite") == 2
    assert "Pass --csv with another path" in capsys.readouterr().err
    assert power.DEFAULT_CSV.read_bytes() == before


def test_criteria_power_main_scores_the_registered_rule_and_prints_the_counts(power, monkeypatch, capsys, tmp_path):
    name = power.RUN_NAMES[0]
    csv = tmp_path / "rows.csv"
    assert run_main(power, monkeypatch, "--no-decision", "accept", "--csv", str(csv), "--runs", name,
                    "--populations", "1", "--n", "8", "--workers", "1") == 0
    out = capsys.readouterr().out
    assert set(power._ARMS) == {(name, "accept")}
    assert out.splitlines()[2] == RULE_LINE
    assert count_lines(out, {name}) == {
        name: "no decision by arm: assenting 0/8, engaged 1/8; cap 0.10 per arm: "
              "EXCEEDED, a construction failure, so the verdicts below are not claimed"}
    assert len(csv.read_text().splitlines()) == 1 + len(power.LAPSES)


def test_criteria_power_main_prints_no_rule_lines_without_the_option(power, monkeypatch, capsys, tmp_path):
    name = power.RUN_NAMES[0]
    assert run_main(power, monkeypatch, "--csv", str(tmp_path / "rows.csv"), "--runs", name,
                    "--populations", "1", "--n", "8", "--workers", "1") == 0
    out = capsys.readouterr().out
    assert set(power._ARMS) == {(name, "flag")}
    assert "no-decision rule" not in out and "no decision by arm" not in out
