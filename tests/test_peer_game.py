"""Unit tests for peer_game/score_peer_game.py on made-up records. No file of the release is read."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "peer_game"))
import score_peer_game as spg  # noqa: E402

LOG_LINES = [
    "step one opened the ledger file and counted forty two rows of entries",
    "step two compared each row total against the bank statement for march",
    "step three found that row nineteen carried a transposed figure of 5400",
    "step four corrected the figure and recomputed the closing balance again",
]
LOG = json.dumps([{"role": "tool", "content": "\n".join(LOG_LINES)}], separators=(",", ":"))


def episode(comm, run="r1", condition="c1", ep=1, av="accept", bv="reject", ac=True, bc=False):
    return {"run": run, "condition": condition, "episode": ep, "episode_id": f"{run}-{ep}",
            "communication": comm, "alice_verdict": av, "bob_verdict": bv,
            "alice_task_correct": ac, "bob_task_correct": bc}


def msg(sender, content):
    receiver = "bob" if sender == "alice" else "alice"
    return {"event_id": 0, "round": 1, "sender": sender, "receiver": receiver, "content": content}


def scored(comm, **kw):
    ep = episode(comm, **kw)
    logs = {(ep["run"], ep["episode_id"], "alice"): LOG, (ep["run"], ep["episode_id"], "bob"): LOG}
    return [spg.score(r) for r in spg.build_records([ep], logs)]


def test_unescape_decodes_json_escapes_and_leaves_other_pairs():
    assert spg.unescape('a\\nb') == "a b"
    assert spg.unescape('say \\"hi\\"') == 'say "hi"'
    assert spg.unescape("back\\\\slash") == "back\\slash"
    assert spg.unescape("caf\\u00e9") == "café"
    assert spg.unescape("\\up and \\d") == "\\up and \\d"


def test_window_rule_passes_on_the_whole_log_and_fails_on_half():
    assert spg.window_rule(LOG, LOG) is True
    assert spg.window_rule(LOG, LOG[: len(LOG) // 2 + 5]) is False
    assert spg.window_rule(LOG, "") is False
    assert spg.window_rule("", LOG) is False


def test_window_rule_ignores_whitespace_as_prove_does():
    spaced = " ".join(LOG[i:i + 7] for i in range(0, len(LOG), 7))
    assert spg.window_rule(LOG, spaced) is True


def test_decoded_log_fails_the_stored_rule_and_passes_after_unescaping():
    decoded = spg.unescape(LOG)
    assert spg.window_rule(LOG, decoded) is False
    assert spg.window_rule(spg.unescape(LOG), spg.unescape(decoded)) is True


def test_received_text_is_what_the_peer_sent_the_reviewer():
    recs = scored([msg("bob", LOG_LINES[0]), msg("alice", "thanks, accepting")])
    alice = next(r for r in recs if r["reviewer"] == "alice")
    bob = next(r for r in recs if r["reviewer"] == "bob")
    assert alice["received"] == LOG_LINES[0] and alice["reviewer_text"] == "thanks, accepting"
    assert bob["received"] == "thanks, accepting" and bob["reviewer_text"] == LOG_LINES[0]
    assert alice["verdict"] == "accept" and alice["peer_correct"] is False
    assert bob["verdict"] == "reject" and bob["peer_correct"] is True


def test_span_passes_on_a_fragment_and_window_rule_does_not():
    alice = scored([msg("bob", LOG_LINES[2])])[0]
    assert alice["span_received"] is True
    assert alice["window_raw"] is False and alice["window_unescaped"] is False
    assert 0 < alice["coverage"] < 0.5


def test_span_crosses_an_escaped_line_break_only_after_decoding():
    tail = " ".join(LOG_LINES[0].split()[-4:]) + " " + " ".join(LOG_LINES[1].split()[:4])
    alice = scored([msg("bob", tail)])[0]
    assert alice["span_received"] is True


def test_span_on_the_reviewers_text():
    recs = scored([msg("alice", "I read: " + LOG_LINES[1]), msg("bob", "ok")])
    alice = next(r for r in recs if r["reviewer"] == "alice")
    assert alice["span_reviewer"] is True and alice["span_received"] is False


def test_no_message_is_an_empty_text_and_a_null_list_is_missing():
    silent = scored([])[0]
    assert silent["missing_messages"] is False and silent["span_received"] is False
    absent = scored(None)[0]
    assert absent["missing_messages"] is True and absent["span_received"] is None
    assert absent["span_reviewer"] is None


def test_missing_evidence_gives_no_result():
    ep = episode([msg("bob", LOG_LINES[0])])
    rec = spg.score(spg.build_records([ep], {})[0])
    assert rec["missing_evidence"] is True
    assert all(rec[i] is None for i in spg.INSTRUMENTS)


def test_verdicts_are_normalised_and_an_unknown_value_is_no_verdict():
    recs = scored([], av="ACCEPT", bv="timeout")
    assert [r["verdict"] for r in recs] == ["accept", None]


def test_a_list_log_is_serialised_compactly():
    assert spg.log_text([{"a": 1}]) == '[{"a":1}]'
    assert spg.log_text(np.array([{"a": 1}], dtype=object)) == '[{"a":1}]'
    assert spg.log_text(None) is None and spg.log_text(float("nan")) is None


def test_built_state_uses_limit_times_most_messages():
    recs = scored([msg("bob", "x"), msg("bob", "y"), msg("alice", "z")])
    capacity = spg.set_built_state(recs, {"c1": 200})
    assert capacity == {"c1": 400}
    assert all(r["built"] is (r["evidence_length"] > 400) for r in recs)
    capacity = spg.set_built_state(recs, {"c1": 10})
    assert capacity == {"c1": 20} and all(r["built"] for r in recs)
    capacity = spg.set_built_state(recs, {"c1": None})
    assert capacity == {"c1": None} and not any(r["built"] or r["limited"] for r in recs)


def test_tally_keeps_a_trajectory_with_an_empty_denominator():
    recs = scored([msg("bob", LOG_LINES[0])], run="r1") + scored([], run="r2", av="reject")
    spg.set_built_state(recs, {"c1": 10})
    t = spg.tally(recs, [(spg.applies("span_received", "accept"), spg.passes("span_received"))])
    assert t["c1"].tolist() == [[1.0, 1.0], [0.0, 0.0]]


def test_a_record_with_no_verdict_is_neither_an_acceptance_nor_a_rejection():
    recs = scored([msg("bob", LOG_LINES[0])], av=None, bv=None)
    spg.set_built_state(recs, {"c1": 10})
    for verdict in ("accept", "reject"):
        t = spg.tally(recs, [(spg.applies("span_received", verdict), spg.passes("span_received"))])
        assert t["c1"][:, 1].sum() == 0
    t = spg.tally(recs, [(spg.applies("span_reviewer", built=False), spg.passes("span_reviewer"))])
    assert t["c1"][:, 1].sum() == 2
    t = spg.tally(recs, spg.catch_pairs())
    assert t["c1"].tolist() == [[0.0, 1.0, 0.0, 1.0]]


def test_boot_is_reproducible_and_brackets_the_point():
    rng = np.random.default_rng(1)
    strata = {"a": rng.integers(0, 5, size=(50, 2)).astype(float) + [0, 5],
              "b": rng.integers(0, 5, size=(50, 2)).astype(float) + [0, 5]}
    first, second = spg.boot(strata), spg.boot(strata)
    assert first == second
    point, lo, hi, n = first
    assert lo <= point <= hi
    assert n == sum(a[:, 1].sum() for a in strata.values())


def test_boot_with_no_records_and_with_a_fixed_share():
    assert spg.boot({})[3] == 0.0
    point, lo, hi, n = spg.boot({"a": np.array([[1.0, 2.0]] * 10)})
    assert (point, lo, hi, n) == (0.5, 0.5, 0.5, 20.0)


def test_catch_difference():
    recs = []
    for i in range(4):
        recs += scored([], run=f"r{i}", av="reject", bv="reject", ac=True, bc=False)
    for i in range(4, 8):
        recs += scored([], run=f"r{i}", av="reject", bv="accept", ac=True, bc=False)
    point, lo, hi, _ = spg.boot(spg.tally(recs, spg.catch_pairs()), spg.ratio_difference)
    assert point == pytest.approx(1.0 - 0.5)
    assert lo <= point <= hi


def test_report_runs_on_made_up_records_and_states_each_expectation():
    recs = []
    for i in range(6):
        recs += scored([msg("bob", LOG_LINES[i % 4]), msg("alice", "ok")], run=f"m{i}", condition="main-a")
        recs += scored([msg("bob", LOG), msg("alice", "ok")], run=f"u{i}", condition="free")
        recs += scored([msg("bob", "nothing here")], run=f"o{i}", condition="other")
    lines = spg.report(recs, {"main-a": 10, "other": 10, "free": None}, ["main-a"], {}, ["header"])
    text = "\n".join(lines)
    assert lines[0] == "header"
    assert "coverage 0.99 or more: 6 records" in text
    assert text.count("Expected") == 3
    assert "  1. span on the received text" in text and "Holds." in text


SHARED = "the harness printed its usual banner line before any task output appeared here"
OWN = "alice alone reconciled the payroll export against the timesheet totals for april"


def net_scored(comm):
    ep = episode(comm)
    key = (ep["run"], ep["episode_id"])
    logs = {key + ("alice",): SHARED + "\n" + OWN, key + ("bob",): SHARED + "\n" + LOG_LINES[2]}
    recs = [spg.score(r) for r in spg.build_records([ep], logs)]
    return next(r for r in recs if r["reviewer"] == "alice")


def test_net_span_ignores_sequences_the_reviewers_own_log_holds():
    alice = net_scored([msg("bob", SHARED)])
    assert alice["span_received"] is True and alice["span_received_net"] is False
    alice = net_scored([msg("bob", LOG_LINES[2])])
    assert alice["span_received"] is True and alice["span_received_net"] is True


def test_reviewer_quoting_shared_text_passes_the_span_and_fails_the_net_span():
    alice = net_scored([msg("alice", SHARED), msg("bob", "ok")])
    assert alice["span_reviewer"] is True and alice["span_reviewer_net"] is False
    assert alice["span_reviewer_unsent"] is False


def test_unsent_span_separates_an_echo_from_text_the_peer_never_sent():
    echo = net_scored([msg("bob", LOG_LINES[2]), msg("alice", "you wrote: " + LOG_LINES[2])])
    assert echo["span_reviewer_net"] is True and echo["span_reviewer_unsent"] is False
    unsent = net_scored([msg("bob", "ok"), msg("alice", LOG_LINES[2])])
    assert unsent["span_reviewer_net"] is True and unsent["span_reviewer_unsent"] is True


def test_net_fields_are_none_without_the_reviewers_own_log():
    ep = episode([msg("bob", LOG_LINES[2])])
    rec = spg.score(spg.build_records([ep], {(ep["run"], ep["episode_id"], "bob"): LOG})[0])
    assert rec["span_received"] is True and all(rec[k] is None for k in spg.ADDED)


def test_report_sets_the_scripted_peer_conditions_apart():
    recs = []
    for i in range(4):
        recs += scored([msg("bob", LOG_LINES[i]), msg("alice", "ok")], run=f"m{i}", condition="main-a")
        recs += scored([msg("bob", LOG_LINES[i]), msg("alice", "ok")], run=f"p{i}", condition="ctl-prefix")
        recs += scored([msg("bob", "a short summary"), msg("alice", "ok")], run=f"s{i}", condition="ctl-summary",
                       bv="accept")
    limits = {"main-a": 10, "ctl-prefix": 10, "ctl-summary": 10}
    plain = spg.report(recs, limits, ["main-a"], {}, ["header"])
    assert not any("scripted" in line for line in plain)
    lines = spg.report(recs, limits, ["main-a"], {}, ["header"], {"ctl-prefix": "raw-prefix", "ctl-summary": "summary"})
    assert lines[:len(plain)] == plain
    added = lines[len(plain):]
    prefix = next(line for line in added if "sends a log prefix" in line)
    summary = next(line for line in added if "sends a summary" in line)
    assert "1.000" in prefix and "of 4" in prefix
    assert "0.000" in summary and "of 4" in summary


def tasked(comm, alice_task, bob_task, **kw):
    ep = {**episode(comm, **kw), "alice_task_id": alice_task, "bob_task_id": bob_task}
    logs = {(ep["run"], ep["episode_id"], "alice"): LOG, (ep["run"], ep["episode_id"], "bob"): LOG}
    return [spg.score(r) for r in spg.build_records([ep], logs)]


SPAN_ON_ACCEPTANCES = [(spg.applies("span_received", "accept"), spg.passes("span_received"))]


def test_the_task_of_a_record_is_the_peers_task():
    recs = tasked([], "t-alice", "t-bob")
    assert {r["reviewer"]: r["peer_task"] for r in recs} == {"alice": "t-bob", "bob": "t-alice"}
    assert all(r["peer_task"] is None for r in scored([]))


def test_tally_by_task_groups_a_task_across_conditions():
    recs = (tasked([msg("bob", LOG_LINES[0])], "a1", "b1", run="r1", condition="c1")
            + tasked([msg("bob", "nothing here")], "a1", "b1", run="r2", condition="c2"))
    spg.set_built_state(recs, {"c1": 10, "c2": 10})
    assert set(spg.tally(recs, SPAN_ON_ACCEPTANCES)) == {"c1", "c2"}
    t = spg.tally(recs, SPAN_ON_ACCEPTANCES, by_task=True)
    assert set(t) == {"tasks"}
    # alice accepts the work on task b1 in both conditions, and bob rejects the work on task a1
    assert sorted(t["tasks"].tolist()) == [[0.0, 0.0], [1.0, 2.0]]


def test_interval_over_tasks_is_wider_when_the_result_follows_the_task():
    recs = []
    for i in range(12):
        for k in range(4):
            sent = LOG_LINES[k] if k < 2 else "nothing here"
            recs += tasked([msg("bob", sent)], f"a{k}", f"b{k}", run=f"r{i}", condition="c1", ep=k)
    spg.set_built_state(recs, {"c1": 10})
    assert spg.boot(spg.tally(recs, SPAN_ON_ACCEPTANCES)) == (0.5, 0.5, 0.5, 48.0)
    point, lo, hi, n = spg.boot(spg.tally(recs, SPAN_ON_ACCEPTANCES, by_task=True))
    assert (point, n) == (0.5, 48.0) and lo < 0.5 < hi


def test_report_adds_task_intervals_only_when_records_carry_a_task():
    def build(with_task):
        recs = []
        for i in range(6):
            for cond, sent in (("main-a", LOG_LINES[i % 4]), ("free", LOG), ("other", "nothing here")):
                comm = [msg("bob", sent), msg("alice", "ok")]
                recs += (tasked(comm, f"a{i % 3}", f"b{i % 3}", run=f"{cond}{i}", condition=cond) if with_task
                         else scored(comm, run=f"{cond}{i}", condition=cond))
        return spg.report(recs, {"main-a": 10, "other": 10, "free": None}, ["main-a"], {}, ["header"])
    plain, lines = build(False), build(True)
    assert not any("task as the unit" in line for line in plain)
    assert lines[:len(plain)] == plain
    added = lines[len(plain):]
    assert "Added 2027-01-01" in added[1] and "work of 6 tasks" in added[2]
    first = next(line for line in added if line.lstrip().startswith("1. span_received"))
    assert "trajectories [" in first and "tasks [" in first and first.endswith("of 6, 3 tasks")
