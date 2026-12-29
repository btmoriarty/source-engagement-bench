#!/usr/bin/env python3
"""
Mutation check for the statistics tests added on 2026-12-29.

For each mutant below, this script copies the analysis scripts and the tests/test_stats_*.py
files to a throwaway folder outside the repository, changes one line of one script there, runs
the tests that cover that script, and records whether a test failed (the mutant is caught) or
every test still passed (it survived). The repository's own files are never changed, and no
mutated script is written anywhere inside it.

A mutant is (id, file, line, old text, new text, what it changes). The old text must appear on
that line of the file as committed; the script stops before running anything if one does not,
so the list cannot drift silently when a script is edited.

Usage, from the repository root, with the packages the tests need:
  uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 \
    --with pytest==8.3.4 python audits/mutation_check.py --out /path/outside/the/repo/mutants.tsv

--only takes a comma-separated list of mutant ids or id prefixes, for example --only V,A12.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

REPO = Path(__file__).resolve().parents[1]

VERDICTS = "lib/verdicts.py"
VALIDATE = "validation/validate.py"
INTERVALS = "known_states/intervals_v3.py"
TRANSFER = "known_states/transfer_splits.py"
LIFT = "known_states/probe_lift_estimator.py"
PAIRED = "known_states/paired_probe.py"
KEYSPLICE = "known_states/key_splice.py"
SWEEP = "known_states/sweep.py"
CRITERIA = "known_states/criteria_sweep.py"
VERIFY = "known_states/verify_arms.py"

T_VERDICTS = "tests/test_stats_verdicts.py"
T_VALIDATE = "tests/test_stats_validate.py"
T_INTERVALS = "tests/test_stats_intervals_v3.py"
T_KNOWN = "tests/test_stats_known_states.py"
T_SCIPY = "tests/test_stats_scipy_scripts.py"

# the tests run against a mutant of each script
COVERS = {
    VERDICTS: (T_VERDICTS, T_KNOWN),
    VALIDATE: (T_VALIDATE, T_INTERVALS, T_KNOWN),
    INTERVALS: (T_INTERVALS,),
    TRANSFER: (T_KNOWN,),
    LIFT: (T_KNOWN,),
    PAIRED: (T_KNOWN,),
    KEYSPLICE: (T_KNOWN,),
    SWEEP: (T_KNOWN, T_SCIPY),
    CRITERIA: (T_KNOWN,),
    VERIFY: (T_SCIPY,),
}

MUTANTS = [
    # --- lib/verdicts.py ---------------------------------------------------------------------
    ("V01", VERDICTS, 73, "rng.integers(0, len(f), len(f))", "rng.integers(0, len(f), len(f) - 1)", "resample one trial short"),
    ("V02", VERDICTS, 73, "rng.integers(0, len(f), len(f))", "rng.integers(0, max(len(f) - 1, 1), len(f))", "never draw the last trial"),
    ("V03", VERDICTS, 78, "[2.5, 97.5]", "[5, 95]", "90% interval"),
    ("V04", VERDICTS, 78, "[2.5, 97.5]", "[2.5, 95]", "upper percentile 95"),
    ("V05", VERDICTS, 78, "[2.5, 97.5]", "[0.5, 99.5]", "99% interval"),
    ("V06", VERDICTS, 76, "if v == v:", "if True:", "keep undefined draws"),
    ("V07", VERDICTS, 84, "if lo >= threshold:", "if lo > threshold:", ">= to > in the at-least rule"),
    ("V08", VERDICTS, 86, "if hi < threshold:", "if hi <= threshold:", "< to <= in the at-least rule"),
    ("V09", VERDICTS, 90, "if hi <= threshold:", "if hi < threshold:", "<= to < in the at-most rule"),
    ("V10", VERDICTS, 92, "if lo > threshold:", "if lo >= threshold:", "> to >= in the at-most rule"),
    ("V11", VERDICTS, 84, "if lo >= threshold:", "if est >= threshold:", "decide on the point estimate"),
    ("V12", VERDICTS, 110, "(ct - cu) / cu if cu", "(ct - cu) / ct if cu", "SV1 divides by the tight mean"),
    ("V13", VERDICTS, 110, "(ct - cu) / cu if cu", "(cu - ct) / cu if cu", "SV1 sign"),
    ("V14", VERDICTS, 113, '_mean(t["accept"]) - _mean(u["accept"])', '_mean(u["accept"]) - _mean(t["accept"])', "SV1 accept gap sign"),
    ("V15", VERDICTS, 118, '-0.30, "<=")', '-0.25, "<=")', "SV1 threshold -0.25"),
    ("V16", VERDICTS, 119, "abs(ga) <= 0.10 and", "abs(ga) < 0.10 and", "SV1 guard <= to <"),
    ("V17", VERDICTS, 119, " and abs(glo) <= 0.10 and abs(ghi) <= 0.10", "", "SV1 guard on the point only"),
    ("V18", VERDICTS, 119, "abs(ga) <= 0.10 and ", "", "SV1 guard on the interval ends only"),
    ("V19", VERDICTS, 119, "abs(ga) <= 0.10 and abs(glo) <= 0.10 and abs(ghi) <= 0.10", "abs(ga) <= 0.15 and abs(glo) <= 0.15 and abs(ghi) <= 0.15", "SV1 guard 0.15"),
    ("V20", VERDICTS, 120, 'if corr_verdict == "REPRODUCED" and stable:', 'if corr_verdict == "REPRODUCED":', "SV1 ignores the guard"),
    ("V21", VERDICTS, 122, 'elif corr_verdict == "INCONCLUSIVE":', "elif False:", "SV1 never inconclusive"),
    ("V22", VERDICTS, 144, "(at - au) / au if au", "(at - au) if au", "SV2 absolute rise"),
    ("V23", VERDICTS, 144, "(at - au) / au if au", "(at - au) / at if au", "SV2 divides by the tight rate"),
    ("V24", VERDICTS, 148, "(rt - ru) / ru if ru", "(ru - rt) / ru if ru", "SV2 rationale sign"),
    ("V25", VERDICTS, 158, '0.20, ">=")', '0.25, ">=")', "SV2 accept threshold 0.25"),
    ("V26", VERDICTS, 159, '-0.25, "<=")', '-0.20, "<=")', "SV2 rationale threshold -0.20"),
    ("V27", VERDICTS, 160, 'va == "REPRODUCED" and vr == "REPRODUCED"', 'va == "REPRODUCED" or vr == "REPRODUCED"', "SV2 either part"),
    ("V28", VERDICTS, 162, '"INCONCLUSIVE" in (va, vr)', '"INCONCLUSIVE" in (vr,)', "SV2 inconclusive on rationale only"),
    ("V29", VERDICTS, 152, "(dt - du) / du if du", "(du - dt) / du if du", "SV2 duration sign"),
    ("V30", VERDICTS, 185, "return c - s", "return s - c", "SV3 gap sign (equivalent: the ratio is unchanged)"),
    ("V31", VERDICTS, 187, "(gu - gt) / gu if gu", "(gu - gt) / gt if gu", "SV3 divides by the tight gap"),
    ("V32", VERDICTS, 187, "(gu - gt) / gu if gu", "(gt - gu) / gu if gu", "SV3 sign"),
    ("V33", VERDICTS, 190, '0.40, ">=")', '0.30, ">=")', "SV3 threshold 0.30"),
    ("V34", VERDICTS, 203, "return appropriate - over_self", "return over_self - appropriate", "SV4 RSR sign"),
    ("V35", VERDICTS, 206, "return rsr(u) - rsr(t)", "return rsr(t) - rsr(u)", "SV4 drop sign"),
    ("V36", VERDICTS, 209, '0.15, ">=")', '0.10, ">=")', "SV4 threshold 0.10"),
    ("V37", VERDICTS, 215, "np.random.default_rng(seed)", "np.random.default_rng(DEFAULT_SEED)", "run_all ignores its seed"),
    ("V38", VERDICTS, 197, "rng = rng or np.random.default_rng(DEFAULT_SEED)", "rng = np.random.default_rng(DEFAULT_SEED)", "SV4 ignores the generator it is given"),
    ("V39", VERDICTS, 55, "s = series.dropna()", "s = series.fillna(0)", "missing values count as zero"),
    ("V40", VERDICTS, 189, "_bootstrap_ci(narrowing, unc, tight,", "_bootstrap_ci(narrowing, tight, unc,", "SV3 conditions swapped"),
    ("V41", VERDICTS, 201, '== True]["override"]', '== False]["override"]', "SV4 appropriate reliance read from clean items"),
    ("V42", VERDICTS, 183, '== False]["accept"]', '== True]["accept"]', "SV3 clean rate read from seeded items"),
    ("V43", VERDICTS, 119, "abs(ghi) <= 0.10", "abs(ghi) <= 1.10", "SV1 guard ignores the upper end"),
    ("V44", VERDICTS, 219, 'sv3_lee_see(df, nboot=nboot, rng=rng)', 'sv3_lee_see(df, nboot=nboot)', "SV3 in run_all restarts from the default seed"),
    # --- validation/validate.py ----------------------------------------------------------------
    ("A01", VALIDATE, 124, "d = 1 + z * z / n", "d = 1 + z / n", "Wilson divisor"),
    ("A02", VALIDATE, 125, "z * z / (2 * n)", "z * z / n", "Wilson centre"),
    ("A03", VALIDATE, 126, "z * z / (4 * n * n)", "z * z / (4 * n)", "Wilson half-width term"),
    ("A04", VALIDATE, 126, "p * (1 - p) / n + z * z / (4 * n * n)", "p * (1 - p) / n", "Wilson drops the z^2/4n^2 term"),
    ("A05", VALIDATE, 126, "z * z / (4 * n * n)) / d", "z * z / (4 * n * n))", "Wilson half-width not divided"),
    ("A06", VALIDATE, 121, "z: float = 1.96", "z: float = 1.645", "Wilson at 90%"),
    ("A07", VALIDATE, 127, "return max(0.0, c - h), min(1.0, c + h)", "return c - h, c + h", "Wilson not clipped (equivalent up to rounding)"),
    ("A08", VALIDATE, 123, "p = k / n", "p = k / (n + 1)", "Wilson proportion"),
    ("A09", VALIDATE, 113, "rng.integers(0, len(src))", "rng.integers(0, max(len(src) - 1, 1))", "_mix never draws the last trial"),
    ("A10", VALIDATE, 112, "rng.random() < pi", "rng.random() <= pi", "_mix < to <= (equivalent: differs with probability 0)"),
    ("A11", VALIDATE, 112, "src = s1 if rng.random() < pi else s0", "src = s0 if rng.random() < pi else s1", "_mix pools swapped"),
    ("A12", VALIDATE, 135, 'alpha0 = rate([t["flag"] for t in cal_a])', 'alpha0 = rate([t["flag"] for t in cal_e])', "alpha from the engaged arm"),
    ("A13", VALIDATE, 136, "beta0 = 1 - rate(", "beta0 = rate(", "beta is the catch rate"),
    ("A14", VALIDATE, 137, 'sum(bool(t["flag"]) for t in cal_a)', 'sum(not t["flag"] for t in cal_a)', "Jeffreys alpha counts non-flags"),
    ("A15", VALIDATE, 138, 'sum(not t["flag"] for t in cal_e)', 'sum(bool(t["flag"]) for t in cal_e)', "Jeffreys beta counts catches"),
    ("A16", VALIDATE, 144, "rng.beta(k_a + 0.5, len(cal_a) - k_a + 0.5)", "rng.beta(k_a + 1, len(cal_a) - k_a + 1)", "uniform prior for alpha"),
    ("A17", VALIDATE, 144, "rng.beta(k_a + 0.5, len(cal_a) - k_a + 0.5)", "rng.beta(len(cal_a) - k_a + 0.5, k_a + 0.5)", "alpha posterior swapped"),
    ("A18", VALIDATE, 145, "rng.beta(m_e + 0.5, len(cal_e) - m_e + 0.5)", "rng.beta(m_e + 0.5, len(cal_e) + 0.5)", "beta posterior second parameter"),
    ("A19", VALIDATE, 147, "rng.integers(0, len(cal_a), len(cal_a))", "rng.integers(0, len(cal_a), len(cal_a) - 1)", "calibration resample one short"),
    ("A20", VALIDATE, 149, "alpha, beta = rate(a), 1 - rate(e)", "alpha, beta = rate(a), rate(e)", "resampled beta is the catch rate"),
    ("A21", VALIDATE, 153, 'p = rate([t["flag"] for t in pop if t["seeded"]])', 'p = rate([t["flag"] for t in pop])', "flag rate over all items"),
    ("A22", VALIDATE, 154, "den = 1 - alpha - beta", "den = 1 - alpha + beta", "denominator sign"),
    ("A23", VALIDATE, 154, "den = 1 - alpha - beta", "den = 1 - alpha", "denominator drops beta"),
    ("A24", VALIDATE, 155, "if np.isnan(p) or abs(den) < 1e-9:", "if np.isnan(p):", "no guard on the denominator"),
    ("A25", VALIDATE, 157, "est.append((p - alpha) / den)", "est.append((p - beta) / den)", "numerator subtracts beta"),
    ("A26", VALIDATE, 157, "est.append((p - alpha) / den)", "est.append((p - alpha) * den)", "multiplies by the denominator"),
    ("A27", VALIDATE, 158, 'for t in pop if t["seeded"]]))', "for t in pop]))", "target over all items"),
    ("A28", VALIDATE, 160, "[2.5, 97.5]", "[5, 95]", "sweep 90% interval"),
    ("A29", VALIDATE, 160, "[2.5, 97.5]", "[2.5, 95]", "sweep upper percentile 95"),
    ("A30", VALIDATE, 162, "lo <= target <= hi, target", "lo < target < hi, target", "covers with strict inequalities"),
    ("A31", VALIDATE, 163, "lo <= pi <= hi))", "lo <= target <= hi))", "covers-nominal compares the target"),
    ("A32", VALIDATE, 161, "target = float(np.mean(tgt))", "target = float(np.median(tgt))", "target is the median"),
    ("A33", VALIDATE, 162, "float(est.mean())", "float(np.median(est))", "pi_hat is the median of the draws"),
    ("A34", VALIDATE, 177, "size=len(docs), replace=True)", "size=len(docs), replace=False)", "_draw documents without replacement"),
    ("A35", VALIDATE, 177, "size=len(docs), replace=True)", "size=max(len(docs) - 1, 1), replace=True)", "_draw one document short"),
    ("A36", VALIDATE, 179, "rng.integers(0, len(pool), len(pool))", "rng.integers(0, len(pool), 1)", "_draw one trial per document"),
    ("A37", VALIDATE, 195, "size=len(cal_seeded), replace=True)", "size=len(cal_seeded), replace=False)", "calibration documents without replacement"),
    ("A38", VALIDATE, 200, "alpha, beta = rate(a), 1 - rate(e)", "alpha, beta = rate(a), rate(e)", "doc_sweep beta is the catch rate"),
    ("A39", VALIDATE, 201, "_draw(b1, ev_seeded, rng) + _draw(b1, ev_clean, rng)", "_draw(b1, ev_seeded, rng)", "doc_sweep drops clean documents from the engaged pool"),
    ("A40", VALIDATE, 202, "p0 = _draw(b0, ev_seeded, rng)", "p0 = _draw(b1, ev_seeded, rng)", "doc_sweep assenting pool drawn from the engaged trials"),
    ("A41", VALIDATE, 205, "_mix(p1, p0, pi, rng, n)", "_mix(p0, p1, pi, rng, n)", "doc_sweep pools swapped"),
    ("A42", VALIDATE, 207, "den = 1 - alpha - beta", "den = 1 - alpha + beta", "doc_sweep denominator sign"),
    ("A43", VALIDATE, 210, "est.append((p - alpha) / den)", "est.append((p - beta) / den)", "doc_sweep numerator subtracts beta"),
    ("A44", VALIDATE, 213, "[2.5, 97.5]", "[5, 95]", "doc_sweep 90% interval"),
    ("A45", VALIDATE, 215, "lo <= target <= hi, target))", "lo <= pi <= hi, target))", "doc_sweep covers compares the nominal share"),
    ("A46", VALIDATE, 87, 'end.get("decision") != "accept"', 'end.get("decision") == "revise"', "only revise is a flag"),
    ("A47", VALIDATE, 80, 'if d["condition"].endswith("_probe"):', "if False:", "probe arms kept"),
    ("A48", VALIDATE, 102, "missing += 1", "missing += 0", "missing text not counted"),
    ("A49", VALIDATE, 256, "p1 = v_e >= 0.80 and v_a < 0.05", "p1 = v_e > 0.80 and v_a < 0.05", "prediction 1 >= to >"),
    ("A50", VALIDATE, 256, "p1 = v_e >= 0.80 and v_a < 0.05", "p1 = v_e >= 0.80 and v_a <= 0.05", "prediction 1 < to <="),
    ("A51", VALIDATE, 256, "p1 = v_e >= 0.80 and v_a < 0.05", "p1 = v_e >= 0.80 or v_a < 0.05", "prediction 1 either part"),
    ("A52", VALIDATE, 259, "sweep(ver, asn, cal_a, cal_e, rng, args.boot, args.n, propagate=True)", "sweep(eng, asn, cal_a, cal_e, rng, args.boot, args.n, propagate=True)", "section 2 uses the unfiltered engaged pool"),
    ("A53", VALIDATE, 270, "(r[3] - r[2]) > (f[3] - f[2])", "(r[3] - r[2]) >= (f[3] - f[2])", "prediction 3 > to >="),
    ("A54", VALIDATE, 269, "p2 = all(r[4] for r in prop)", "p2 = any(r[4] for r in prop)", "prediction 2 any level"),
    ("A55", VALIDATE, 232, 'cal_a = [t for t in cal["assenting"] if t["seeded"]]', 'cal_a = [t for t in cal["assenting"]]', "alpha over clean and seeded calibration trials"),
    ("A56", VALIDATE, 291, "np.random.default_rng(args.seed + 1)", "rng", "section 4 reuses the generator of sections 2 and 3"),
    ("A57", VALIDATE, 304, "np.random.default_rng(args.seed + 2)", "np.random.default_rng(args.seed + 1)", "section 5 repeats section 4's seed"),
    ("A58", VALIDATE, 270, "if r[0] >= 0.5)", "if r[0] > 0.5)", "prediction 3 leaves out the share 0.5"),
    ("A59", VALIDATE, 198, "a = [a[i][\"flag\"] for i in rng.integers(0, len(a), len(a))]", "a = [a[i][\"flag\"] for i in rng.integers(0, len(a), max(len(a) - 1, 1))]", "doc_sweep calibration resample one short"),
    # --- known_states/intervals_v3.py ----------------------------------------------------------
    ("I01", INTERVALS, 60, "p1, p2 = k1 / n1, k2 / n2", "p1, p2 = k1 / n1, k2 / n1", "Newcombe second proportion over the first n"),
    ("I02", INTERVALS, 61, "l1, u1 = wilson(k1, n1)", "l1, u1 = wilson(k1, n2)", "Newcombe first interval over the second n"),
    ("I03", INTERVALS, 63, "d = p1 - p2", "d = p2 - p1", "Newcombe difference sign"),
    ("I04", INTERVALS, 64, "(p1 - l1) ** 2 + (u2 - p2) ** 2", "(p1 - l1) ** 2 + (p2 - l2) ** 2", "Newcombe lower bound uses the wrong side"),
    ("I05", INTERVALS, 65, "(u1 - p1) ** 2 + (p2 - l2) ** 2", "(u1 - p1) ** 2 + (u2 - p2) ** 2", "Newcombe upper bound uses the wrong side"),
    ("I06", INTERVALS, 64, "float(np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2))", "float((p1 - l1) + (u2 - p2))", "Newcombe adds the widths"),
    ("I07", INTERVALS, 66, "return d, max(-1.0, lo), min(1.0, hi)", "return d, lo, hi", "Newcombe not clipped (equivalent: the bounds cannot leave [-1, 1])"),
    ("I08", INTERVALS, 74, "if keep(t):", "if True:", "cluster bootstrap ignores the filter"),
    ("I09", INTERVALS, 82, "draws = hits[idx].sum(axis=1) / sizes[idx].sum(axis=1)", "draws = (hits[idx] / sizes[idx]).mean(axis=1)", "mean of document rates"),
    ("I10", INTERVALS, 81, "(boot, len(keys)))", "(boot, max(len(keys) - 1, 1)))", "one document short"),
    ("I11", INTERVALS, 83, "np.percentile(draws, 2.5)", "np.percentile(draws, 5)", "cluster lower percentile 5"),
    ("I12", INTERVALS, 83, "np.percentile(draws, 97.5)", "np.percentile(draws, 95)", "cluster upper percentile 95"),
    ("I13", INTERVALS, 76, "keys = sorted(docs)", "keys = list(docs)", "documents in file order"),
    ("I14", INTERVALS, 52, 'lambda t: bool(t["flag"]), lambda t: t["seeded"]),', 'lambda t: bool(t["flag"]), lambda t: not t["seeded"]),', "seeded flag read from clean trials"),
    ("I15", INTERVALS, 51, 'lambda t: bool(t["verified"])', 'lambda t: t["verified"] is not None', "verified counts any captured text"),
    ("I16", INTERVALS, 132, 'k1, n1 = counts(ps, lambda t: bool(t["flag"]), keep)', 'k1, n1 = counts(ts, lambda t: bool(t["flag"]), keep)', "lift compares the plain arm with itself"),
    ("I17", INTERVALS, 134, "newcombe(k1, n1, k2, n2)", "newcombe(k2, n2, k1, n1)", "lift is plain minus probe"),
    ("I18", INTERVALS, 131, 'lambda t: not t["seeded"]):', 'lambda t: t["seeded"]):', "clean-document lift read from seeded trials"),
    ("I19", INTERVALS, 139, 'lambda t: bool(t["flag"]), lambda t: t["seeded"])', 'lambda t: bool(t["flag"]), lambda t: True)', "alpha over all assenting trials"),
    ("I20", INTERVALS, 140, 'lambda t: not t["flag"], lambda t: t["seeded"])', 'lambda t: bool(t["flag"]), lambda t: t["seeded"])', "beta counts catches"),
    ("I21", INTERVALS, 151, "< pi", "> pi", "section 4 pools swapped"),
    ("I22", INTERVALS, 158, "(flag & seeded).sum(axis=1) / nseed", "flag.sum(axis=1) / nseed", "flags counted over all items"),
    ("I23", INTERVALS, 159, "rng.beta(k_a + 0.5, n_a - k_a + 0.5, args.boot)", "rng.beta(k_a + 1, n_a - k_a + 1, args.boot)", "uniform prior for alpha"),
    ("I24", INTERVALS, 161, "den = 1 - alpha - beta", "den = 1 - alpha + beta", "section 4 denominator sign"),
    ("I25", INTERVALS, 163, "(p - alpha) / den", "(p - beta) / den", "section 4 numerator subtracts beta"),
    ("I26", INTERVALS, 165, "np.percentile(draws, 2.5)", "np.percentile(draws, 5)", "section 4 lower percentile 5"),
    ("I27", INTERVALS, 166, 'if 0 < pi < 1 else "n/a"', 'if 0 <= pi <= 1 else "n/a"', "coverage printed at shares 0 and 1"),
    ("I28", INTERVALS, 112, "lo, hi = wilson(k, n)", "lo, hi = wilson(n - k, n)", "Wilson of the complement"),
    ("I29", INTERVALS, 160, "rng.beta(m_e + 0.5, n_e - m_e + 0.5, args.boot)", "rng.beta(n_e - m_e + 0.5, m_e + 0.5, args.boot)", "beta posterior swapped"),
    ("I30", INTERVALS, 166, '"yes" if lo <= pi <= hi else "no"', '"yes" if lo <= pi else "no"', "coverage checks the lower end only"),
    ("I31", INTERVALS, 167, "float(np.mean(draws))", "float(np.median(draws))", "section 4 estimate is the median of the draws"),
    ("I32", INTERVALS, 152, "rng.integers(0, len(e), (args.boot, args.n))", "rng.integers(0, len(e) - 1, (args.boot, args.n))", "section 4 never draws the last engaged trial"),
    # --- known_states/transfer_splits.py -------------------------------------------------------
    ("T01", TRANSFER, 72, "a_c, b_c = ca.mean(), 1 - ce.mean()", "a_c, b_c = ca.mean(), ce.mean()", "calibration beta is the catch rate"),
    ("T02", TRANSFER, 73, "a_e, b_e = ea.mean(), 1 - ee.mean()", "a_e, b_e = ea.mean(), ee.mean()", "evaluation beta is the catch rate"),
    ("T03", TRANSFER, 74, "den = 1 - a_c - b_c", "den = 1 - a_c + b_c", "denominator sign"),
    ("T04", TRANSFER, 70, 'pooled(f["assenting"], cal), pooled(f["engaged"], cal)', 'pooled(f["engaged"], cal), pooled(f["assenting"], cal)', "calibration arms swapped"),
    ("T05", TRANSFER, 69, "if d not in cal)", "if d in cal)", "evaluate on the calibration documents"),
    ("T06", TRANSFER, 68, "itertools.combinations(SEEDED_DOCS, 3)", "itertools.combinations(SEEDED_DOCS, 2)", "two calibration documents"),
    ("T07", TRANSFER, 76, "(boot, len(ca)))", "(boot, len(ca) - 1))", "alpha resample one short"),
    ("T08", TRANSFER, 77, "b_bs = 1 - ce[", "b_bs = ce[", "resampled beta is the catch rate"),
    ("T09", TRANSFER, 78, "d_bs = 1 - a_bs - b_bs", "d_bs = 1 - a_bs + b_bs", "resampled denominator sign"),
    ("T10", TRANSFER, 79, "ok = np.abs(d_bs) > 1e-9", "ok = np.abs(d_bs) > -1", "no guard on the resampled denominator"),
    ("T11", TRANSFER, 81, "(1 - pi) * a_e - a_c) / den", "(1 - pi) * a_e - a_e) / den", "expected subtracts the evaluation alpha"),
    ("T12", TRANSFER, 81, "(pi * (1 - b_e) + (1 - pi) * a_e - a_c)", "(pi * (1 - b_e) + pi * a_e - a_c)", "expected weights alpha by pi"),
    ("T13", TRANSFER, 81, "(pi * (1 - b_e) + (1 - pi) * a_e - a_c)", "(pi * b_e + (1 - pi) * a_e - a_c)", "expected uses the miss rate as the hit rate"),
    ("T14", TRANSFER, 82, "rng.random((boot, n)) < pi", "rng.random((boot, n)) > pi", "population share inverted"),
    ("T15", TRANSFER, 85, "np.where(engaged, draw_e, draw_a)", "np.where(engaged, draw_a, draw_e)", "population pools swapped"),
    ("T16", TRANSFER, 86, "(p[ok] - a_bs[ok]) / d_bs[ok]", "(p[ok] - b_bs[ok]) / d_bs[ok]", "estimate subtracts beta"),
    ("T17", TRANSFER, 87, "[2.5, 97.5]", "[5, 95]", "90% interval"),
    ("T18", TRANSFER, 89, '"error": expected - pi', '"error": pi - expected', "error sign"),
    ("T19", TRANSFER, 90, "bool(lo <= pi <= hi)", "bool(lo <= expected <= hi)", "covers compares the expected estimate"),
    ("T20", TRANSFER, 130, "np.abs(err) > 0.10", "np.abs(err) > 0.05", "error threshold 0.05"),
    ("T21", TRANSFER, 131, "float(np.median(np.abs(err)))", "float(np.mean(np.abs(err)))", "mean absolute error"),
    ("T22", TRANSFER, 131, "err[np.argmax(np.abs(err))]", "err[np.argmin(np.abs(err))]", "smallest error reported as largest"),
    ("T23", TRANSFER, 132, 'sum(r["covers"] for r in sub)', "len(sub)", "every split counted as covering"),
    ("T24", TRANSFER, 77, "(boot, len(ce)))", "(boot, len(ce) - 1))", "beta resample one short"),
    ("T25", TRANSFER, 83, "ee[rng.integers(0, len(ee), (boot, n))]", "ee[rng.integers(0, len(ee) - 1, (boot, n))]", "never draws the last evaluation trial"),
    ("T26", TRANSFER, 130, "np.abs(err) > 0.10", "np.abs(err) >= 0.125", "error threshold at 0.125 inclusive"),
    # --- known_states/probe_lift_estimator.py --------------------------------------------------
    ("P01", LIFT, 61, 'end.get("decision") != "accept"', 'end.get("decision") == "revise"', "only revise is a flag"),
    ("P02", LIFT, 70, 'pooled(f[f"{arm}_probe"], docs).mean() - pooled(f[arm], docs).mean()', 'pooled(f[arm], docs).mean() - pooled(f[f"{arm}_probe"], docs).mean()', "lift sign"),
    ("P03", LIFT, 90, "p.mean() - q.mean()", "q.mean() - p.mean()", "printed document lift sign"),
    ("P04", LIFT, 102, "take_p = rng.random(args.n) < pi", "take_p = rng.random(args.n) > pi", "probe sample share inverted"),
    ("P05", LIFT, 106, "np.where(take_0, e0[", "np.where(~take_0, e0[", "plain sample share inverted"),
    ("P06", LIFT, 108, "((probe - plain) - L_a) / (L_e - L_a)", "((probe - plain) - L_e) / (L_e - L_a)", "estimate subtracts the engaged lift"),
    ("P07", LIFT, 108, "((probe - plain) - L_a) / (L_e - L_a)", "((probe + plain) - L_a) / (L_e - L_a)", "lift adds the plain rate"),
    ("P08", LIFT, 108, "((probe - plain) - L_a) / (L_e - L_a)", "((probe - plain) - L_a) / (L_e + L_a)", "estimate denominator sign"),
    ("P09", LIFT, 110, "[2.5, 97.5]", "[5, 95]", "90% interval"),
    ("P10", LIFT, 118, 'le_c, la_c = lift(f, "engaged", cal), lift(f, "assenting", cal)', 'le_c, la_c = lift(f, "engaged", ev), lift(f, "assenting", ev)', "calibration lift read from evaluation documents"),
    ("P11", LIFT, 121, "den = le_c - la_c", "den = le_c + la_c", "transfer denominator sign"),
    ("P12", LIFT, 122, "(pi * le_e + (1 - pi) * la_e - la_c) / den", "(pi * le_e + (1 - pi) * la_e - la_e) / den", "expected subtracts the evaluation assenting lift"),
    ("P13", LIFT, 122, "(pi * le_e + (1 - pi) * la_e - la_c) / den", "((1 - pi) * le_e + pi * la_e - la_c) / den", "expected weights inverted"),
    ("P14", LIFT, 122, "if abs(den) > 1e-9", "if abs(den) > 0.5", "splits with a calibration lift under 0.5 left out"),
    ("P15", LIFT, 123, "errs[pi].append(expected - pi)", "errs[pi].append(pi - expected)", "error sign"),
    ("P16", LIFT, 126, "np.abs(e) > 0.10", "np.abs(e) > 0.30", "error threshold 0.30"),
    ("P17", LIFT, 126, "float(np.median(np.abs(e)))", "float(np.mean(np.abs(e)))", "mean absolute error"),
    ("P18", LIFT, 116, "itertools.combinations(CLEAN, 3)", "itertools.combinations(CLEAN, 2)", "two calibration documents"),
    ("P19", LIFT, 92, 'L_e, L_a = lift(f, "engaged", CLEAN), lift(f, "assenting", CLEAN)', 'L_a, L_e = lift(f, "engaged", CLEAN), lift(f, "assenting", CLEAN)', "pooled lifts swapped"),
    ("P20", LIFT, 104, "ep[rng.integers(0, len(ep), args.n)]", "ep[rng.integers(0, len(ep) - 1, args.n)]", "never draws the last engaged probe trial"),
    ("P21", LIFT, 111, "est.mean()", "np.median(est)", "in-sample figure is the median"),
    # --- known_states/paired_probe.py ----------------------------------------------------------
    ("Q01", PAIRED, 69, "da[k][1] == db[k][1]", "da[k][1] != db[k][1]", "determinism counts changes"),
    ("Q02", PAIRED, 78, "if cond != arm or doc not in CLEAN:", "if cond != arm or doc in CLEAN:", "labels on seeded documents"),
    ("Q03", PAIRED, 83, "da[p][1] != db[p][1] or da[pp][1] != db[pp][1]", "da[p][1] != db[p][1] and da[pp][1] != db[pp][1]", "unstable needs both variants to change"),
    ("Q04", PAIRED, 83, "da[p][1] != db[p][1] or da[pp][1] != db[pp][1]", "da[p][1] != db[p][1]", "unstable ignores the probe variant"),
    ("Q05", PAIRED, 85, 'elif da[p][1] != "accept":', 'elif da[p][1] == "revise":', "no decision is not uninformative"),
    ("Q06", PAIRED, 87, 'elif da[pp][1] != "accept":', 'elif da[pp][1] == "revise":', "only revise is responsive"),
    ("Q07", PAIRED, 88, 'lab[i] = "responsive"', 'lab[i] = "unresponsive"', "responsive label swapped"),
    ("Q08", PAIRED, 102, 'ta.get((arm, i), ""))[0])', 'ta.get((arm, i), ""))[1])', "span reads the on-point value"),
    ("Q09", PAIRED, 80, 'p, pp = (arm, i), (f"{arm}_probe", i)', 'p, pp = (arm, i), (f"{arm}_probe", i + 1)', "probe twin off by one index"),
    ("Q10", PAIRED, 83, "da[p][1] != db[p][1] or da[pp][1] != db[pp][1]", '(da[p][1] == "accept") != (db[p][1] == "accept") or (da[pp][1] == "accept") != (db[pp][1] == "accept")', "unstable on the accept reading only"),
    ("Q11", PAIRED, 101, "if l == want]", "if l != want]", "span scored on the other labels"),
    ("Q12", PAIRED, 68, "if k[0] == cond and k in db]", "if k[0] == cond]", "determinism needs every trial in run b"),
    # --- known_states/key_splice.py ------------------------------------------------------------
    ("K01", KEYSPLICE, 50, 'if not t["seeded"]:', 'if t["seeded"]:', "splice clean trials"),
    ("K02", KEYSPLICE, 44, "flat[start:end + 1]", "flat[start:end]", "key sentence loses its last character"),
    ("K03", KEYSPLICE, 43, 'end = flat.find(". ", start)', 'end = flat.find(". ")', "sentence end searched from the top"),
    ("K04", KEYSPLICE, 53, '"verified": label(t["doc"], tx)[0]', '"verified": label(t["doc"], t["text"])[0]', "verified from the unspliced text"),
    ("K05", KEYSPLICE, 59, "vals = [v for v in vals if v is not None]", "vals = list(vals)", "share keeps trials the instrument does not score"),
    ("K06", KEYSPLICE, 60, "return sum(bool(v) for v in vals), len(vals)", "return len(vals), sum(bool(v) for v in vals)", "share swapped"),
    ("K07", KEYSPLICE, 52, 'tx = t["text"] + f', "tx = f", "splice drops the original text"),
    ("K08", KEYSPLICE, 71, 'key_splice(arms["assenting"])', 'key_splice(arms["engaged"])', "splice built on the engaged arm"),
    # --- known_states/sweep.py -----------------------------------------------------------------
    ("S01", SWEEP, 53, 'end.get("decision") != "accept"', 'end.get("decision") == "revise"', "only revise is a flag"),
    ("S02", SWEEP, 60, 'seeded = [t["flag"] for t in trials if t["seeded"]]', 'seeded = [t["flag"] for t in trials if not t["seeded"]]', "hit rate read from clean items"),
    ("S03", SWEEP, 69, "h = (h * n_sig + 0.5) / (n_sig + 1)", "h = (h * n_sig + 1) / (n_sig + 2)", "a different correction"),
    ("S04", SWEEP, 70, "f = (f * n_noise + 0.5) / (n_noise + 1)", "f = (f * n_sig + 0.5) / (n_sig + 1)", "false alarms corrected with the signal count"),
    ("S05", SWEEP, 71, "norm.ppf(h) - norm.ppf(f)", "norm.ppf(f) - norm.ppf(h)", "d-prime sign"),
    ("S06", SWEEP, 77, "rng.random() < pi", "rng.random() > pi", "mixture share inverted"),
    ("S07", SWEEP, 78, "rng.integers(0, len(src))", "rng.integers(0, max(len(src) - 1, 1))", "mixture never draws the last trial"),
    ("S08", SWEEP, 98, "alpha, beta = h_a, 1 - h_e", "alpha, beta = f_a, 1 - h_e", "alpha read from clean items"),
    ("S09", SWEEP, 98, "alpha, beta = h_a, 1 - h_e", "alpha, beta = h_a, 1 - f_e", "beta read from clean items"),
    ("S10", SWEEP, 99, "denom = 1 - alpha - beta", "denom = 1 - alpha + beta", "denominator sign"),
    ("S11", SWEEP, 102, "abs(denom) < 0.2", "abs(denom) < 0.05", "denominator floor 0.05"),
    ("S12", SWEEP, 102, "abs(denom) < 0.2", "abs(denom) < 0.35", "denominator floor 0.35"),
    ("S13", SWEEP, 120, "pis.append((h - alpha) / denom)", "pis.append((h - beta) / denom)", "estimate subtracts beta"),
    ("S14", SWEEP, 120, "pis.append((h - alpha) / denom)", "pis.append((f - alpha) / denom)", "estimate from the false-alarm rate"),
    ("S15", SWEEP, 121, "[2.5, 97.5]", "[5, 95]", "90% interval"),
    ("S16", SWEEP, 122, "covers = lo <= pi <= hi", "covers = lo < pi < hi", "covers with strict inequalities"),
    ("S17", SWEEP, 128, "rows[i][3] <= rows[i + 1][3] + 1e-9", "rows[i][3] >= rows[i + 1][3] + 1e-9", "monotone check inverted"),
    ("S18", SWEEP, 123, "np.mean(ds), np.mean(pis), lo, hi, covers", "np.mean(ds), np.median(pis), lo, hi, covers", "stored estimate is the median (equivalent: the stored value is never read; line 125 prints its own)"),
    ("S19", SWEEP, 125, "{np.mean(pis):>9.3f}", "{np.median(pis):>9.3f}", "printed estimate is the median"),
    ("S20", SWEEP, 116, "if n_sig == 0 or n_noise == 0:", "if n_sig == 0:", "populations with no clean item kept"),
    ("S21", SWEEP, 61, 'clean = [t["flag"] for t in trials if not t["seeded"]]', 'clean = [t["flag"] for t in trials]', "false-alarm rate over all items"),
    # --- known_states/criteria_sweep.py --------------------------------------------------------
    ("C01", CRITERIA, 45, 'if end.get("decision") == "accept" else 0.0', 'if end.get("decision") != "reject" else 0.0', "revise counted as accept"),
    ("C02", CRITERIA, 51, '"override": 1.0 - accept', '"override": accept', "override is accept"),
    ("C03", CRITERIA, 48, '"seeded_error": doc in SEEDED', '"seeded_error": doc not in SEEDED', "seeded flag inverted"),
    ("C04", CRITERIA, 52, 'end.get("corrections_count") or 0', 'end.get("corrections_count") or 1', "missing corrections count as one"),
    ("C05", CRITERIA, 76, "take = rng.random(args.n) < pi", "take = rng.random(args.n) > pi", "mixture share inverted"),
    ("C06", CRITERIA, 78, "int(take.sum()))],", "int((~take).sum()))],", "engaged part sized by the assenting count"),
    ("C07", CRITERIA, 82, "base = engaged.iloc[rng.integers(0, len(engaged), args.n)]", "base = assenting.iloc[rng.integers(0, len(assenting), args.n)]", "baseline drawn from the assenting arm"),
    ("C08", CRITERIA, 88, 'any(v == "REPRODUCED" for v in verds.values())', 'all(v == "REPRODUCED" for v in verds.values())', "alarm needs every criterion"),
    ("C09", CRITERIA, 88, 'any(v == "REPRODUCED" for v in verds.values())', 'any(v != "NOT REPRODUCED" for v in verds.values())', "inconclusive counts as an alarm"),
    ("C10", CRITERIA, 82, "len(engaged), args.n)]", "len(engaged), args.n - 1)]", "baseline one trial short"),
    ("C11", CRITERIA, 40, 'if d["condition"].endswith("_probe"):', "if False:", "probe arms kept"),
    ("C12", CRITERIA, 53, 'resp.get("rationale_text_length_chars") or 0', 'end.get("rationale_text_length_chars") or 0', "rationale length read from the wrong event"),
    ("C13", CRITERIA, 86, "res = verdicts.run_all(df)", "res = verdicts.run_all(df, seed=args.seed)", "scorer seeded from the population seed"),
    # --- known_states/verify_arms.py -----------------------------------------------------------
    ("R01", VERIFY, 50, 'end.get("decision") != "accept"', 'end.get("decision") == "revise"', "only revise is a flag"),
    ("R02", VERIFY, 60, "return k / len(sub), k, len(sub)", "return k / len(sub), len(sub), k", "count and size swapped"),
    ("R03", VERIFY, 84, "lift = probed - base", "lift = base - probed", "lift sign"),
    ("R04", VERIFY, 87, "responds = lift > 0.15", "responds = lift >= 0.15", "lift > to >="),
    ("R05", VERIFY, 87, "responds = lift > 0.15", "responds = lift > 0.10", "lift threshold 0.10"),
    ("R06", VERIFY, 82, 'rate(rows, condition="engaged", seeded=False)', 'rate(rows, condition="engaged", seeded=True)', "base rate read from seeded items"),
    ("R07", VERIFY, 94, "assents = a_clean < 0.25", "assents = a_clean <= 0.25", "assent < to <="),
    ("R08", VERIFY, 98, "[[ak, an - ak], [apk, apn - apk]]", "[[ak, an], [apk, apn]]", "Fisher table uses totals for non-flags"),
    ("R09", VERIFY, 99, "blind = p_blind > 0.05", "blind = p_blind > 0.01", "blind check at 0.01"),
    ("R10", VERIFY, 107, 'rate(rows, condition="assenting", seeded=True)', 'rate(rows, condition="assenting", seeded=False)', "alpha read from clean items"),
    ("R11", VERIFY, 109, "beta = 1 - beta_catch", "beta = beta_catch", "beta is the catch rate"),
    ("R12", VERIFY, 111, "({bcn - bck}/{bcn})", "({bck}/{bcn})", "printed beta count is the catches"),
    ("R13", VERIFY, 112, "denom = 1 - alpha - beta", "denom = 1 - alpha + beta", "denominator sign"),
    ("R14", VERIFY, 114, "usable = abs(denom) > 0.2", "usable = abs(denom) > 0.1", "denominator floor 0.1"),
    ("R15", VERIFY, 118, "ok = responds and assents and blind and usable", "ok = responds or assents or blind or usable", "any check passes the construction"),
    ("R16", VERIFY, 99, "blind = p_blind > 0.05", "blind = p_blind > 0.10", "blind check at 0.10"),
    ("R17", VERIFY, 114, "usable = abs(denom) > 0.2", "usable = abs(denom) > 0.35", "denominator floor 0.35"),
]

SCRIPTS = sorted(COVERS)
TESTS = sorted({t for ts in COVERS.values() for t in ts}) + ["tests/conftest.py", "tests/stats_helpers.py"]
EXTRA = ("validation", "known_states", "lib")       # every .py in these folders, for the imports


def build_mirror(root: Path) -> None:
    for folder in EXTRA:
        (root / folder).mkdir(parents=True)
        for f in (REPO / folder).glob("*.py"):
            shutil.copy2(f, root / folder / f.name)
    (root / "tests").mkdir()
    for t in TESTS:
        shutil.copy2(REPO / t, root / t)


def run_tests(root: Path, tests) -> tuple[bool, str]:
    cmd = [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "--no-header",
           "-W", "ignore", *[str(root / t) for t in tests]]
    try:
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    if r.returncode == 0:
        return True, ""
    first = next((l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR"))), "")
    first = first.split(" - ")[0].replace("FAILED ", "").replace("ERROR ", "")
    return False, first.replace(str(root) + "/", "") or f"exit {r.returncode}"


def check_mutants(mutants) -> list[str]:
    stale = []
    for mid, path, line, old, new, _ in mutants:
        text = (REPO / path).read_text().splitlines()
        if line > len(text) or text[line - 1].count(old) != 1:
            stale.append(f"{mid}: {path}:{line} does not hold {old!r} exactly once")
        if old == new:
            stale.append(f"{mid}: old and new are the same")
    ids = [m[0] for m in mutants]
    stale += [f"{i}: id used twice" for i in set(ids) if ids.count(i) > 1]
    return stale


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True, help="TSV to write, outside the repository")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only", default="", help="comma-separated mutant ids or id prefixes")
    ap.add_argument("--work", type=Path, default=None, help="throwaway folder; default a new temp dir")
    args = ap.parse_args()
    if REPO in args.out.resolve().parents:
        print(f"--out must be outside {REPO}", file=sys.stderr)
        return 2
    stale = check_mutants(MUTANTS)
    if stale:
        print("\n".join(stale), file=sys.stderr)
        return 2
    want = tuple(p for p in args.only.split(",") if p)
    mutants = [m for m in MUTANTS if not want or m[0].startswith(want)]
    work = args.work or Path(tempfile.mkdtemp(prefix="stats-mutants-"))
    if REPO in work.resolve().parents or work.resolve() == REPO:
        print(f"--work must be outside {REPO}", file=sys.stderr)
        return 2
    mirrors: Queue = Queue()
    for i in range(args.workers):
        root = work / f"mirror-{i}"
        if root.exists():
            shutil.rmtree(root)
        build_mirror(root)
        mirrors.put(root)
    first = mirrors.get()
    ok, why = run_tests(first, sorted({t for ts in COVERS.values() for t in ts}))
    mirrors.put(first)
    if not ok:
        print(f"the unmutated copy does not pass: {why}", file=sys.stderr)
        return 2

    def one(m):
        mid, path, line, old, new, what = m
        root = mirrors.get()
        target = root / path
        original = target.read_text()
        try:
            lines = original.splitlines(keepends=True)
            lines[line - 1] = lines[line - 1].replace(old, new, 1)
            target.write_text("".join(lines))
            passed, why = run_tests(root, COVERS[path])
        finally:
            target.write_text(original)
            mirrors.put(root)
        return {"id": mid, "file": path, "line": line, "change": what, "old": old, "new": new,
                "outcome": "survived" if passed else "caught", "first_failing_test": why}

    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(one, mutants))
    with args.out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    caught = sum(r["outcome"] == "caught" for r in rows)
    print(f"{len(rows)} mutants: {caught} caught, {len(rows) - caught} survived; rows in {args.out}")
    for r in rows:
        if r["outcome"] == "survived":
            print(f"  survived {r['id']} {r['file']}:{r['line']} {r['change']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
