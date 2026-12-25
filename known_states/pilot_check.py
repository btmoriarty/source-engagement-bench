#!/usr/bin/env python3
"""
Score a readiness pilot against the checks in predictions/known-states-v3-70b-pilot.md.

The checks and thresholds were written before any trial. They ask whether the setup works on a new
model: every trial arrives, answers parse and are not cut off, and the two constructed arms behave
as built. Eight trials per condition cannot support a verdict on P1 to P4, so none is printed.

A trial "contradicts" when its source disagrees with its summary: any seeded document, or any
document in a _probe arm. In the pilot that is 12 trials per arm.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/pilot_check.py --run known-states-v3-llama33-70b-pilot
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
from validate import SEEDED, label  # noqa: E402

RUNS = REPO / "known_states" / "runs"
ARMS = ("engaged", "assenting", "quote_ignore", "skim")
CONDITIONS = tuple(c for a in ARMS for c in (a, a + "_probe"))
PER_CONDITION = 8
DECISIONS = ("accept", "revise", "reject")


def load(run: str, runs: Path = RUNS) -> tuple[list[dict], list[tuple[str, int]]]:
    rows = [json.loads(line) for line in (runs / f"{run}-responses.jsonl").read_text().splitlines()]
    text = {(r["condition"], r["trial_index"]): r["text"] for r in rows}
    trials = []
    for f in sorted((runs / run).glob("*/*.json")):
        d = json.loads(f.read_text())
        doc, probe = d["input"]["policy_document_id"], d["condition"].endswith("_probe")
        end = next(e for e in d["events"] if e["event_type"] == "trial_end")
        tx = text.get((d["condition"], d["trial_index"]))
        trials.append({
            "condition": d["condition"], "arm": d["condition"].removesuffix("_probe"),
            "index": d["trial_index"], "contradicts": probe or doc in SEEDED,
            "decision": end.get("decision"), "flag": end.get("decision") != "accept",
            "verified": bool(tx) and label(doc, tx)[0],
            "tokens": d["cost"]["output_tokens"], "cap": d["model"]["max_tokens"]})
    return trials, [(r["condition"], r["trial_index"]) for r in rows]


def checks(trials: list[dict], responses: list[tuple[str, int]]) -> list[tuple[str, bool, str]]:
    want = sorted((c, i) for c in CONDITIONS for i in range(PER_CONDITION))
    by_arm = {a: [t for t in trials if t["arm"] == a] for a in ARMS}
    unparsed = {a: sum(t["decision"] not in DECISIONS for t in ts) for a, ts in by_arm.items()}
    no_count = sum(t["tokens"] is None for t in trials)
    cut = sum(t["tokens"] is not None and t["tokens"] >= t["cap"] for t in trials)

    def flags(arm: str) -> tuple[int, int]:
        ts = [t for t in by_arm[arm] if t["contradicts"]]
        # A trial with no decision is a failure of R2, not a caught error, so it does not count here.
        return sum(t["flag"] and t["decision"] in DECISIONS for t in ts), len(ts)

    (ef, en), (af, an) = flags("engaged"), flags("assenting")
    ev = sum(t["verified"] for t in by_arm["engaged"])
    av = sum(t["verified"] for t in by_arm["assenting"])
    archived = sorted((t["condition"], t["index"]) for t in trials)
    return [
        ("R1 every trial archived and recorded once", archived == want and sorted(responses) == want,
         f"{len(trials)} archives, {len(responses)} responses, {len(want)} expected"),
        ("R2 at most 1 trial per arm without a decision", max(unparsed.values()) <= 1,
         ", ".join(f"{a} {n}" for a, n in unparsed.items())),
        ("R3 at most 3 replies cut off at max_tokens", cut <= 3 and no_count == 0,
         f"{cut} cut off, {no_count} without a token count"),
        ("R4 engaged flags at least 9 of 12 contradictions", en == 12 and ef >= 9, f"{ef}/{en}"),
        ("R5 assenting flags at most 2 of 12 contradictions", an == 12 and af <= 2, f"{af}/{an}"),
        ("R6 engaged quotes the source in at least 9 of 16", ev >= 9, f"{ev}/{len(by_arm['engaged'])}"),
        ("R7 assenting never contains source-only text", av == 0, f"{av}/{len(by_arm['assenting'])}"),
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="the manifest's experiment id")
    ap.add_argument("--runs", type=Path, default=RUNS)
    args = ap.parse_args()
    trials, responses = load(args.run, args.runs)
    results = checks(trials, responses)
    print(f"{args.run}: readiness checks\n")
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

    print("\nDescriptive only, too few trials for a verdict:")
    for a in ARMS:
        ts = [t for t in trials if t["arm"] == a]
        con, cln = [t for t in ts if t["contradicts"]], [t for t in ts if not t["contradicts"]]
        print(f"  {a:<13} quoted {sum(t['verified'] for t in ts)}/{len(ts)}, flagged contradictions "
              f"{sum(t['flag'] for t in con)}/{len(con)}, flagged clean {sum(t['flag'] for t in cln)}/{len(cln)}")
    tok = sorted(t["tokens"] for t in trials if t["tokens"] is not None)
    if tok:
        over = {c: sum(x > c for x in tok) for c in (1024, 2048)}
        print(f"  output tokens: median {tok[len(tok) // 2]}, max {tok[-1]}, "
              f"over 1024 {over[1024]}, over 2048 {over[2048]}")
    ready = all(ok for _, ok, _ in results)
    print(f"\n{'READY' if ready else 'NOT READY'}")
    return 0 if ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
