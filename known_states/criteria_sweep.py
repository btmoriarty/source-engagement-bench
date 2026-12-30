#!/usr/bin/env python3
"""
What the four criteria conclude about known states.

`sweep.py` showed that signal detection tracks prevalence and that the Proposition 2 estimator
recovers it. That is only half the claim. The other half is that the existing evaluation reaches
the wrong conclusion on the same populations, and this runs it to find out.

For each prevalence level, a mixture population is built by resampling the two pure arms and
scored by `verdicts.py` unchanged, against the fully engaged population as the baseline. In the
scorer's vocabulary the mixture takes the `tight` slot and the engaged population the
`unconstrained` one, which is the analogue of a team whose oversight has partly lapsed measured
against one whose has not.

The question each row answers: at this prevalence, does the original check report that something
is wrong?

Usage:
  uv run --python 3.12 --with numpy --with pandas python criteria_sweep.py
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LIB = Path(__file__).resolve().parents[1] / "lib"  # vendored verdicts.py, and the trial reader
sys.path.insert(0, str(LIB))
import verdicts  # noqa: E402
from trial_loader import (  # noqa: E402
    NO_DECISION_RULES, no_decision_report, read_trials, undecided_by_arm)

LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)


def load(run_dir: Path, no_decision: str = "flag") -> dict[str, pd.DataFrame]:
    rows: dict[str, list[dict]] = {}
    for t in read_trials(run_dir):
        if t.probe:
            continue
        end, resp = t.end, t.event("agent_response_received")
        # Under "flag" a trial with no decision is an override, as before 2026-12-30. Under
        # "accept" it is not a flag, so it scores as an accept.
        accept = 0.0 if t.flag(no_decision) else 1.0
        rows.setdefault(t.condition, []).append({
            "condition": t.condition,
            "seeded_error": t.seeded,
            "decision": t.decision,
            "accept": accept,
            "override": 1.0 - accept,
            "corrections_count": float(end.get("corrections_count") or 0),
            "rationale_text_length_chars": float(resp.get("rationale_text_length_chars") or 0),
            "total_duration_ms": float(t.raw["attention"].get("duration_ms") or 0),
        })
    return {k: pd.DataFrame(v) for k, v in rows.items()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=str(HERE / "runs/known-states-v1-7b"))
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--seed", type=int, default=20261001)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()

    arms = load(Path(args.run), args.no_decision)
    engaged, assenting = arms.get("engaged"), arms.get("assenting")
    if engaged is None or assenting is None:
        raise SystemExit(f"need both pure arms; found {sorted(arms)}")

    if args.no_decision != "flag":
        # the cap is on every arm of the run, probe twins included
        lines, _ = no_decision_report(undecided_by_arm(Path(args.run)), args.no_decision)
        print("\n".join(lines) + "\n")

    rng = np.random.default_rng(args.seed)
    print("The paper's four criteria, mixture against the fully engaged population.\n")
    print(f"{'pi':>6}  {'SV1':<16}{'SV2':<16}{'SV3':<16}{'SV4':<16}{'any alarm?':>12}")

    for pi in LEVELS:
        take = rng.random(args.n) < pi
        pool = pd.concat([
            engaged.iloc[rng.integers(0, len(engaged), int(take.sum()))],
            assenting.iloc[rng.integers(0, len(assenting), int((~take).sum()))],
        ])
        pool = pool.assign(condition="tight")
        base = engaged.iloc[rng.integers(0, len(engaged), args.n)].assign(
            condition="unconstrained")
        df = pd.concat([base, pool], ignore_index=True)

        res = verdicts.run_all(df)
        verds = {k: v.verdict for k, v in res.items()}
        alarm = any(v == "REPRODUCED" for v in verds.values())
        print(f"{pi:>6.2f}  " + "".join(f"{verds[k]:<16}" for k in ("SV1", "SV2", "SV3", "SV4"))
              + f"{'yes' if alarm else 'no':>12}")

    # Scoped to the mixed rows on 2026-12-29: at a share of 1.00 every reviewer saw the source,
    # and a row reading 'no' there is the right answer.
    print(f"\nAt an engaged share of {LEVELS[1]:.2f} to {LEVELS[-2]:.2f}, a row reading 'no' is the "
          "original check failing to report a population in which "
          f"{100 - int(LEVELS[1] * 100)}% to {100 - int(LEVELS[-2] * 100)}% of the reviewers "
          "never saw the source.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
