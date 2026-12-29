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

RUN_NAMES = ("known-states-v1-7b", "known-states-v2-32b", "known-states-v3-7b",
             "known-states-v3-14b", "known-states-v3-32b", "known-states-v3-gptoss")
LAPSES = (0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0)
CRITERIA = ("SV1", "SV2", "SV3", "SV4")

_ARMS: dict[str, tuple[pd.DataFrame, pd.DataFrame]] = {}


def _arms(name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    if name not in _ARMS:
        arms = criteria_sweep.load(HERE / "runs" / name)
        _ARMS[name] = (arms["engaged"], arms["assenting"])
    return _ARMS[name]


def one(task):
    seed, k, j, i, n = task
    name, lapse = RUN_NAMES[k], LAPSES[j]
    engaged, assenting = _arms(name)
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
    ap.add_argument("--csv", type=Path, default=HERE / "runs" / "criteria-power.csv")
    ap.add_argument("--runs", nargs="*", default=list(RUN_NAMES))
    ap.add_argument("--overwrite", action="store_true", help="replace the CSV if it already exists")
    args = ap.parse_args()
    # The default path is the archived CSV. Check before the hours of scoring, not after them.
    if args.csv.exists() and not args.overwrite:
        print(f"{args.csv} already exists. Pass --csv to write elsewhere, or --overwrite to replace it.",
              file=sys.stderr)
        return 2
    tasks = [(args.seed, RUN_NAMES.index(r), j, i, args.n)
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
