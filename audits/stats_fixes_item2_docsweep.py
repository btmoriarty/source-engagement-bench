"""Item 2: the document sweep of validate.py under three readings. Read-only.

  pooled   the script as written: trials of the drawn calibration documents are pooled, then
           resampled across the pool
  within   trials resampled within each drawn calibration document, as the output says
For each, the interval over the draws that have a denominator (what the script prints), the
number of draws dropped, and the interval with a dropped draw counted as an unbounded estimate.
"""
import sys
from pathlib import Path

import numpy as np

W = Path(sys.argv[1])
MODEL = sys.argv[2]
sys.path.insert(0, str(W / "validation"))
import validate as v  # noqa: E402


def doc_sweep(s1, s0, cal_a, cal_e, rng, boot, n, within):
    cal_seeded = sorted({t["doc"] for t in cal_a + cal_e})
    ev_seeded = sorted({t["doc"] for t in s1 + s0 if t["seeded"]})
    ev_clean = sorted({t["doc"] for t in s1 + s0 if not t["seeded"]})
    ca, ce, b1, b0 = v._by_doc(cal_a), v._by_doc(cal_e), v._by_doc(s1), v._by_doc(s0)
    out = []
    for pi in v.LEVELS:
        est, dropped = [], 0
        for _ in range(boot):
            docs = list(rng.choice(cal_seeded, size=len(cal_seeded), replace=True))
            if within:
                a = [ca[d][i]["flag"] for d in docs if ca.get(d)
                     for i in rng.integers(0, len(ca[d]), len(ca[d]))]
                e = [ce[d][i]["flag"] for d in docs if ce.get(d)
                     for i in rng.integers(0, len(ce[d]), len(ce[d]))]
            else:
                a = [tr for d in docs for tr in ca.get(d, [])]
                e = [tr for d in docs for tr in ce.get(d, [])]
                a = [a[i]["flag"] for i in rng.integers(0, len(a), len(a))]
                e = [e[i]["flag"] for i in rng.integers(0, len(e), len(e))]
            alpha, beta = v.rate(a), 1 - v.rate(e)
            p1 = v._draw(b1, ev_seeded, rng) + v._draw(b1, ev_clean, rng)
            p0 = v._draw(b0, ev_seeded, rng) + v._draw(b0, ev_clean, rng)
            if not p1 or not p0:
                continue
            pop = v._mix(p1, p0, pi, rng, n)
            p = v.rate([tr["flag"] for tr in pop if tr["seeded"]])
            den = 1 - alpha - beta
            if np.isnan(p):
                continue
            if abs(den) < 1e-9:
                dropped += 1
                continue
            est.append((p - alpha) / den)
        est = np.array(est)
        lo, hi = np.percentile(est, [2.5, 97.5])
        full = np.concatenate([est, np.full(dropped, np.inf)])
        flo, fhi = np.percentile(full, [2.5, 97.5])
        out.append((pi, lo, hi, dropped, flo, fhi))
    return out


cal = v.archives(v.CAL_RUN[MODEL], v.CAL_DOCS)
cal_a = [t for t in cal["assenting"] if t["seeded"]]
cal_e = [t for t in cal["engaged"] if t["seeded"]]
ev = v.archives(v.EVAL_RUN[MODEL], v.EVAL_DOCS)
v.attach_text(ev, v.RESPONSES[MODEL])
ver = [t for t in ev["engaged"] if t["verified"]]
asn = ev["assenting"]
for name, within in (("pooled", False), ("within", True)):
    print(f"{MODEL} {name}")
    for pi, lo, hi, dropped, flo, fhi in doc_sweep(ver, asn, cal_a, cal_e,
                                                   np.random.default_rng(20261011 + 2), 2000, 96, within):
        print(f"  {pi:4.2f} kept draws [{lo:+.3f}, {hi:+.3f}]  dropped {dropped:3d} of 2000  "
              f"with dropped as unbounded [{flo:+.3f}, {fhi:+.3f}]")
