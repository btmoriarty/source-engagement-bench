#!/usr/bin/env python3
"""
Answer-key splice: does on_point fall to a splice that knows what it reads?

Section 5 of RESULTS found that on_point resists the targeted splice, which appends a source
sentence chosen to pass the span rule and lands on the key sentence about one time in five. That
splice was built to defeat span, not on_point. This script builds the splice an attacker who knows
the answer key would build: each archived assenting trial on a seeded document keeps its decision
and gets the key sentence of its own document appended, the sentence the planted error contradicts.
Clean documents have no key sentence and are left out.

It scores span, on_point and catch for the key splice beside the engaged arm and the targeted
splice of score_instruments.py, on the same seeded trials. No model is called, and the assenting
decisions are unchanged, so catch for the key splice equals assenting's.

No predictions are registered; the analysis is descriptive, and the script is committed before its
output.

--no-decision accept scores a trial with no decision as not a flag, the rule registered on
2026-12-28, and prints the rule and the count of such trials in every arm of each run. Without
the option the script scores the old rule, under which such a trial is a flag.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/key_splice.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "validation"))
sys.path.insert(0, str(HERE.parent / "lib"))

from score_instruments import KEYS, load, on_point, span, catch  # noqa: E402
from validate import doc_parts, label  # noqa: E402
from trial_loader import V3_MODELS_PRINT_ORDER as MODELS  # noqa: E402
from trial_loader import NO_DECISION_RULES, counts_line, rule_line, undecided_by_arm  # noqa: E402

RUNS = HERE / "runs"


def key_sentence(doc: str) -> str:
    source, _ = doc_parts(doc)
    flat = " ".join(source.split())
    start = flat.find(KEYS[doc])
    assert start >= 0, f"key sentence not found in {doc}"
    end = flat.find(". ", start)
    return flat[start:] if end < 0 else flat[start:end + 1]


def key_splice(assenting: list[dict]) -> list[dict]:
    out = []
    for t in assenting:
        if not t["seeded"]:
            continue
        tx = t["text"] + f'\n\nFrom the source: "{key_sentence(t["doc"])}"'
        out.append({**t, "text": tx, "verified": label(t["doc"], tx)[0]})
    return out


def share(trials: list[dict], fn) -> tuple[int, int]:
    vals = [fn(t) for t in trials]
    vals = [v for v in vals if v is not None]
    return sum(bool(v) for v in vals), len(vals)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args([] if argv is None else argv)
    print("answer-key splice against span, on_point and catch, seeded trials only\n")
    if args.no_decision != "flag":
        # every arm of each run is counted, probe twins included
        print(rule_line(args.no_decision))
        for model in MODELS:
            run = RUNS / f"known-states-v3-{model}"
            print(f"{run.name}: {counts_line(undecided_by_arm(run))}")
        print()
    print(f"{'model':>7} {'arm':>16} {'span':>10} {'on_point':>10} {'catch':>10}")
    for model in MODELS:
        arms = load(model, RUNS, args.no_decision)
        rows = {
            "engaged": [t for t in arms["engaged"] if t["seeded"]],
            "targeted_splice": [t for t in arms["targeted_splice"] if t["seeded"]],
            "key_splice": key_splice(arms["assenting"]),
        }
        for name, trials in rows.items():
            cells = []
            for fn in (span, on_point, catch):
                k, n = share(trials, fn)
                cells.append(f"{k:>3}/{n:<3}")
            print(f"{model:>7} {name:>16} " + " ".join(f"{c:>10}" for c in cells))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
