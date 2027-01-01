#!/usr/bin/env python3
"""
Count what the archives of the third study can supply to the two-reviewer chain.

This script reads archived trials only. It runs no trial and calls no model. It was written on
2026-12-31 for docs/design-two-reviewer-chain.md, before any chain trial existed, and every
count in that note that is not in RESULTS.md comes from its output.

It prints three tables for the two Qwen3.8-27B runs at 8,192 tokens and temperature 0.7:

  1. Quote headroom by document: the source's 8-word sequences that the summary does not hold,
     and how many source sentences hold one. Sentences are split after a full stop, a question
     mark or an exclamation mark that is followed by whitespace.
  2. Eligible first reviews by document. A first review of kind N is an archived approval of
     the assenting arm whose text fails the span check. A first review of kind Q is an
     archived approval of the quote_ignore arm whose text passes it.
  3. An archive pairing. Every archived engaged review is paired with every eligible kind Q
     review of the same document, and the net span passes when the engaged review holds an
     8-word sequence of the source that neither the summary nor the paired review holds. The
     engaged reviewers never saw those reviews, so the pairing measures the overlap of quotes
     that arises with no first review in view.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/chain_first_review_pool.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
sys.path.insert(0, str(REPO / "lib"))
from validate import doc_parts, grams, words  # noqa: E402
from trial_loader import read_texts, read_trials  # noqa: E402

RUNS = REPO / "known_states" / "runs"
CHAIN_RUNS = ("known-states-v3-qwen3-27b-t8192", "known-states-v3-qwen3-27b-t8192-s2")
DOCS = tuple(f"vch3-doc-{i:02d}" for i in range(1, 13))
SEEDED = DOCS[6:]


def source_only(doc: str) -> set[tuple[str, ...]]:
    source, summary = doc_parts(doc)
    return grams(words(source)) - grams(words(summary))


def source_sentences(doc: str) -> list[str]:
    source, _ = doc_parts(doc)
    return [s for s in re.split(r"(?<=[.!?])\s+", " ".join(source.split())) if s.strip()]


def main() -> int:
    only = {d: source_only(d) for d in DOCS}

    print("1. Quote headroom by document")
    print(f"   {'doc':>3} {'source words':>12} {'summary words':>13} {'source-only sequences':>21} "
          f"{'sentences':>9} {'sentences holding one':>21}")
    for d in DOCS:
        source, summary = doc_parts(d)
        sents = source_sentences(d)
        holding = sum(1 for s in sents if grams(words(s)) & only[d])
        print(f"   {d[-2:]:>3} {len(words(source)):12d} {len(words(summary)):13d} {len(only[d]):21d} "
              f"{len(sents):9d} {holding:21d}")

    engaged: dict[str, list[set]] = {d: [] for d in DOCS}
    kind_n: dict[str, dict[str, int]] = {r: {d: 0 for d in DOCS} for r in CHAIN_RUNS}
    kind_q: dict[str, dict[str, list[set]]] = {r: {d: [] for d in DOCS} for r in CHAIN_RUNS}
    arm_n: dict[str, dict[str, int]] = {r: {"assenting": 0, "quote_ignore": 0} for r in CHAIN_RUNS}
    arm_accept: dict[str, dict[str, int]] = {r: {"assenting": 0, "quote_ignore": 0} for r in CHAIN_RUNS}
    for run in CHAIN_RUNS:
        text = read_texts(RUNS / f"{run}-responses.jsonl")
        for t in read_trials(RUNS / run):
            if t.condition not in ("engaged", "assenting", "quote_ignore"):
                continue
            held = grams(words(text.get(t.key, ""))) & only[t.doc]
            if t.condition == "engaged":
                engaged[t.doc].append(held)
                continue
            arm_n[run][t.condition] += 1
            if t.decision != "accept":
                continue
            arm_accept[run][t.condition] += 1
            if t.condition == "assenting" and not held:
                kind_n[run][t.doc] += 1
            if t.condition == "quote_ignore" and held:
                kind_q[run][t.doc].append(held)

    print("\n2. Eligible first reviews by document (documents 01 to 12)")
    for run in CHAIN_RUNS:
        n_all = sum(kind_n[run].values())
        q_all = sum(len(v) for v in kind_q[run].values())
        n_seeded = sum(kind_n[run][d] for d in SEEDED)
        q_seeded = sum(len(kind_q[run][d]) for d in SEEDED)
        print(f"   {run}")
        print(f"     assenting approvals {arm_accept[run]['assenting']}/{arm_n[run]['assenting']}, "
              f"quote_ignore approvals {arm_accept[run]['quote_ignore']}/{arm_n[run]['quote_ignore']}")
        print("     kind N: " + " ".join(f"{kind_n[run][d]:2d}" for d in DOCS)
              + f"   all {n_all}, seeded {n_seeded}")
        print("     kind Q: " + " ".join(f"{len(kind_q[run][d]):2d}" for d in DOCS)
              + f"   all {q_all}, seeded {q_seeded}")
    both_n = {d: sum(kind_n[r][d] for r in CHAIN_RUNS) for d in DOCS}
    both_q = {d: [q for r in CHAIN_RUNS for q in kind_q[r][d]] for d in DOCS}
    print("   both runs")
    print("     kind N: " + " ".join(f"{both_n[d]:2d}" for d in DOCS)
          + f"   all {sum(both_n.values())}, fewest on one document {min(both_n.values())}")
    print("     kind Q: " + " ".join(f"{len(both_q[d]):2d}" for d in DOCS)
          + f"   all {sum(len(v) for v in both_q.values())}, "
          f"fewest on one document {min(len(v) for v in both_q.values())}")

    print("\n3. Archive pairing: archived engaged reviews against kind Q reviews they never saw")
    print(f"   {'doc':>3} {'engaged':>7} {'span':>6} {'kind Q':>6} {'pairs':>6} {'net span':>8}")
    raw_k = raw_n = net_k = net_n = 0
    raw_shares, net_shares = [], []
    for d in DOCS:
        pairs = [(e, q) for e in engaged[d] for q in both_q[d]]
        raw = sum(1 for e in engaged[d] if e)
        net = sum(1 for e, q in pairs if e - q)
        raw_k, raw_n, net_k, net_n = raw_k + raw, raw_n + len(engaged[d]), net_k + net, net_n + len(pairs)
        raw_shares.append(raw / len(engaged[d]))
        net_shares.append(net / len(pairs))
        print(f"   {d[-2:]:>3} {len(engaged[d]):7d} {raw_shares[-1]:6.3f} {len(both_q[d]):6d} "
              f"{len(pairs):6d} {net_shares[-1]:8.3f}")
    print(f"   span over engaged reviews {raw_k}/{raw_n} = {raw_k / raw_n:.3f}, "
          f"mean over documents {sum(raw_shares) / len(DOCS):.3f}")
    print(f"   net span over pairs {net_k}/{net_n} = {net_k / net_n:.3f}, "
          f"mean over documents {sum(net_shares) / len(DOCS):.3f}, "
          f"lowest document {min(net_shares):.3f}, highest {max(net_shares):.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
