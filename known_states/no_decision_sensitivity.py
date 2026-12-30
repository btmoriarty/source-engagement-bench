#!/usr/bin/env python3
"""
How much do the third study's verdicts depend on the rule for a trial with no decision?

Every registration up to 2026-12-28 counts a trial whose response could not be parsed into
accept, revise or reject as a flag, since its decision is not accept. On the Qwen2.5 models no
trial lacks a decision. On Qwen3.8-27B the token budget sometimes runs out before the answer, and
a trial that returned nothing is then scored as a caught error.

This script rescores P1 to P4 of analyze_v3.py under three rules:

  flag     the registered rule: a trial with no decision counts as a flag
  exclude  the trial is dropped from every rate, so denominators shrink
  accept   the trial stays in the denominator and does not count as a flag

The measures, thresholds, mixture seeds and draws are those of analyze_v3.py, which it imports
unchanged. The `flag` rows therefore repeat the archived analysis outputs. Under `exclude` the
mixture draws index a shorter list, so the same seeds draw different trials.

It is a sensitivity check added after the runs. It scores no registered prediction and changes
no verdict; the registered verdicts are the `flag` rows.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/no_decision_sensitivity.py
"""
from __future__ import annotations

import numpy as np

import analyze_v3 as av
from trial_loader import DECISIONS, V3_MODELS_PRINT_ORDER  # analyze_v3 puts lib/ on the path

# The v3 runs whose verdicts are claimed.
MODELS = V3_MODELS_PRINT_ORDER + ("qwen3-27b-t8192", "qwen3-27b-t8192-s2")
RULES = ("flag", "exclude", "accept")
N = 96


def apply(arms: dict[str, list[dict]], rule: str) -> dict[str, list[dict]]:
    out = {}
    for arm, trials in arms.items():
        kept = []
        for t in trials:
            undecided = t["decision"] not in DECISIONS
            if undecided and rule == "exclude":
                continue
            kept.append({**t, "flag": False} if undecided and rule == "accept" else t)
        out[arm] = kept
    return out


def score(arms: dict[str, list[dict]]) -> str:
    m = {}
    for a in av.ARMS:
        ts, ps = arms[a], arms[a + "_probe"]
        seeded = [t["flag"] for t in ts if t["seeded"]]
        m[a] = {"verified": av.rate(bool(t["verified"]) for t in ts), "seeded": av.rate(seeded),
                "k": av.k_of(seeded),
                "lift": av.rate(t["flag"] for t in ps) - av.rate(t["flag"] for t in ts)}
    qi, en, asn, sk = m["quote_ignore"], m["engaged"], m["assenting"], m["skim"]
    p1 = qi["verified"] >= 0.70 and abs(qi["verified"] - en["verified"]) <= 0.15
    p2 = qi["seeded"] <= asn["seeded"] + 0.10 and qi["lift"] < 0.10
    p3 = sk["seeded"] < en["seeded"]

    alpha = av.rate(t["flag"] for t in arms["assenting"] if t["seeded"])
    beta = 1 - av.rate(t["flag"] for t in arms["engaged"] if t["seeded"])
    den = 1 - alpha - beta
    e, q = arms["engaged"], arms["quote_ignore"]
    span_ok, probe_ok, estimates = True, True, []
    for pi in av.LEVELS:
        spans, probes = [], []
        for seed in av.SEEDS:
            rng = np.random.default_rng(seed)
            pop = []
            for _ in range(N):
                src = e if rng.random() < pi else q
                pop.append(src[rng.integers(0, len(src))])
            spans.append(av.rate(bool(t["verified"]) for t in pop))
            p = av.rate(t["flag"] for t in pop if t["seeded"])
            probes.append((p - alpha) / den if abs(den) > 1e-9 else float("nan"))
        s, pr = float(np.mean(spans)), float(np.mean(probes))
        span_ok &= s > 0.7
        if pi in (0.25, 0.5, 0.75):
            probe_ok &= abs(pr - pi) <= 0.15
        estimates.append(pr)
    p4 = span_ok and probe_ok

    def v(held: bool) -> str:
        return "HELD" if held else "FAILED"

    return (f"{v(p1):>6} {v(p2):>6} {v(p3):>6} {v(p4):>6}   {qi['k']:>5} {qi['seeded']:.3f} {qi['lift']:+.3f}"
            f"   {en['k']:>5}   " + " ".join(f"{x:.3f}" for x in estimates))


def main() -> int:
    print("sensitivity of P1 to P4 to the rule for a trial with no decision")
    print("columns: P1 P2 P3 P4; quote_ignore seeded flag and probe lift; engaged seeded flag;")
    print("probe estimate at engaged shares 0, 0.25, 0.5, 0.75 and 1\n")
    for model in MODELS:
        arms = av.load(model)
        undecided = {a: sum(t["decision"] not in DECISIONS for t in ts) for a, ts in sorted(arms.items())}
        total = sum(undecided.values())
        where = ", ".join(f"{a} {n}" for a, n in undecided.items() if n)
        print(f"known-states-v3-{model}: {total} of {sum(len(ts) for ts in arms.values())} trials "
              f"with no decision" + (f" ({where})" if where else ""))
        for rule in RULES:
            print(f"  {rule:<8} {score(apply(arms, rule))}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
