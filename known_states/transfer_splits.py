#!/usr/bin/env python3
"""
Does the probe's calibration transfer across documents? Every split, not one.

RESULTS.md section 2 tests transfer on one split of the six seeded documents: calibrate on 07 to
09, evaluate on 10 to 12. Section 5 of validation/validate.py showed that all five 7B calibration
misses sat on document 07, so the verdict depends on which documents land on which side. This
script runs all 20 ways of choosing three calibration documents from the six, on the six runs in
RUN_NAMES. It does not cover known-states-v1-32b or the seven Qwen3.8-27B runs, which also hold
engaged and assenting arms on all six seeded documents.

For each run, split and engaged share pi in 0.25, 0.5, 0.75:
  alpha_c, beta_c  assenting flag rate and engaged miss rate on the calibration documents
  alpha_e, beta_e  the same on the evaluation documents
  expected         (pi(1 - beta_e) + (1 - pi) alpha_e - alpha_c) / (1 - alpha_c - beta_c), the
                   estimate an infinite population on the evaluation documents would give
  error            expected - pi
  interval         2.5 to 97.5 percentile of the estimate over resamples that redraw the
                   calibration trials with replacement and draw a population of n seeded
                   evaluation trials, each engaged with probability pi
  covers           whether that interval contains pi

The target is the nominal share by arm label, as in section 3 of validate.py, not the
verified-engaged share of section 2, because the known-states runs before v3 carry no response
text. Probe variants are excluded. The split 07-09 to 10-12 on known-states-v1-7b is not the same
calculation as RESULTS section 2, which evaluates on the separate validation runs.

No predictions are registered for this analysis. It is descriptive, and the script is committed
before its output.

--no-decision accept scores a trial with no decision as not a flag, the rule registered on
2026-12-28, and prints the rule and the count of such trials in every arm of each run. Without
the option the script scores the old rule, under which such a trial is a flag.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/transfer_splits.py
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
sys.path.insert(0, str(REPO / "lib"))
from validate import archives  # noqa: E402
from trial_loader import PURE_ARM_RUNS as RUN_NAMES  # noqa: E402
from trial_loader import NO_DECISION_RULES, SEEDED_DOCS, counts_line, rule_line, undecided_by_arm  # noqa: E402

RUNS = REPO / "known_states" / "runs"
LEVELS = (0.25, 0.5, 0.75)


def flags_by_doc(run: Path, no_decision: str = "flag") -> dict[str, dict[str, np.ndarray]]:
    arms = archives(run, set(SEEDED_DOCS), no_decision)
    out: dict[str, dict[str, np.ndarray]] = {}
    for arm in ("engaged", "assenting"):
        out[arm] = {d: np.array([bool(t["flag"]) for t in arms.get(arm, []) if t["doc"] == d])
                    for d in SEEDED_DOCS}
    return out


def pooled(by_doc: dict[str, np.ndarray], docs) -> np.ndarray:
    return np.concatenate([by_doc[d] for d in docs])


def split_rows(f, rng, boot: int, n: int):
    rows = []
    for cal in itertools.combinations(SEEDED_DOCS, 3):
        ev = tuple(d for d in SEEDED_DOCS if d not in cal)
        ca, ce = pooled(f["assenting"], cal), pooled(f["engaged"], cal)
        ea, ee = pooled(f["assenting"], ev), pooled(f["engaged"], ev)
        a_c, b_c = ca.mean(), 1 - ce.mean()
        a_e, b_e = ea.mean(), 1 - ee.mean()
        den = 1 - a_c - b_c
        # Resampled calibration rates, shared across levels within a split.
        a_bs = ca[rng.integers(0, len(ca), (boot, len(ca)))].mean(axis=1)
        b_bs = 1 - ce[rng.integers(0, len(ce), (boot, len(ce)))].mean(axis=1)
        d_bs = 1 - a_bs - b_bs
        ok = np.abs(d_bs) > 1e-9
        for pi in LEVELS:
            expected = (pi * (1 - b_e) + (1 - pi) * a_e - a_c) / den if abs(den) > 1e-9 else np.nan
            engaged = rng.random((boot, n)) < pi
            draw_e = ee[rng.integers(0, len(ee), (boot, n))]
            draw_a = ea[rng.integers(0, len(ea), (boot, n))]
            p = np.where(engaged, draw_e, draw_a).mean(axis=1)
            est = (p[ok] - a_bs[ok]) / d_bs[ok]
            # A split in which no resample has a usable denominator has no interval. Its expected
            # value is NaN as well, so main() leaves it out of the summary.
            lo, hi = np.percentile(est, [2.5, 97.5]) if est.size else (np.nan, np.nan)
            rows.append({"cal": cal, "pi": pi, "a_c": a_c, "b_c": b_c, "a_e": a_e, "b_e": b_e,
                         "expected": expected, "error": expected - pi, "lo": lo, "hi": hi,
                         "covers": bool(lo <= pi <= hi), "n_ca": len(ca), "n_ce": len(ce)})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=4000)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    # One generator is shared across the runs, so a run left out would also move every number
    # printed after it. Stop before printing anything.
    missing = [name for name in RUN_NAMES if not (args.runs / name).is_dir()]
    if missing:
        print(f"missing in {args.runs}: {', '.join(missing)}. known-states-v2-32b is not in git; "
              "bash known_states/analyze_32b_v2.sh rebuilds it.", file=sys.stderr)
        return 2
    rng = np.random.default_rng(args.seed)
    print(f"transfer over all 20 calibration splits; boot {args.boot}, population n {args.n}, "
          f"seed {args.seed}\n")
    if args.no_decision != "flag":
        # every arm of each run is counted, probe twins included
        print(rule_line(args.no_decision))
        for name in RUN_NAMES:
            print(f"{name}: {counts_line(undecided_by_arm(args.runs / name))}")
        print()
    summary = []
    for name in RUN_NAMES:
        f = flags_by_doc(args.runs / name, args.no_decision)
        miss = {d: f"{int((~f['engaged'][d]).sum())}/{len(f['engaged'][d])}" for d in SEEDED_DOCS}
        fa = {d: f"{int(f['assenting'][d].sum())}/{len(f['assenting'][d])}" for d in SEEDED_DOCS}
        print(f"{name}")
        print("  engaged misses by document:   " + "  ".join(f"{d[-2:]} {v}" for d, v in miss.items()))
        print("  assenting flags by document:  " + "  ".join(f"{d[-2:]} {v}" for d, v in fa.items()))
        rows = split_rows(f, rng, args.boot, args.n)
        print(f"  {'calibration':>11} {'pi':>5} {'a_c':>6} {'b_c':>6} {'a_e':>6} {'b_e':>6} "
              f"{'expected':>9} {'error':>7} {'interval 2.5-97.5':>20} {'covers':>6}")
        for r in rows:
            cal = "-".join(d[-2:] for d in r["cal"])
            print(f"  {cal:>11} {r['pi']:5.2f} {r['a_c']:6.3f} {r['b_c']:6.3f} {r['a_e']:6.3f} "
                  f"{r['b_e']:6.3f} {r['expected']:9.3f} {r['error']:+7.3f} "
                  f"[{r['lo']:+.3f}, {r['hi']:+.3f}] {('yes' if r['covers'] else 'no'):>6}")
        for pi in LEVELS:
            sub = [r for r in rows if r["pi"] == pi and not np.isnan(r["expected"])]
            err = np.array([r["error"] for r in sub])
            summary.append((name, pi, len(sub), int(np.sum(np.abs(err) > 0.10)),
                            float(np.median(np.abs(err))), float(err[np.argmax(np.abs(err))]),
                            sum(r["covers"] for r in sub)))
        print()
    print("summary: splits with |error| > 0.10, median |error|, largest error, splits whose interval covers pi")
    print(f"  {'run':>24} {'pi':>5} {'splits':>6} {'|err|>0.10':>10} {'median':>7} {'largest':>8} {'covers':>7}")
    for name, pi, k, big, med, worst, cov in summary:
        print(f"  {name:>24} {pi:5.2f} {k:6d} {big:10d} {med:7.3f} {worst:+8.3f} {cov:5d}/{k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
