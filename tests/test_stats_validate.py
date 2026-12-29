"""Unit tests for the estimators in validation/validate.py: the Wilson interval, the Rogan-Gladen
sweep with its three ways of carrying calibration error, and the document-level resampling.

Trials are synthetic dictionaries, and the end-to-end tests write a synthetic corpus and two
synthetic runs to a temporary folder, so no archived run is read. The tests marked xfail record
defects found in the statistics review of 2026-12-29 (audits/statistics-review-2026-12-29.md).
"""
import math
import re
import sys

import numpy as np
import pytest

import validate
from validate import _by_doc, _draw, _mix, archives, attach_text, doc_sweep, rate, sweep, wilson

from stats_helpers import SpyRng, doc_id, source_sentence, write_arm, write_corpus, write_responses

Z = 1.96


def pool(flags, *, seeded=True, verified=False, doc="d"):
    return [{"flag": bool(f), "seeded": seeded, "verified": verified, "doc": doc} for f in flags]


def flagged(k, n, **kw):
    """n trials of which the first k are flags."""
    return pool([True] * k + [False] * (n - k), **kw)


# --- Wilson score interval --------------------------------------------------------------------

@pytest.mark.parametrize("k, n, lo, hi", [(2, 4, 0.5 - math.sqrt(0.125), 0.5 + math.sqrt(0.125)),
                                          (1, 4, 0.375 - math.sqrt(0.109375), 0.375 + math.sqrt(0.109375))])
def test_wilson_matches_a_hand_computation_with_z_2(k, n, lo, hi):
    """With n = 4 and z = 2 the divisor 1 + z^2/n is 2. For 2 of 4 the centre is 0.5 and the
    half-width sqrt(0.125); for 1 of 4 the centre is 0.375 and the half-width sqrt(0.109375)."""
    assert wilson(k, n, z=2.0) == pytest.approx((lo, hi), abs=1e-12)


@pytest.mark.parametrize("k, n", [(0, 96), (1, 45), (5, 19), (38, 45), (53, 96), (76, 96), (45, 45)])
def test_wilson_ends_solve_the_score_equation(k, n):
    """Each end p of the Wilson interval satisfies |k/n - p| = z sqrt(p(1 - p)/n)."""
    for p in wilson(k, n):
        assert abs(k / n - p) == pytest.approx(Z * math.sqrt(p * (1 - p) / n), abs=1e-12)


def test_wilson_for_45_of_45_keeps_width():
    """At n of n the upper end is 1 and the lower end is n / (n + z^2) = 45 / 48.8416."""
    lo, hi = wilson(45, 45)
    assert hi == 1.0
    assert lo == pytest.approx(45 / (45 + Z * Z), abs=1e-12)
    assert round(lo, 3) == 0.921                     # RESULTS section 8


def test_wilson_for_0_of_n_keeps_width():
    """At 0 of n the lower end is 0 and the upper end is z^2 / (n + z^2)."""
    lo, hi = wilson(0, 19)
    assert lo == pytest.approx(0.0, abs=1e-15)
    assert hi == pytest.approx(Z * Z / (19 + Z * Z), abs=1e-12)
    assert round(hi, 3) == 0.168                     # RESULTS section 2


@pytest.mark.parametrize("k, n", [(0, 10), (3, 10), (5, 10), (45, 96)])
def test_wilson_is_symmetric_under_swapping_successes_and_failures(k, n):
    lo, hi = wilson(k, n)
    lo2, hi2 = wilson(n - k, n)
    assert (lo, hi) == pytest.approx((1 - hi2, 1 - lo2), abs=1e-12)


@pytest.mark.parametrize("k, n, expected", [(76, 96, (0.700, 0.861)), (53, 96, (0.453, 0.648)),
                                            (84, 96, (0.794, 0.927)), (71, 96, (0.644, 0.817))])
def test_wilson_reproduces_the_intervals_quoted_in_results_section_8(k, n, expected):
    lo, hi = wilson(k, n)
    assert (round(lo, 3), round(hi, 3)) == expected


def test_wilson_default_is_the_95_percent_interval_with_z_1_96():
    assert wilson(7, 20) == wilson(7, 20, z=1.96)
    wide = wilson(7, 20, z=2.576)
    assert wide[0] < wilson(7, 20)[0] and wide[1] > wilson(7, 20)[1]


def test_wilson_stays_inside_the_unit_interval():
    for n in (1, 2, 7, 45, 96):
        for k in range(n + 1):
            lo, hi = wilson(k, n)
            assert 0.0 <= lo <= k / n <= hi <= 1.0


def test_wilson_of_no_trials_raises():
    """There is no guard for n = 0. A caller with an empty cell gets ZeroDivisionError."""
    with pytest.raises(ZeroDivisionError):
        wilson(0, 0)


def test_rate_of_nothing_is_nan():
    assert math.isnan(rate([]))
    assert rate([True, False, False, False]) == 0.25


# --- building a population ----------------------------------------------------------------------

def test_mix_at_share_0_and_1_draws_from_one_pool_only():
    s1, s0 = pool([True] * 4, doc="one"), pool([False] * 4, doc="zero")
    rng = np.random.default_rng(1)
    assert {t["doc"] for t in _mix(s1, s0, 0.0, rng, 200)} == {"zero"}
    assert {t["doc"] for t in _mix(s1, s0, 1.0, rng, 200)} == {"one"}


def test_mix_returns_n_trials_with_about_the_asked_share_from_the_first_pool():
    s1, s0 = pool([True], doc="one"), pool([False], doc="zero")
    pop = _mix(s1, s0, 0.25, np.random.default_rng(2), 20000)
    assert len(pop) == 20000
    share = sum(t["doc"] == "one" for t in pop) / len(pop)
    assert share == pytest.approx(0.25, abs=0.01)    # standard error 0.003


def test_mix_draws_each_trial_of_a_pool_with_equal_chance():
    s1 = [{"doc": str(i)} for i in range(4)]
    pop = _mix(s1, s1, 1.0, np.random.default_rng(3), 20000)
    for i in range(4):
        assert sum(t["doc"] == str(i) for t in pop) / len(pop) == pytest.approx(0.25, abs=0.012)


# --- the Rogan-Gladen sweep ---------------------------------------------------------------------

def test_sweep_returns_the_calibration_rates_and_one_row_per_level():
    cal_a, cal_e = flagged(1, 5), flagged(3, 4)
    alpha, beta, rows = sweep(flagged(1, 1, verified=True), flagged(0, 1), cal_a, cal_e,
                              np.random.default_rng(1), 20, 30, propagate=False)
    assert alpha == pytest.approx(0.2)               # assenting flags 1 of 5 seeded items
    assert beta == pytest.approx(0.25)               # engaged misses 1 of 4 seeded items
    assert [r[0] for r in rows] == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert all(len(r) == 7 for r in rows)


@pytest.mark.parametrize("observed, expected", [(True, (1 - 0.2) / (1 - 0.2 - 0.25)),
                                                (False, (0 - 0.2) / (1 - 0.2 - 0.25))])
def test_sweep_estimate_is_p_minus_alpha_over_one_minus_alpha_minus_beta(observed, expected):
    """Every seeded item in the population has the same decision, so the observed flag rate p is
    1 or 0 in every draw. With alpha 0.2 and beta 0.25 the estimate is 0.8/0.55 or -0.2/0.55,
    and it is not truncated to the unit interval."""
    one = flagged(1 if observed else 0, 1)
    _, _, rows = sweep(one, one, flagged(1, 5), flagged(3, 4), np.random.default_rng(1), 30, 20,
                       propagate=False)
    for _, mean, lo, hi, _, _, _ in rows:
        assert (mean, lo, hi) == pytest.approx((expected, expected, expected), abs=1e-12)


def test_sweep_with_a_perfect_test_returns_the_built_in_share_exactly():
    """With alpha = beta = 0, engaged trials always flagging and assenting trials never, the
    estimate in each draw is the engaged share of that draw, which is also its target."""
    s1, s0 = flagged(3, 3, verified=True), flagged(0, 3)
    _, _, rows = sweep(s1, s0, flagged(0, 6), flagged(6, 6), np.random.default_rng(4), 200, 50,
                       propagate=True)
    for pi, mean, lo, hi, covers, target, covers_nominal in rows:
        assert mean == pytest.approx(target, abs=1e-12)
        assert mean == pytest.approx(pi, abs=0.02)   # standard error of the mean below 0.005
        assert covers and covers_nominal
    assert rows[0][1:4] == (0.0, 0.0, 0.0)
    assert rows[-1][1:4] == (1.0, 1.0, 1.0)


def test_sweep_recovers_a_known_share_through_an_imperfect_test():
    """Assenting trials flag 1 time in 5 and engaged trials miss 1 time in 4, in calibration and
    in the population alike, so E[p] = 0.75 pi + 0.2 (1 - pi) and the estimate is unbiased."""
    s1, s0 = flagged(3, 4, verified=True), flagged(1, 5)
    _, _, rows = sweep(s1, s0, flagged(1, 5), flagged(3, 4), np.random.default_rng(5), 150, 3000,
                       propagate=False)
    for pi, mean, lo, hi, covers, target, covers_nominal in rows:
        assert mean == pytest.approx(pi, abs=0.01)   # standard error of the mean about 0.001
        assert target == pytest.approx(pi, abs=0.01)
        assert covers and covers_nominal


def test_sweep_interval_is_the_2_5_and_97_5_percentiles(monkeypatch):
    """With a perfect test the estimate at share 0.5 over n = 100 is Binomial(100, 0.5) / 100,
    whose 2.5% and 97.5% quantiles are 0.40 and 0.60 (see test_stats_verdicts.py)."""
    monkeypatch.setattr(validate, "LEVELS", (0.5,))
    s1, s0 = flagged(1, 1, verified=True), flagged(0, 1)
    _, _, rows = sweep(s1, s0, flagged(0, 6), flagged(6, 6), np.random.default_rng(20261229), 6000,
                       100, propagate=False)
    assert rows[0][2:4] == pytest.approx((0.40, 0.60), abs=1e-12)


def test_sweep_target_is_the_verified_share_among_seeded_items_not_the_mixing_share():
    """The engaged pool is all seeded and the assenting pool half seeded, so at a mixing share of
    0.5 the engaged share among seeded items is 0.5 / (0.5 + 0.25) = 2/3."""
    s1 = flagged(4, 4, verified=True)
    s0 = flagged(0, 2) + flagged(0, 2, seeded=False)
    _, _, rows = sweep(s1, s0, flagged(0, 6), flagged(6, 6), np.random.default_rng(6), 300, 2000,
                       propagate=False)
    pi, mean, lo, hi, covers, target, covers_nominal = rows[2]
    assert pi == 0.5
    assert target == pytest.approx(2 / 3, abs=0.01)
    assert mean == pytest.approx(target, abs=1e-12)
    assert covers
    assert not covers_nominal


def test_sweep_ignores_clean_items_when_it_measures_the_flag_rate():
    """Clean items that are always flagged do not move the estimate."""
    s1 = flagged(2, 2, verified=True) + flagged(2, 2, seeded=False, verified=True)
    s0 = flagged(0, 2) + flagged(2, 2, seeded=False)
    _, _, rows = sweep(s1, s0, flagged(0, 6), flagged(6, 6), np.random.default_rng(7), 100, 400,
                       propagate=False)
    for pi, mean, lo, hi, covers, target, _ in rows:
        assert mean == pytest.approx(target, abs=1e-12)
        assert mean == pytest.approx(pi, abs=0.03)


def test_sweep_reports_a_miss_when_calibration_does_not_match_the_population():
    """Calibration says engaged reviewers miss half the seeded items; in the population they miss
    none. The estimate is twice the target, and the interval does not cover it."""
    s1, s0 = flagged(1, 1, verified=True), flagged(0, 1)
    _, _, rows = sweep(s1, s0, flagged(0, 4), flagged(2, 4), np.random.default_rng(8), 100, 200,
                       propagate=False)
    pi, mean, lo, hi, covers, target, covers_nominal = rows[-1]
    assert (mean, lo, hi, target) == (2.0, 2.0, 2.0, 1.0)
    assert not covers and not covers_nominal
    assert rows[2][1] == pytest.approx(2 * rows[2][5], abs=1e-12)


def one_flagged_population():
    one = flagged(1, 1, verified=True)
    return one, one


def test_fixed_calibration_adds_no_width_and_resampled_calibration_does():
    s1, s0 = one_flagged_population()
    cal_a, cal_e = flagged(2, 10), flagged(7, 10)
    _, _, fixed = sweep(s1, s0, cal_a, cal_e, np.random.default_rng(9), 300, 20, propagate=False)
    _, _, prop = sweep(s1, s0, cal_a, cal_e, np.random.default_rng(9), 300, 20, propagate=True)
    assert fixed[-1][3] - fixed[-1][2] == 0.0
    assert prop[-1][3] - prop[-1][2] > 0.5


def test_resampled_calibration_has_no_width_at_0_of_n_and_n_of_n_and_jeffreys_does():
    """RESULTS section 2: a percentile bootstrap of 0/19 and 19/19 adds nothing, which is why
    section 4 of the script draws alpha and beta from Jeffreys posteriors."""
    s1, s0 = one_flagged_population()
    cal_a, cal_e = flagged(0, 19), flagged(19, 19)
    _, _, prop = sweep(s1, s0, cal_a, cal_e, np.random.default_rng(10), 300, 20, propagate=True)
    _, _, jef = sweep(s1, s0, cal_a, cal_e, np.random.default_rng(10), 300, 20, propagate="jeffreys")
    assert prop[-1][1:4] == (1.0, 1.0, 1.0)
    assert jef[-1][3] - jef[-1][2] > 0.02
    assert jef[-1][2] >= 1.0                         # (1 - a) / (1 - a - b) is at least 1


def test_jeffreys_draws_use_beta_k_plus_half_n_minus_k_plus_half():
    """alpha is drawn from Beta(k + 1/2, n - k + 1/2) on the assenting flags, 2 of 7 here, and
    beta from the same form on the engaged misses, 1 of 9."""
    s1, s0 = one_flagged_population()
    rng = SpyRng(11)
    sweep(s1, s0, flagged(2, 7), flagged(8, 9), rng, 5, 10, propagate="jeffreys")
    assert set(rng.beta_calls) == {(2.5, 5.5), (1.5, 8.5)}
    assert len(rng.beta_calls) == 2 * 5 * len(validate.LEVELS)
    assert rng.beta_calls[0] == (2.5, 5.5)           # alpha first, then beta


def test_jeffreys_estimate_matches_the_posterior_mean_of_the_ratio(monkeypatch):
    """No seeded item is flagged, so p = 0, and the engaged arm misses 0 of 4,000 calibration
    trials, so beta is within 0.001 of 0 in every draw. Alpha is drawn from Beta(0.5, 4.5), the
    estimate is then -alpha / (1 - alpha), and for Beta(a, b) the mean of alpha / (1 - alpha)
    is a / (b - 1), here 0.5 / 3.5."""
    monkeypatch.setattr(validate, "LEVELS", (0.5,))
    none = flagged(0, 1)
    _, _, rows = sweep(none, none, flagged(0, 4), flagged(4000, 4000), np.random.default_rng(12),
                       20000, 5, propagate="jeffreys")
    assert rows[0][1] == pytest.approx(-0.5 / 3.5, abs=0.006)


def test_resampled_calibration_redraws_each_calibration_set_at_its_own_size():
    s1, s0 = one_flagged_population()
    rng = SpyRng(13)
    sweep(s1, s0, flagged(2, 7), flagged(8, 9), rng, 4, 3, propagate=True)
    sizes = [c for c in rng.integers_calls if c[2] is not None]
    assert set(sizes) == {(0, 7, 7), (0, 9, 9)}
    assert len(sizes) == 2 * 4 * len(validate.LEVELS)


def test_pi_hat_under_resampled_calibration_should_be_the_estimate_at_the_measured_rates():
    """Item 1 of the statistics review of 2026-12-29, fixed the same day. sweep reported the mean
    of the resampled estimates as pi_hat, which sits above the Rogan-Gladen estimate at the
    measured alpha and beta because 1 / (1 - alpha - beta) is convex: 1.387 for the 7B at share
    1, where the estimate at the measured rates is 1 / 0.737 = 1.357. The interval still comes
    from the resampled estimates, so it keeps its width."""
    s1, s0 = one_flagged_population()
    cal_a, cal_e = flagged(0, 19), flagged(14, 19)   # the 7B calibration counts
    _, _, prop = sweep(s1, s0, cal_a, cal_e, np.random.default_rng(14), 4000, 20, propagate=True)
    assert prop[-1][1] == pytest.approx(1 / (1 - 5 / 19), abs=1e-12)
    assert prop[-1][3] - prop[-1][2] > 0.5


def test_doc_sweep_point_estimate_is_the_estimate_at_the_measured_rates(monkeypatch):
    """The same correction in the document sweep. Six misses of twelve engaged calibration
    trials give beta = 0.5, every seeded evaluation trial is flagged, and the estimate at the
    measured rates is 1 / (1 - 0.5) = 2 whatever documents a draw takes."""
    monkeypatch.setattr(validate, "LEVELS", (1.0,))
    cal_e = flagged(0, 6, doc="c1") + flagged(6, 6, doc="c2")
    cal_a = flagged(0, 6, doc="c1") + flagged(0, 6, doc="c2")
    s1 = s0 = flagged(1, 1, verified=True, doc="e1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(26), 400, 5)
    assert rows[0][1] == pytest.approx(2.0, abs=1e-12)


def test_pi_hat_under_fixed_calibration_is_the_estimate_at_the_measured_rates():
    s1, s0 = one_flagged_population()
    _, _, fixed = sweep(s1, s0, flagged(0, 19), flagged(14, 19), np.random.default_rng(14), 50, 20,
                        propagate=False)
    assert fixed[-1][1] == pytest.approx(1 / (1 - 5 / 19), abs=1e-12)
    assert round(fixed[-1][1], 3) == 1.357           # the fixed column of validate-7b-corrected.txt


def test_sweep_skips_draws_with_no_usable_denominator_without_a_message():
    """Resampling 1 flag and 1 miss of 2 engaged calibration trials gives beta = 1 in a quarter
    of the draws, where 1 - alpha - beta = 0. Those draws are left out, so the largest estimate
    that remains is 1 / (1 - 0.5) = 2, and nothing reports how many were dropped."""
    s1, s0 = one_flagged_population()
    _, _, rows = sweep(s1, s0, flagged(0, 2), flagged(1, 2), np.random.default_rng(15), 400, 5,
                       propagate=True)
    assert rows[-1][3] == 2.0
    assert rows[-1][2] == 1.0


def test_sweep_fails_with_an_index_error_when_no_draw_is_usable():
    """alpha + beta = 1 at the measured rates leaves no draw, and np.percentile raises on the
    empty array. known_states/sweep.py stops with a message in the same case."""
    s1, s0 = one_flagged_population()
    with pytest.raises(IndexError):
        sweep(s1, s0, flagged(1, 2), flagged(1, 2), np.random.default_rng(16), 20, 5, propagate=False)


def test_sweep_is_reproducible_from_its_generator():
    s1, s0 = flagged(3, 4, verified=True), flagged(1, 5)
    args = (s1, s0, flagged(1, 5), flagged(3, 4))
    a = sweep(*args, np.random.default_rng(17), 40, 30, propagate=True)
    b = sweep(*args, np.random.default_rng(17), 40, 30, propagate=True)
    c = sweep(*args, np.random.default_rng(18), 40, 30, propagate=True)
    assert a == b
    assert a != c


# --- documents as the resampling unit ------------------------------------------------------------

def test_by_doc_groups_trials_by_their_document():
    trials = pool([True], doc="a") + pool([False, True], doc="b")
    grouped = _by_doc(trials)
    assert {d: len(ts) for d, ts in grouped.items()} == {"a": 1, "b": 2}


def test_draw_takes_as_many_documents_as_there_are_and_keeps_each_at_its_size():
    by_doc = {"a": pool([True] * 3, doc="a"), "b": pool([True] * 5, doc="b")}
    rng = np.random.default_rng(19)
    sizes = [len(_draw(by_doc, ["a", "b"], rng)) for _ in range(2000)]
    assert set(sizes) == {6, 8, 10}                  # a twice, a and b, b twice
    assert sizes.count(8) / len(sizes) == pytest.approx(0.5, abs=0.04)


def test_draw_resamples_trials_inside_the_drawn_document():
    by_doc = {"a": [{"doc": "a", "i": i} for i in range(4)]}
    rng = np.random.default_rng(20)
    seen = [tuple(t["i"] for t in _draw(by_doc, ["a"], rng)) for _ in range(300)]
    assert all(len(s) == 4 for s in seen)
    assert any(len(set(s)) < 4 for s in seen)        # with replacement
    assert {i for s in seen for i in s} == {0, 1, 2, 3}


def test_draw_gives_nothing_for_a_document_with_no_trials_in_the_pool():
    by_doc = {"a": pool([True] * 2, doc="a")}
    rng = np.random.default_rng(21)
    assert _draw(by_doc, ["missing"], rng) == []
    assert _draw({}, [], rng) == []


def test_doc_sweep_with_a_perfect_test_returns_the_built_in_share():
    s1, s0 = flagged(3, 3, verified=True, doc="e1"), flagged(0, 3, doc="e1")
    cal_a, cal_e = flagged(0, 4, doc="c1"), flagged(4, 4, doc="c1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(22), 200, 50)
    assert [r[0] for r in rows] == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert all(len(r) == 7 for r in rows)
    for pi, mean, lo, hi, covers, target, zero_den in rows:
        assert mean == pytest.approx(target, abs=1e-12)
        assert mean == pytest.approx(pi, abs=0.02)
        assert covers
        assert zero_den == 0


def test_doc_sweep_interval_is_the_2_5_and_97_5_percentiles(monkeypatch):
    monkeypatch.setattr(validate, "LEVELS", (0.5,))
    s1, s0 = flagged(1, 1, verified=True, doc="e1"), flagged(0, 1, doc="e1")
    cal_a, cal_e = flagged(0, 4, doc="c1"), flagged(4, 4, doc="c1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(20261229), 6000, 100)
    assert rows[0][2:4] == pytest.approx((0.40, 0.60), abs=1e-12)


def three_document_calibration():
    """The 7B pattern of RESULTS section 2: the engaged arm misses every trial on one
    calibration document and none on the other two."""
    cal_e = flagged(0, 5, doc="c1") + flagged(5, 5, doc="c2") + flagged(5, 5, doc="c3")
    cal_a = flagged(0, 5, doc="c1") + flagged(0, 5, doc="c2") + flagged(0, 5, doc="c3")
    return cal_a, cal_e


def test_doc_sweep_is_wider_than_the_trial_level_sweep_when_misses_sit_on_one_document():
    cal_a, cal_e = three_document_calibration()
    s1 = s0 = flagged(1, 1, verified=True, doc="e1")
    _, _, trial = sweep(s1, s0, cal_a, cal_e, np.random.default_rng(23), 1500, 10, propagate=True)
    docs = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(23), 1500, 10)
    trial_width = trial[-1][3] - trial[-1][2]
    doc_width = docs[-1][3] - docs[-1][2]
    # With trials resampled within each drawn document (item 2 of the statistics review of
    # 2026-12-29), beta is 0, 1/3, 2/3 or 1, so the estimate is 1, 1.5, 3 or unbounded. Three
    # draws of the all-miss document have probability 1/27, which is more than the 2.5% tail,
    # so the interval has no finite upper end.
    assert docs[-1][2] == pytest.approx(1.0, abs=1e-12)
    assert docs[-1][3] == math.inf
    assert doc_width > 1.4 * trial_width


def test_doc_sweep_draws_calibration_documents_once_for_both_arms():
    """One draw of the calibration documents serves the assenting and the engaged trials, so a
    document's false alarms and its misses stay together."""
    cal_a, cal_e = three_document_calibration()
    s1 = s0 = flagged(1, 1, verified=True, doc="e1")
    rng = SpyRng(24)
    doc_sweep(s1, s0, cal_a, cal_e, rng, 3, 4)
    cal_draws = [c for c in rng.choice_calls if c[0] == ("c1", "c2", "c3")]
    assert len(cal_draws) == 3 * len(validate.LEVELS)
    assert all(size == 3 and replace for _, size, replace in cal_draws)


def test_doc_sweep_draws_seeded_and_clean_evaluation_documents_separately():
    """Evaluation documents are resampled inside their stratum, so a population always holds
    seeded items. Each pool makes its own draw of the documents."""
    cal_a, cal_e = flagged(0, 4, doc="c1"), flagged(4, 4, doc="c1")
    s1 = (flagged(2, 2, verified=True, doc="s1") + flagged(2, 2, verified=True, doc="s2")
          + flagged(0, 2, seeded=False, verified=True, doc="k1"))
    s0 = flagged(0, 2, doc="s1") + flagged(0, 2, doc="s2") + flagged(0, 2, seeded=False, doc="k1")
    rng = SpyRng(25)
    doc_sweep(s1, s0, cal_a, cal_e, rng, 2, 4)
    per_draw = 2 * len(validate.LEVELS)
    assert sum(c[0] == ("s1", "s2") for c in rng.choice_calls) == 2 * per_draw   # once per pool
    assert sum(c[0] == ("k1",) for c in rng.choice_calls) == 2 * per_draw


def test_doc_sweep_should_resample_calibration_trials_within_each_drawn_document(monkeypatch):
    """Item 2 of the statistics review of 2026-12-29, the half fixed the same day. doc_sweep
    pooled the trials of the drawn calibration documents and resampled across the pool, where
    its output says trials are drawn within each document, as _draw does on the evaluation side.
    With one document all misses and one all catches, within-document resampling leaves beta at
    0, 0.5 or 1, so a resampled estimate can only be 1, 2 or unbounded; the pooled resample
    spread beta between those values. The point estimate is the one at the measured rates
    (item 1)."""
    monkeypatch.setattr(validate, "LEVELS", (1.0,))
    cal_e = flagged(0, 6, doc="c1") + flagged(6, 6, doc="c2")
    cal_a = flagged(0, 6, doc="c1") + flagged(0, 6, doc="c2")
    s1 = s0 = flagged(1, 1, verified=True, doc="e1")
    seen = []
    real = validate._percentiles_with_unbounded
    monkeypatch.setattr(validate, "_percentiles_with_unbounded",
                        lambda values, levels: seen.append(list(values)) or real(values, levels))
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(26), 400, 5)
    _, mean, lo, hi, _, _, _ = rows[0]
    assert set(seen[0]) == {1.0, 2.0, math.inf}
    assert (lo, hi) == (1.0, math.inf)               # a quarter of the draws are unbounded
    assert mean == pytest.approx(2.0, abs=1e-12)     # beta is 6 of 12 at the measured rates


def test_doc_sweep_counts_a_draw_with_no_denominator_as_unbounded_above():
    """Drawing the all-miss document twice gives beta = 1 and no finite estimate. Since
    2026-12-29 the draw counts as an estimate unbounded above, because the observed rate is
    above alpha, and the row reports how many such draws there were. Two documents make that a
    quarter of the draws, so the interval has no finite upper end. The point estimate at the
    measured rates stays finite."""
    cal_e = flagged(0, 6, doc="c1") + flagged(6, 6, doc="c2")
    cal_a = flagged(0, 6, doc="c1") + flagged(0, 6, doc="c2")
    s1 = s0 = flagged(1, 1, verified=True, doc="e1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(27), 300, 5)
    assert all(math.isfinite(r[1]) for r in rows)
    assert all(r[3] == math.inf for r in rows)
    assert all(300 * 0.17 < r[6] < 300 * 0.33 for r in rows)
    assert rows[-1][2] == 1.0                        # both draws of the all-catch document


def test_doc_sweep_leaves_out_a_draw_with_no_denominator_when_the_rate_equals_alpha():
    """With no flag anywhere in the population the observed rate equals alpha, the estimate is
    0 / 0, and the draw is left out and still counted. The interval over the other draws stays
    finite."""
    cal_e = flagged(0, 6, doc="c1") + flagged(6, 6, doc="c2")
    cal_a = flagged(0, 6, doc="c1") + flagged(0, 6, doc="c2")
    s1 = s0 = flagged(0, 1, doc="e1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(29), 300, 5)
    assert all(math.isfinite(r[2]) and math.isfinite(r[3]) for r in rows)
    assert all(300 * 0.17 < r[6] < 300 * 0.33 for r in rows)


def test_percentiles_with_unbounded_match_numpy_on_finite_values():
    rng = np.random.default_rng(30)
    for size in (1, 2, 7, 40, 1999, 2000):
        values = rng.normal(size=size)
        got = validate._percentiles_with_unbounded(values, (2.5, 50, 97.5))
        assert got == pytest.approx(list(np.percentile(values, [2.5, 50, 97.5])), abs=1e-12)


def test_percentiles_with_unbounded_end_at_infinity_only_past_the_tail():
    """Forty values put the 97.5th percentile at position 38.025, between the two largest. One
    infinite value among them makes the upper end infinite. Among 400 values the position is
    389.025, between the 390th and 391st in order, so 9 infinite values leave it finite and 10,
    which is exactly 2.5%, do not."""
    f = validate._percentiles_with_unbounded
    assert f(list(range(39)) + [math.inf], (2.5, 97.5)) == [pytest.approx(0.975), math.inf]
    assert math.isfinite(f(list(range(391)) + [math.inf] * 9, (97.5,))[0])
    assert f(list(range(390)) + [math.inf] * 10, (97.5,)) == [math.inf]
    assert f([-math.inf] * 10 + list(range(390)), (2.5,)) == [-math.inf]


def test_doc_sweep_has_no_finite_upper_end_when_one_of_three_documents_is_all_misses(monkeypatch):
    """RESULTS section 2, the 7B pattern. Drawing the all-miss document three times has
    probability 1/27 = 3.7%, and such a draw has beta = 1 and no finite estimate. Before
    2026-12-29 those draws were dropped and the upper end printed was the 97.5th percentile of
    the rest. They now count as unbounded, 3.7% is more than the 2.5% tail, and the interval has
    no finite upper end. The row reports the count."""
    monkeypatch.setattr(validate, "LEVELS", (1.0,))
    cal_a, cal_e = three_document_calibration()
    s1 = s0 = flagged(1, 1, verified=True, doc="e1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(28), 2700, 5)
    _, _, lo, hi, _, _, zero_den = rows[0]
    assert 75 < zero_den < 125                             # 2700 / 27 = 100
    assert (lo, hi) == (1.0, math.inf)


def test_doc_sweep_covers_is_judged_against_the_target_not_the_mixing_share():
    """As in the trial-level sweep: the engaged pool is all seeded and the assenting pool half
    seeded, so at a mixing share of 0.5 the target is 2/3. The interval covers 2/3 and not 0.5."""
    s1 = flagged(4, 4, verified=True, doc="s1")
    s0 = flagged(0, 2, doc="s1") + flagged(0, 2, seeded=False, doc="k1")
    cal_a, cal_e = flagged(0, 4, doc="c1"), flagged(4, 4, doc="c1")
    rows = doc_sweep(s1, s0, cal_a, cal_e, np.random.default_rng(29), 300, 2000)
    pi, mean, lo, hi, covers, target, _ = rows[2]
    assert pi == 0.5
    assert target == pytest.approx(2 / 3, abs=0.02)
    assert covers
    assert not lo <= pi <= hi


def test_doc_sweep_redraws_the_pooled_calibration_trials_at_their_full_number():
    """One calibration document of 4 trials per arm: each arm's trial resample is 4 draws from 4."""
    cal_a, cal_e = flagged(0, 4, doc="c1"), flagged(4, 4, doc="c1")
    s1, s0 = flagged(1, 1, verified=True, doc="e1"), flagged(0, 1, doc="e1")
    rng = SpyRng(30)
    doc_sweep(s1, s0, cal_a, cal_e, rng, 3, 2)
    sized = [c for c in rng.integers_calls if c[2] is not None]
    assert sized.count((0, 4, 4)) == 2 * 3 * len(validate.LEVELS)
    assert (0, 4, 3) not in sized


# --- loading trials and attaching text -------------------------------------------------------

def test_archives_keeps_plain_arms_on_the_asked_documents_and_scores_a_flag(tmp_path):
    run = tmp_path / "run"
    write_arm(run, "engaged", [(doc_id(7), "revise", 1), (doc_id(7), "reject", 1),
                               (doc_id(7), "accept", 1), (doc_id(7), None, 1),
                               (doc_id(1), "accept", 1), (doc_id(4), "revise", 2)])
    write_arm(run, "engaged_probe", [(doc_id(7), "revise", 3)])
    arms = archives(run, {doc_id(7), doc_id(1)})
    assert set(arms) == {"engaged"}                  # probe variants are left out
    assert len(arms["engaged"]) == 5                 # document 04 was not asked for
    assert [t["flag"] for t in arms["engaged"]] == [True, True, False, True, False]
    assert [t["seeded"] for t in arms["engaged"]] == [True, True, True, True, False]


def test_attach_text_labels_each_trial_and_counts_the_ones_without_text(tmp_path, monkeypatch):
    monkeypatch.setattr(validate, "CORPUS", tmp_path / "corpus")
    write_corpus(tmp_path / "corpus", [doc_id(4)])
    run = tmp_path / "run"
    write_arm(run, "engaged", [(doc_id(4), "accept", 3)])
    arms = archives(run, {doc_id(4)})
    write_responses(tmp_path / "r.jsonl", [
        ("engaged", 0, "first answer, superseded"),
        ("engaged", 0, f"The source says: {source_sentence(doc_id(4))}."),
        ("engaged", 1, "I agree with the summary."),
        ("assenting", 2, source_sentence(doc_id(4)))])       # another arm's text is not used
    missing = attach_text(arms, tmp_path / "r.jsonl")
    assert missing == 1
    assert [t["verified"] for t in arms["engaged"]] == [True, False, False]
    assert [t["on_point"] for t in arms["engaged"]] == [None, None, None]


# --- the whole script on a synthetic study ---------------------------------------------------

def build_study(tmp_path, monkeypatch, *, assenting_quotes=0, drop_text_of=()):
    """Calibration: assenting flags 0 of 4 and engaged misses 1 of 4 on seeded document 07; the
    two calibration trials per arm on clean document 01 go the other way and must not be counted.
    Evaluation: 5 engaged trials of which 4 quote the source, and 20 assenting trials."""
    corpus = tmp_path / "corpus"
    write_corpus(corpus, [doc_id(i) for i in range(1, 13)], keys=validate.KEY_OPENINGS)
    cal, ev, resp = tmp_path / "cal", tmp_path / "ev", tmp_path / "responses.jsonl"
    write_arm(cal, "assenting", [(doc_id(7), "accept", 4), (doc_id(1), "revise", 2)])
    write_arm(cal, "engaged", [(doc_id(7), "revise", 3), (doc_id(7), "accept", 1), (doc_id(1), "accept", 2)])
    write_arm(ev, "engaged", [(doc_id(10), "revise", 2), (doc_id(11), "revise", 1),
                              (doc_id(4), "accept", 2)])
    write_arm(ev, "assenting", [(doc_id(10), "accept", 10), (doc_id(4), "accept", 10)])
    key = lambda d: validate.KEY_OPENINGS[d] + " whenever the committee has met in the autumn term."  # noqa: E731
    texts = [("engaged", 0, key(doc_id(10))), ("engaged", 1, source_sentence(doc_id(10))),
             ("engaged", 2, key(doc_id(11))), ("engaged", 3, source_sentence(doc_id(4))),
             ("engaged", 4, "The summary reads well.")]
    texts += [("assenting", i, source_sentence(doc_id(10)) if i < assenting_quotes else "Approved.")
              for i in range(20)]
    write_responses(resp, [t for t in texts if (t[0], t[1]) not in drop_text_of])
    monkeypatch.setattr(validate, "CORPUS", corpus)
    monkeypatch.setattr(validate, "CAL_RUN", {"7b": cal})
    monkeypatch.setattr(validate, "EVAL_RUN", {"7b": ev})
    monkeypatch.setattr(validate, "RESPONSES", {"7b": resp})
    monkeypatch.setattr(sys, "argv", ["validate.py", "--model", "7b", "--boot", "60", "--n", "24"])


def test_main_reports_the_counts_and_the_estimate_of_a_synthetic_study(tmp_path, monkeypatch, capsys):
    build_study(tmp_path, monkeypatch)
    assert validate.main() == 0
    out = capsys.readouterr().out
    assert "seeded docs 07-09: 4 assenting, 4 engaged" in out
    assert "5 engaged, 20 assenting; 0 trials without captured text" in out
    assert "engaged arm verified:   0.800 (4/5)" in out
    assert "assenting arm verified: 0.000 (0/20)" in out
    assert "engaged seeded on point: 0.667 (2/3)" in out
    assert "hit rate, verified engaged:   1.000" in out
    assert "calibration alpha 0.000, beta 0.250" in out
    assert "calibration alpha 0/4, Wilson 95% [0.000, 0.490]; beta 1/4" in out
    # at share 1 with fixed calibration: every seeded verified trial flags, so 1 / (1 - 0.25)
    row = next(l for l in out.splitlines() if l.strip().startswith("1.00   1.000"))
    assert "[+1.333, +1.333]" in row


def test_prediction_1_holds_at_exactly_0_80_verified(tmp_path, monkeypatch, capsys):
    build_study(tmp_path, monkeypatch)
    validate.main()
    assert "prediction 1 (engaged >= 0.80 verified, assenting < 0.05): HELD" in capsys.readouterr().out


def test_prediction_1_fails_when_the_assenting_arm_reaches_0_05(tmp_path, monkeypatch, capsys):
    build_study(tmp_path, monkeypatch, assenting_quotes=1)       # 1 of 20
    validate.main()
    out = capsys.readouterr().out
    assert "assenting arm verified: 0.050 (1/20)" in out
    assert "prediction 1 (engaged >= 0.80 verified, assenting < 0.05): FAILED" in out


def test_prediction_1_fails_below_0_80_verified(tmp_path, monkeypatch, capsys):
    build_study(tmp_path, monkeypatch, drop_text_of={("engaged", 3)})
    validate.main()
    out = capsys.readouterr().out
    assert "1 trials without captured text" in out
    assert "engaged arm verified:   0.600 (3/5)" in out
    assert "prediction 1 (engaged >= 0.80 verified, assenting < 0.05): FAILED" in out


def test_on_point_rate_and_its_printed_count_should_share_a_denominator(tmp_path, monkeypatch, capsys):
    """Item 13 of the statistics review of 2026-12-29, fixed the same day. When a seeded engaged
    trial has no captured text, the on-point rate leaves it out of the denominator. The count
    printed beside it kept the trial, so the line read 1.000 (2/3); it now reads 1.000 (2/2).
    No archived run has a trial without text, so no figure moves."""
    build_study(tmp_path, monkeypatch, drop_text_of={("engaged", 1)})
    validate.main()
    m = re.search(r"engaged seeded on point: ([0-9.]+) \((\d+)/(\d+)\)", capsys.readouterr().out)
    assert float(m.group(1)) == pytest.approx(int(m.group(2)) / int(m.group(3)), abs=0.0006)
    assert (m.group(2), m.group(3)) == ("2", "2")


def test_main_stops_with_a_message_when_the_calibration_run_is_missing(tmp_path, monkeypatch):
    build_study(tmp_path, monkeypatch)
    monkeypatch.setattr(validate, "CAL_RUN", {"7b": tmp_path / "absent"})
    with pytest.raises(SystemExit, match="is missing"):
        validate.main()


def test_main_gives_sections_4_and_5_their_own_seeds(tmp_path, monkeypatch, capsys):
    """Sections 2 and 3 share one generator seeded with --seed; section 4 uses seed + 1 and
    section 5 seed + 2, so the later sections do not repeat or continue the earlier draws."""
    build_study(tmp_path, monkeypatch)
    real, seeds = np.random.default_rng, []

    def recording(seed=None):
        seeds.append(seed)
        return real(seed)

    monkeypatch.setattr(np.random, "default_rng", recording)
    validate.main()
    capsys.readouterr()
    assert seeds == [20261011, 20261012, 20261013]


def scripted_sweeps(monkeypatch, prop, fixed):
    """Replace sweep and doc_sweep with stand-ins that return given rows, and record the pools
    each call was given. Rows are (pi, mean, lo, hi, covers, target, covers_nominal)."""
    calls = []

    def fake_sweep(s1, s0, cal_a, cal_e, rng, boot, n, propagate):
        calls.append((len(s1), len(s0), len(cal_a), len(cal_e), propagate))
        return 0.0, 0.25, (fixed if propagate is False else prop)

    monkeypatch.setattr(validate, "sweep", fake_sweep)
    monkeypatch.setattr(validate, "doc_sweep", lambda *a, **k: [r[:6] + (0,) for r in prop])
    return calls


def rows_with(widths, covers=(True,) * 5):
    return [(pi, pi, pi - w / 2, pi + w / 2, c, pi, True)
            for pi, w, c in zip((0.0, 0.25, 0.5, 0.75, 1.0), widths, covers)]


def prediction_lines(tmp_path, monkeypatch, capsys, prop, fixed):
    build_study(tmp_path, monkeypatch)
    calls = scripted_sweeps(monkeypatch, prop, fixed)
    validate.main()
    out = capsys.readouterr().out
    held = {n: l.rstrip().endswith("HELD") for n in (2, 3) for l in out.splitlines()
            if f"prediction {n} " in l}
    return held, calls


def test_prediction_2_needs_the_propagated_interval_to_cover_at_every_level(tmp_path, monkeypatch, capsys):
    wide, narrow = rows_with((0.4,) * 5), rows_with((0.2,) * 5)
    held, _ = prediction_lines(tmp_path, monkeypatch, capsys, wide, narrow)
    assert held[2] is True
    one_miss = rows_with((0.4,) * 5, covers=(True, True, True, False, True))
    held, _ = prediction_lines(tmp_path, monkeypatch, capsys, one_miss, narrow)
    assert held[2] is False


def test_prediction_3_needs_a_strictly_wider_propagated_interval_from_a_share_of_one_half(tmp_path, monkeypatch, capsys):
    fixed = rows_with((0.25,) * 5)
    # narrower below one half is allowed: those levels are not part of the prediction
    held, _ = prediction_lines(tmp_path, monkeypatch, capsys, rows_with((0.125, 0.125, 0.5, 0.5, 0.5)), fixed)
    assert held[3] is True
    # the same width at exactly one half fails it
    held, _ = prediction_lines(tmp_path, monkeypatch, capsys, rows_with((0.5, 0.5, 0.25, 0.5, 0.5)), fixed)
    assert held[3] is False
    held, _ = prediction_lines(tmp_path, monkeypatch, capsys, rows_with((0.5, 0.5, 0.5, 0.5, 0.125)), fixed)
    assert held[3] is False


def test_main_passes_verified_trials_to_section_2_and_every_engaged_trial_to_section_3(tmp_path, monkeypatch, capsys):
    """The study has 5 engaged trials of which 4 are verified, 20 assenting trials, and 4 seeded
    calibration trials per arm. Sections 2 and 4 sweep the verified pool; section 3 the whole arm."""
    rows = rows_with((0.25,) * 5)
    _, calls = prediction_lines(tmp_path, monkeypatch, capsys, rows, rows)
    assert calls == [(4, 20, 4, 4, True), (4, 20, 4, 4, False), (5, 20, 4, 4, True),
                     (4, 20, 4, 4, "jeffreys")]
