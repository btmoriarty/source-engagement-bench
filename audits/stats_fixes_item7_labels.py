"""Item 7 of the statistics review: the SV1 and SV2 labels of the archived 32B criteria sweep,
replayed with each condition's own decision recorded. Read-only.

SV1 and SV2 each need two conditions at once. lib/verdicts.py returns INCONCLUSIVE when one
condition is uncertain, also where the other is already refuted. This script reruns the five
seeds of known_states/analyze_32b_v2.sh, checks that every label matches the archive, and counts
the populations whose label a conjunction of the two conditions would give differently.

It needs known_states/runs/known-states-v2-32b/, which known_states/analyze_32b_v2.sh rebuilds.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 \
    python audits/stats_fixes_item7_labels.py
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "known_states"))
import criteria_sweep as cs  # noqa: E402

verdicts = cs.verdicts
RUN = ROOT / "known_states/runs/known-states-v2-32b"
ARCHIVE = ROOT / "known_states/runs/known-states-v2-32b-outputs/criteria_sweep.txt"
SEEDS = (20261001, 20261002, 20261003, 20261004, 20261005)


def archived():
    out, seed = {}, None
    for line in ARCHIVE.read_text().splitlines():
        if line.startswith("===== seed"):
            seed = int(line.split()[-1])
        parts = line.split()
        if seed and parts and parts[0] in ("0.00", "0.25", "0.50", "0.75", "1.00"):
            labels = line[8:].replace("NOT REPRODUCED", "NOT_REPRODUCED").split()
            out[(seed, float(parts[0]))] = tuple(l.replace("_", " ") for l in labels[:2])
    return out


def conjunction(parts):
    if "NOT REPRODUCED" in parts:
        return "NOT REPRODUCED"
    if all(p == "REPRODUCED" for p in parts):
        return "REPRODUCED"
    return "INCONCLUSIVE"


def main() -> int:
    arms = cs.load(RUN)
    engaged, assenting = arms["engaged"], arms["assenting"]
    boots, decides = [], []
    real_boot, real_decide = verdicts._bootstrap_ci, verdicts._decide

    def boot(*a, **k):
        r = real_boot(*a, **k)
        boots.append(r)
        return r

    def decide(*a, **k):
        r = real_decide(*a, **k)
        decides.append(r)
        return r

    verdicts._bootstrap_ci, verdicts._decide = boot, decide
    arch, same, changed = archived(), 0, Counter()
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        for pi in cs.LEVELS:
            take = rng.random(96) < pi
            pool = pd.concat([
                engaged.iloc[rng.integers(0, len(engaged), int(take.sum()))],
                assenting.iloc[rng.integers(0, len(assenting), int((~take).sum()))],
            ]).assign(condition="tight")
            base = engaged.iloc[rng.integers(0, len(engaged), 96)].assign(condition="unconstrained")
            df = pd.concat([base, pool], ignore_index=True)
            boots.clear()
            decides.clear()
            res = verdicts.run_all(df)
            got = (res["SV1"].verdict, res["SV2"].verdict)
            same += got == arch[(seed, pi)]
            _, glo, ghi = boots[1]
            ga = boots[1][0]
            if abs(ga) <= 0.10 and abs(glo) <= 0.10 and abs(ghi) <= 0.10:
                guard = "REPRODUCED"
            elif glo > 0.10 or ghi < -0.10:
                guard = "NOT REPRODUCED"
            else:
                guard = "INCONCLUSIVE"
            want = (conjunction((decides[0], guard)), conjunction((decides[1], decides[2])))
            for name, g, w in zip(("SV1", "SV2"), got, want):
                if g != w:
                    changed[(name, g, w)] += 1
                    print(f"  seed {seed} share {pi:.2f} {name}: archived {g}, conjunction {w}")
    verdicts._bootstrap_ci, verdicts._decide = real_boot, real_decide
    print(f"labels that match the archive: {same} of {len(SEEDS) * len(cs.LEVELS)} populations")
    for (name, g, w), n in sorted(changed.items()):
        print(f"{name}: {n} from {g} to {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
