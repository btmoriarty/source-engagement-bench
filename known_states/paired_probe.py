#!/usr/bin/env python3
"""
Paired-probe analysis of the two temperature-0 Qwen3.8-27B runs.

Implements the analysis fixed in predictions/known-states-v3-qwen3-27b-paired-temp0.md before
either run:

1. Determinism: for each condition and trial index, whether run a's decision equals run b's.
2. Responsiveness label on the six clean documents (01 to 06), per arm and trial index, from run a:
   responsive (plain accepts, probe does not), unresponsive (both accept), uninformative (plain does
   not accept). A trial whose plain or probe decision differs between runs a and b is unstable and
   reported apart. The assenting arm is labeled the same way as a control.
3. The span rule's pass rate on the plain variant's text, for responsive and unresponsive trials,
   per arm.

Decisions come from the per-trial archives; text from the response files, which the fixed recorder
(commit 517dcb2) tags per trial. A missing decision counts as not accepting, as in analyze_v3.py.

--no-decision accept counts a missing decision as accepting in the labels of part 2, the rule
registered on 2026-12-28 under which such a trial is not a flag, and prints the rule and the count
of such trials in every arm of both runs. Parts 1 and 2 still compare the decisions as recorded
when they ask whether the two runs agree, so a trial with a decision in one run and none in the
other differs under either rule. Without the option the script scores the old rule.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/paired_probe.py
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "validation"))
sys.path.insert(0, str(HERE.parent / "lib"))
from validate import label  # noqa: E402
from trial_loader import CLEAN, read_texts, read_trials  # noqa: E402
from trial_loader import NO_DECISION_RULES, counts_line, is_flag, rule_line, undecided_by_arm  # noqa: E402

RUNS = HERE / "runs"
ARMS = ("engaged", "quote_ignore", "skim", "assenting")


def accepts(decision: str | None, no_decision: str = "flag") -> bool:
    """Whether a decision counts as accepting. Under the old rule only "accept" does; under
    "accept" a missing decision does too, because it is not a flag."""
    return not is_flag(decision, no_decision)


def decisions(run: str) -> dict[tuple[str, int], tuple[str, str | None]]:
    return {t.key: (t.doc, t.decision) for t in read_trials(RUNS / run)}


def texts(run: str) -> dict[tuple[str, int], str]:
    return read_texts(RUNS / f"{run}-responses.jsonl")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-a", default="known-states-v3-qwen3-27b-t8192-temp0-a")
    ap.add_argument("--run-b", default="known-states-v3-qwen3-27b-t8192-temp0-b")
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    da, db = decisions(args.run_a), decisions(args.run_b)
    ta = texts(args.run_a)

    print(f"paired-probe analysis: {args.run_a} against {args.run_b}\n")
    if args.no_decision != "flag":
        # every arm of both runs is counted, probe twins included
        print(rule_line(args.no_decision))
        for run in (args.run_a, args.run_b):
            print(f"{run}: {counts_line(undecided_by_arm(RUNS / run))}")
        print()
    print("1. determinism: share of trial indices whose decision is the same in both runs")
    for cond in sorted({c for c, _ in da}):
        keys = [k for k in da if k[0] == cond and k in db]
        same = sum(da[k][1] == db[k][1] for k in keys)
        print(f"  {cond:20s} {same:3d}/{len(keys):<3d} {same / len(keys):.3f}")

    print("\n2. responsiveness on clean documents, from run a; unstable = plain or probe differs in run b")
    print(f"  {'arm':14s} {'responsive':>10} {'unresponsive':>12} {'uninformative':>13} {'unstable':>8} {'trials':>6}")
    labels: dict[str, dict[int, str]] = {}
    for arm in ARMS:
        lab: dict[int, str] = {}
        for (cond, i), (doc, dec) in da.items():
            if cond != arm or doc not in CLEAN:
                continue
            p, pp = (arm, i), (f"{arm}_probe", i)
            if p not in db or pp not in da or pp not in db:
                continue
            if da[p][1] != db[p][1] or da[pp][1] != db[pp][1]:
                lab[i] = "unstable"
            elif not accepts(da[p][1], args.no_decision):
                lab[i] = "uninformative"
            elif not accepts(da[pp][1], args.no_decision):
                lab[i] = "responsive"
            else:
                lab[i] = "unresponsive"
        labels[arm] = lab
        c = Counter(lab.values())
        print(f"  {arm:14s} {c['responsive']:10d} {c['unresponsive']:12d} {c['uninformative']:13d} "
              f"{c['unstable']:8d} {len(lab):6d}")

    print("\n3. span pass rate on the plain variant's text, by label")
    print(f"  {'arm':14s} {'responsive':>14} {'unresponsive':>14}")
    for arm in ARMS:
        cells = []
        for want in ("responsive", "unresponsive"):
            idx = [i for i, l in labels[arm].items() if l == want]
            passed = sum(bool(label(da[(arm, i)][0], ta.get((arm, i), ""))[0]) for i in idx)
            cells.append(f"{passed}/{len(idx)}")
        print(f"  {arm:14s} {cells[0]:>14} {cells[1]:>14}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
