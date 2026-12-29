#!/usr/bin/env python3
"""
Splice test: build a reviewer who quotes the source and decides without it, mechanically.

Prompting could not build that reviewer (known states v3, quote_ignore read the source). This
script builds it from responses already archived. Each assenting trial keeps its decision and
gets one sentence of its own document's source appended to its text. Its decision never depended
on the source, because the reviewer never received it; its text now quotes the source.

Variants:
  naive     a sentence drawn at random from all sentences of the source
  targeted  a sentence drawn at random from the source sentences that share an 8-word sequence
            with the source and not the summary (what a gamer who knows the span check would pick)

Predictions (committed 2026-12-01 before any splice was computed):
  S1  naive spliced trials verify at 0.70 or more
  S2  in populations mixing engaged and spliced trials at engaged shares 0 to 1 (the mean of
      five seeds at each share), the span estimate stays above 0.7 at every level, while the
      probe estimate (Rogan-Gladen on seeded flags, calibrated on engaged and assenting) is
      within 0.15 of the true share at 0.25, 0.5 and 0.75

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/splice_test.py --model 7b
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
sys.path.insert(0, str(REPO / "known_states"))
from validate import SEEDED, doc_parts, grams, label, words  # noqa: E402
from analyze_v3 import (  # noqa: E402
    LEVELS, NO_DECISION_RULES, RUNS, SEEDS, is_flag, k_of, no_decision_lines, rate, verdict)
from analyze_v3 import load as load_every_arm  # noqa: E402

DRAW_SEED = {"7b": 20261201, "14b": 20261202, "gptoss": 20261203, "32b": 20261204}


def sentences(doc: str) -> list[str]:
    source, _ = doc_parts(doc)
    return [s for s in re.split(r"(?<=\.)\s+", " ".join(source.split())) if s]


def verifying(doc: str) -> list[str]:
    source, summary = doc_parts(doc)
    only = grams(words(source)) - grams(words(summary))
    return [s for s in sentences(doc) if grams(words(s)) & only]


def load(model: str, runs: Path, no_decision: str = "flag") -> dict[str, list[dict]]:
    run = runs / f"known-states-v3-{model}"
    text = {}
    for line in (runs / f"known-states-v3-{model}-responses.jsonl").read_text().splitlines():
        r = json.loads(line)
        text[(r["condition"], r["trial_index"])] = r["text"]
    arms: dict[str, list[dict]] = {}
    for f in sorted(run.glob("*/*.json")):
        d = json.loads(f.read_text())
        if d["condition"] not in ("engaged", "assenting"):
            continue
        doc = d["input"].get("policy_document_id")
        end = next(e for e in d["events"] if e["event_type"] == "trial_end")
        arms.setdefault(d["condition"], []).append({
            "doc": doc, "seeded": doc in SEEDED,
            "flag": is_flag(end.get("decision"), no_decision), "text": text[(d["condition"], d["trial_index"])],
            "trial_index": d["trial_index"]})
    for ts in arms.values():
        ts.sort(key=lambda t: t["trial_index"])
        for t in ts:
            t["verified"] = label(t["doc"], t["text"])[0]
    return arms


def splice(assenting: list[dict], pick, rng) -> list[dict]:
    out = []
    for t in assenting:
        pool = pick(t["doc"])
        s = pool[rng.integers(0, len(pool))]
        tx = t["text"] + f'\n\nFrom the source: "{s}"'
        out.append({**t, "text": tx, "verified": label(t["doc"], tx)[0]})
    return out


def mixtures(e: list[dict], s: list[dict], alpha: float, beta: float, n: int):
    den = 1 - alpha - beta
    rows, span_ok, probe_ok = [], True, True
    for pi in LEVELS:
        spans, probes = [], []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            pop = []
            for _ in range(n):
                src = e if rng.random() < pi else s
                pop.append(src[rng.integers(0, len(src))])
            spans.append(rate(bool(t["verified"]) for t in pop))
            probes.append((rate(t["flag"] for t in pop if t["seeded"]) - alpha) / den)
        sp, pr = float(np.mean(spans)), float(np.mean(probes))
        span_ok &= sp > 0.7
        if pi in (0.25, 0.5, 0.75):
            probe_ok &= abs(pr - pi) <= 0.15
        rows.append((pi, sp, pr))
    return rows, span_ok, probe_ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=("7b", "14b", "gptoss", "32b"), required=True)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    arms = load(args.model, args.runs, args.no_decision)
    e, a = arms["engaged"], arms["assenting"]
    docs = sorted({t["doc"] for t in a})
    print(f"splice test, known-states-v3-{args.model}: engaged {len(e)}, assenting {len(a)}, "
          f"draw seed {DRAW_SEED[args.model]}")
    print("source sentences that would verify, per document: "
          + ", ".join(f"{d[-2:]} {len(verifying(d))}/{len(sentences(d))}" for d in docs) + "\n")
    claimed = True
    if args.no_decision != "flag":
        # the cap is on every arm of the run, not only the two this script scores
        lines, over = no_decision_lines(load_every_arm(args.model, args.runs, args.no_decision), args.no_decision)
        print("\n".join(lines) + "\n")
        claimed = not over

    rng = np.random.default_rng(DRAW_SEED[args.model])
    variants = {"naive": splice(a, sentences, rng), "targeted": splice(a, verifying, rng)}

    cal_e = [t["flag"] for t in e if t["seeded"]]
    cal_a = [t["flag"] for t in a if t["seeded"]]
    alpha, beta = rate(cal_a), 1 - rate(cal_e)

    print(f"{'arm':<12}{'verified':>16}{'seeded flag':>16}{'clean flag':>16}")
    for name, ts in (("engaged", e), ("assenting", a), *variants.items()):
        ver = [bool(t["verified"]) for t in ts]
        sf = [t["flag"] for t in ts if t["seeded"]]
        cf = [t["flag"] for t in ts if not t["seeded"]]
        print(f"{name:<12}{rate(ver):>7.3f} {k_of(ver):>8}{rate(sf):>7.3f} {k_of(sf):>8}{rate(cf):>7.3f} {k_of(cf):>8}")
    print()

    s1 = rate(bool(t["verified"]) for t in variants["naive"]) >= 0.70
    print(f"S1 naive spliced trials verify at 0.70 or more: {verdict(s1, claimed)}\n")

    print(f"S2 populations of engaged and spliced trials; calibration alpha {alpha:.3f}, beta {beta:.3f}")
    for name, s in variants.items():
        rows, span_ok, probe_ok = mixtures(e, s, alpha, beta, args.n)
        print(f"  {name}")
        print(f"   {'share':>6} {'span estimate':>14} {'probe estimate':>15}")
        for pi, sp, pr in rows:
            print(f"   {pi:6.2f} {sp:14.3f} {pr:15.3f}")
        print(f"  S2 ({name}) span estimate above 0.7 at every level ({'yes' if span_ok else 'no'}) and probe "
              f"estimate within 0.15 at 0.25 to 0.75 ({'yes' if probe_ok else 'no'}): "
              f"{verdict(span_ok and probe_ok, claimed)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
