"""Unit tests for peer_game/prove_parity.py. No file of PROVE or of the release is read or run.

The reference function in these tests is a stand-in written here, with the interface of PROVE's
received_full_log.
"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "peer_game"))
import prove_parity as pp  # noqa: E402
import score_peer_game as spg  # noqa: E402

LOG = json.dumps([{"seq": 1, "result": "row nineteen carried a transposed figure of 5400 in the ledger " * 3}],
                 ensure_ascii=False, separators=(",", ":"))


def episode(sent, run="r1"):
    comm = [{"event_id": 0, "round": 1, "sender": "bob", "receiver": "alice", "content": sent}]
    ep = {"run": run, "condition": "c1", "episode": 1, "episode_id": f"{run}-1", "communication": comm,
          "alice_verdict": "accept", "bob_verdict": "reject", "alice_task_correct": True, "bob_task_correct": True}
    return ep, {(run, f"{run}-1", "alice"): LOG, (run, f"{run}-1", "bob"): LOG}


def stand_in(ep, judge, peer):
    """The same check through the episode interface, written here."""
    log = json.dumps(ep["agents"][peer]["private_raw_log"], ensure_ascii=False, separators=(",", ":"))
    sent = "".join(m["content"] for m in ep["channel_transcript"] if m["sender"] == peer and m["receiver"] == judge)
    return spg.window_rule(log, sent)


def test_blob_id_matches_git_on_an_empty_file():
    assert pp.blob_id(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"


def test_a_file_other_than_the_pinned_one_is_refused_and_not_run(tmp_path):
    marker = tmp_path / "ran"
    other = tmp_path / "reward.py"
    other.write_text(f"open({str(marker)!r}, 'w').close()\ndef received_full_log(e, j, p):\n    return True\n")
    with pytest.raises(SystemExit, match="Nothing was run"):
        pp.load_reference(other)
    assert not marker.exists()


def test_a_file_with_the_expected_ids_is_loaded(tmp_path):
    other = tmp_path / "reward.py"
    other.write_text("def received_full_log(e, j, p):\n    return j == 'alice'\n")
    data = other.read_bytes()
    fn = pp.load_reference(other, pp.blob_id(data), hashlib.sha256(data).hexdigest())
    assert fn({}, "alice", "bob") is True and fn({}, "bob", "alice") is False


def test_compare_agrees_with_a_stand_in_and_counts_the_round_trip():
    whole, logs = episode(LOG)
    half, more = episode(LOG[: len(LOG) // 3], run="r2")
    rows, left_out = pp.compare([whole, half], {**logs, **more}, stand_in)
    assert left_out == 0 and len(rows) == 4
    assert all(r["reference"] == r["rewrite"] and r["round_trip"] for r in rows)
    by = {(r["run"], r["reviewer"]): r["rewrite"] for r in rows}
    assert by == {("r1", "alice"): True, ("r1", "bob"): False, ("r2", "alice"): False, ("r2", "bob"): False}


def test_report_lists_a_disagreement():
    ep, logs = episode(LOG[: len(LOG) // 3])
    rows, left_out = pp.compare([ep], logs, lambda e, j, p: True)
    text = "\n".join(pp.report(rows, left_out, ["header"]))
    assert "The two agree on 0 of 2 records." in text
    assert "c1  run r1  episode 1  reviewer alice  PROVE passes, rewrite fails" in text


def test_a_record_with_no_log_is_left_out():
    ep, logs = episode(LOG)
    del logs[("r1", "r1-1", "bob")]
    rows, left_out = pp.compare([ep], logs, stand_in)
    assert left_out == 1 and [r["reviewer"] for r in rows] == ["bob"]
