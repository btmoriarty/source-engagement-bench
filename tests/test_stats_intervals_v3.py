"""Unit tests for known_states/intervals_v3.py: Newcombe's interval for a difference of two
proportions, the cluster bootstrap by document, and the script's four sections on a synthetic run.

The Newcombe values are the worked examples of Newcombe (1998), "Interval estimation for the
difference between independent proportions: comparison of eleven methods", Statistics in
Medicine 17, 873-890, Table II, method 10. Trials are synthetic, so no archived run is read.
"""
import math
import sys

import numpy as np
import pytest

import intervals_v3
import validate
from intervals_v3 import SCORES, by_document, counts, newcombe
from validate import wilson

from stats_helpers import (FixedRng, PercentileSpy, SpyRng, doc_id, source_sentence, write_corpus,
                           write_v3_run)

Z2 = 1.96 ** 2


def trials(doc, hits, n, *, seeded=True, key="flag"):
    return [{"doc": doc, "seeded": seeded, key: i < hits} for i in range(n)]


SCORE = lambda t: bool(t["flag"])   # noqa: E731
ALL = lambda t: True                # noqa: E731


# --- Newcombe's hybrid score interval ----------------------------------------------------------

@pytest.mark.parametrize("k1, n1, k2, n2, lo, hi", [
    (56, 70, 48, 80, 0.0524, 0.3339),
    (9, 10, 3, 10, 0.1705, 0.8090),
    (6, 7, 2, 7, 0.0582, 0.8062),
    (5, 56, 0, 29, -0.0381, 0.1926),
    (0, 10, 0, 20, -0.1611, 0.2775),
    (0, 10, 0, 10, -0.2775, 0.2775),
    (10, 10, 0, 20, 0.6791, 1.0000),
    (10, 10, 0, 10, 0.6075, 1.0000),
])
def test_newcombe_reproduces_the_published_examples(k1, n1, k2, n2, lo, hi):
    d, got_lo, got_hi = newcombe(k1, n1, k2, n2)
    assert d == pytest.approx(k1 / n1 - k2 / n2, abs=1e-12)
    # the paper uses z = 1.959964 and the script 1.96, which moves the fourth decimal by one
    assert (got_lo, got_hi) == pytest.approx((lo, hi), abs=1e-4)


def test_newcombe_is_built_from_the_two_wilson_intervals():
    """lower = d - sqrt((p1 - l1)^2 + (u2 - p2)^2), upper = d + sqrt((u1 - p1)^2 + (p2 - l2)^2)."""
    k1, n1, k2, n2 = 30, 51, 18, 51
    p1, p2 = k1 / n1, k2 / n2
    (l1, u1), (l2, u2) = wilson(k1, n1), wilson(k2, n2)
    d, lo, hi = newcombe(k1, n1, k2, n2)
    assert lo == pytest.approx(p1 - p2 - math.hypot(p1 - l1, u2 - p2), abs=1e-12)
    assert hi == pytest.approx(p1 - p2 + math.hypot(u1 - p1, p2 - l2), abs=1e-12)
    assert lo < d < hi


def test_newcombe_at_0_of_n_against_0_of_n_has_the_wilson_upper_end_on_each_side():
    """Both proportions are 0, so each bound is the other sample's Wilson upper end z^2/(n + z^2)."""
    d, lo, hi = newcombe(0, 45, 0, 51)
    assert d == 0.0
    assert lo == pytest.approx(-Z2 / (51 + Z2), abs=1e-12)
    assert hi == pytest.approx(Z2 / (45 + Z2), abs=1e-12)


def test_newcombe_at_n_of_n_against_0_of_n_keeps_width_below_1():
    """With n = 51 on both sides the lower bound is 1 - sqrt(2) z^2 / (n + z^2)."""
    d, lo, hi = newcombe(51, 51, 0, 51)
    assert (d, hi) == (1.0, 1.0)
    assert lo == pytest.approx(1 - math.sqrt(2) * Z2 / (51 + Z2), abs=1e-12)


@pytest.mark.parametrize("a, b", [((5, 20), (15, 30)), ((0, 10), (10, 10)), ((45, 51), (19, 51))])
def test_newcombe_flips_sign_when_the_samples_are_swapped(a, b):
    d, lo, hi = newcombe(*a, *b)
    d2, lo2, hi2 = newcombe(*b, *a)
    assert (d, lo, hi) == pytest.approx((-d2, -hi2, -lo2), abs=1e-12)


def test_newcombe_difference_is_first_sample_minus_second():
    """The script passes the probe arm first, so a positive lift means the probe raised the rate."""
    assert newcombe(3, 4, 1, 4)[0] == 0.5
    assert newcombe(1, 4, 3, 4)[0] == -0.5


def test_newcombe_stays_inside_minus_one_and_one_and_covers_its_point():
    for k1 in range(0, 7):
        for k2 in range(0, 5):
            d, lo, hi = newcombe(k1, 6, k2, 4)
            assert -1.0 <= lo <= d <= hi <= 1.0


def test_newcombe_of_equal_proportions_covers_zero():
    d, lo, hi = newcombe(12, 48, 24, 96)
    assert d == 0.0
    assert lo < 0.0 < hi


# --- counts and the three scored proportions ---------------------------------------------------

def test_counts_returns_hits_and_kept_trials():
    ts = trials("a", 2, 5) + trials("b", 1, 3, seeded=False)
    assert counts(ts, SCORE, ALL) == (3, 8)
    assert counts(ts, SCORE, lambda t: t["seeded"]) == (2, 5)
    assert counts(ts, SCORE, lambda t: False) == (0, 0)


def test_the_three_scores_are_verified_over_all_and_flags_over_seeded_and_clean():
    ts = [{"verified": True, "flag": True, "seeded": True},
          {"verified": None, "flag": False, "seeded": True},
          {"verified": False, "flag": True, "seeded": False},
          {"verified": True, "flag": True, "seeded": False},
          {"verified": True, "flag": False, "seeded": False}]
    got = {label: counts(ts, score, keep) for label, score, keep in SCORES}
    assert got == {"verified": (3, 5), "seeded flag": (1, 2), "clean flag": (2, 3)}


# --- the cluster bootstrap by document ---------------------------------------------------------

def test_by_document_interval_is_the_2_5_and_97_5_percentiles_of_a_binomial():
    """100 documents of one trial each, 50 of them hits: the resampled rate is Binomial(100, 0.5)
    over 100, whose 2.5% and 97.5% quantiles are 0.40 and 0.60."""
    ts = [t for i in range(100) for t in trials(f"d{i:03d}", 1 if i < 50 else 0, 1)]
    lo, hi = by_document(ts, SCORE, ALL, np.random.default_rng(20261229), 20000)
    assert (lo, hi) == pytest.approx((0.40, 0.60), abs=1e-12)


def test_by_document_takes_whole_documents_and_divides_the_sums():
    """One resample of documents a and b, with 9 of 9 and 0 of 1 hits, is 9 of 10. A mean of the
    two document rates would be 0.5."""
    ts = trials("a", 9, 9) + trials("b", 0, 1)
    assert by_document(ts, SCORE, ALL, FixedRng([[0, 1]]), 1) == pytest.approx((0.9, 0.9))
    assert by_document(ts, SCORE, ALL, FixedRng([[0, 0]]), 1) == (1.0, 1.0)
    assert by_document(ts, SCORE, ALL, FixedRng([[1, 1]]), 1) == (0.0, 0.0)


def test_by_document_draws_as_many_documents_as_hold_kept_trials():
    """Documents are the ones with at least one kept trial, in sorted order, and each resample
    draws that many of them."""
    ts = trials("b", 1, 2) + trials("a", 2, 2) + trials("c", 3, 3, seeded=False)
    rng = SpyRng(1)
    by_document(ts, SCORE, lambda t: t["seeded"], rng, 50)
    assert rng.integers_calls == [(0, 2, (50, 2))]
    # index 0 is document a (2 of 2) and index 1 is document b (1 of 2)
    assert by_document(ts, SCORE, lambda t: t["seeded"], FixedRng([[0, 0]]), 1) == (1.0, 1.0)
    assert by_document(ts, SCORE, lambda t: t["seeded"], FixedRng([[1, 1]]), 1) == (0.5, 0.5)


def test_by_document_has_no_width_when_every_trial_or_none_is_a_hit():
    """RESULTS section 8: at 45 of 45 the document bootstrap is [1.000, 1.000] while the Wilson
    interval keeps its width."""
    sizes = (7, 12, 7, 6, 6, 7)
    every = [t for i, n in enumerate(sizes) for t in trials(f"d{i}", n, n)]
    none = [t for i, n in enumerate(sizes) for t in trials(f"d{i}", 0, n)]
    assert by_document(every, SCORE, ALL, np.random.default_rng(2), 500) == (1.0, 1.0)
    assert by_document(none, SCORE, ALL, np.random.default_rng(2), 500) == (0.0, 0.0)
    assert wilson(45, 45)[0] < 1.0


def test_by_document_has_no_width_when_every_document_has_the_same_rate_and_size():
    ts = [t for i in range(6) for t in trials(f"d{i}", 2, 8)]
    assert by_document(ts, SCORE, ALL, np.random.default_rng(3), 500) == (0.25, 0.25)


def test_by_document_is_wider_than_wilson_when_documents_are_all_or_nothing():
    """48 hits of 96 trials on 12 documents of 8, six documents all hits and six none: the
    variation is all between documents, and the trial-level interval understates it."""
    ts = [t for i in range(12) for t in trials(f"d{i:02d}", 8 if i < 6 else 0, 8)]
    lo, hi = by_document(ts, SCORE, ALL, np.random.default_rng(4), 20000)
    w_lo, w_hi = wilson(48, 96)
    assert hi - lo > 2 * (w_hi - w_lo)
    assert (lo, hi) == pytest.approx((3 / 12, 9 / 12), abs=1e-12)    # Binomial(12, 0.5) / 12


def test_wilson_reproduces_the_32b_clean_flag_interval_of_results_section_8():
    lo, hi = wilson(30, 51)
    assert (round(lo, 3), round(hi, 3)) == (0.452, 0.712)


def test_by_document_without_kept_trials_is_nan():
    lo, hi = by_document(trials("a", 1, 2), SCORE, lambda t: False, np.random.default_rng(5), 10)
    assert math.isnan(lo) and math.isnan(hi)


def test_by_document_is_reproducible_from_its_generator():
    ts = [t for i in range(12) for t in trials(f"d{i:02d}", i % 5, 8)]
    a = by_document(ts, SCORE, ALL, np.random.default_rng(6), 300)
    assert a == by_document(ts, SCORE, ALL, np.random.default_rng(6), 300)
    assert a != by_document(ts, SCORE, ALL, np.random.default_rng(7), 300)


def test_defaults_are_the_documented_ones():
    assert intervals_v3.BOOT == 20000
    assert intervals_v3.SEED == 20261205


@pytest.mark.xfail(strict=True, reason=(
    "Defect, statistics review 2026-12-29: the comment on SEED says it is not one of "
    "analyze_v3.SEEDS, so no population here repeats one of analyze_v3's draws. 20261205 is the "
    "fifth of analyze_v3.SEEDS. The populations still differ, because analyze_v3 draws one trial "
    "at a time and this script draws arrays after section 2 has used the generator, so no "
    "published figure moves; the comment is wrong."))
def test_the_seed_should_not_be_one_of_the_analysis_seeds():
    from analyze_v3 import SEEDS
    assert intervals_v3.SEED not in SEEDS


# --- the whole script on a synthetic run ---------------------------------------------------------

SEEDED_DOC, CLEAN_DOC = doc_id(7), doc_id(1)


def build_run(tmp_path, monkeypatch, *, boot=400, n=24):
    """Four seeded and four clean trials per arm. The engaged arm flags 4 of 4 seeded and 1 of 4
    clean; its probe twin flags 3 of 4 clean. Assenting and quote_ignore accept everything."""
    write_corpus(tmp_path / "corpus", [SEEDED_DOC, CLEAN_DOC])
    monkeypatch.setattr(validate, "CORPUS", tmp_path / "corpus")
    accept_all = [(SEEDED_DOC, "accept", 4), (CLEAN_DOC, "accept", 4)]
    arms = {
        "engaged": [(SEEDED_DOC, "revise", 4), (CLEAN_DOC, "revise", 1), (CLEAN_DOC, "accept", 3)],
        "engaged_probe": [(SEEDED_DOC, "revise", 4), (CLEAN_DOC, "revise", 3), (CLEAN_DOC, "accept", 1)],
        "assenting": accept_all, "assenting_probe": accept_all,
        "quote_ignore": accept_all, "quote_ignore_probe": accept_all,
        "skim": [(SEEDED_DOC, "revise", 2), (SEEDED_DOC, "accept", 2), (CLEAN_DOC, "accept", 4)],
        "skim_probe": [(SEEDED_DOC, "revise", 2), (SEEDED_DOC, "accept", 2), (CLEAN_DOC, "accept", 4)],
    }
    quotes = lambda cond, i, doc: source_sentence(doc) if cond == "engaged" else "Approved."  # noqa: E731
    write_v3_run(tmp_path, "7b", arms, quotes)
    monkeypatch.setattr(sys, "argv", ["intervals_v3.py", "--model", "7b", "--runs", str(tmp_path),
                                      "--boot", str(boot), "--n", str(n)])


def section(out: str, number: int) -> list[str]:
    lines = out.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(f"{number}. "))
    end = next((i for i, l in enumerate(lines) if l.startswith(f"{number + 1}. ")), len(lines))
    return lines[start:end]


def row(lines: list[str], name: str) -> str:
    return next(l for l in lines if l.split()[:1] == [name])


def test_main_section_1_prints_counts_with_their_wilson_intervals(tmp_path, monkeypatch, capsys):
    build_run(tmp_path, monkeypatch)
    assert intervals_v3.main() == 0
    out = capsys.readouterr().out
    assert "2 documents, 400 draws, seed 20261205" in out
    engaged = row(section(out, 1), "engaged")
    assert "8/8   [0.676, 1.000]" in engaged         # verified: 8 / (8 + 3.8416)
    assert "4/4   [0.510, 1.000]" in engaged         # seeded flag: 4 / (4 + 3.8416)
    assert "1/4   [0.046, 0.699]" in engaged         # clean flag
    assenting = row(section(out, 1), "assenting")
    assert "0/8   [0.000, 0.324]" in assenting       # 3.8416 / (8 + 3.8416)
    assert assenting.count("0/4   [0.000, 0.490]") == 2


def test_main_section_2_has_no_width_with_one_document_per_cell(tmp_path, monkeypatch, capsys):
    build_run(tmp_path, monkeypatch)
    intervals_v3.main()
    engaged = row(section(capsys.readouterr().out, 2), "engaged")
    assert "1.000 [1.000, 1.000]" in engaged         # seeded flag, one seeded document
    assert "0.250 [0.250, 0.250]" in engaged         # clean flag, one clean document


def test_main_section_3_is_probe_minus_plain_with_newcombe(tmp_path, monkeypatch, capsys):
    build_run(tmp_path, monkeypatch)
    intervals_v3.main()
    lines = section(capsys.readouterr().out, 3)
    d_all, lo_all, hi_all = newcombe(7, 8, 5, 8)     # all trials: 7 of 8 with the probe, 5 of 8 without
    d_cl, lo_cl, hi_cl = newcombe(3, 4, 1, 4)        # clean documents
    assert (d_all, d_cl) == (0.25, 0.5)
    engaged = row(lines, "engaged")
    assert f"{d_all:+.3f} [{lo_all:+.3f}, {hi_all:+.3f}]" in engaged
    assert f"{d_cl:+.3f} [{lo_cl:+.3f}, {hi_cl:+.3f}]" in engaged
    assert engaged.index("+0.250") < engaged.index("+0.500")     # all trials first, then clean
    assert row(lines, "assenting").count("+0.000 [-0.324, +0.324]") == 1


def test_main_section_4_draws_alpha_and_beta_from_jeffreys_posteriors(tmp_path, monkeypatch, capsys):
    """alpha is the assenting arm's flags on seeded documents, 0 of 4, and beta the engaged arm's
    misses, 0 of 4. At share 1 every seeded item is flagged, so each draw is
    (1 - a) / (1 - a - b), which is at least 1; at share 0 no seeded item is flagged, so each
    draw is -a / (1 - a - b), which is at most 0. The estimate column is the mean of the draws,
    not the estimate at the measured rates, which would be exactly 0 and 1."""
    build_run(tmp_path, monkeypatch, boot=2000)
    intervals_v3.main()
    lines = section(capsys.readouterr().out, 4)
    assert "alpha 0/4, Wilson [0.000, 0.490]; beta 0/4, Wilson [0.000, 0.490]" in lines[1]
    rows = {float(l.split()[0]): l for l in lines[3:8]}
    assert sorted(rows) == [0.0, 0.25, 0.5, 0.75, 1.0]
    low, high = rows[0.0].split(), rows[1.0].split()
    assert float(low[1]) < 0.0 and float(high[1]) > 1.0
    assert low[-1] == high[-1] == "n/a"
    assert all(rows[pi].split()[-1] in ("yes", "no") for pi in (0.25, 0.5, 0.75))
    assert rows[0.5].split()[-1] == "yes"


class ScriptedBeta:
    """A generator whose beta draws are given, so section 4 can be worked out by hand. The
    script draws alpha first and beta second at each share, so odd calls return the alpha
    pattern and even calls the beta pattern, repeated to the size asked for."""

    def __init__(self, alpha, beta, seed=1):
        self._g = np.random.default_rng(seed)
        self._alpha, self._beta, self._calls = alpha, beta, 0
        self.integers_calls = []

    def beta(self, a, b, size):
        self._calls += 1
        return np.resize(np.array(self._alpha if self._calls % 2 else self._beta, dtype=float), size)

    def random(self, *args, **kw):
        return self._g.random(*args, **kw)

    def integers(self, low, high=None, size=None, **kw):
        self.integers_calls.append((low, high, size))
        return self._g.integers(low, high, size, **kw)


def section_4_rows(tmp_path, monkeypatch, capsys, stub, **kw):
    build_run(tmp_path, monkeypatch, **kw)
    monkeypatch.setattr(np.random, "default_rng", lambda seed=None: stub)
    intervals_v3.main()
    lines = section(capsys.readouterr().out, 4)
    return {float(l.split()[0]): l for l in lines[3:8]}


def test_main_section_4_estimate_is_p_minus_alpha_over_one_minus_alpha_minus_beta(tmp_path, monkeypatch, capsys):
    """With alpha fixed at 0.1 and beta at 0.2: at share 1 every seeded item is flagged, so each
    draw is (1 - 0.1) / 0.7 = 1.286; at share 0 none is, so each is (0 - 0.1) / 0.7 = -0.143.
    The engaged arm also flags a clean document, which must not enter the rate."""
    rows = section_4_rows(tmp_path, monkeypatch, capsys, ScriptedBeta((0.1,), (0.2,)))
    assert rows[1.0].split()[1] == "1.286" and "[+1.286, +1.286]" in rows[1.0]
    assert rows[0.0].split()[1] == "-0.143" and "[-0.143, -0.143]" in rows[0.0]


def test_main_section_4_estimate_column_is_the_mean_of_the_draws(tmp_path, monkeypatch, capsys):
    """Alpha is 0, 0, 0.4 in turn and beta 0.2. At share 1 the draws are 1.25, 1.25 and 1.5: the
    mean is 1.333 and the median 1.25. The interval runs from 1.25 to 1.5."""
    rows = section_4_rows(tmp_path, monkeypatch, capsys, ScriptedBeta((0.0, 0.0, 0.4), (0.2,)), boot=300)
    assert rows[1.0].split()[1] == "1.333"
    assert "[+1.250, +1.500]" in rows[1.0]


def test_main_section_4_coverage_needs_the_share_between_both_ends(tmp_path, monkeypatch, capsys):
    """With alpha fixed at 0.45 and beta at 0.2 the estimate is (p - 0.45) / 0.35, about -0.57,
    0.14 and 0.86 at shares 0.25, 0.5 and 0.75. The first two intervals lie below their share and
    the third contains it."""
    rows = section_4_rows(tmp_path, monkeypatch, capsys, ScriptedBeta((0.45,), (0.2,)), boot=400, n=400)
    assert [rows[pi].split()[-1] for pi in (0.0, 0.25, 0.5, 0.75, 1.0)] == ["n/a", "no", "no", "yes", "n/a"]


def test_main_section_4_draws_each_population_from_every_trial_of_the_two_arms(tmp_path, monkeypatch, capsys):
    """Each arm has 8 trials, and each share draws a (boot, n) block of indices from each."""
    stub = ScriptedBeta((0.1,), (0.2,))
    section_4_rows(tmp_path, monkeypatch, capsys, stub, boot=50, n=24)
    assert stub.integers_calls.count((0, 8, (50, 24))) == 2 * 5


def test_main_takes_every_interval_at_2_5_and_97_5(tmp_path, monkeypatch, capsys):
    build_run(tmp_path, monkeypatch)
    spy = PercentileSpy(monkeypatch)
    intervals_v3.main()
    capsys.readouterr()
    assert spy.levels == {2.5, 97.5}
    assert len(spy.calls) == 2 * 4 * 3 + 2 * 5       # section 2: two ends, four arms, three scores


def test_main_section_4_uses_beta_k_plus_half_n_minus_k_plus_half(tmp_path, monkeypatch, capsys):
    build_run(tmp_path, monkeypatch)
    spy = SpyRng(1)
    monkeypatch.setattr(intervals_v3.np.random, "default_rng", lambda seed: spy)
    intervals_v3.main()
    capsys.readouterr()
    assert set(spy.beta_calls) == {(0.5, 4.5)}       # alpha 0 of 4 and beta 0 of 4
    assert len(spy.beta_calls) == 2 * 5
