"""Two scripts that used to go wrong without an error.

transfer_splits.py skipped a run it could not find and still exited 0. criteria_power.py wrote
over its archived CSV whenever it ran with its default path. Both now stop with a message.
"""
import sys

import pytest

import transfer_splits


def run_main(module, monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", [module.__name__ + ".py", *args])
    return module.main()


# --- transfer_splits.py ---------------------------------------------------------------------

def test_transfer_splits_stops_when_every_run_is_missing(tmp_path, monkeypatch, capsys):
    assert run_main(transfer_splits, monkeypatch, "--runs", str(tmp_path)) == 2
    out, err = capsys.readouterr()
    assert out == ""
    for name in transfer_splits.RUN_NAMES:
        assert name in err


def test_transfer_splits_names_the_one_missing_run(tmp_path, monkeypatch, capsys):
    absent = "known-states-v2-32b"
    for name in transfer_splits.RUN_NAMES:
        if name != absent:
            (tmp_path / name).mkdir()
    assert run_main(transfer_splits, monkeypatch, "--runs", str(tmp_path)) == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert absent in err
    assert "analyze_32b_v2.sh" in err
    assert "known-states-v3-7b" not in err


# --- criteria_power.py ----------------------------------------------------------------------

def test_criteria_power_does_not_write_over_an_existing_csv(tmp_path, monkeypatch, capsys):
    pytest.importorskip("pandas", reason="criteria_power.py scores with lib/verdicts.py, which needs pandas")
    import criteria_power

    archived = tmp_path / "criteria-power.csv"
    archived.write_text("the archived rows\n")
    assert run_main(criteria_power, monkeypatch, "--csv", str(archived)) == 2
    assert archived.read_text() == "the archived rows\n"
    out, err = capsys.readouterr()
    assert out == ""
    assert "--overwrite" in err and "--csv" in err


def test_criteria_power_default_path_is_the_archived_csv():
    pytest.importorskip("pandas", reason="criteria_power.py scores with lib/verdicts.py, which needs pandas")
    import criteria_power

    default = criteria_power.HERE / "runs" / "criteria-power.csv"
    assert default.exists(), "the archived CSV is what the default path would write over"
