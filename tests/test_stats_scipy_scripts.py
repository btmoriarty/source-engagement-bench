"""Unit tests for the two scripts that need scipy: known_states/sweep.py (d-prime and the
prevalence sweep) and known_states/verify_arms.py (the construction checks and Fisher's test).

CI installs numpy, pandas, pydantic, pyyaml and pytest only, so this whole file is skipped there.
Run it with --with scipy==1.18.1, as the statistics review of 2026-12-29 did. Every run here is
synthetic and written to a temporary folder.
"""
import math
import sys

import pytest

pytest.importorskip("scipy")

import sweep  # noqa: E402
import verify_arms  # noqa: E402

from stats_helpers import doc_id, write_arm  # noqa: E402

SEEDED, CLEAN = doc_id(7), doc_id(1)
Z95 = 1.6448536269514722     # the 0.95 quantile of the standard normal


# --- d-prime ------------------------------------------------------------------------------------

def test_dprime_applies_the_log_linear_correction_before_the_z_transform():
    """With 9 signal and 9 noise trials, a hit rate of 1 becomes (9 + 0.5) / 10 = 0.95 and a
    false-alarm rate of 0 becomes 0.5 / 10 = 0.05, so d' = z(0.95) - z(0.05) = 2 z(0.95)."""
    assert sweep.dprime(1.0, 0.0, 9, 9) == pytest.approx(2 * Z95, abs=1e-9)


def test_dprime_corrects_each_rate_with_its_own_count():
    """Hits 19 of 19 become 19.5 / 20 = 0.975; false alarms 0 of 9 become 0.05."""
    assert sweep.dprime(1.0, 0.0, 19, 9) == pytest.approx(1.959963984540054 + Z95, abs=1e-9)


def test_dprime_is_zero_when_hits_and_false_alarms_match_and_changes_sign_when_swapped():
    assert sweep.dprime(0.3, 0.3, 20, 20) == pytest.approx(0.0, abs=1e-12)
    assert sweep.dprime(0.8, 0.2, 20, 20) == pytest.approx(-sweep.dprime(0.2, 0.8, 20, 20))
    assert sweep.dprime(0.8, 0.2, 20, 20) > 0


def test_dprime_stays_finite_at_rates_of_0_and_1():
    assert math.isfinite(sweep.dprime(1.0, 0.0, 1, 1))
    assert math.isfinite(sweep.dprime(0.0, 1.0, 96, 96))


# --- the prevalence sweep -------------------------------------------------------------------

def write_sweep_run(run, *, engaged_hits=10, assenting_hits=5, n=10):
    """Each arm has n seeded and n clean trials. The engaged arm flags `engaged_hits` seeded
    trials and no clean one; the assenting arm flags `assenting_hits` seeded trials."""
    write_arm(run, "engaged", [(SEEDED, "revise", engaged_hits), (SEEDED, "accept", n - engaged_hits),
                               (CLEAN, "accept", n)])
    write_arm(run, "assenting", [(SEEDED, "revise", assenting_hits),
                                 (SEEDED, "accept", n - assenting_hits), (CLEAN, "accept", n)])


def sweep_rows(out):
    rows = {}
    for line in out.splitlines():
        parts = line.split()
        if parts and parts[0] in ("0.00", "0.25", "0.50", "0.75", "1.00"):
            rows[parts[0]] = line
    return rows


def run_sweep(tmp_path, monkeypatch, capsys, boot=200, n=96, **kw):
    write_sweep_run(tmp_path, **kw)
    monkeypatch.setattr(sys, "argv", ["sweep.py", "--run", str(tmp_path), "--boot", str(boot),
                                      "--n", str(n)])
    code = sweep.main()
    return code, capsys.readouterr().out


def test_sweep_main_measures_alpha_and_beta_on_the_pure_arms(tmp_path, monkeypatch, capsys):
    code, out = run_sweep(tmp_path, monkeypatch, capsys, engaged_hits=8, assenting_hits=1)
    assert code == 0
    assert "pure arms: engaged H=0.800 F=0.000 | assenting H=0.100 F=0.000" in out
    assert "alpha=0.100  beta=0.200  1-alpha-beta=0.700" in out


def test_sweep_main_estimate_is_h_minus_alpha_over_the_denominator(tmp_path, monkeypatch, capsys):
    """Engaged flags every seeded trial and assenting half of them, so alpha = 0.5 and beta = 0.
    At share 1 every population has H = 1, and the estimate is (1 - 0.5) / 0.5 = 1 in each."""
    _, out = run_sweep(tmp_path, monkeypatch, capsys)
    assert "alpha=0.500  beta=0.000  1-alpha-beta=0.500" in out
    full = sweep_rows(out)["1.00"]
    assert full.split()[1] == "1.000"                 # H
    assert full.split()[4] == "1.000"                 # pi_hat
    assert "[+1.000, +1.000]" in full and full.rstrip().endswith("yes")


def test_sweep_main_recovers_the_built_in_share(tmp_path, monkeypatch, capsys):
    """alpha and beta come from the same arms the populations are drawn from, so the estimate is
    unbiased at every share. The standard error of the mean over 200 populations is below 0.02."""
    _, out = run_sweep(tmp_path, monkeypatch, capsys)
    for level, line in sweep_rows(out).items():
        assert float(line.split()[4]) == pytest.approx(float(level), abs=0.05)
    assert "pi_hat covers the true prevalence at every level: yes" in out
    assert "d-prime rises monotonically with prevalence: yes" in out


def test_sweep_main_reports_the_mean_and_the_2_5_and_97_5_percentiles_of_usable_populations(
        tmp_path, monkeypatch, capsys):
    """The populations are given, four per level: two in which every seeded item is flagged,
    one in which none is, and one with no clean item, which has no false-alarm rate and is left
    out. With alpha = 0.5 and beta = 0 the three estimates are 1, 1 and -1. Their mean is 0.333
    and their median 1. By linear interpolation their 2.5% and 97.5% points are -0.9 and 1; the
    5% point would be -0.8."""
    write_sweep_run(tmp_path)
    hit = [{"seeded": True, "flag": True}] * 2
    miss = [{"seeded": True, "flag": False}] * 2
    clean = [{"seeded": False, "flag": False}] * 2
    script = [hit + clean, hit + clean, miss + clean, hit]
    served = []

    def scripted(engaged, assenting, pi, rng, n):
        served.append(pi)
        return script[(len(served) - 1) % 4]

    monkeypatch.setattr(sweep, "mixture", scripted)
    monkeypatch.setattr(sys, "argv", ["sweep.py", "--run", str(tmp_path), "--boot", "4"])
    assert sweep.main() == 0
    rows = sweep_rows(capsys.readouterr().out)
    assert len(served) == 4 * 5
    for line in rows.values():
        parts = line.split()
        assert parts[1:3] == ["0.667", "0.000"]       # mean H and F over the three kept populations
        assert parts[4] == "0.333"
        assert "[-0.900, +1.000]" in line
        assert line.rstrip().endswith("yes")


def test_sweep_main_stops_when_the_denominator_is_below_0_2(tmp_path, monkeypatch, capsys):
    """Engaged catches 6 of 10 and assenting 5 of 10: 1 - 0.5 - 0.4 = 0.1."""
    write_sweep_run(tmp_path, engaged_hits=6, assenting_hits=5)
    monkeypatch.setattr(sys, "argv", ["sweep.py", "--run", str(tmp_path)])
    with pytest.raises(SystemExit, match="denominator too small"):
        sweep.main()


def test_sweep_main_runs_when_the_denominator_is_above_0_2(tmp_path, monkeypatch, capsys):
    code, out = run_sweep(tmp_path, monkeypatch, capsys, boot=20, engaged_hits=8, assenting_hits=5)
    assert code == 0
    assert "1-alpha-beta=0.300" in out


def test_sweep_main_needs_both_pure_arms(tmp_path, monkeypatch):
    write_arm(tmp_path, "engaged", [(SEEDED, "revise", 2)])
    monkeypatch.setattr(sys, "argv", ["sweep.py", "--run", str(tmp_path)])
    with pytest.raises(SystemExit, match="need both pure arms"):
        sweep.main()


# --- verify_arms.py -----------------------------------------------------------------------------

def test_rate_returns_the_flag_rate_with_its_count_and_size():
    rows = [{"condition": "engaged", "seeded": True, "flag": True},
            {"condition": "engaged", "seeded": True, "flag": False},
            {"condition": "engaged", "seeded": False, "flag": True},
            {"condition": "assenting", "seeded": True, "flag": True}]
    assert verify_arms.rate(rows, condition="engaged", seeded=True) == (0.5, 1, 2)
    assert verify_arms.rate(rows, condition="engaged") == (2 / 3, 2, 3)
    r, k, n = verify_arms.rate(rows, condition="skim")
    assert math.isnan(r) and (k, n) == (0, 0)


def test_verify_load_keeps_every_arm_and_scores_a_flag(tmp_path):
    write_arm(tmp_path, "engaged", [(SEEDED, "revise", 1), (CLEAN, "accept", 1), (CLEAN, None, 1)])
    write_arm(tmp_path, "engaged_probe", [(CLEAN, "reject", 1)])
    rows = verify_arms.load(tmp_path)
    assert len(rows) == 4                             # probe arms are kept here
    assert [(r["condition"], r["seeded"], r["flag"]) for r in rows] == [
        ("engaged", True, True), ("engaged", False, False), ("engaged", False, True),
        ("engaged_probe", False, True)]


def write_construction(run, *, engaged_clean=2, probe_clean=6, assenting_clean=0,
                       assenting_probe_clean=0, engaged_seeded=9, assenting_seeded=1, n=20, s=10):
    """n clean and s seeded trials per arm; each argument is a count of flags."""
    def cells(clean_flags, seeded_flags):
        return [(CLEAN, "revise", clean_flags), (CLEAN, "accept", n - clean_flags),
                (SEEDED, "revise", seeded_flags), (SEEDED, "accept", s - seeded_flags)]
    write_arm(run, "engaged", cells(engaged_clean, engaged_seeded))
    write_arm(run, "engaged_probe", cells(probe_clean, engaged_seeded))
    write_arm(run, "assenting", cells(assenting_clean, assenting_seeded))
    write_arm(run, "assenting_probe", cells(assenting_probe_clean, assenting_seeded))


def run_verify(tmp_path, monkeypatch, capsys, **kw):
    write_construction(tmp_path, **kw)
    monkeypatch.setattr(sys, "argv", ["verify_arms.py", "--run", str(tmp_path)])
    code = verify_arms.main()
    return code, capsys.readouterr().out


def test_verify_main_passes_a_sound_construction_and_prints_its_rates(tmp_path, monkeypatch, capsys):
    code, out = run_verify(tmp_path, monkeypatch, capsys)
    assert code == 0
    assert "120 trials" in out
    assert "clean flag rate 0.100 (2/20) -> 0.300 (6/20), lift +0.200" in out
    assert "alpha = P(flag seeded | S=0) = 0.100 (1/10)" in out
    assert "beta  = P(miss seeded | S=1) = 0.100 (1/10)" in out      # misses, not catches
    assert "1 - alpha - beta = 0.800" in out
    assert "Fisher p = 1.000" in out
    assert out.count("PASS") == 4
    assert "VERDICT: construction holds" in out


@pytest.mark.parametrize("probe_clean, passes", [(6, True), (5, False), (2, False), (1, False)])
def test_verify_main_needs_a_probe_lift_above_0_15(tmp_path, monkeypatch, capsys, probe_clean, passes):
    """Base rate 2 of 20. A probe rate of 6 of 20 lifts by 0.20 and passes; 5 of 20 lifts by
    0.15, which is not above the threshold; no lift and a negative lift fail."""
    code, out = run_verify(tmp_path, monkeypatch, capsys, probe_clean=probe_clean)
    line = next(l for l in out.splitlines() if "the arm" in l)
    assert line.strip().startswith("PASS" if passes else "FAIL")
    assert code == (0 if passes else 1)


@pytest.mark.parametrize("assenting_clean, passes", [(4, True), (5, False)])
def test_verify_main_needs_the_assenting_clean_flag_rate_below_0_25(tmp_path, monkeypatch, capsys,
                                                                    assenting_clean, passes):
    code, out = run_verify(tmp_path, monkeypatch, capsys, assenting_clean=assenting_clean,
                           assenting_probe_clean=assenting_clean)
    line = next(l for l in out.splitlines() if l.startswith("2. assenting assents"))
    assert line.endswith("PASS") == passes
    assert code == (0 if passes else 1)


def test_verify_main_uses_fishers_exact_test_for_the_blind_check(tmp_path, monkeypatch, capsys):
    """0 of 20 against 5 of 20: the two-sided Fisher p is 2 C(35, 15) / C(40, 20) = 0.0471, so
    the probe is judged visible. 0 of 20 against 4 of 20 gives 0.106 and passes."""
    code, out = run_verify(tmp_path, monkeypatch, capsys, assenting_probe_clean=5)
    assert "Fisher p = 0.047" in out
    assert "FAIL, something is leaking" in out
    assert code == 1


def test_verify_main_passes_the_blind_check_at_a_difference_fisher_does_not_reject(tmp_path, monkeypatch, capsys):
    code, out = run_verify(tmp_path, monkeypatch, capsys, assenting_probe_clean=4)
    assert "Fisher p = 0.106" in out
    assert code == 0


def test_verify_main_blind_check_is_at_the_0_05_level(tmp_path, monkeypatch, capsys):
    """1 of 20 against 6 of 20 gives a two-sided Fisher p of 0.0915: above 0.05, so the check
    passes, and below 0.10."""
    code, out = run_verify(tmp_path, monkeypatch, capsys, assenting_clean=1, assenting_probe_clean=6)
    assert "Fisher p = 0.092" in out or "Fisher p = 0.091" in out
    assert "FAIL, something is leaking" not in out
    assert code == 0


@pytest.mark.parametrize("engaged_seeded, assenting_seeded, passes", [(9, 1, True), (6, 3, True),
                                                                      (6, 4, False), (5, 5, False)])
def test_verify_main_needs_the_denominator_above_0_2(tmp_path, monkeypatch, capsys, engaged_seeded,
                                                     assenting_seeded, passes):
    """With 10 seeded trials per arm: catches 6 and false alarms 3 leave 0.3; 6 and 4 leave 0.2,
    which is not above the threshold."""
    code, out = run_verify(tmp_path, monkeypatch, capsys, engaged_seeded=engaged_seeded,
                           assenting_seeded=assenting_seeded)
    line = next(l for l in out.splitlines() if "Proposition 2 estimator" in l)
    assert line.strip().startswith("PASS" if passes else "FAIL")
    assert code == (0 if passes else 1)


def test_verify_main_stops_on_an_empty_run(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["verify_arms.py", "--run", str(tmp_path)])
    with pytest.raises(SystemExit, match="no trials"):
        verify_arms.main()
