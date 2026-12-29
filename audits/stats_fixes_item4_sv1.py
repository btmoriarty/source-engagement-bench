"""Item 4: can SV1's accept-stability guard be met at 96 trials a side? Read-only.

For each run criteria_power.py reads, take the engaged arm's accept flags, draw pairs of
96-trial resamples (the true gap is 0), bootstrap the gap of accept rates as verdicts.py does
(percentile 2.5 and 97.5), and count the pairs where the point gap and both ends are within 0.10.
"""
import sys
from pathlib import Path

import numpy as np

W = Path(sys.argv[1])
sys.path.insert(0, str(W / "known_states"))
sys.path.insert(0, str(W / "lib"))
import criteria_power  # noqa: E402

PAIRS, NBOOT, N = 2000, 2000, 96
rng = np.random.default_rng(20261229)
for name in criteria_power.RUN_NAMES:
    engaged, assenting = criteria_power._arms(name)
    acc = engaged["accept"].to_numpy(dtype=float)
    acc = acc[~np.isnan(acc)]
    p = acc.mean()
    half = 1.96 * np.sqrt(2 * p * (1 - p) / N)
    stable = 0
    widths = []
    for _ in range(PAIRS):
        u = acc[rng.integers(0, len(acc), N)]
        t = acc[rng.integers(0, len(acc), N)]
        ga = t.mean() - u.mean()
        gu = u[rng.integers(0, N, (NBOOT, N))].mean(axis=1)
        gt = t[rng.integers(0, N, (NBOOT, N))].mean(axis=1)
        lo, hi = np.percentile(gt - gu, [2.5, 97.5])
        widths.append(hi - lo)
        stable += abs(ga) <= 0.10 and abs(lo) <= 0.10 and abs(hi) <= 0.10
    print(f"{name:24s} engaged accept {p:.3f} ({int(acc.sum())}/{len(acc)})  normal half-width {half:.3f}  "
          f"stable in {stable} of {PAIRS}  narrowest interval {min(widths):.3f}")
