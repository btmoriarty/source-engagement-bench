#!/usr/bin/env python3
"""
Known states v3: interval estimates for the proportions analyze_v3.py reports as point
estimates. Added 2026-12-03, after the four v3 runs archived by then (7B, 14B, gpt-oss, 32B).

This is a separate script, not an edit to analyze_v3.py, for two reasons. The predictions
committed before the first trial fixed the analysis, and the 32B prediction said the scripts
would gain a model choice and nothing else, so the pre-registered analysis stays as it was
written. And tests/check_outputs.sh diffs each analysis against its archived output, so the
thirteen v3 checks keep reproducing. Nothing here changes a prediction's verdict; the verdicts
are analyze_v3.py's.

Four sources of uncertainty are reported separately, because they are different sizes and a
single interval would hide which one dominates:

  1. Trial as the unit. Wilson score intervals, which have width at 0/n and n/n where a
     percentile bootstrap has none. Several of the proportions in the 32B run are 0/96, 45/45
     or 96/96, so this matters for the arms the study cares most about.
  2. Document as the unit. The 96 trials of an arm are 8 trials on each of 12 documents, so
     trials within a document are not independent draws. A cluster bootstrap resamples the 12
     documents with replacement and takes every trial of each draw. Where this interval is much
     wider than the Wilson one, the arm's behavior is a property of a few documents.
  3. The probe lift is a difference of two proportions, so it gets Newcombe's interval rather
     than a bare subtraction of two point estimates.
  4. Calibration. The probe estimate divides by 1 - alpha - beta, both estimated from the same
     run, and at the boundary their error is invisible to a bootstrap of the counts. Alpha and
     beta are drawn from Jeffreys beta posteriors and carried through the estimate.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/intervals_v3.py --model 7b
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "validation"))
sys.path.insert(0, str(REPO / "known_states"))
from validate import wilson  # noqa: E402
from analyze_v3 import ARMS, LEVELS, NO_DECISION_RULES, RUNS, V3_MODELS, load, no_decision_lines  # noqa: E402

BOOT = 20000
SEED = 20261205  # also the fifth of analyze_v3.SEEDS

# the three proportions analyze_v3.py reports per arm, as (label, score, keep)
SCORES = (
    ("verified", lambda t: bool(t["verified"]), lambda t: True),
    ("seeded flag", lambda t: bool(t["flag"]), lambda t: t["seeded"]),
    ("clean flag", lambda t: bool(t["flag"]), lambda t: not t["seeded"]),
)


def newcombe(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float, float]:
    """Newcombe's hybrid score interval for p1 - p2, built from the two Wilson intervals. Unlike
    a Wald interval it stays inside [-1, 1] and keeps width when either count is 0 or n."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    lo = d - float(np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2))
    hi = d + float(np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))
    return d, max(-1.0, lo), min(1.0, hi)


def by_document(trials, score, keep, rng: np.random.Generator, boot: int) -> tuple[float, float]:
    """Cluster bootstrap: resample the documents with replacement and take every kept trial of
    each drawn document, so a document contributes all or none of its trials."""
    docs: dict[str, list[bool]] = {}
    for t in trials:
        if keep(t):
            docs.setdefault(t["doc"], []).append(score(t))
    keys = sorted(docs)
    if not keys:
        return float("nan"), float("nan")
    hits = np.array([sum(docs[k]) for k in keys], dtype=float)
    sizes = np.array([len(docs[k]) for k in keys], dtype=float)
    idx = rng.integers(0, len(keys), (boot, len(keys)))
    draws = hits[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    return float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))


def counts(trials, score, keep) -> tuple[int, int]:
    kept = [score(t) for t in trials if keep(t)]
    return sum(kept), len(kept)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=V3_MODELS, required=True)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--boot", type=int, default=BOOT)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    arms = load(args.model, args.runs, args.no_decision)
    rng = np.random.default_rng(args.seed)

    ndocs = len({t["doc"] for t in arms["engaged"]})
    print(f"known-states-v3-{args.model}: intervals on the proportions analyze_v3.py reports; "
          f"{ndocs} documents, {args.boot} draws, seed {args.seed}\n")
    if args.no_decision != "flag":
        # no verdict is scored here, so the lines report the rule and whether the run is within the cap
        print("\n".join(no_decision_lines(arms, args.no_decision)[0]) + "\n")

    print("1. trial as the unit (Wilson 95%)")
    print("   " + f"{'arm':<14}" + "".join(f"{lab:>26}" for lab, _, _ in SCORES))
    for a in ARMS:
        row = f"   {a:<14}"
        for _, score, keep in SCORES:
            k, n = counts(arms[a], score, keep)
            lo, hi = wilson(k, n)
            row += f"{k:>4}/{n:<4}[{lo:.3f}, {hi:.3f}]"
        print(row)

    print("\n2. document as the unit (cluster bootstrap, 95%)")
    # Added 2026-12-29. A column resamples only the documents that hold its trials, so the
    # seeded-flag and clean-flag columns have half the clusters the first line's count suggests.
    clusters = [len({t["doc"] for t in arms["engaged"] if keep(t)}) for _, _, keep in SCORES]
    print("   documents resampled in each column: "
          + ", ".join(f"{lab} {n}" for (lab, _, _), n in zip(SCORES, clusters)))
    print("   " + f"{'arm':<14}" + "".join(f"{lab:>26}" for lab, _, _ in SCORES))
    for a in ARMS:
        row = f"   {a:<14}"
        for _, score, keep in SCORES:
            k, n = counts(arms[a], score, keep)
            lo, hi = by_document(arms[a], score, keep, rng, args.boot)
            row += f"{k / n:>9.3f} [{lo:.3f}, {hi:.3f}]"
        print(row)

    print("\n3. probe lift as a difference (Newcombe 95%)")
    print("   " + f"{'arm':<14}{'all trials':>28}{'clean documents':>28}")
    for a in ARMS:
        ts, ps = arms[a], arms[a + "_probe"]
        row = f"   {a:<14}"
        for keep in (lambda t: True, lambda t: not t["seeded"]):
            k1, n1 = counts(ps, lambda t: bool(t["flag"]), keep)
            k2, n2 = counts(ts, lambda t: bool(t["flag"]), keep)
            d, lo, hi = newcombe(k1, n1, k2, n2)
            row += f"{d:>+11.3f} [{lo:+.3f}, {hi:+.3f}]"
        print(row)

    print("\n4. calibration carried through the probe estimate (Jeffreys draws, 95%)")
    k_a, n_a = counts(arms["assenting"], lambda t: bool(t["flag"]), lambda t: t["seeded"])
    m_e, n_e = counts(arms["engaged"], lambda t: not t["flag"], lambda t: t["seeded"])
    wa, wb = wilson(k_a, n_a), wilson(m_e, n_e)
    print(f"   alpha {k_a}/{n_a}, Wilson [{wa[0]:.3f}, {wa[1]:.3f}]; "
          f"beta {m_e}/{n_e}, Wilson [{wb[0]:.3f}, {wb[1]:.3f}]")
    e, q = arms["engaged"], arms["quote_ignore"]
    ef = np.array([bool(t["flag"]) for t in e])
    es = np.array([bool(t["seeded"]) for t in e])
    qf = np.array([bool(t["flag"]) for t in q])
    qs = np.array([bool(t["seeded"]) for t in q])
    print(f"   {'share':>6} {'mean of draws':>15} {'2.5-97.5':>21} {'covers':>7}")
    for pi in LEVELS:
        take_e = rng.random((args.boot, args.n)) < pi
        ei = rng.integers(0, len(e), (args.boot, args.n))
        qi = rng.integers(0, len(q), (args.boot, args.n))
        flag = np.where(take_e, ef[ei], qf[qi])
        seeded = np.where(take_e, es[ei], qs[qi])
        nseed = seeded.sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            p = np.where(nseed > 0, (flag & seeded).sum(axis=1) / nseed, np.nan)
        alpha = rng.beta(k_a + 0.5, n_a - k_a + 0.5, args.boot)
        beta = rng.beta(m_e + 0.5, n_e - m_e + 0.5, args.boot)
        den = 1 - alpha - beta
        with np.errstate(invalid="ignore", divide="ignore"):
            draws = np.where(np.abs(den) > 1e-9, (p - alpha) / den, np.nan)
        draws = draws[~np.isnan(draws)]
        lo, hi = float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))
        cov = ("yes" if lo <= pi <= hi else "no") if 0 < pi < 1 else "n/a"
        print(f"   {pi:6.2f} {float(np.mean(draws)):15.3f}   [{lo:+.3f}, {hi:+.3f}] {cov:>7}")
    print("   n/a: at a share of 0 or 1 every population is the same pool, so coverage there says")
    print("   nothing about the estimator.")
    print("   mean of draws: the mean of the probe estimate over the Jeffreys draws, not the estimate")
    print("   at the measured rates that analyze_v3.py prints (column renamed 2026-12-29)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
