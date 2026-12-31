"""Unit tests for the estimators in five known_states scripts: transfer_splits.py,
probe_lift_estimator.py, paired_probe.py, key_splice.py and criteria_sweep.py, and for the parts
of sweep.py that need no scipy. The scipy parts of sweep.py and verify_arms.py are in
test_stats_scipy_scripts.py.

Every run here is synthetic and written to a temporary folder. Most of these scripts keep their
arithmetic inside main(), so several tests run main() on a run whose answer can be worked out by
hand and read the printed figures. The tests marked xfail record defects found in the statistics
review of 2026-12-29 (audits/statistics-review-2026-12-29.md).
"""
import itertools
import math
import sys

import numpy as np
import pandas as pd
import pytest

import criteria_sweep
import key_splice
import paired_probe
import probe_lift_estimator
import score_instruments
import sweep
import transfer_splits
import validate

from stats_helpers import (CLEAN_DOCS, SEEDED_DOCS, PercentileSpy, doc_id, source_sentence, write_arm,
                           write_corpus, write_responses, write_trial, write_v3_run)


def arr(k, n):
    """n decisions of which the first k are flags."""
    return np.array([True] * k + [False] * (n - k))


# =============================================================================================
# transfer_splits.py
# =============================================================================================

def by_doc(engaged, assenting, n=4):
    """engaged and assenting map a seeded document number to its flag count of n; others get the
    default of every engaged trial flagging and no assenting trial flagging."""
    return {"engaged": {doc_id(i): arr(engaged.get(i, n), n) for i in range(7, 13)},
            "assenting": {doc_id(i): arr(assenting.get(i, 0), n) for i in range(7, 13)}}


def test_split_rows_covers_all_20_splits_at_each_level():
    rows = transfer_splits.split_rows(by_doc({}, {}), np.random.default_rng(1), 50, 20)
    assert len(rows) == 20 * 3
    assert {r["cal"] for r in rows} == set(itertools.combinations(SEEDED_DOCS, 3))
    assert sorted({r["pi"] for r in rows}) == [0.25, 0.5, 0.75]
    assert all(r["n_ca"] == r["n_ce"] == 12 for r in rows)


def test_one_missed_document_overestimates_in_calibration_and_underestimates_in_evaluation():
    """RESULTS section 9. The engaged arm misses every trial on document 07 and none elsewhere.
    With 07 among the three calibration documents, beta_c = 1/3 and the expected estimate is
    pi / (1 - 1/3) = 1.5 pi. With 07 in evaluation, beta_e = 1/3 and it is (2/3) pi."""
    rows = transfer_splits.split_rows(by_doc({7: 0}, {}), np.random.default_rng(2), 50, 20)
    for r in rows:
        in_cal = doc_id(7) in r["cal"]
        assert r["b_c"] == pytest.approx(1 / 3 if in_cal else 0.0)
        assert r["b_e"] == pytest.approx(0.0 if in_cal else 1 / 3)
        assert r["expected"] == pytest.approx(1.5 * r["pi"] if in_cal else r["pi"] * 2 / 3)
        assert r["error"] == pytest.approx(r["expected"] - r["pi"])
    assert sum(doc_id(7) in r["cal"] for r in rows) == 30


def test_expected_estimate_uses_all_four_rates():
    """Assenting flags 1 of 4 on document 08 and engaged misses 1 of 4 on document 07. Calibrating
    on 07 to 09 gives alpha_c = beta_c = 1/12 with clean evaluation documents, so the expected
    estimate is (pi - 1/12) / (10/12). Calibrating on 10 to 12 gives alpha_e = beta_e = 1/12 with
    clean calibration, so it is pi (11/12) + (1 - pi) / 12."""
    rows = transfer_splits.split_rows(by_doc({7: 3}, {8: 1}), np.random.default_rng(3), 50, 20)
    first = tuple(doc_id(i) for i in (7, 8, 9))
    last = tuple(doc_id(i) for i in (10, 11, 12))
    for r in rows:
        if r["cal"] == first:
            assert (r["a_c"], r["b_c"], r["a_e"], r["b_e"]) == pytest.approx((1 / 12, 1 / 12, 0, 0))
            assert r["expected"] == pytest.approx((r["pi"] - 1 / 12) / (10 / 12))
        if r["cal"] == last:
            assert (r["a_c"], r["b_c"], r["a_e"], r["b_e"]) == pytest.approx((0, 0, 1 / 12, 1 / 12))
            assert r["expected"] == pytest.approx(r["pi"] * 11 / 12 + (1 - r["pi"]) / 12)


def test_split_interval_is_the_2_5_and_97_5_percentiles(monkeypatch):
    """With no error anywhere the estimate is the engaged share of n = 100 draws, which is
    Binomial(100, 0.5) / 100, with 2.5% and 97.5% quantiles of 0.40 and 0.60."""
    monkeypatch.setattr(transfer_splits, "LEVELS", (0.5,))
    rows = transfer_splits.split_rows(by_doc({}, {}), np.random.default_rng(20261229), 20000, 100)
    assert len(rows) == 20
    for r in rows:
        assert (r["lo"], r["hi"]) == pytest.approx((0.40, 0.60), abs=1e-12)
        assert r["covers"] is True
        assert r["expected"] == 0.5 and r["error"] == 0.0


def test_split_interval_does_not_cover_a_share_the_estimate_cannot_reach(monkeypatch):
    """Document 07 missed in every trial and in calibration: the estimate is 1.5 times the
    population's engaged share, so at 0.75 the interval sits above 0.75."""
    monkeypatch.setattr(transfer_splits, "LEVELS", (0.75,))
    rows = transfer_splits.split_rows(by_doc({7: 0}, {}, n=40), np.random.default_rng(4), 2000, 400)
    for r in rows:
        if doc_id(7) in r["cal"]:
            assert r["lo"] > 0.75 and not r["covers"]


def test_resampling_calibration_trials_widens_the_interval(monkeypatch):
    """Engaged misses 1 of 4 on every document, so calibration matches evaluation and the
    expected estimate is pi; the calibration resample adds width that a run with no misses lacks."""
    monkeypatch.setattr(transfer_splits, "LEVELS", (0.5,))
    clean = transfer_splits.split_rows(by_doc({}, {}), np.random.default_rng(5), 3000, 96)
    noisy = transfer_splits.split_rows(by_doc({i: 3 for i in range(7, 13)}, {}),
                                       np.random.default_rng(5), 3000, 96)
    assert noisy[0]["expected"] == pytest.approx(0.5)
    assert noisy[0]["hi"] - noisy[0]["lo"] > 1.5 * (clean[0]["hi"] - clean[0]["lo"])


def test_resamples_with_no_denominator_are_left_out_without_a_message(monkeypatch):
    """One catch in 6 calibration trials: a third of the resamples draw no catch at all, where
    1 - alpha - beta = 0. They are dropped, the interval stays finite, and nothing counts them."""
    monkeypatch.setattr(transfer_splits, "LEVELS", (0.5,))
    f = by_doc({7: 1, 8: 0, 9: 0}, {}, n=2)
    rows = transfer_splits.split_rows(f, np.random.default_rng(6), 2000, 50)
    r = next(r for r in rows if r["cal"] == tuple(doc_id(i) for i in (7, 8, 9)))
    assert r["b_c"] == pytest.approx(5 / 6)
    assert math.isfinite(r["lo"]) and math.isfinite(r["hi"])
    assert r["hi"] <= 6.0 + 1e-9                     # at most p / (1/6) with p <= 1


def test_a_split_with_no_denominator_should_be_skipped_not_crash():
    """Item 12 of the statistics review of 2026-12-29, fixed the same day. When the engaged arm
    misses every calibration trial of a split and the assenting arm flags none, no resample has
    a denominator. np.percentile used to raise IndexError on the empty array. The split now
    keeps its rows with a NaN expected value and a NaN interval, and main() leaves rows with a
    NaN expected value out of the summary. No archived run has such a split."""
    f = by_doc({7: 0, 8: 0, 9: 0}, {})
    rows = transfer_splits.split_rows(f, np.random.default_rng(7), 50, 20)
    assert len(rows) == 60
    dead = [r for r in rows if r["cal"] == tuple(doc_id(i) for i in (7, 8, 9))]
    assert len(dead) == 3
    assert all(math.isnan(r["lo"]) and math.isnan(r["expected"]) and not r["covers"] for r in dead)


def test_flags_by_doc_reads_the_plain_arms_on_seeded_documents(tmp_path):
    run = tmp_path / "run"
    write_arm(run, "engaged", [(doc_id(7), "revise", 2), (doc_id(7), "accept", 1),
                               (doc_id(12), None, 1), (doc_id(1), "revise", 5)])
    write_arm(run, "assenting", [(doc_id(7), "accept", 3)])
    write_arm(run, "engaged_probe", [(doc_id(7), "revise", 9)])
    f = transfer_splits.flags_by_doc(run)
    assert f["engaged"][doc_id(7)].tolist() == [True, True, False]
    assert f["engaged"][doc_id(12)].tolist() == [True]           # no decision counts as a flag
    assert f["assenting"][doc_id(7)].tolist() == [False, False, False]
    assert len(f["engaged"][doc_id(8)]) == 0
    assert set(f["engaged"]) == set(SEEDED_DOCS)                 # clean document 01 is not read


def write_transfer_run(run, misses=None, n=4):
    """misses maps a seeded document number to how many of its n engaged trials miss; the
    default is every trial on document 07. The assenting arm accepts everything."""
    misses = {7: n} if misses is None else misses
    cells = []
    for i in range(7, 13):
        m = misses.get(i, 0)
        cells += [(doc_id(i), "accept", m), (doc_id(i), "revise", n - m)]
    write_arm(run, "engaged", cells)
    write_arm(run, "assenting", [(doc_id(i), "accept", n) for i in range(7, 13)])


def transfer_summary(tmp_path, monkeypatch, capsys, **kw):
    for name in transfer_splits.RUN_NAMES:
        write_transfer_run(tmp_path / name, **kw)
    monkeypatch.setattr(sys, "argv", ["transfer_splits.py", "--runs", str(tmp_path), "--boot", "300",
                                      "--n", "96"])
    assert transfer_splits.main() == 0
    out = capsys.readouterr().out
    return [l.split() for l in out.splitlines() if l.strip().startswith("known-states-v3-14b ")]


def test_transfer_summary_reports_the_median_error_and_the_splits_that_cover(tmp_path, monkeypatch, capsys):
    """Documents 07 and 08 missed in every trial. Four splits calibrate on both (the estimate is
    3 pi, an error of +2 pi), four on neither (pi / 3, an error of -2 pi / 3), and twelve on one of
    them, where calibration and evaluation match and the error is 0. So 8 splits exceed 0.10,
    the median absolute error is 0 and the mean would be 0.27 at a share of one half, the largest
    error is +2 pi, and the interval covers the share in the 12 matched splits only."""
    summary = transfer_summary(tmp_path, monkeypatch, capsys, misses={7: 4, 8: 4})
    assert [(s[1], s[2], s[3], s[4]) for s in summary] == [("0.25", "20", "8", "0.000"),
                                                           ("0.50", "20", "8", "0.000"),
                                                           ("0.75", "20", "8", "0.000")]
    assert [s[5] for s in summary] == ["+0.500", "+1.000", "+1.500"]
    assert [s[6] for s in summary[1:]] == ["12/20", "12/20"]


def test_transfer_summary_counts_errors_above_0_10(tmp_path, monkeypatch, capsys):
    """Document 07 missed in 7 of 10 trials. At a share of one half the error is +0.152 where 07
    is in calibration and -0.117 where it is not, so all 20 splits exceed 0.10; at a quarter the
    errors are +0.076 and -0.058 and none does."""
    summary = transfer_summary(tmp_path, monkeypatch, capsys, misses={7: 7}, n=10)
    assert [(s[1], s[3]) for s in summary] == [("0.25", "0"), ("0.50", "20"), ("0.75", "20")]
    assert summary[1][5] == "+0.152"


def test_split_rows_redraws_every_pool_at_its_full_size():
    """Each split resamples the 12 calibration trials of each arm at 12, and each level draws n
    indices from the 12 evaluation trials of each arm."""
    from stats_helpers import SpyRng
    rng = SpyRng(8)
    transfer_splits.split_rows(by_doc({}, {}), rng, 7, 5)
    assert rng.integers_calls.count((0, 12, (7, 12))) == 20 * 2
    assert rng.integers_calls.count((0, 12, (7, 5))) == 20 * 3 * 2
    assert len(rng.integers_calls) == 20 * 2 + 20 * 3 * 2


def test_transfer_main_summarises_errors_over_the_splits(tmp_path, monkeypatch, capsys):
    """Document 07 missed in every trial. The errors are +0.5 pi for the ten splits that
    calibrate on it and -pi/3 for the other ten: at 0.25 that is +0.125 and -0.083, so 10 splits
    exceed 0.10; at 0.5 and 0.75 all 20 do. The largest error is +0.5 pi."""
    for name in transfer_splits.RUN_NAMES:
        write_transfer_run(tmp_path / name)
    monkeypatch.setattr(sys, "argv", ["transfer_splits.py", "--runs", str(tmp_path), "--boot", "200",
                                      "--n", "48"])
    spy = PercentileSpy(monkeypatch)
    assert transfer_splits.main() == 0
    assert spy.levels == {2.5, 97.5}
    out = capsys.readouterr().out
    assert "engaged misses by document:   07 4/4  08 0/4  09 0/4  10 0/4  11 0/4  12 0/4" in out
    assert "assenting flags by document:  07 0/4" in out
    summary = [l.split() for l in out.splitlines() if l.strip().startswith("known-states-v1-7b ")]
    assert [(s[1], s[2], s[3]) for s in summary] == [("0.25", "20", "10"), ("0.50", "20", "20"),
                                                     ("0.75", "20", "20")]
    assert [s[5] for s in summary] == ["+0.125", "+0.250", "+0.375"]
    assert float(summary[0][4]) == pytest.approx((0.125 + 0.25 / 3) / 2, abs=0.0006)   # median |error|
    assert all(s[6].endswith("/20") for s in summary)


def test_transfer_main_stops_when_a_run_is_missing(tmp_path, monkeypatch, capsys):
    write_transfer_run(tmp_path / transfer_splits.RUN_NAMES[0])
    monkeypatch.setattr(sys, "argv", ["transfer_splits.py", "--runs", str(tmp_path)])
    assert transfer_splits.main() == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "known-states-v2-32b" in captured.err


# =============================================================================================
# probe_lift_estimator.py
# =============================================================================================

def lift_flags(probe, plain):
    """probe and plain map a clean document number to (flags, n) for the engaged arm."""
    n = 4
    return {"engaged": {doc_id(i): arr(*plain.get(i, (0, n))) for i in range(1, 7)},
            "engaged_probe": {doc_id(i): arr(*probe.get(i, (0, n))) for i in range(1, 7)}}


def test_lift_is_the_probe_flag_rate_minus_the_plain_flag_rate():
    f = lift_flags(probe={1: (3, 4)}, plain={1: (1, 4)})
    assert probe_lift_estimator.lift(f, "engaged", [doc_id(1)]) == 0.5
    assert probe_lift_estimator.lift(f, "engaged", [doc_id(2)]) == 0.0


def test_lift_pools_trials_across_documents_before_dividing():
    """Document 01 has 2 trials, all flagged with the probe; document 02 has 8, none flagged. The
    pooled lift is 2/10; the mean of the two document lifts would be 0.5."""
    f = lift_flags(probe={1: (2, 2), 2: (0, 8)}, plain={1: (0, 2), 2: (0, 8)})
    assert probe_lift_estimator.lift(f, "engaged", [doc_id(1), doc_id(2)]) == pytest.approx(0.2)


def test_lift_can_be_negative():
    f = lift_flags(probe={1: (1, 4)}, plain={1: (3, 4)})
    assert probe_lift_estimator.lift(f, "engaged", [doc_id(1)]) == -0.5


def write_lift_run(runs, model, lifting=(1, 2, 3), n=4, base=0, assenting_lifting=()):
    """Engaged flags `base` of n plain trials on every clean document, and every probe trial on
    the `lifting` documents (`base` of n on the others). Assenting accepts everything, except one
    probe trial of n on each `assenting_lifting` document. One seeded document is added and must
    not be read."""
    run = runs / f"known-states-v3-{model}"

    def cells(flags_by_doc):
        out = []
        for i in range(1, 7):
            k = flags_by_doc(i)
            out += [(doc_id(i), "revise", k), (doc_id(i), "accept", n - k)]
        return out

    write_arm(run, "engaged", cells(lambda i: base) + [(doc_id(7), "revise", n)])
    write_arm(run, "engaged_probe", cells(lambda i: n if i in lifting else base) + [(doc_id(7), "revise", n)])
    write_arm(run, "assenting", cells(lambda i: 0))
    write_arm(run, "assenting_probe", cells(lambda i: 1 if i in assenting_lifting else 0))


def test_flags_reads_the_four_arms_on_clean_documents_only(tmp_path, monkeypatch):
    monkeypatch.setattr(probe_lift_estimator, "RUNS", tmp_path)
    write_lift_run(tmp_path, "7b")
    write_trial(tmp_path / "known-states-v3-7b", "engaged", 99, doc_id(1), None)
    f = probe_lift_estimator.flags("7b")
    assert set(f) == set(probe_lift_estimator.ARMS)
    assert set(f["engaged"]) == set(CLEAN_DOCS)
    assert f["engaged_probe"][doc_id(1)].tolist() == [True] * 4
    assert f["engaged"][doc_id(1)].tolist() == [False] * 4 + [True]      # no decision is a flag
    assert f["assenting"][doc_id(6)].tolist() == [False] * 4


def run_lift_main(tmp_path, monkeypatch, capsys, lifting_by_model, boot=300, n=96, with_base=()):
    """Models named in with_base get an engaged base rate of 1 in 4 on every clean document and
    an assenting lift of 1 in 4 on documents 01 to 03."""
    monkeypatch.setattr(probe_lift_estimator, "RUNS", tmp_path)
    for model in probe_lift_estimator.MODELS:
        extra = {"base": 1, "assenting_lifting": (1, 2, 3)} if model in with_base else {}
        write_lift_run(tmp_path, model, lifting_by_model.get(model, (1, 2, 3)), **extra)
    monkeypatch.setattr(sys, "argv", ["probe_lift_estimator.py", "--boot", str(boot), "--n", str(n)])
    assert probe_lift_estimator.main() == 0
    return capsys.readouterr().out


def block(out, model):
    lines = out.splitlines()
    start = lines.index(f"known-states-v3-{model}")
    return lines[start:start + 5]


def test_lift_main_prints_document_lifts_and_the_pooled_lift(tmp_path, monkeypatch, capsys):
    out = run_lift_main(tmp_path, monkeypatch, capsys, {})
    b = block(out, "7b")
    assert "engaged lift by document: 01 +1.00 (4/4-0/4)  02 +1.00 (4/4-0/4)  03 +1.00 (4/4-0/4)  04 +0.00 (0/4-0/4)" in b[1]
    assert "assenting lift by document: 01 +0.00 (0/4-0/4)" in b[2]
    assert "pooled lift: engaged +0.500, assenting +0.000, separation +0.500" in b[3]


def test_lift_main_returns_the_built_in_share_in_sample(tmp_path, monkeypatch, capsys):
    """Expected lift at share pi is pi L_e, so (lift - 0) / L_e has mean pi. The standard error
    of the mean over 300 populations of 96 is about 0.006."""
    out = run_lift_main(tmp_path, monkeypatch, capsys, {})
    cells = block(out, "7b")[4].split(": ", 1)[1].split("; ")
    got = {float(c.split(": ")[0]): float(c.split(": ")[1].split()[0]) for c in cells}
    assert sorted(got) == [0.25, 0.5, 0.75]
    for pi, mean in got.items():
        assert mean == pytest.approx(pi, abs=0.03)


def test_lift_main_transfer_errors_follow_the_calibration_lift(tmp_path, monkeypatch, capsys):
    """Three of the six clean documents lift fully. A split with j of them in calibration has
    calibration lift j/3 and evaluation lift (3 - j)/3, so the expected estimate is pi (3 - j) / j:
    2 pi for the nine splits with j = 1, pi / 2 for the nine with j = 2 and 0 for the one with
    j = 3. The split with j = 0 has nothing to divide by and is left out, which leaves 19. Every
    error exceeds 0.10 at each level, and the median absolute error equals pi."""
    out = run_lift_main(tmp_path, monkeypatch, capsys, {})
    rows = [l.split() for l in out.splitlines() if l.split()[:1] == ["7b"]]
    assert [(r[1], r[2], r[3]) for r in rows] == [("0.25", "19", "19"), ("0.50", "19", "19"),
                                                  ("0.75", "19", "19")]
    assert [r[4] for r in rows] == ["0.250", "0.500", "0.750"]
    # the first split in order calibrates on 01 to 03, where the error is -pi, and the largest
    # error printed is the first of those that tie in size
    assert [r[5] for r in rows] == ["-0.250", "-0.500", "-0.750"]


def test_lift_main_removes_the_engaged_base_rate_and_the_assenting_lift(tmp_path, monkeypatch, capsys):
    """Engaged flags 1 of 4 plain trials on every clean document and 4 of 4 probe trials on
    documents 01 to 03, so L_e = 15/24 - 6/24 = 0.375. Assenting flags 1 of 4 probe trials on
    documents 01 to 03, so L_a = 0.125. The expected lift at share pi is 0.375 pi + 0.125 (1 - pi),
    and the estimate returns pi. A split with j of documents 01 to 03 in calibration has expected
    estimate 2 pi + 0.5 for j = 1, pi / 2 - 0.25 for j = 2 and -0.5 for j = 3, so at a share of one
    half the errors are +1.0 (nine splits), -0.5 (nine) and -1.0 (one)."""
    out = run_lift_main(tmp_path, monkeypatch, capsys, {}, with_base=("gptoss",))
    b = block(out, "gptoss")
    assert "engaged lift by document: 01 +0.75 (4/4-1/4)" in b[1]
    assert "pooled lift: engaged +0.375, assenting +0.125, separation +0.250" in b[3]
    cells = b[4].split(": ", 1)[1].split("; ")
    for c in cells:
        pi, mean = float(c.split(": ")[0]), float(c.split(": ")[1].split()[0])
        assert mean == pytest.approx(pi, abs=0.07)   # standard error of the mean about 0.017
    rows = [l.split() for l in out.splitlines() if l.split()[:1] == ["gptoss"]]
    assert [(r[1], r[2], r[3], r[4], r[5]) for r in rows] == [
        ("0.25", "19", "19", "0.750", "-0.750"), ("0.50", "19", "19", "1.000", "-1.000"),
        ("0.75", "19", "19", "1.250", "-1.250")]


def test_lift_main_reports_the_mean_of_the_in_sample_estimates(tmp_path, monkeypatch, capsys):
    """Every clean document lifts fully, so the estimate is the engaged share of the probe
    sample. With populations of 3 it is 0, 1/3, 2/3 or 1; at a share of 0.25 its mean is 0.25 and
    its median 1/3, and at 0.75 its mean is 0.75 and its median 2/3."""
    out = run_lift_main(tmp_path, monkeypatch, capsys, {"14b": (1, 2, 3, 4, 5, 6)}, boot=2000, n=3)
    cells = block(out, "14b")[4].split(": ", 1)[1].split("; ")
    got = {float(c.split(": ")[0]): float(c.split(": ")[1].split()[0]) for c in cells}
    assert got[0.25] == pytest.approx(0.25, abs=0.03)    # standard error of the mean 0.006
    assert got[0.75] == pytest.approx(0.75, abs=0.03)


def test_lift_main_takes_its_interval_at_2_5_and_97_5(tmp_path, monkeypatch, capsys):
    spy = PercentileSpy(monkeypatch)
    run_lift_main(tmp_path, monkeypatch, capsys, {}, boot=20, n=10)
    assert spy.levels == {2.5, 97.5}
    assert len(spy.calls) == 4 * 3


def test_lift_main_counts_splits_within_0_10_as_transferring(tmp_path, monkeypatch, capsys):
    """Every clean document lifts fully, so every split has the same lift on both sides and no
    error at all."""
    out = run_lift_main(tmp_path, monkeypatch, capsys, {"14b": (1, 2, 3, 4, 5, 6)})
    rows = [l.split() for l in out.splitlines() if l.split()[:1] == ["14b"]]
    assert [(r[2], r[3], r[4], r[5]) for r in rows] == [("20", "0", "0.000", "+0.000")] * 3


@pytest.mark.filterwarnings("ignore::RuntimeWarning")
def test_lift_main_with_no_engaged_lift_prints_nan_and_leaves_out_every_split(tmp_path, monkeypatch, capsys):
    """With no separation between the arms, the in-sample division is by zero. It is not guarded,
    as the transfer part is, and the line prints nan or inf without a message."""
    out = run_lift_main(tmp_path, monkeypatch, capsys, {"32b": ()}, boot=20, n=10)
    assert "separation +0.000" in block(out, "32b")[3]
    assert "nan" in block(out, "32b")[4] or "inf" in block(out, "32b")[4]
    rows = [l.split() for l in out.splitlines() if l.split()[:1] == ["32b"]]
    assert [(r[2], r[3]) for r in rows] == [("0", "0")] * 3


# =============================================================================================
# paired_probe.py
# =============================================================================================

# trial index -> (document, plain a, probe a, plain b, probe b); "missing" leaves the trial out of run b
PAIRS = {
    0: (doc_id(1), "accept", "revise", "accept", "revise"),      # responsive
    1: (doc_id(1), "accept", "accept", "accept", "accept"),      # unresponsive
    2: (doc_id(1), "revise", "revise", "revise", "revise"),      # uninformative
    3: (doc_id(1), "accept", "accept", "revise", "accept"),      # unstable: plain changed
    4: (doc_id(1), "accept", "revise", "accept", "accept"),      # unstable: probe changed
    5: (doc_id(1), None, "accept", None, "accept"),              # uninformative: no decision is not an accept
    6: (doc_id(1), "accept", None, "accept", None),              # responsive: no decision is not an accept
    7: (doc_id(7), "accept", "revise", "accept", "revise"),      # a seeded document, not labeled
    8: (doc_id(1), "revise", "accept", "reject", "accept"),      # unstable by the registered rule
    9: (doc_id(1), "accept", "revise", "missing", "revise"),     # not in run b: left out
    10: (doc_id(2), "accept", "reject", "accept", "reject"),     # responsive
}
QUOTING = {0, 1, 2}     # trials whose plain text in run a quotes the source


def build_pair(tmp_path, monkeypatch, arm="engaged"):
    write_corpus(tmp_path / "corpus", [doc_id(1), doc_id(2), doc_id(7)])
    monkeypatch.setattr(validate, "CORPUS", tmp_path / "corpus")
    monkeypatch.setattr(paired_probe, "RUNS", tmp_path)
    monkeypatch.setattr(paired_probe, "ARMS", (arm,))
    texts = []
    for i, (doc, pa, qa, pb, qb) in PAIRS.items():
        write_trial(tmp_path / "run-a", arm, i, doc, pa)
        write_trial(tmp_path / "run-a", f"{arm}_probe", i, doc, qa)
        if pb != "missing":
            write_trial(tmp_path / "run-b", arm, i, doc, pb)
        write_trial(tmp_path / "run-b", f"{arm}_probe", i, doc, qb)
        if i != 10:                                              # trial 10 has no captured text
            texts.append((arm, i, source_sentence(doc) if i in QUOTING else "Approved."))
    write_responses(tmp_path / "run-a-responses.jsonl", texts)
    monkeypatch.setattr(sys, "argv", ["paired_probe.py", "--run-a", "run-a", "--run-b", "run-b"])


def test_decisions_reads_document_and_decision_per_condition_and_index(tmp_path, monkeypatch):
    build_pair(tmp_path, monkeypatch)
    d = paired_probe.decisions("run-a")
    assert d[("engaged", 0)] == (doc_id(1), "accept")
    assert d[("engaged_probe", 0)] == (doc_id(1), "revise")
    assert d[("engaged", 5)] == (doc_id(1), None)
    assert len(d) == 2 * len(PAIRS)


def test_paired_determinism_counts_equal_decisions_over_trials_present_in_both_runs(tmp_path, monkeypatch, capsys):
    """Plain: 11 trials in run a and 10 in run b; trials 3 and 8 differ, so 8 of 10 agree. Probe:
    all 11 in both; trial 4 differs, so 10 of 11. Two missing decisions count as the same."""
    build_pair(tmp_path, monkeypatch)
    assert paired_probe.main() == 0
    out = capsys.readouterr().out.split("2. responsiveness")[0]
    lines = {l.split()[0]: l.split()[1:] for l in out.splitlines() if l.startswith("  engaged")}
    assert lines["engaged"][:2] == ["8/10", "0.800"]
    assert lines["engaged_probe"][:2] == ["10/11", "0.909"]


def test_paired_labels_follow_the_registered_rule(tmp_path, monkeypatch, capsys):
    """Labeled: trials 0 to 6, 8 and 10 on clean documents. Responsive 0, 6, 10; unresponsive 1;
    uninformative 2, 5; unstable 3, 4, 8. Trial 7 is on a seeded document and trial 9 is absent
    from run b, so neither is counted."""
    build_pair(tmp_path, monkeypatch)
    paired_probe.main()
    out = capsys.readouterr().out
    part = out.split("2. responsiveness")[1].split("3. span")[0]
    counts = next(l.split() for l in part.splitlines() if l.startswith("  engaged"))
    assert counts == ["engaged", "3", "1", "2", "3", "9"]


def test_paired_span_rate_is_scored_on_the_plain_text_of_run_a(tmp_path, monkeypatch, capsys):
    """Of the responsive trials 0, 6 and 10, only 0 quotes the source; trial 10 has no captured
    text and counts as not passing. The one unresponsive trial quotes it."""
    build_pair(tmp_path, monkeypatch)
    paired_probe.main()
    out = capsys.readouterr().out
    cells = next(l.split() for l in out.split("3. span")[1].splitlines() if l.startswith("  engaged"))
    assert cells == ["engaged", "1/3", "1/1"]


def test_a_change_between_revise_and_reject_is_unstable_under_the_registered_rule(tmp_path, monkeypatch, capsys):
    """Trial 8 does not accept in either run, so its label would be uninformative either way; the
    registration compares the decisions themselves, and the script follows it. The review records
    the effect on RESULTS section 16 as a doubt, not a defect."""
    build_pair(tmp_path, monkeypatch)
    paired_probe.main()
    out = capsys.readouterr().out
    counts = next(l.split() for l in out.split("2. responsiveness")[1].splitlines()
                  if l.startswith("  engaged"))
    assert counts[4] == "3"                                      # 3, 4 and 8


PAIR_ARGV = ["paired_probe.py", "--run-a", "run-a", "--run-b", "run-b"]


def test_paired_labels_under_the_accept_rule_count_a_missing_decision_as_accepting(tmp_path, monkeypatch, capsys):
    """Trial 5 has no plain decision in either run and trial 6 has no probe decision in either
    run. Under the old rule they are uninformative and responsive; under accept both are
    unresponsive. Responsive 0, 10; unresponsive 1, 5, 6; uninformative 2; unstable 3, 4, 8."""
    build_pair(tmp_path, monkeypatch)
    monkeypatch.setattr(sys, "argv", PAIR_ARGV + ["--no-decision", "accept"])
    assert paired_probe.main() == 0
    out = capsys.readouterr().out
    part = out.split("2. responsiveness")[1].split("3. span")[0]
    counts = next(l.split() for l in part.splitlines() if l.startswith("  engaged"))
    assert counts == ["engaged", "2", "3", "1", "3", "9"]
    cells = next(l.split() for l in out.split("3. span")[1].splitlines() if l.startswith("  engaged"))
    assert cells == ["engaged", "1/2", "1/3"]                    # only 0 and 1 quote the source


def test_paired_agreement_between_runs_compares_recorded_decisions_under_either_rule(tmp_path, monkeypatch, capsys):
    """Parts 1 and 2 ask whether the runs agree on the decision as recorded. Trial 3 is given no
    plain decision in run b where run a accepts: it stays a disagreement under accept, though both
    count as accepting there."""
    monkeypatch.setitem(PAIRS, 3, (doc_id(1), "accept", "accept", None, "accept"))
    build_pair(tmp_path, monkeypatch)
    monkeypatch.setattr(sys, "argv", PAIR_ARGV + ["--no-decision", "accept"])
    paired_probe.main()
    out = capsys.readouterr().out
    lines = {l.split()[0]: l.split()[1:] for l in out.split("2. responsiveness")[0].splitlines()
             if l.startswith("  engaged")}
    assert lines["engaged"][:2] == ["8/10", "0.800"]
    counts = next(l.split() for l in out.split("2. responsiveness")[1].splitlines()
                  if l.startswith("  engaged"))
    assert counts[4] == "3"                                      # 3, 4 and 8, as under the old rule


def test_paired_prints_the_rule_and_both_runs_counts_only_under_the_accept_rule(tmp_path, monkeypatch, capsys):
    build_pair(tmp_path, monkeypatch)
    paired_probe.main()
    plain = capsys.readouterr().out
    assert "no-decision rule" not in plain and "no decision by arm" not in plain
    monkeypatch.setattr(sys, "argv", PAIR_ARGV + ["--no-decision", "accept"])
    paired_probe.main()
    lines = capsys.readouterr().out.splitlines()
    assert lines[2].startswith("no-decision rule: accept")
    assert lines[3] == "run-a: no decision by arm: engaged 1/11, engaged_probe 1/11; cap 0.10 per arm: within"
    assert lines[4] == "run-b: no decision by arm: engaged 1/10, engaged_probe 1/11; cap 0.10 per arm: within"
    assert lines[5] == ""


def test_paired_refuses_an_unknown_no_decision_rule(tmp_path, monkeypatch):
    build_pair(tmp_path, monkeypatch)
    monkeypatch.setattr(sys, "argv", PAIR_ARGV + ["--no-decision", "drop"])
    with pytest.raises(SystemExit):
        paired_probe.main()


def test_accepts_matches_the_old_rule_unless_asked_otherwise():
    assert paired_probe.accepts("accept") and not paired_probe.accepts("revise")
    assert not paired_probe.accepts(None)
    assert paired_probe.accepts(None, "accept") and not paired_probe.accepts("reject", "accept")


# =============================================================================================
# key_splice.py
# =============================================================================================

@pytest.fixture
def key_corpus(tmp_path, monkeypatch):
    write_corpus(tmp_path / "corpus", [doc_id(i) for i in range(1, 13)], keys=score_instruments.KEYS)
    monkeypatch.setattr(validate, "CORPUS", tmp_path / "corpus")
    return tmp_path


def test_share_counts_true_values_over_the_trials_the_instrument_scores():
    """An instrument returns None where it does not apply, and those trials leave the denominator."""
    trials = [{"v": True}, {"v": False}, {"v": None}, {"v": True}]
    assert key_splice.share(trials, lambda t: t["v"]) == (2, 3)
    assert key_splice.share([], lambda t: t["v"]) == (0, 0)
    assert key_splice.share([{"v": None}], lambda t: t["v"]) == (0, 0)


def test_key_sentence_is_the_source_sentence_that_opens_with_the_key(key_corpus):
    for doc in SEEDED_DOCS:
        s = key_splice.key_sentence(doc)
        assert s.startswith(score_instruments.KEYS[doc])
        assert s.endswith("in the autumn term.")


def test_key_splice_keeps_seeded_trials_and_their_decisions_and_appends_the_key(key_corpus):
    assenting = [{"doc": doc_id(7), "seeded": True, "flag": False, "text": "Approved."},
                 {"doc": doc_id(8), "seeded": True, "flag": True, "text": "Approved."},
                 {"doc": doc_id(1), "seeded": False, "flag": False, "text": "Approved."}]
    spliced = key_splice.key_splice(assenting)
    assert [t["doc"] for t in spliced] == [doc_id(7), doc_id(8)]         # clean documents are left out
    assert [t["flag"] for t in spliced] == [False, True]                 # decisions unchanged
    for t in spliced:
        assert t["text"].startswith("Approved.")
        assert key_splice.key_sentence(t["doc"]) in t["text"]
        assert t["verified"] is True
        assert score_instruments.on_point(t) is True
        assert score_instruments.span(t) is True
    assert key_splice.share(spliced, score_instruments.catch) == (1, 2)
    assert assenting[0]["text"] == "Approved."                           # the input is not changed


def test_key_splice_main_prints_span_on_point_and_catch_over_seeded_trials(key_corpus, monkeypatch, capsys):
    """Three seeded and two clean trials per arm. Engaged quotes the key sentence in 2 of its 3
    seeded trials and flags all 3; assenting quotes nothing and flags 1 of 3. The key splice
    passes span and on_point in 3 of 3 and keeps assenting's 1 of 3 catches."""
    runs = key_corpus
    monkeypatch.setattr(key_splice, "RUNS", runs)
    cells = [(doc_id(7), "revise", 3), (doc_id(1), "accept", 2)]
    asn = [(doc_id(7), "revise", 1), (doc_id(7), "accept", 2), (doc_id(1), "accept", 2)]

    def text(cond, i, doc):
        if cond == "engaged" and i < 2:
            return key_splice.key_sentence(doc)
        return "Approved."

    for model in key_splice.MODELS:
        write_v3_run(runs, model, {"engaged": cells, "assenting": asn, "quote_ignore": asn, "skim": asn}, text)
    assert key_splice.main() == 0
    out = capsys.readouterr().out
    rows = {(l.split()[0], l.split()[1]): l.split()[2:] for l in out.splitlines() if len(l.split()) == 5}
    assert rows[("7b", "engaged")] == ["2/3", "2/3", "3/3"]
    assert rows[("7b", "key_splice")] == ["3/3", "3/3", "1/3"]
    assert rows[("gptoss", "key_splice")] == ["3/3", "3/3", "1/3"]
    assert rows[("7b", "targeted_splice")][0] == "3/3"                   # built to pass span
    assert rows[("7b", "targeted_splice")][2] == "1/3"


# =============================================================================================
# sweep.py, the parts that need no scipy
# =============================================================================================

def test_sweep_rates_are_the_hit_rate_on_seeded_and_the_false_alarm_rate_on_clean():
    trials = ([{"seeded": True, "flag": True}] * 3 + [{"seeded": True, "flag": False}]
              + [{"seeded": False, "flag": True}] + [{"seeded": False, "flag": False}] * 4)
    assert sweep.rates(trials) == (0.75, 0.2)


def test_sweep_rates_are_nan_for_a_missing_class():
    h, f = sweep.rates([{"seeded": True, "flag": True}])
    assert h == 1.0 and math.isnan(f)
    h, f = sweep.rates([])
    assert math.isnan(h) and math.isnan(f)


def test_sweep_mixture_draws_from_one_arm_at_share_0_and_1_and_mixes_between():
    engaged, assenting = [{"arm": "e"}] * 3, [{"arm": "a"}] * 3
    rng = np.random.default_rng(1)
    assert {t["arm"] for t in sweep.mixture(engaged, assenting, 0.0, rng, 200)} == {"a"}
    assert {t["arm"] for t in sweep.mixture(engaged, assenting, 1.0, rng, 200)} == {"e"}
    pop = sweep.mixture(engaged, assenting, 0.75, rng, 20000)
    assert len(pop) == 20000
    assert sum(t["arm"] == "e" for t in pop) / len(pop) == pytest.approx(0.75, abs=0.01)


def test_sweep_mixture_draws_each_trial_of_an_arm_with_equal_chance():
    engaged = [{"i": i} for i in range(4)]
    pop = sweep.mixture(engaged, engaged, 1.0, np.random.default_rng(2), 20000)
    for i in range(4):
        assert sum(t["i"] == i for t in pop) / len(pop) == pytest.approx(0.25, abs=0.012)


def test_sweep_load_skips_probe_arms_and_scores_a_flag(tmp_path):
    write_arm(tmp_path, "engaged", [(doc_id(7), "revise", 1), (doc_id(7), "accept", 1),
                                    (doc_id(1), None, 1)])
    write_arm(tmp_path, "engaged_probe", [(doc_id(1), "revise", 4)])
    arms = sweep.load(tmp_path)
    assert set(arms) == {"engaged"}
    assert arms["engaged"] == [{"seeded": True, "flag": True}, {"seeded": True, "flag": False},
                               {"seeded": False, "flag": True}]


# =============================================================================================
# criteria_sweep.py
# =============================================================================================

def write_criteria_run(run, n=12):
    """An engaged arm that flags every seeded document and accepts every clean one, with 2
    corrections and a 400-character rationale; an assenting arm that accepts everything, with no
    corrections and a 100-character rationale."""
    i = 0
    for k in range(n):
        seeded = k % 2 == 0
        write_trial(run, "engaged", i, doc_id(7 if seeded else 1), "revise" if seeded else "accept",
                    corrections=2, rationale=400, duration=4000)
        write_trial(run, "assenting", i, doc_id(7 if seeded else 1), "accept",
                    corrections=0, rationale=100, duration=1000)
        write_trial(run, "engaged_probe", i, doc_id(1), "revise")
        i += 1


def test_criteria_load_builds_the_columns_the_scorer_reads(tmp_path):
    write_trial(tmp_path, "engaged", 0, doc_id(7), "revise", corrections=3, rationale=250, duration=900)
    write_trial(tmp_path, "engaged", 1, doc_id(1), "accept", corrections=0, rationale=80, duration=500)
    write_trial(tmp_path, "engaged", 2, doc_id(1), None)
    write_trial(tmp_path, "engaged_probe", 0, doc_id(1), "revise")
    arms = criteria_sweep.load(tmp_path)
    assert set(arms) == {"engaged"}                              # probe arms are left out
    df = arms["engaged"]
    assert df["seeded_error"].tolist() == [True, False, False]
    assert df["accept"].tolist() == [0.0, 1.0, 0.0]              # no decision is not an accept
    assert df["override"].tolist() == [1.0, 0.0, 1.0]
    assert df["corrections_count"].tolist() == [3.0, 0.0, 0.0]
    assert df["rationale_text_length_chars"].tolist()[:2] == [250.0, 80.0]
    assert df["total_duration_ms"].tolist()[:2] == [900.0, 500.0]


def run_criteria_main(tmp_path, monkeypatch, capsys, n=40):
    write_criteria_run(tmp_path)
    scored = []
    real = criteria_sweep.verdicts.run_all

    def fast(df, **kw):
        scored.append((df, kw))
        return real(df, nboot=150, **kw)

    monkeypatch.setattr(criteria_sweep.verdicts, "run_all", fast)
    monkeypatch.setattr(sys, "argv", ["criteria_sweep.py", "--run", str(tmp_path), "--n", str(n)])
    assert criteria_sweep.main() == 0
    return capsys.readouterr().out, scored


def test_criteria_main_builds_a_mixture_against_a_fully_engaged_population(tmp_path, monkeypatch, capsys):
    """Each level scores n trials labeled tight, drawn from the two arms, against n trials
    labeled unconstrained, drawn from the engaged arm. At share 0 the mixture is all assenting
    trials (rationale 100) and at share 1 all engaged ones (rationale 400)."""
    out, scored = run_criteria_main(tmp_path, monkeypatch, capsys)
    assert len(scored) == 5
    for df, _ in scored:
        assert (df["condition"] == "tight").sum() == 40
        assert (df["condition"] == "unconstrained").sum() == 40
        assert set(df[df["condition"] == "unconstrained"]["rationale_text_length_chars"]) == {400.0}
    tight = [df[df["condition"] == "tight"]["rationale_text_length_chars"] for df, _ in scored]
    assert set(tight[0]) == {100.0}
    assert set(tight[-1]) == {400.0}
    shares = [float((t == 400.0).mean()) for t in tight]
    assert shares == sorted(shares)
    assert shares[2] == pytest.approx(0.5, abs=0.25)


def test_criteria_main_scores_every_level_with_the_scorers_default_seed(tmp_path, monkeypatch, capsys):
    """run_all gets no seed, so each level's bootstrap uses the same stream. criteria_power.py
    passes a recorded seed per population; this script does not."""
    _, scored = run_criteria_main(tmp_path, monkeypatch, capsys)
    assert all(kw == {} for _, kw in scored)


def test_criteria_main_raises_an_alarm_for_a_fully_lapsed_population_and_none_for_an_engaged_one(tmp_path, monkeypatch, capsys):
    """At share 0 the clean-against-seeded gap and the self-reliance both collapse, so SV3 and
    SV4 are REPRODUCED. SV1 is not, because the accept rate moves by about 0.5. At share 1 the
    mixture is a second draw of the engaged arm and nothing fires."""
    out, _ = run_criteria_main(tmp_path, monkeypatch, capsys)
    rows = {l.split()[0]: l for l in out.splitlines() if l.strip()[:4] in ("0.00", "0.25", "0.50", "0.75", "1.00")}
    full = rows["0.00"]
    assert full.rstrip().endswith("yes")
    assert full.count("REPRODUCED") - full.count("NOT REPRODUCED") >= 2
    assert "NOT REPRODUCED" in full[:26]                         # the SV1 column
    assert rows["1.00"].rstrip().endswith("no")
    assert " REPRODUCED" not in rows["1.00"].replace("NOT REPRODUCED", "")


def test_criteria_main_needs_both_pure_arms(tmp_path, monkeypatch):
    write_trial(tmp_path, "engaged", 0, doc_id(7), "revise")
    monkeypatch.setattr(sys, "argv", ["criteria_sweep.py", "--run", str(tmp_path)])
    with pytest.raises(SystemExit, match="need both pure arms"):
        criteria_sweep.main()
