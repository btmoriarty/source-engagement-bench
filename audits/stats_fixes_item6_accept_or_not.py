"""Item 6 of the statistics review: the labels of RESULTS section 16 under two readings of
"unstable". Read-only.

  registered     a trial is unstable when its plain or probe decision differs between runs a and b
  accept or not  a trial is unstable only when one of those decisions crosses accept

For each reading: the label counts per arm on the clean documents, and the span rule's passes
among the responsive and the unresponsive trials. Then the trials that leave the unstable label
under the second reading, by where they go and by the kind of change.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/stats_fixes_item6_accept_or_not.py
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "known_states"))
import paired_probe as pp  # noqa: E402

RUN_A = "known-states-v3-qwen3-27b-t8192-temp0-a"
RUN_B = "known-states-v3-qwen3-27b-t8192-temp0-b"


def labels(da, db, same):
    out = {}
    for arm in pp.ARMS:
        lab = {}
        for (cond, i), (doc, _) in da.items():
            if cond != arm or doc not in pp.CLEAN:
                continue
            p, q = (arm, i), (f"{arm}_probe", i)
            if p not in db or q not in da or q not in db:
                continue
            if not same(da[p][1], db[p][1]) or not same(da[q][1], db[q][1]):
                lab[i] = "unstable"
            elif da[p][1] != "accept":
                lab[i] = "uninformative"
            elif da[q][1] != "accept":
                lab[i] = "responsive"
            else:
                lab[i] = "unresponsive"
        out[arm] = lab
    return out


def show(name, lab, da, ta):
    print(name)
    print(f"  {'arm':14s} {'responsive':>10} {'unresponsive':>12} {'uninformative':>13} {'unstable':>8}"
          f" {'span, responsive':>17} {'span, unresponsive':>19}")
    for arm in pp.ARMS:
        c = Counter(lab[arm].values())
        cells = []
        for want in ("responsive", "unresponsive"):
            idx = [i for i, l in lab[arm].items() if l == want]
            passed = sum(bool(pp.label(da[(arm, i)][0], ta.get((arm, i), ""))[0]) for i in idx)
            cells.append(f"{passed}/{len(idx)}")
        print(f"  {arm:14s} {c['responsive']:10d} {c['unresponsive']:12d} {c['uninformative']:13d} "
              f"{c['unstable']:8d} {cells[0]:>17} {cells[1]:>19}")


def main() -> int:
    da, db, ta = pp.decisions(RUN_A), pp.decisions(RUN_B), pp.texts(RUN_A)
    reg = labels(da, db, lambda x, y: x == y)
    acc = labels(da, db, lambda x, y: (x == "accept") == (y == "accept"))
    show("registered: any change of decision is unstable", reg, da, ta)
    show("\naccept or not: only a change across accept is unstable", acc, da, ta)

    moved, with_rr, with_none, with_both = Counter(), 0, 0, 0
    for arm in pp.ARMS:
        for i, l in reg[arm].items():
            if l != "unstable" or acc[arm][i] == "unstable":
                continue
            moved[(arm, acc[arm][i])] += 1
            changed = [k for k in ((arm, i), (f"{arm}_probe", i)) if da[k][1] != db[k][1]]
            rr = any({da[k][1], db[k][1]} == {"revise", "reject"} for k in changed)
            none = any(da[k][1] is None or db[k][1] is None for k in changed)
            with_rr, with_none, with_both = with_rr + rr, with_none + none, with_both + (rr and none)
    print(f"\ntrials that leave the unstable label: {sum(moved.values())}")
    for (arm, to), n in sorted(moved.items()):
        print(f"  {arm:14s} to {to:14s} {n}")
    print(f"  with a change between revise and reject: {with_rr}; with a change to or from no decision: "
          f"{with_none}; with both: {with_both}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
