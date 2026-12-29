"""Items 3 and 5 of the statistics review, reproduced. Read-only.

Item 3: P4's probe estimate on the first 8,192-token Qwen3.8-27B run, its expectation at each
share, and how often a fresh batch of five populations lands within 0.15 at a share of 0.25.
Item 5: coverage of a percentile cluster bootstrap on six documents of the 32B engaged arm's
clean-flag sizes at a true rate of 0.588.
"""
import sys
from pathlib import Path

import numpy as np

W = Path(sys.argv[1])
sys.path.insert(0, str(W / "known_states"))
sys.path.insert(0, str(W / "validation"))
import analyze_v3 as a  # noqa: E402

arms = a.load("qwen3-27b-t8192", a.RUNS)
e, q = arms["engaged"], arms["quote_ignore"]
cal_e = [t["flag"] for t in e if t["seeded"]]
cal_a = [t["flag"] for t in arms["assenting"] if t["seeded"]]
alpha, beta = float(np.mean(cal_a)), 1 - float(np.mean(cal_e))
den = 1 - alpha - beta
ef = np.array([bool(t["flag"]) for t in e]); es = np.array([bool(t["seeded"]) for t in e])
qf = np.array([bool(t["flag"]) for t in q]); qs = np.array([bool(t["seeded"]) for t in q])
print(f"item 3: alpha {alpha:.3f} beta {beta:.3f}; quote_ignore seeded flags {int((qf & qs).sum())}/{int(qs.sum())}")
rng = np.random.default_rng(20261229)
N, BATCHES = 96, 20000
for pi in (0.25, 0.5, 0.75, 1.0):
    # expectation of the ratio estimate, to first order: flags over seeded in the mixture
    num = pi * (ef & es).mean() + (1 - pi) * (qf & qs).mean()
    dnm = pi * es.mean() + (1 - pi) * qs.mean()
    expect = (num / dnm - alpha) / den
    take = rng.random((BATCHES, 5, N)) < pi
    ei = rng.integers(0, len(e), (BATCHES, 5, N)); qi = rng.integers(0, len(q), (BATCHES, 5, N))
    flag = np.where(take, ef[ei], qf[qi]); seeded = np.where(take, es[ei], qs[qi])
    p = (flag & seeded).sum(axis=2) / seeded.sum(axis=2)
    est = ((p - alpha) / den).mean(axis=1)
    print(f"  share {pi:.2f}: expectation {expect:.3f}; mean of batches {est.mean():.3f}; "
          f"within 0.15 in {100 * (np.abs(est - pi) <= 0.15).mean():.1f}% of {BATCHES} five-seed batches")

sizes = np.array([6, 7, 9, 6, 7, 16]); TRUE, RUNS, BOOT = 0.588, 3000, 2000
cover = 0
for _ in range(RUNS):
    hits = rng.binomial(sizes, TRUE).astype(float)
    idx = rng.integers(0, 6, (BOOT, 6))
    draws = hits[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    cover += lo <= TRUE <= hi
print(f"item 5: percentile cluster bootstrap on six documents covers {TRUE} in {100 * cover / RUNS:.1f}% of {RUNS} runs "
      "(independent trials, nominal 95%)")
