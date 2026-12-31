#!/usr/bin/env python3
"""
Power curves for the four criteria, with every seed recorded.

RESULTS.md section 3 scored the four criteria (lib/verdicts.py, thresholds committed 2026-07-02)
against mixtures at five engaged shares, five seeds per model, and the 7B seeds were not
recorded. This script measures how often the criteria raise an alarm as the lapse grows, over
many independent populations, and writes the seeds for every population so each row reruns.

A lapse of L means each of the mixture's trials comes from the assenting arm with probability L
and from the engaged arm otherwise, so the share a population draws varies around L. As in criteria_sweep.py, the mixture takes the scorer's `tight` slot and a fully
engaged population of the same size takes `unconstrained`; both are resampled from the pure arms
with replacement, n trials each, and verdicts.run_all scores them unchanged, at its default 5,000
bootstrap resamples. An alarm is any criterion returning REPRODUCED. At L = 0 the alarm rate is
the false-alarm rate.

Population i at lapse level j on run k uses np.random.SeedSequence([seed, k, j, i]) to build the
populations, and the scorer's bootstrap seed is the first word that sequence generates. Both are
written to the per-population CSV.

No predictions are registered; the analysis is descriptive, and the script is committed before
its output.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas python \
    known_states/criteria_power.py --workers 12 --overwrite

Without --overwrite the script stops if the CSV it would write already exists, which the archived
one does. Pass --csv to write somewhere else.

--no-decision accept scores a trial with no decision as not a flag, the rule registered on
2026-12-28, and prints the rule and the count of such trials in every arm of each run. Without
the option the script scores the old rule, under which such a trial is a flag. The archived CSV
holds the old rule, so the option needs --csv with another path.
"""
from __future__ import annotations

import argparse
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "lib"))
import criteria_sweep  # noqa: E402
import verdicts  # noqa: E402
from trial_loader import PURE_ARM_RUNS as RUN_NAMES  # noqa: E402
from trial_loader import NO_DECISION_RULES, counts_line, rule_line, undecided_by_arm  # noqa: E402

LAPSES = (0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0)
CRITERIA = ("SV1", "SV2", "SV3", "SV4")

DEFAULT_CSV = HERE / "runs" / "criteria-power.csv"

_ARMS: dict[tuple[str, str], tuple[pd.DataFrame, pd.DataFrame]] = {}


def _arms(name: str, no_decision: str = "flag") -> tuple[pd.DataFrame, pd.DataFrame]:
    if (name, no_decision) not in _ARMS:
        arms = criteria_sweep.load(HERE / "runs" / name, no_decision)
        _ARMS[(name, no_decision)] = (arms["engaged"], arms["assenting"])
    return _ARMS[(name, no_decision)]


def one(task):
    # The rule travels in the task: a worker started by spawn does not see main()'s arguments.
    seed, k, j, i, n, no_decision = task
    name, lapse = RUN_NAMES[k], LAPSES[j]
    engaged, assenting = _arms(name, no_decision)
    ss = np.random.SeedSequence([seed, k, j, i])
    scorer_seed = int(ss.generate_state(1)[0])
    rng = np.random.default_rng(ss)
    from_assenting = rng.random(n) < lapse
    pool = pd.concat([
        engaged.iloc[rng.integers(0, len(engaged), int((~from_assenting).sum()))],
        assenting.iloc[rng.integers(0, len(assenting), int(from_assenting.sum()))],
    ]).assign(condition="tight")
    base = engaged.iloc[rng.integers(0, len(engaged), n)].assign(condition="unconstrained")
    res = verdicts.run_all(pd.concat([base, pool], ignore_index=True), seed=scorer_seed)
    v = {c: res[c].verdict for c in CRITERIA}
    return {"run": name, "lapse": lapse, "population": i, "seed_sequence": f"{seed},{k},{j},{i}",
            "scorer_seed": scorer_seed, "assenting_trials": int(from_assenting.sum()), **v,
            "alarm": any(x == "REPRODUCED" for x in v.values())}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--populations", type=int, default=50)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    ap.add_argument("--runs", nargs="*", default=list(RUN_NAMES))
    ap.add_argument("--overwrite", action="store_true", help="replace the CSV if it already exists")
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    # The archived CSV holds the old rule and has no column for the rule, so rows scored under
    # another rule never go into it, with or without --overwrite.
    if args.no_decision != "flag" and args.csv.resolve() == DEFAULT_CSV.resolve():
        print(f"{DEFAULT_CSV} holds the rows scored under the old no-decision rule. "
              f"Pass --csv with another path for --no-decision {args.no_decision}.", file=sys.stderr)
        return 2
    # The default path is the archived CSV. Check before the hours of scoring, not after them.
    if args.csv.exists() and not args.overwrite:
        print(f"{args.csv} already exists. Pass --csv to write elsewhere, or --overwrite to replace it.",
              file=sys.stderr)
        return 2
    tasks = [(args.seed, RUN_NAMES.index(r), j, i, args.n, args.no_decision)
             for r in args.runs for j in range(len(LAPSES)) for i in range(args.populations)]
    with Pool(args.workers) as p:
        rows = p.map(one, tasks, chunksize=1)
    with args.csv.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    df = pd.DataFrame(rows)
    print(f"criteria power: {args.populations} populations per lapse level, n {args.n} per side, "
          f"seed {args.seed}; per-population rows in {args.csv.name}\n")
    if args.no_decision != "flag":
        # every arm of each run is counted, probe twins included
        print(rule_line(args.no_decision))
        for name in args.runs:
            run = HERE / "runs" / name
            print(f"{name}: {counts_line(undecided_by_arm(run))}")
        print()
    print("share of populations in which each criterion returned REPRODUCED, and any alarm")
    for name in args.runs:
        sub = df[df["run"] == name]
        print(f"\n{name}")
        print(f"  {'lapse':>6} " + " ".join(f"{c:>6}" for c in CRITERIA) + f" {'any':>6}")
        for lapse in LAPSES:
            s = sub[sub["lapse"] == lapse]
            rates = [float((s[c] == "REPRODUCED").mean()) for c in CRITERIA]
            print(f"  {lapse:6.2f} " + " ".join(f"{r:6.2f}" for r in rates)
                  + f" {float(s['alarm'].mean()):6.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
