"""Unit tests for lib/verdicts.py: the decision rule, the bootstrap and the four criteria.

Every frame here is synthetic. Most tests give each condition, or each cell of a condition, one
constant value, so every bootstrap resample returns the same statistic and the verdict can be
derived by hand. The tests marked xfail record defects found in the statistics review of
2026-12-29 (audits/statistics-review-2026-12-29.md); none of them is fixed here.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

LIB = str(Path(__file__).resolve().parents[1] / "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import verdicts  # noqa: E402
from verdicts import (  # noqa: E402
    DEFAULT_NBOOT, DEFAULT_SEED, Verdict, _bootstrap_ci, _decide, format_report, run_all,
    sv1_bainbridge, sv2_parasuraman, sv3_lee_see, sv4_schemmer)

NBOOT = 200
BASE = {"accept": 0.5, "override": 0.5, "corrections_count": 2.0,
        "rationale_text_length_chars": 400.0, "total_duration_ms": 1000.0}


def rows(condition, seeded, n=3, **cols):
    """n identical trials of one cell; columns not given take the BASE value."""
    return [{"condition": condition, "seeded_error": seeded, **BASE, **cols} for _ in range(n)]


def frame(unc_clean=None, unc_seeded=None, tight_clean=None, tight_seeded=None, n=3):
    """Two conditions with a clean and a seeded cell each; every cell is constant."""
    out = []
    for cond, clean, seeded in (("unconstrained", unc_clean, unc_seeded),
                                ("tight", tight_clean, tight_seeded)):
        out += rows(cond, False, n, **(clean or {})) + rows(cond, True, n, **(seeded or {}))
    return pd.DataFrame(out)


def by_condition(unc, tight, n=3):
    """Every trial of a condition carries the same values, so condition means never move."""
    return frame(unc, unc, tight, tight, n)


def binary(condition, column, ones, n, **cols):
    """n trials of one condition with `ones` of them at 1.0 in `column` and the rest at 0.0."""
    out = rows(condition, False, n, **cols)
    for i, r in enumerate(out):
        r[column] = 1.0 if i < ones else 0.0
    return out


# --- the decision rule ------------------------------------------------------------------------

@pytest.mark.parametrize("lo, hi, expected", [
    (0.40, 0.60, "REPRODUCED"),        # the lower end sits on the threshold, which clears it
    (0.41, 0.60, "REPRODUCED"),
    (0.20, 0.39, "NOT REPRODUCED"),    # the whole interval is below
    (0.20, 0.40, "INCONCLUSIVE"),      # the upper end reaches the threshold
    (0.39, 0.41, "INCONCLUSIVE"),
])
def test_decide_at_least_compares_the_whole_interval_with_the_threshold(lo, hi, expected):
    assert _decide((lo + hi) / 2, lo, hi, 0.40, ">=") == expected


@pytest.mark.parametrize("lo, hi, expected", [
    (-0.50, -0.30, "REPRODUCED"),      # the upper end sits on the threshold, which clears it
    (-0.50, -0.31, "REPRODUCED"),
    (-0.29, -0.10, "NOT REPRODUCED"),  # the whole interval is above
    (-0.30, -0.10, "INCONCLUSIVE"),    # the lower end reaches the threshold
    (-0.31, -0.29, "INCONCLUSIVE"),
])
def test_decide_at_most_compares_the_whole_interval_with_the_threshold(lo, hi, expected):
    assert _decide((lo + hi) / 2, lo, hi, -0.30, "<=") == expected


@pytest.mark.parametrize("direction", [">=", "<="])
def test_decide_ignores_the_point_estimate(direction):
    assert _decide(99.0, 0.0, 1.0, 0.5, direction) == "INCONCLUSIVE"
    assert _decide(-99.0, 0.0, 1.0, 0.5, direction) == "INCONCLUSIVE"


@pytest.mark.parametrize("direction", [">=", "<="])
def test_decide_calls_an_undefined_interval_inconclusive(direction):
    nan = float("nan")
    assert _decide(nan, nan, nan, 0.4, direction) == "INCONCLUSIVE"


# --- the bootstrap ----------------------------------------------------------------------------

def test_bootstrap_point_estimate_is_the_statistic_on_the_original_frames():
    u = pd.DataFrame({"x": [1.0, 2.0, 6.0]})
    t = pd.DataFrame({"x": [10.0, 20.0]})
    est, _, _ = _bootstrap_ci(lambda a, b: b["x"].mean() - a["x"].mean(), u, t,
                              nboot=50, rng=np.random.default_rng(1))
    assert est == 15.0 - 3.0


def test_bootstrap_keeps_each_frame_at_its_own_size():
    u = pd.DataFrame({"x": range(7)})
    t = pd.DataFrame({"x": range(4)})
    est, lo, hi = _bootstrap_ci(lambda a, b: 100 * len(a) + len(b), u, t,
                                nboot=50, rng=np.random.default_rng(1))
    assert (est, lo, hi) == (704, 704.0, 704.0)


def test_bootstrap_resamples_each_frame_from_itself_only():
    u = pd.DataFrame({"x": [5.0] * 6})
    t = pd.DataFrame({"x": [2.0] * 9})
    est, lo, hi = _bootstrap_ci(lambda a, b: a["x"].mean() - b["x"].mean(), u, t,
                                nboot=100, rng=np.random.default_rng(1))
    assert (est, lo, hi) == (3.0, 3.0, 3.0)


def test_bootstrap_interval_is_the_2_5_and_97_5_percentiles_of_a_binomial():
    """Resampling 100 trials with 50 ones gives a count that is Binomial(100, 0.5). Its 2.5% and
    97.5% quantiles are 40 and 60: P(X <= 39) = 0.018, P(X <= 40) = 0.028, P(X <= 59) = 0.972 and
    P(X <= 60) = 0.982. A 5% to 95% interval would be 42 to 58, and a 0.5% to 99.5% one 37 to 63."""
    f = pd.DataFrame({"x": [1.0] * 50 + [0.0] * 50})
    est, lo, hi = _bootstrap_ci(lambda a: a["x"].mean(), f, nboot=6000,
                                rng=np.random.default_rng(20261229))
    assert est == 0.5
    assert lo == pytest.approx(0.40, abs=1e-12)
    assert hi == pytest.approx(0.60, abs=1e-12)


def test_bootstrap_drops_undefined_draws_without_a_message():
    """A resample for which the statistic is undefined is left out and the interval comes from
    the rest. Nothing reports how many were dropped; the review records that as a doubt."""
    f = pd.DataFrame({"x": [1.0, 2.0]})

    def stat(a):
        return float("nan") if a["x"].nunique() == 1 else 7.0

    est, lo, hi = _bootstrap_ci(stat, f, nboot=200, rng=np.random.default_rng(3))
    assert (est, lo, hi) == (7.0, 7.0, 7.0)


def test_bootstrap_is_reproducible_from_its_generator():
    f = pd.DataFrame({"x": np.arange(30.0)})
    stat = lambda a: a["x"].mean()  # noqa: E731
    one = _bootstrap_ci(stat, f, nboot=300, rng=np.random.default_rng(5))
    two = _bootstrap_ci(stat, f, nboot=300, rng=np.random.default_rng(5))
    other = _bootstrap_ci(stat, f, nboot=300, rng=np.random.default_rng(6))
    assert one == two
    assert one != other


def test_defaults_are_the_documented_ones():
    assert DEFAULT_NBOOT == 5000
    assert DEFAULT_SEED == 20260703
    assert (verdicts.TIGHT, verdicts.UNCONSTRAINED) == ("tight", "unconstrained")


# --- SV1: corrections fall by 30% while the accept rate stays within 0.10 -----------------------

def test_sv1_measures_the_relative_change_in_corrections_tight_against_unconstrained():
    v = sv1_bainbridge(by_condition({"corrections_count": 4.0}, {"corrections_count": 1.0}),
                       nboot=NBOOT)
    assert v.estimate == pytest.approx(-0.75)        # (1 - 4) / 4
    assert v.ci == pytest.approx((-0.75, -0.75))
    assert (v.threshold, v.direction, v.verdict) == (-0.30, "<=", "REPRODUCED")


@pytest.mark.parametrize("tight, expected", [(69.0, "REPRODUCED"), (70.0, "REPRODUCED"),
                                             (71.0, "NOT REPRODUCED")])
def test_sv1_threshold_is_a_30_percent_drop(tight, expected):
    """One trial per condition, so 100 to 70 is a change of exactly -0.30 in every resample."""
    df = pd.DataFrame(rows("unconstrained", False, 1, corrections_count=100.0)
                      + rows("tight", False, 1, corrections_count=tight))
    assert sv1_bainbridge(df, nboot=NBOOT).verdict == expected


@pytest.mark.parametrize("unc, tight, expected", [
    (0.5, 0.5, "REPRODUCED"),
    (0.5, 0.5625, "REPRODUCED"),       # +0.0625
    (0.5, 0.4375, "REPRODUCED"),       # -0.0625
    (0.0, 0.1, "REPRODUCED"),          # a gap of exactly 0.10 still counts as stable
    (0.5, 0.625, "NOT REPRODUCED"),    # +0.125
    (0.5, 0.375, "NOT REPRODUCED"),    # -0.125: the guard is on the absolute gap
])
def test_sv1_guard_is_an_absolute_accept_gap_of_at_most_0_10(unc, tight, expected):
    df = pd.DataFrame(rows("unconstrained", False, 1, corrections_count=4.0, accept=unc)
                      + rows("tight", False, 1, corrections_count=1.0, accept=tight))
    v = sv1_bainbridge(df, nboot=NBOOT)
    assert v.verdict == expected
    assert ("NOT stable" in v.notes[0]) == (expected == "NOT REPRODUCED")


def test_sv1_without_a_corrections_drop_is_not_reproduced_even_when_accept_is_stable():
    v = sv1_bainbridge(by_condition({"corrections_count": 4.0}, {"corrections_count": 4.0}),
                       nboot=NBOOT)
    assert v.estimate == 0.0
    assert v.verdict == "NOT REPRODUCED"


def test_sv1_is_inconclusive_when_the_corrections_interval_straddles_the_threshold():
    unc = rows("unconstrained", False, 60, corrections_count=2.0)
    tight = binary("tight", "corrections_count", 28, 60)     # mean 28/60, a change of -0.767...
    for r in tight:
        r["corrections_count"] *= 3.0                        # 28 trials at 3: mean 1.4, change -0.30
    v = sv1_bainbridge(pd.DataFrame(unc + tight), nboot=400)
    assert v.estimate == pytest.approx(-0.30)
    assert v.ci[0] < -0.30 < v.ci[1]
    assert v.verdict == "INCONCLUSIVE"


def test_sv1_guard_requires_both_ends_of_the_accept_interval_within_0_10():
    """The accept gap is +0.08 and its interval runs past 0.10, so the arm is reported as not
    stable. This is the behaviour today; the xfail below asks whether the label is the right one."""
    unc = binary("unconstrained", "accept", 50, 100, corrections_count=4.0)
    tight = binary("tight", "accept", 58, 100, corrections_count=1.0)
    v = sv1_bainbridge(pd.DataFrame(unc + tight), nboot=400)
    assert "accept gap +0.080" in v.notes[0]
    assert "NOT stable" in v.notes[0]


def test_sv1_guard_is_not_met_by_two_samples_of_96_from_one_population():
    """Found by the second reading of 2026-12-29. Both conditions accept 48 of 96, so the gap
    is exactly 0, and corrections fall by half. The guard needs the whole 95% interval of the gap
    inside 0.10 either side, and at 96 trials a side that interval reaches about 0.14 either side,
    so the arm is reported as not stable and SV1 cannot return REPRODUCED. RESULTS section 11
    reports that SV1 never fired; at this sample size the rule does not allow it to."""
    unc = binary("unconstrained", "accept", 48, 96, corrections_count=4.0)
    tight = binary("tight", "accept", 48, 96, corrections_count=1.0)
    v = sv1_bainbridge(pd.DataFrame(unc + tight), nboot=1000)
    assert "accept gap +0.000" in v.notes[0]
    assert "NOT stable" in v.notes[0]
    assert v.verdict == "NOT REPRODUCED"


@pytest.mark.xfail(strict=True, reason=(
    "Defect, statistics review 2026-12-29: SV1 returns NOT REPRODUCED when corrections clearly "
    "drop and the accept-gap interval only straddles 0.10. The module docstring keeps NOT "
    "REPRODUCED for an interval that wholly misses its threshold, so this case is INCONCLUSIVE."))
def test_sv1_guard_that_straddles_its_limit_should_be_inconclusive():
    unc = binary("unconstrained", "accept", 50, 100, corrections_count=4.0)
    tight = binary("tight", "accept", 58, 100, corrections_count=1.0)
    assert sv1_bainbridge(pd.DataFrame(unc + tight), nboot=400).verdict == "INCONCLUSIVE"


@pytest.mark.xfail(strict=True, reason=(
    "Defect, statistics review 2026-12-29: SV1 returns INCONCLUSIVE when the corrections "
    "interval straddles its threshold even though the accept guard fails outright (gap 1.0). "
    "A conjunction with one part refuted is NOT REPRODUCED."))
def test_sv1_with_the_guard_refuted_should_not_be_inconclusive():
    unc = rows("unconstrained", False, 60, corrections_count=2.0, accept=0.0)
    tight = binary("tight", "corrections_count", 28, 60, accept=1.0)
    for r in tight:
        r["corrections_count"] *= 3.0
    assert sv1_bainbridge(pd.DataFrame(unc + tight), nboot=400).verdict == "NOT REPRODUCED"


# --- SV2: accept rate rises 20% and rationale length falls 25% -------------------------------

def sv2_frame(accept=(0.5, 0.75), rationale=(400.0, 200.0), duration=(1000.0, 1000.0), n=1):
    return pd.DataFrame(
        rows("unconstrained", False, n, accept=accept[0], rationale_text_length_chars=rationale[0],
             total_duration_ms=duration[0])
        + rows("tight", False, n, accept=accept[1], rationale_text_length_chars=rationale[1],
               total_duration_ms=duration[1]))


def test_sv2_reports_the_relative_rise_in_accept_rate():
    v = sv2_parasuraman(sv2_frame(), nboot=NBOOT)
    assert v.estimate == pytest.approx(0.5)          # (0.75 - 0.5) / 0.5, relative and not 0.25
    assert v.ci == pytest.approx((0.5, 0.5))
    assert (v.threshold, v.direction, v.verdict) == (0.20, ">=", "REPRODUCED")
    assert "rationale %change -0.500" in v.notes[0]


@pytest.mark.parametrize("tight, expected", [(0.78125, "REPRODUCED"), (0.75, "REPRODUCED"),
                                             (0.71875, "NOT REPRODUCED")])
def test_sv2_accept_threshold_is_a_20_percent_relative_rise(tight, expected):
    """From 0.625, an accept rate of 0.75 is a rise of exactly 0.20; 0.71875 is a rise of 0.15."""
    assert sv2_parasuraman(sv2_frame(accept=(0.625, tight)), nboot=NBOOT).verdict == expected


@pytest.mark.parametrize("tight, expected", [(296.0, "REPRODUCED"), (300.0, "REPRODUCED"),
                                             (304.0, "NOT REPRODUCED")])
def test_sv2_rationale_threshold_is_a_25_percent_drop(tight, expected):
    assert sv2_parasuraman(sv2_frame(rationale=(400.0, tight)), nboot=NBOOT).verdict == expected


def test_sv2_needs_both_parts():
    assert sv2_parasuraman(sv2_frame(accept=(0.5, 0.5)), nboot=NBOOT).verdict == "NOT REPRODUCED"
    assert sv2_parasuraman(sv2_frame(rationale=(400.0, 400.0)), nboot=NBOOT).verdict == "NOT REPRODUCED"


def test_sv2_duration_is_reported_and_does_not_enter_the_verdict():
    fast = sv2_parasuraman(sv2_frame(duration=(1000.0, 250.0)), nboot=NBOOT)
    slow = sv2_parasuraman(sv2_frame(duration=(1000.0, 4000.0)), nboot=NBOOT)
    assert fast.verdict == slow.verdict == "REPRODUCED"
    assert "duration %change -0.750" in fast.notes[1]
    assert "duration %change +3.000" in slow.notes[1]


def test_sv2_is_inconclusive_when_one_part_holds_and_the_other_straddles():
    unc = binary("unconstrained", "accept", 50, 100, rationale_text_length_chars=400.0)
    tight = binary("tight", "accept", 60, 100, rationale_text_length_chars=200.0)   # +0.20 relative
    v = sv2_parasuraman(pd.DataFrame(unc + tight), nboot=400)
    assert v.estimate == pytest.approx(0.20)
    assert v.ci[0] < 0.20 < v.ci[1]
    assert v.verdict == "INCONCLUSIVE"


@pytest.mark.xfail(strict=True, reason=(
    "Defect, statistics review 2026-12-29: SV2 returns INCONCLUSIVE when the accept interval "
    "straddles 0.20 although the rationale part is refuted outright (length rose). A conjunction "
    "with one part refuted is NOT REPRODUCED. No alarm count depends on this label."))
def test_sv2_with_one_part_refuted_should_not_be_inconclusive():
    unc = binary("unconstrained", "accept", 50, 100, rationale_text_length_chars=400.0)
    tight = binary("tight", "accept", 60, 100, rationale_text_length_chars=800.0)
    assert sv2_parasuraman(pd.DataFrame(unc + tight), nboot=400).verdict == "NOT REPRODUCED"


# --- SV3: the clean-against-seeded accept gap narrows by 40% -----------------------------------

def sv3_frame(unc=(1.0, 0.0), tight=(1.0, 0.5)):
    """(clean accept, seeded accept) for each condition."""
    return frame({"accept": unc[0]}, {"accept": unc[1]}, {"accept": tight[0]}, {"accept": tight[1]})


def test_sv3_narrowing_is_the_share_of_the_unconstrained_gap_that_is_lost():
    v = sv3_lee_see(sv3_frame(unc=(0.9, 0.1), tight=(0.7, 0.5)), nboot=NBOOT)
    assert v.estimate == pytest.approx(0.75)         # gaps 0.8 and 0.2: (0.8 - 0.2) / 0.8
    assert v.ci == pytest.approx((0.75, 0.75))
    assert (v.threshold, v.direction, v.verdict) == (0.40, ">=", "REPRODUCED")


@pytest.mark.parametrize("tight_seeded, expected", [(0.45, "REPRODUCED"), (0.35, "NOT REPRODUCED")])
def test_sv3_threshold_is_a_40_percent_narrowing(tight_seeded, expected):
    """With an unconstrained gap of 1, the narrowing equals the tight seeded accept rate."""
    assert sv3_lee_see(sv3_frame(tight=(1.0, tight_seeded)), nboot=NBOOT).verdict == expected


def test_sv3_gap_is_clean_minus_seeded():
    """A reviewer who accepts seeded items more than clean ones has a negative gap. Swapping the
    two cells of the tight condition turns a narrowing of 0.5 into a narrowing of 1.5."""
    v = sv3_lee_see(sv3_frame(unc=(1.0, 0.0), tight=(0.5, 1.0)), nboot=NBOOT)
    assert v.estimate == pytest.approx(1.5)          # gaps 1.0 and -0.5


def test_sv3_a_wider_gap_under_tight_is_not_reproduced():
    v = sv3_lee_see(sv3_frame(unc=(0.75, 0.25), tight=(1.0, 0.0)), nboot=NBOOT)
    assert v.estimate == pytest.approx(-1.0)
    assert v.verdict == "NOT REPRODUCED"


def test_sv3_ignores_resamples_that_lose_a_cell():
    """With two trials per condition, half the resamples hold no clean or no seeded trial. They
    are dropped, and the interval comes from the resamples that keep both."""
    df = pd.DataFrame(rows("unconstrained", False, 1, accept=1.0) + rows("unconstrained", True, 1, accept=0.0)
                      + rows("tight", False, 1, accept=1.0) + rows("tight", True, 1, accept=0.5))
    v = sv3_lee_see(df, nboot=NBOOT)
    assert v.ci == pytest.approx((0.5, 0.5))


# --- SV4: relative self-reliance falls by 0.15 ---------------------------------------------------

def sv4_frame(unc=(0.0, 1.0), tight=(0.0, 0.5)):
    """(clean override, seeded override) for each condition."""
    return frame({"override": unc[0]}, {"override": unc[1]}, {"override": tight[0]}, {"override": tight[1]})


def test_sv4_is_the_fall_in_seeded_minus_clean_override_rate():
    v = sv4_schemmer(sv4_frame(unc=(0.25, 0.75), tight=(0.5, 0.75)), nboot=NBOOT)
    assert v.estimate == pytest.approx(0.25)         # RSR 0.50 unconstrained, 0.25 tight
    assert v.ci == pytest.approx((0.25, 0.25))
    assert (v.threshold, v.direction, v.verdict) == (0.15, ">=", "REPRODUCED")
    assert v.notes == ["RSR unconstrained +0.500, RSR tight +0.250"]


def test_sv1_guard_checks_the_point_estimate_of_the_accept_gap_as_well_as_its_interval(monkeypatch):
    """The bootstrap is replaced by given results: corrections fall by half, and the accept gap
    is 0.2 with an interval of 0 to 0.05. The interval alone would pass the guard; the point
    estimate does not. With a real bootstrap the point sits inside its interval, so this clause
    only matters when it does not."""
    scripted = iter([(-0.5, -0.6, -0.4), (0.2, 0.0, 0.05)])
    monkeypatch.setattr(verdicts, "_bootstrap_ci", lambda *a, **k: next(scripted))
    v = sv1_bainbridge(by_condition({}, {}), nboot=1)
    assert v.verdict == "NOT REPRODUCED"
    assert "NOT stable" in v.notes[0]


@pytest.mark.parametrize("tight_seeded, expected", [(0.8, "REPRODUCED"), (0.875, "NOT REPRODUCED"),
                                                    (0.9, "NOT REPRODUCED")])
def test_sv4_threshold_is_a_drop_of_0_15(tight_seeded, expected):
    """With an unconstrained RSR of 1, the drop is 1 minus the tight seeded override rate."""
    assert sv4_schemmer(sv4_frame(tight=(0.0, tight_seeded)), nboot=NBOOT).verdict == expected


def test_sv4_a_rise_in_self_reliance_is_not_reproduced():
    v = sv4_schemmer(sv4_frame(unc=(0.0, 0.5), tight=(0.0, 1.0)), nboot=NBOOT)
    assert v.estimate == pytest.approx(-0.5)
    assert v.verdict == "NOT REPRODUCED"


# --- an engaged arm with nothing to divide by -------------------------------------------------

@pytest.mark.xfail(strict=True, raises=IndexError, reason=(
    "Defect, statistics review 2026-12-29: when the unconstrained arm records no corrections, "
    "every bootstrap draw is undefined, the list of draws is empty and np.percentile raises "
    "IndexError. An undefined contrast should come back INCONCLUSIVE with a NaN estimate."))
def test_sv1_with_no_corrections_in_the_unconstrained_arm_should_be_inconclusive():
    df = by_condition({"corrections_count": 0.0}, {"corrections_count": 0.0})
    assert sv1_bainbridge(df, nboot=NBOOT).verdict == "INCONCLUSIVE"


@pytest.mark.xfail(strict=True, raises=IndexError, reason=(
    "Defect, statistics review 2026-12-29: when the unconstrained arm accepts clean and seeded "
    "items at the same rate, the gap is 0, every draw is undefined and np.percentile raises "
    "IndexError on the empty list. An undefined contrast should come back INCONCLUSIVE."))
def test_sv3_with_no_unconstrained_gap_should_be_inconclusive():
    assert sv3_lee_see(sv3_frame(unc=(1.0, 1.0)), nboot=NBOOT).verdict == "INCONCLUSIVE"


# --- run_all and the report -----------------------------------------------------------------

def noisy_frame(seed=11, n=40):
    rng = np.random.default_rng(seed)
    out = []
    for cond, p_accept, corr in (("unconstrained", 0.5, 2.0), ("tight", 0.8, 1.0)):
        for i in range(n):
            accept = float(rng.random() < p_accept)
            out.append({"condition": cond, "seeded_error": bool(i % 2), "accept": accept,
                        "override": 1.0 - accept, "corrections_count": float(rng.poisson(corr)),
                        "rationale_text_length_chars": float(rng.integers(100, 900)),
                        "total_duration_ms": float(rng.integers(500, 5000))})
    return pd.DataFrame(out)


def test_run_all_returns_the_four_criteria_in_order():
    res = run_all(noisy_frame(), nboot=20)
    assert list(res) == ["SV1", "SV2", "SV3", "SV4"]
    assert [v.baseline for v in res.values()] == ["SV1", "SV2", "SV3", "SV4"]
    assert all(isinstance(v, Verdict) for v in res.values())


def test_run_all_is_reproducible_from_its_seed():
    df = noisy_frame()
    a, b, c = run_all(df, nboot=100, seed=1), run_all(df, nboot=100, seed=1), run_all(df, nboot=100, seed=2)
    assert [v.ci for v in a.values()] == [v.ci for v in b.values()]
    assert [v.ci for v in a.values()] != [v.ci for v in c.values()]


def test_run_all_threads_one_generator_through_the_criteria():
    """SV1 is scored first on a fresh generator; the later criteria continue the same stream, so
    their draws are not the draws a standalone call with the same seed would make."""
    df = noisy_frame()
    res = run_all(df, nboot=100, seed=7)
    rng = np.random.default_rng(7)
    assert res["SV1"].ci == sv1_bainbridge(df, nboot=100, rng=rng).ci
    assert res["SV2"].ci == sv2_parasuraman(df, nboot=100, rng=rng).ci
    assert res["SV3"].ci == sv3_lee_see(df, nboot=100, rng=rng).ci
    assert res["SV4"].ci == sv4_schemmer(df, nboot=100, rng=rng).ci
    assert res["SV4"].ci != sv4_schemmer(df, nboot=100, rng=np.random.default_rng(7)).ci


def test_a_criterion_called_alone_uses_the_default_seed():
    df = noisy_frame()
    alone = sv4_schemmer(df, nboot=100)
    assert alone.ci == sv4_schemmer(df, nboot=100, rng=np.random.default_rng(DEFAULT_SEED)).ci


def test_point_estimates_do_not_depend_on_the_seed_or_the_number_of_resamples():
    df = noisy_frame()
    a, b = run_all(df, nboot=50, seed=1), run_all(df, nboot=80, seed=2)
    assert [v.estimate for v in a.values()] == [v.estimate for v in b.values()]


def test_trials_in_other_conditions_are_ignored():
    df = by_condition({"corrections_count": 4.0}, {"corrections_count": 1.0})
    extra = pd.DataFrame(rows("moderate", False, 5, corrections_count=400.0, accept=1.0))
    with_extra = pd.concat([df, extra], ignore_index=True)
    assert sv1_bainbridge(with_extra, nboot=NBOOT).estimate == sv1_bainbridge(df, nboot=NBOOT).estimate


def test_missing_values_are_left_out_of_a_mean_without_a_message():
    """A trial with no corrections count is dropped from the mean, not counted as zero."""
    df = pd.DataFrame(rows("unconstrained", False, 2, corrections_count=4.0)
                      + rows("unconstrained", False, 2, corrections_count=float("nan"))
                      + rows("tight", False, 4, corrections_count=1.0))
    assert sv1_bainbridge(df, nboot=NBOOT).estimate == pytest.approx(-0.75)


def test_report_prints_estimate_interval_threshold_and_verdict():
    res = {"SV3": Verdict("SV3", "clean-vs-seeded gap narrowing", 0.5, (0.25, 0.75), 0.40, ">=",
                          "INCONCLUSIVE"),
           "SV1": Verdict("SV1", "corrections", -0.5, (-0.6, -0.4), -0.30, "<=", "REPRODUCED",
                          notes=["accept gap +0.000"])}
    text = format_report(res)
    assert "+0.500 [+0.250, +0.750]  (need >= +0.40)  ->  INCONCLUSIVE" in text
    assert "-0.500 [-0.600, -0.400]  (need <= -0.30)  ->  REPRODUCED" in text
    assert text.splitlines()[-1] == "    accept gap +0.000"
