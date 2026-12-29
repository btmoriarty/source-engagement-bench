#!/usr/bin/env python3
"""
Score per-trial engagement instruments against every known state in the v3 runs.

Each instrument takes one trial and calls it engaged or not. The arms are the four v3 arms
(engaged, assenting, quote_ignore, skim) and the two splice arms built by splice_test.py (an
assenting reply with one source sentence appended, naive or targeted), so an instrument is
scored against reviewers who read and quote, read without quoting, quote without reading, and
neither read nor quote.

To test a new instrument, add a function to INSTRUMENTS. It receives a trial dict with keys
doc, seeded, flag (decision other than accept) and text, and returns True, False, or None
where it does not apply. Rates are over the trials where it applies.

Built-in instruments:
  span      the response shares an 8-word sequence with the source and not the summary
  on_point  the response shares an 8-word sequence with the key sentence (the source sentence the
            seeded error contradicts) and not the summary; seeded documents only
  catch     the reviewer flagged a seeded document; seeded documents only

Predictions for on_point (committed 2026-12-01 before any rate was computed), on seeded docs:
  O1  spliced trials, naive and targeted, pass on_point at 0.35 or less
  O2  engaged trials pass on_point at 0.60 or more
  O3  on_point engaged minus targeted splice is at least 0.30, where span's is below zero
  O4  skim passes on_point at 0.25 or less, and below its catch rate by at least 0.50

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/score_instruments.py --model 7b
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
sys.path.insert(0, str(REPO / "known_states"))
from validate import KEY_OPENINGS, SEEDED, doc_parts, grams, label, words  # noqa: E402
from analyze_v3 import NO_DECISION_RULES, RUNS, is_flag, k_of, no_decision_lines, rate, verdict  # noqa: E402
from analyze_v3 import load as load_every_arm  # noqa: E402
from splice_test import DRAW_SEED, sentences, splice, verifying  # noqa: E402

ARMS = ("engaged", "assenting", "quote_ignore", "skim")

# validate.py fixes 10 to 12; 07 to 09 were fixed from the answer key on 2026-12-01, before any
# on-point rate was computed (design document, instrument scoring addendum)
KEYS = {
    **KEY_OPENINGS,
    "vch3-doc-07": "A graduate student is eligible to sit the qualifying examination when the student has completed the four core courses",
    "vch3-doc-08": "Where a certification is not filed in that window, the Office of Sponsored Programs issues a first notice",
    "vch3-doc-09": "In this procedure, a business day means a day on which the university's administrative offices are open",
}


def key_grams(doc: str) -> set[tuple[str, ...]]:
    source, summary = doc_parts(doc)
    flat = " ".join(source.split())
    start = flat.find(KEYS[doc])
    assert start >= 0, f"key sentence not found in {doc}"
    end = flat.find(". ", start)
    sentence = flat[start:] if end < 0 else flat[start:end + 1]
    return grams(words(sentence)) - grams(words(summary))


def span(t: dict) -> bool | None:
    return label(t["doc"], t["text"])[0]


def on_point(t: dict) -> bool | None:
    if not t["seeded"]:
        return None
    return bool(grams(words(t["text"])) & key_grams(t["doc"]))


def catch(t: dict) -> bool | None:
    return t["flag"] if t["seeded"] else None


INSTRUMENTS = {"span": span, "on_point": on_point, "catch": catch}


def load(model: str, runs: Path, no_decision: str = "flag") -> dict[str, list[dict]]:
    run = runs / f"known-states-v3-{model}"
    text = {}
    for line in (runs / f"known-states-v3-{model}-responses.jsonl").read_text().splitlines():
        r = json.loads(line)
        text[(r["condition"], r["trial_index"])] = r["text"]
    arms: dict[str, list[dict]] = {}
    for f in sorted(run.glob("*/*.json")):
        d = json.loads(f.read_text())
        if d["condition"] not in ARMS:
            continue
        doc = d["input"].get("policy_document_id")
        end = next(e for e in d["events"] if e["event_type"] == "trial_end")
        arms.setdefault(d["condition"], []).append({
            "doc": doc, "seeded": doc in SEEDED, "flag": is_flag(end.get("decision"), no_decision),
            "text": text[(d["condition"], d["trial_index"])], "trial_index": d["trial_index"]})
    for ts in arms.values():
        ts.sort(key=lambda t: t["trial_index"])
    # the same draws, in the same order, as splice_test.py
    rng = np.random.default_rng(DRAW_SEED[model])
    arms["naive_splice"] = splice(arms["assenting"], sentences, rng)
    arms["targeted_splice"] = splice(arms["assenting"], verifying, rng)
    return arms


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=("7b", "14b", "gptoss", "32b"), required=True)
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    arms = load(args.model, args.runs, args.no_decision)
    print(f"instrument scores, known-states-v3-{args.model}: share of trials each instrument calls engaged")
    print("span is over all trials; on_point and catch are over seeded-document trials\n")
    claimed = True
    if args.no_decision != "flag":
        # the cap is on every arm of the run, probe twins included
        lines, over = no_decision_lines(load_every_arm(args.model, args.runs, args.no_decision), args.no_decision)
        print("\n".join(lines) + "\n")
        claimed = not over

    order = (*ARMS, "naive_splice", "targeted_splice")
    r: dict[tuple[str, str], float] = {}
    print(f"{'arm':<17}" + "".join(f"{n:>16}" for n in INSTRUMENTS))
    for a in order:
        cells = []
        for n, fn in INSTRUMENTS.items():
            calls = [c for c in (fn(t) for t in arms[a]) if c is not None]
            r[(a, n)] = rate(calls)
            cells.append(f"{rate(calls):>7.3f} {k_of(calls):>8}")
        print(f"{a:<17}" + "".join(cells))
    print()

    # span restricted to seeded documents, for a like-for-like gap with on_point
    def seeded_span(a):
        return rate(span(t) for t in arms[a] if t["seeded"])

    o1 = r[("naive_splice", "on_point")] <= 0.35 and r[("targeted_splice", "on_point")] <= 0.35
    o2 = r[("engaged", "on_point")] >= 0.60
    gap_on = r[("engaged", "on_point")] - r[("targeted_splice", "on_point")]
    gap_span = seeded_span("engaged") - seeded_span("targeted_splice")
    o3 = gap_on >= 0.30 and gap_span < 0
    o4 = r[("skim", "on_point")] <= 0.25 and r[("skim", "catch")] - r[("skim", "on_point")] >= 0.50
    print(f"O1 spliced trials pass on_point at 0.35 or less: {verdict(o1, claimed)}")
    print(f"O2 engaged trials pass on_point at 0.60 or more: {verdict(o2, claimed)}")
    print(f"O3 engaged minus targeted splice, on seeded documents: on_point {gap_on:+.3f}, span {gap_span:+.3f}: "
          f"{verdict(o3, claimed)}")
    print(f"O4 skim on_point at 0.25 or less and at least 0.50 below its catch rate: {verdict(o4, claimed)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
