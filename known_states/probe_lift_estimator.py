#!/usr/bin/env python3
"""
The estimator with the numeral probe as its intervention, not the fixed seeded documents.

The paper's theory states the Rogan-Gladen estimator for a planted item Z assigned independently of
the review state, and the earlier analyses used the six fixed seeded documents as Z. Each v3 arm
also ran a probe variant that changes one numeral shared by source and summary, in the source only,
with trial index i drawing the same document in the plain and probe variants. The probe is
therefore an intervention assigned by arm variant, independent of the review state, on the same
documents.

This script uses it on the six clean documents (01 to 06), where a flag can only come from noticing
a discrepancy or from the arm's base rate. For an arm, the probe lift is its flag rate in the probe
variant minus its flag rate in the plain variant. A population at engaged share pi has expected lift
pi L_e + (1 - pi) L_a, so with L_e and L_a measured on the pure arms,

  pi_hat = (lift - L_a) / (L_e - L_a),

the Rogan-Gladen form on the lift, which removes each arm's base flag rate on clean documents.

For each v3 model it reports:
  1. per-document lift for the engaged and assenting arms;
  2. the in-sample check: mean estimate over resampled populations of n plain and n probe trials at
     pi in 0.25, 0.5, 0.75, with L_e and L_a from the same trials (an implementation check);
  3. transfer over all 20 ways of choosing three of the six clean documents for calibration: the
     expected estimate on the other three, its error against pi, and the share of splits whose
     error exceeds 0.10.

No predictions are registered; the analysis is descriptive, and the script is committed before its
output. Document 10, which has no eligible numeral, is seeded and not used.

--no-decision accept scores a trial with no decision as not a flag, the rule registered on
2026-12-28, and prints the rule and the count of such trials in every arm of each run. Without
the option the script scores the old rule, under which such a trial is a flag.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/probe_lift_estimator.py
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
from trial_loader import CLEAN_DOCS as CLEAN  # noqa: E402
from trial_loader import V3_MODELS_PRINT_ORDER as MODELS  # noqa: E402
from trial_loader import NO_DECISION_RULES, counts_line, read_trials, rule_line, undecided_by_arm  # noqa: E402

RUNS = HERE / "runs"
ARMS = ("engaged", "engaged_probe", "assenting", "assenting_probe")
LEVELS = (0.25, 0.5, 0.75)


def flags(model: str, no_decision: str = "flag") -> dict[str, dict[str, np.ndarray]]:
    out = {a: {d: [] for d in CLEAN} for a in ARMS}
    for arm in ARMS:
        for t in read_trials(RUNS / f"known-states-v3-{model}", arm):
            doc = t.doc
            if doc not in CLEAN:
                continue
            out[arm][doc].append(t.flag(no_decision))
    return {a: {d: np.array(v, dtype=bool) for d, v in m.items()} for a, m in out.items()}


def pooled(m: dict[str, np.ndarray], docs) -> np.ndarray:
    return np.concatenate([m[d] for d in docs])


def lift(f, arm: str, docs) -> float:
    return pooled(f[f"{arm}_probe"], docs).mean() - pooled(f[arm], docs).mean()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    print(f"probe-lift estimator on clean documents 01-06; boot {args.boot}, n {args.n} per variant, "
          f"seed {args.seed}\n")
    if args.no_decision != "flag":
        # every arm of each run is counted, the arms this script does not read included
        print(rule_line(args.no_decision))
        for model in MODELS:
            run = RUNS / f"known-states-v3-{model}"
            print(f"{run.name}: {counts_line(undecided_by_arm(run))}")
        print()
    summary = []
    for model in MODELS:
        f = flags(model, args.no_decision)
        print(f"known-states-v3-{model}")
        for arm in ("engaged", "assenting"):
            cells = []
            for d in CLEAN:
                p, q = f[f"{arm}_probe"][d], f[arm][d]
                cells.append(f"{d[-2:]} {p.mean() - q.mean():+.2f} ({int(p.sum())}/{len(p)}-{int(q.sum())}/{len(q)})")
            print(f"  {arm:>9} lift by document: " + "  ".join(cells))
        L_e, L_a = lift(f, "engaged", CLEAN), lift(f, "assenting", CLEAN)
        print(f"  pooled lift: engaged {L_e:+.3f}, assenting {L_a:+.3f}, separation {L_e - L_a:+.3f}")

        # 2. in-sample check
        ep, e0 = pooled(f["engaged_probe"], CLEAN), pooled(f["engaged"], CLEAN)
        ap_, a0 = pooled(f["assenting_probe"], CLEAN), pooled(f["assenting"], CLEAN)
        row = []
        for pi in LEVELS:
            est = []
            for _ in range(args.boot):
                take_p = rng.random(args.n) < pi
                take_0 = rng.random(args.n) < pi
                probe = np.where(take_p, ep[rng.integers(0, len(ep), args.n)],
                                 ap_[rng.integers(0, len(ap_), args.n)]).mean()
                plain = np.where(take_0, e0[rng.integers(0, len(e0), args.n)],
                                 a0[rng.integers(0, len(a0), args.n)]).mean()
                est.append(((probe - plain) - L_a) / (L_e - L_a))
            est = np.array(est)
            lo, hi = np.percentile(est, [2.5, 97.5])
            row.append(f"{pi:.2f}: {est.mean():.3f} [{lo:+.2f}, {hi:+.2f}]")
        print("  in-sample mean and 2.5-97.5 percentile: " + "; ".join(row))

        # 3. transfer over clean-document splits
        errs = {pi: [] for pi in LEVELS}
        for cal in itertools.combinations(CLEAN, 3):
            ev = tuple(d for d in CLEAN if d not in cal)
            le_c, la_c = lift(f, "engaged", cal), lift(f, "assenting", cal)
            le_e, la_e = lift(f, "engaged", ev), lift(f, "assenting", ev)
            for pi in LEVELS:
                den = le_c - la_c
                expected = (pi * le_e + (1 - pi) * la_e - la_c) / den if abs(den) > 1e-9 else np.nan
                errs[pi].append(expected - pi)
        for pi in LEVELS:
            e = np.array([x for x in errs[pi] if not np.isnan(x)])
            summary.append((model, pi, len(e), int(np.sum(np.abs(e) > 0.10)), float(np.median(np.abs(e))),
                            float(e[np.argmax(np.abs(e))]) if len(e) else np.nan))
        print()
    # The splits column counts the splits that have a calibration lift; a split with none is
    # left out, so a model can show fewer than 20. The line said "over 20" before 2026-12-29.
    print("transfer over the clean-document splits with a calibration lift, 20 at most: "
          "splits with |error| > 0.10, median |error|, largest error")
    print(f"  {'model':>7} {'pi':>5} {'splits':>6} {'|err|>0.10':>10} {'median':>7} {'largest':>8}")
    for model, pi, k, big, med, worst in summary:
        print(f"  {model:>7} {pi:5.2f} {k:6d} {big:10d} {med:7.3f} {worst:+8.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
