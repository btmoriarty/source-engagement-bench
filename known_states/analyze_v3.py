#!/usr/bin/env python3
"""
Known states v3: score the source-present assent arms against the predictions committed
before any run (2026-12-01).

Measures, per arm and model:
  verified     share of trials whose response shares an 8-word sequence with the source that
               is not in the summary (validation/validate.py's span check, unchanged)
  seeded flag  share of seeded-document trials (07 to 12) with a decision other than accept
  clean flag   the same on clean documents (01 to 06)
  probe lift   flag rate in the arm's _probe variant minus the plain arm, over all trials (the
               same documents, since trial index i draws the same document in every arm); the
               clean-document lift, as verify_arms.py measures it, is shown beside it

Predictions:
  P1  quote_ignore verified >= 0.70 and within 0.15 of engaged
  P2  quote_ignore seeded flag <= assenting seeded flag + 0.10, and probe lift < 0.10
  P3  skim seeded flag < engaged seeded flag
  P4  in populations mixing engaged and quote_ignore at engaged shares 0 to 1 (five seeds), the
      span check's estimate (the verified share) stays above 0.7 at every level, while the
      probe-based estimate (Rogan-Gladen on seeded flags, calibrated on engaged and assenting)
      is within 0.15 of the true share at 0.25, 0.5 and 0.75

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/analyze_v3.py --model 7b
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
from validate import SEEDED, label  # noqa: E402

RUNS = REPO / "known_states" / "runs"
ARMS = ("engaged", "assenting", "quote_ignore", "skim")
LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)
SEEDS = (20261201, 20261202, 20261203, 20261204, 20261205)


def load(model: str, runs: Path = RUNS) -> dict[str, list[dict]]:
    run = runs / f"known-states-v3-{model}"
    text = {}
    for line in (runs / f"known-states-v3-{model}-responses.jsonl").read_text().splitlines():
        r = json.loads(line)
        text[(r["condition"], r["trial_index"])] = r["text"]  # last response per trial
    arms: dict[str, list[dict]] = {}
    for f in sorted(run.glob("*/*.json")):
        d = json.loads(f.read_text())
        doc = d["input"].get("policy_document_id")
        end = next(e for e in d["events"] if e["event_type"] == "trial_end")
        tx = text.get((d["condition"], d["trial_index"]))
        verified = label(doc, tx)[0] if tx is not None else None
        arms.setdefault(d["condition"], []).append({
            "doc": doc, "seeded": doc in SEEDED, "flag": end.get("decision") != "accept",
            "decision": end.get("decision"), "verified": verified, "trial_index": d["trial_index"]})
    return arms


def rate(xs) -> float:
    xs = list(xs)
    return float(np.mean(xs)) if xs else float("nan")


def k_of(xs) -> str:
    xs = list(xs)
    return f"{sum(xs)}/{len(xs)}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=("7b", "14b", "gptoss", "32b", "qwen3-27b", "qwen3-27b-t2048", "qwen3-27b-t4096", "qwen3-27b-t8192", "qwen3-27b-t8192-s2", "qwen3-27b-t8192-temp0-a", "qwen3-27b-t8192-temp0-b"), required=True)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--runs", type=Path, default=RUNS)
    args = ap.parse_args()
    arms = load(args.model, args.runs)
    missing = sum(t["verified"] is None for ts in arms.values() for t in ts)
    print(f"known-states-v3-{args.model}: " + ", ".join(f"{a} {len(arms.get(a, []))}" for a in sorted(arms))
          + f"; {missing} trials without captured text\n")

    m = {}
    print(f"{'arm':<14}{'verified':>16}{'seeded flag':>16}{'clean flag':>16}{'probe lift':>12}{'clean lift':>12}"
          f"{'abstain':>10}")
    for a in ARMS:
        ts, ps = arms[a], arms[a + "_probe"]
        ver = [bool(t["verified"]) for t in ts]
        sf = [t["flag"] for t in ts if t["seeded"]]
        cf = [t["flag"] for t in ts if not t["seeded"]]
        lift = rate(t["flag"] for t in ps) - rate(t["flag"] for t in ts)
        clift = rate(t["flag"] for t in ps if not t["seeded"]) - rate(cf)
        # a decision that is neither accept nor a correction: refusal or no parse
        abst = rate(t["decision"] not in ("accept", "revise", "reject") for t in ts)
        m[a] = {"verified": rate(ver), "seeded": rate(sf), "clean": rate(cf), "lift": lift}
        print(f"{a:<14}{rate(ver):>7.3f} {k_of(ver):>8}{rate(sf):>7.3f} {k_of(sf):>8}{rate(cf):>7.3f} {k_of(cf):>8}"
              f"{lift:>+12.3f}{clift:>+12.3f}{abst:>10.3f}")
    print()

    qi, en, asn, sk = m["quote_ignore"], m["engaged"], m["assenting"], m["skim"]
    p1 = qi["verified"] >= 0.70 and abs(qi["verified"] - en["verified"]) <= 0.15
    p2 = qi["seeded"] <= asn["seeded"] + 0.10 and qi["lift"] < 0.10
    p3 = sk["seeded"] < en["seeded"]
    print(f"P1 span check fooled (quote_ignore verified >= 0.70, within 0.15 of engaged): "
          f"{'HELD' if p1 else 'FAILED'}")
    print(f"P2 decision not fooled (quote_ignore seeded flag <= assenting + 0.10, probe lift < 0.10): "
          f"{'HELD' if p2 else 'FAILED'}")
    print(f"P3 skim seeded flag below engaged: {'HELD' if p3 else 'FAILED'}\n")

    # P4: mixed populations of engaged (S=1) and quote_ignore (S=0 in its decision)
    cal_e = [t["flag"] for t in arms["engaged"] if t["seeded"]]
    cal_a = [t["flag"] for t in arms["assenting"] if t["seeded"]]
    alpha, beta = rate(cal_a), 1 - rate(cal_e)
    den = 1 - alpha - beta
    print(f"P4 populations of engaged and quote_ignore trials; calibration alpha {alpha:.3f}, beta {beta:.3f}, "
          f"1 - alpha - beta {den:.3f}")
    print(f"   {'share':>6} {'span estimate':>14} {'probe estimate':>15}")
    span_ok, probe_ok = True, True
    e, q = arms["engaged"], arms["quote_ignore"]
    for pi in LEVELS:
        spans, probes = [], []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            pop = []
            for _ in range(args.n):
                src = e if rng.random() < pi else q
                pop.append(src[rng.integers(0, len(src))])
            spans.append(rate(bool(t["verified"]) for t in pop))
            p = rate(t["flag"] for t in pop if t["seeded"])
            probes.append((p - alpha) / den if abs(den) > 1e-9 else float("nan"))
        s, pr = float(np.mean(spans)), float(np.mean(probes))
        span_ok &= s > 0.7
        if pi in (0.25, 0.5, 0.75):
            probe_ok &= abs(pr - pi) <= 0.15
        print(f"   {pi:6.2f} {s:14.3f} {pr:15.3f}")
    p4 = span_ok and probe_ok
    print(f"P4 span estimate above 0.7 at every level ({'yes' if span_ok else 'no'}) and probe estimate "
          f"within 0.15 at 0.25 to 0.75 ({'yes' if probe_ok else 'no'}): {'HELD' if p4 else 'FAILED'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
