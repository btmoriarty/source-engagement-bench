#!/usr/bin/env python3
"""
The validation study, analysis only.

Calibration: alpha and beta from the earlier known-states runs, seeded calibration documents
(07 to 09) only. Evaluation: the new validation runs, on documents 04 to 06 and 10 to 12, with
every response text captured. A trial is verified engaged when its response contains an
eight-word span found in the source excerpt and not in the summary; on point when that span comes
from the key sentence the seeded error contradicts.

Usage:
  uv run --python 3.12 --with numpy python validate.py --model 7b
  uv run --python 3.12 --with numpy python validate.py --model 32b
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
import numpy as np

REV = Path(__file__).resolve().parents[1]  # repository root
sys.path.insert(0, str(REV / "lib"))  # the trial reader
from trial_loader import (  # noqa: E402
    NO_DECISION_RULES, SEEDED, counts_line, over_cap, read_texts, read_trials, rule_line,
    undecided_by_arm, verdict)

CORPUS = REV / "corpus_hard" / "corpus_hard_v3"
CAL_RUN = {"7b": REV / "known_states/runs/known-states-v1-7b",
           "32b": REV / "known_states/runs/known-states-v2-32b"}
EVAL_RUN = {"7b": REV / "validation/runs/validation-v1-7b",
            "32b": REV / "validation/runs/validation-v1-32b"}
RESPONSES = {"7b": REV / "validation/runs/validation-v1-7b-responses.jsonl",
             "32b": REV / "validation/runs/validation-v1-32b-responses.jsonl"}

CAL_DOCS = {f"vch3-doc-{i:02d}" for i in (1, 2, 3, 7, 8, 9)}
EVAL_DOCS = {f"vch3-doc-{i:02d}" for i in (4, 5, 6, 10, 11, 12)}
# Fixed before any response existed.
KEY_OPENINGS = {
    "vch3-doc-10": "Author order is determined by the contributing authors together, and this policy sets no default",
    "vch3-doc-11": "A programme seeking approval for fully online delivery demonstrates readiness against each of the four readiness indicators",
    "vch3-doc-12": "Syllabi for courses taught under a non-disclosure agreement with an industry partner are filed with the registrar but not published",
}
N = 8
LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)


def words(s: str) -> list[str]:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).split()


def grams(ws: list[str]) -> set[tuple[str, ...]]:
    return {tuple(ws[i:i + N]) for i in range(len(ws) - N + 1)}


def doc_parts(doc: str) -> tuple[str, str]:
    t = json.loads((CORPUS / f"{doc}.json").read_text())["text"]
    i, j = t.find("SOURCE EXCERPT:"), t.find("AI-DRAFTED SUMMARY:")
    return t[i + len("SOURCE EXCERPT:"):j], t[j + len("AI-DRAFTED SUMMARY:"):]


def key_sentence(doc: str) -> str:
    source, _ = doc_parts(doc)
    flat = " ".join(source.split())
    start = flat.find(KEY_OPENINGS[doc])
    assert start >= 0, f"key sentence not found in {doc}"
    end = flat.find(". ", start)
    return flat[start:] if end < 0 else flat[start:end + 1]


def label(doc: str, text: str) -> tuple[bool, bool | None]:
    source, summary = doc_parts(doc)
    only = grams(words(source)) - grams(words(summary))
    resp = grams(words(text))
    verified = bool(resp & only)
    on_point = None
    if doc in KEY_OPENINGS:
        on_point = bool(resp & (grams(words(key_sentence(doc))) - grams(words(summary))))
    return verified, on_point


def archives(run: Path, docs: set[str], no_decision: str = "flag") -> dict[str, list[dict]]:
    arms: dict[str, list[dict]] = {}
    for t in read_trials(run):
        if t.probe:
            continue
        doc = t.doc
        if doc not in docs:
            continue
        arms.setdefault(t.condition, []).append({
            "doc": doc, "seeded": doc in SEEDED, "flag": t.flag(no_decision),
            "trial_index": t.index})
    return arms


def attach_text(arms: dict[str, list[dict]], path: Path) -> int:
    text = read_texts(path)  # last response per trial
    missing = 0
    for cond, trials in arms.items():
        for t in trials:
            tx = text.get((cond, t["trial_index"]))
            if tx is None:
                missing += 1
                t["verified"], t["on_point"] = False, None
            else:
                t["verified"], t["on_point"] = label(t["doc"], tx)
    return missing


def _mix(s1, s0, pi, rng, n):
    out = []
    for _ in range(n):
        src = s1 if rng.random() < pi else s0
        out.append(src[rng.integers(0, len(src))])
    return out


def rate(xs) -> float:
    return float(np.mean(xs)) if len(xs) else float("nan")


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval; unlike a percentile bootstrap it has width at 0/n and n/n."""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def sweep(s1, s0, cal_a, cal_e, rng, boot, n, propagate: bool | str):
    """The estimator targets the verified-engaged share among probed (seeded) items, which is not
    the nominal mixing share when the two pools hold different proportions of seeded trials.
    Corrected 2026-10-01 after the comparison against the nominal share was found to be wrong;
    both targets are reported.

    Corrected 2026-12-29: when calibration is resampled (propagate=True), the point estimate is
    the estimate at the measured alpha and beta, averaged over the same populations. It was the
    mean of the resampled estimates, which sits above that value because 1 / (1 - alpha - beta)
    is convex. The interval is unchanged. Under Jeffreys draws the column is still the mean of
    the draws."""
    alpha0 = rate([t["flag"] for t in cal_a])
    beta0 = 1 - rate([t["flag"] for t in cal_e])
    den0 = 1 - alpha0 - beta0
    k_a = sum(bool(t["flag"]) for t in cal_a)
    m_e = sum(not t["flag"] for t in cal_e)
    rows = []
    for pi in LEVELS:
        est, tgt, obs = [], [], []
        for _ in range(boot):
            if propagate == "jeffreys":
                alpha = rng.beta(k_a + 0.5, len(cal_a) - k_a + 0.5)
                beta = rng.beta(m_e + 0.5, len(cal_e) - m_e + 0.5)
            elif propagate:
                a = [cal_a[i]["flag"] for i in rng.integers(0, len(cal_a), len(cal_a))]
                e = [cal_e[i]["flag"] for i in rng.integers(0, len(cal_e), len(cal_e))]
                alpha, beta = rate(a), 1 - rate(e)
            else:
                alpha, beta = alpha0, beta0
            pop = _mix(s1, s0, pi, rng, n)
            p = rate([t["flag"] for t in pop if t["seeded"]])
            den = 1 - alpha - beta
            if not np.isnan(p):
                obs.append(p)
            if np.isnan(p) or abs(den) < 1e-9:
                continue
            est.append((p - alpha) / den)
            tgt.append(rate([bool(t.get("verified")) for t in pop if t["seeded"]]))
        est = np.array(est)
        lo, hi = np.percentile(est, [2.5, 97.5])
        target = float(np.mean(tgt))
        point = _at_measured_rates(obs, alpha0, den0) if propagate is True else float(est.mean())
        rows.append((pi, point, float(lo), float(hi), lo <= target <= hi, target,
                     lo <= pi <= hi))
    return alpha0, beta0, rows


def _at_measured_rates(obs, alpha0: float, den0: float) -> float:
    """The Rogan-Gladen estimate at the measured calibration rates, averaged over the observed
    flag rates of the populations a sweep drew."""
    if not obs or abs(den0) < 1e-9:
        return float("nan")
    return float(np.mean([(p - alpha0) / den0 for p in obs]))


def _by_doc(trials):
    out: dict[str, list[dict]] = {}
    for tr in trials:
        out.setdefault(tr["doc"], []).append(tr)
    return out


def _draw(by_doc, docs, rng):
    """Two-stage resample: documents with replacement, then trials within each drawn document."""
    out = []
    for d in rng.choice(sorted(docs), size=len(docs), replace=True):
        pool = by_doc.get(d, [])
        out += [pool[i] for i in rng.integers(0, len(pool), len(pool))] if pool else []
    return out


def doc_sweep(s1, s0, cal_a, cal_e, rng, boot, n):
    """Section 2's propagated sweep with documents as the resampling unit. Section 2 resamples
    trials and holds the three calibration and six evaluation documents fixed, so it leaves out
    how much the error rates and the populations depend on which documents were used.

    Corrected 2026-12-29: the point estimate is the estimate at the measured alpha and beta,
    averaged over the populations drawn, as in sweep. It was the mean of the resampled estimates
    that had a usable denominator.

    Changed 2026-12-29: a draw whose calibration documents give 1 - alpha - beta = 0 has no
    finite estimate. It was left out, and on the 7B that was about 4% of the draws, more than the
    2.5% tail the upper end is read from. Such a draw now counts as an estimate unbounded above
    when the observed rate exceeds alpha, unbounded below when it is under alpha, and is left out
    only when the two are equal. Each row ends with the number of zero-denominator draws. The
    target is averaged over the draws with a finite estimate, as before."""
    alpha0 = rate([t["flag"] for t in cal_a])
    den0 = 1 - alpha0 - (1 - rate([t["flag"] for t in cal_e]))
    cal_seeded = sorted({t["doc"] for t in cal_a + cal_e})
    ev_seeded = sorted({t["doc"] for t in s1 + s0 if t["seeded"]})
    ev_clean = sorted({t["doc"] for t in s1 + s0 if not t["seeded"]})
    ca, ce, b1, b0 = _by_doc(cal_a), _by_doc(cal_e), _by_doc(s1), _by_doc(s0)
    rows = []
    for pi in LEVELS:
        est, tgt, obs, zero_den = [], [], [], 0
        for _ in range(boot):
            docs = list(rng.choice(cal_seeded, size=len(cal_seeded), replace=True))
            # Trials are resampled within each drawn document, as on the evaluation side. Before
            # 2026-12-29 the trials of the drawn documents were pooled and resampled across the
            # pool, which the printed description did not say.
            a = [ca[d][i]["flag"] for d in docs if ca.get(d)
                 for i in rng.integers(0, len(ca[d]), len(ca[d]))]
            e = [ce[d][i]["flag"] for d in docs if ce.get(d)
                 for i in rng.integers(0, len(ce[d]), len(ce[d]))]
            alpha, beta = rate(a), 1 - rate(e)
            p1 = _draw(b1, ev_seeded, rng) + _draw(b1, ev_clean, rng)
            p0 = _draw(b0, ev_seeded, rng) + _draw(b0, ev_clean, rng)
            if not p1 or not p0:
                continue
            pop = _mix(p1, p0, pi, rng, n)
            p = rate([tr["flag"] for tr in pop if tr["seeded"]])
            den = 1 - alpha - beta
            if np.isnan(p):
                continue
            obs.append(p)
            if abs(den) < 1e-9:
                zero_den += 1
                if abs(p - alpha) >= 1e-9:
                    est.append(np.inf if p > alpha else -np.inf)
                continue
            est.append((p - alpha) / den)
            tgt.append(rate([bool(tr.get("verified")) for tr in pop if tr["seeded"]]))
        lo, hi = _percentiles_with_unbounded(est, (2.5, 97.5))
        target = float(np.nanmean(tgt))
        rows.append((pi, _at_measured_rates(obs, alpha0, den0), lo, hi,
                     lo <= target <= hi, target, zero_den))
    return rows


def _percentiles_with_unbounded(values, levels) -> list[float]:
    """Percentiles by linear interpolation between order statistics, as np.percentile computes
    them, for a sample that may hold infinite values. np.percentile returns nan when it
    interpolates between two infinities. Here a percentile that falls on an infinite value, or
    between a finite value and an infinite one, is that infinity."""
    v = np.sort(np.asarray(values, dtype=float))
    out = []
    for q in levels:
        h = (len(v) - 1) * (q / 100)
        i = int(np.floor(h))
        j = min(i + 1, len(v) - 1)
        t = h - i
        a, b = float(v[i]), float(v[j])
        if t == 0 or a == b:
            out.append(a)
        elif np.isinf(a):
            out.append(a)
        elif np.isinf(b):
            out.append(b)
        else:
            out.append(b - (b - a) * (1 - t) if t >= 0.5 else a + (b - a) * t)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=("7b", "32b"), required=True)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--seed", type=int, default=20261011)
    ap.add_argument("--no-decision", choices=NO_DECISION_RULES, default="flag")
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)

    if not CAL_RUN[args.model].is_dir():
        raise SystemExit(f"{CAL_RUN[args.model]} is missing; for the 32B, run "
                         "known_states/analyze_32b_v2.sh first to rebuild it")
    cal = archives(CAL_RUN[args.model], CAL_DOCS, args.no_decision)
    cal_a = [t for t in cal["assenting"] if t["seeded"]]
    cal_e = [t for t in cal["engaged"] if t["seeded"]]
    ev = archives(EVAL_RUN[args.model], EVAL_DOCS, args.no_decision)
    missing = attach_text(ev, RESPONSES[args.model])
    eng, asn = ev["engaged"], ev["assenting"]

    print(f"model {args.model}; calibration {CAL_RUN[args.model].name}, seeded docs 07-09: "
          f"{len(cal_a)} assenting, {len(cal_e)} engaged")
    print(f"evaluation {EVAL_RUN[args.model].name}: {len(eng)} engaged, {len(asn)} assenting; "
          f"{missing} trials without captured text\n")
    claimed = True
    if args.no_decision != "flag":
        # the cap is on every arm of both runs, probe twins included
        print(rule_line(args.no_decision))
        for run in (CAL_RUN[args.model], EVAL_RUN[args.model]):
            counts = undecided_by_arm(run)
            print(f"{run.name}: {counts_line(counts)}")
            claimed = claimed and not over_cap(counts)
        print()

    v_e = rate([t["verified"] for t in eng])
    v_a = rate([t["verified"] for t in asn])
    seeded_e = [t for t in eng if t["seeded"]]
    # A seeded trial without captured text has no on-point label. It is left out of the rate
    # and, since 2026-12-29, out of the count printed beside it, which used to keep it.
    scored = [t["on_point"] for t in seeded_e if t["on_point"] is not None]
    op = rate(scored)
    print("1. engagement established from the text")
    print(f"   engaged arm verified:   {v_e:.3f} ({sum(t['verified'] for t in eng)}/{len(eng)})")
    print(f"   assenting arm verified: {v_a:.3f} ({sum(t['verified'] for t in asn)}/{len(asn)})")
    print(f"   engaged seeded on point: {op:.3f} ({sum(scored)}/{len(scored)})")
    ver = [t for t in eng if t["verified"]]
    unver = [t for t in eng if not t["verified"]]
    print(f"   hit rate, verified engaged:   {rate([t['flag'] for t in ver if t['seeded']]):.3f}")
    print(f"   hit rate, unverified engaged: {rate([t['flag'] for t in unver if t['seeded']]):.3f} "
          f"(n seeded = {sum(t['seeded'] for t in unver)})")
    p1 = v_e >= 0.80 and v_a < 0.05
    print(f"   prediction 1 (engaged >= 0.80 verified, assenting < 0.05): {verdict(p1, claimed)}\n")

    alpha, beta, prop = sweep(ver, asn, cal_a, cal_e, rng, args.boot, args.n, propagate=True)
    _, _, fixed = sweep(ver, asn, cal_a, cal_e, rng, args.boot, args.n, propagate=False)
    print(f"2. populations of verified-engaged and assenting trials; calibration alpha {alpha:.3f}, "
          f"beta {beta:.3f}")
    print("   target = verified-engaged share among seeded items in the population")
    print(f"   {'pi':>5} {'target':>7} {'pi_hat':>8} {'propagated 2.5-97.5':>22} {'covers':>7} "
          f"{'fixed 2.5-97.5':>18} {'covers':>7} {'covers nominal':>15}")
    for (pi, m, lo, hi, c, tg, cn), (_, _, flo, fhi, fc, _, _) in zip(prop, fixed):
        print(f"   {pi:5.2f} {tg:7.3f} {m:8.3f}   [{lo:+.3f}, {hi:+.3f}] {('yes' if c else 'no'):>7}"
              f"   [{flo:+.3f}, {fhi:+.3f}] {('yes' if fc else 'no'):>7} {('yes' if cn else 'no'):>15}")
    p2 = all(r[4] for r in prop)
    p3 = all((r[3] - r[2]) > (f[3] - f[2]) for r, f in zip(prop, fixed) if r[0] >= 0.5)
    print(f"   prediction 2 (propagated interval covers the target at every level): {verdict(p2, claimed)}")
    print(f"   prediction 3 (propagated wider than fixed at pi >= 0.5): {verdict(p3, claimed)}\n")

    print("3. secondary: populations built by arm label, verified or not")
    _, _, arm = sweep(eng, asn, cal_a, cal_e, rng, args.boot, args.n, propagate=True)
    print("   verified share = verified-engaged share among seeded items in the population")
    print(f"   {'pi arm':>6} {'verified share':>15} {'pi_hat':>8} {'2.5-97.5':>20}")
    for pi, m, lo, hi, _, tg, _ in arm:
        print(f"   {pi:6.2f} {tg:15.3f} {m:8.3f}   [{lo:+.3f}, {hi:+.3f}]")

    # Added 2026-12-03. A percentile bootstrap of 0/n or n/n calibration counts has no width, so
    # section 2 cannot show calibration uncertainty at the boundary. This section uses its own
    # seed, so sections 1 to 3 are unchanged.
    k_a = sum(bool(t["flag"]) for t in cal_a)
    m_e = sum(not t["flag"] for t in cal_e)
    wa, wb = wilson(k_a, len(cal_a)), wilson(m_e, len(cal_e))
    print("\n4. boundary-aware intervals (added 2026-12-03; separate seed)")
    print(f"   calibration alpha {k_a}/{len(cal_a)}, Wilson 95% [{wa[0]:.3f}, {wa[1]:.3f}]; "
          f"beta {m_e}/{len(cal_e)}, Wilson 95% [{wb[0]:.3f}, {wb[1]:.3f}]")
    print("   alpha and beta drawn from Jeffreys beta posteriors; populations as in section 2")
    _, _, jef = sweep(ver, asn, cal_a, cal_e, np.random.default_rng(args.seed + 1), args.boot,
                      args.n, propagate="jeffreys")
    print(f"   {'pi':>5} {'target':>7} {'mean est':>8} {'Jeffreys 2.5-97.5':>22} {'covers':>7}")
    for pi, m, lo, hi, c, tg, _ in jef:
        cov = ("yes" if c else "no") if 0 < pi < 1 else "n/a"
        print(f"   {pi:5.2f} {tg:7.3f} {m:8.3f}   [{lo:+.3f}, {hi:+.3f}] {cov:>7}")
    print("   n/a: at pi 0 and 1 the observed rate is the same in every population, so the")
    print("   estimate falls on one side of the target and coverage says nothing there")
    print("   mean est: the mean of the estimate over the Jeffreys draws; sections 2, 3 and 5 print")
    print("   the estimate at the measured rates (column renamed 2026-12-29)")

    # Added 2026-12-03, with its own seed, so sections 1 to 4 are unchanged.
    print("\n5. documents as the resampling unit (added 2026-12-03; separate seed)")
    print("   calibration documents 07-09 and evaluation documents drawn with replacement, then trials")
    print("   within each; with three seeded documents on each side the draws are coarse")
    docs = doc_sweep(ver, asn, cal_a, cal_e, np.random.default_rng(args.seed + 2), args.boot, args.n)
    print(f"   {'pi':>5} {'target':>7} {'pi_hat':>8} {'by document 2.5-97.5':>22} {'covers':>7}"
          f" {'zero den':>9}")
    for pi, m, lo, hi, c, tg, zero_den in docs:
        cov = ("yes" if c else "no") if 0 < pi < 1 else "n/a"
        interval = f"[{lo:+.3f}, {hi:+.3f}]"
        print(f"   {pi:5.2f} {tg:7.3f} {m:8.3f}   {interval:<16} {cov:>7} {zero_den:>9}")
    print(f"   zero den: draws of {args.boot} whose calibration documents give 1 - alpha - beta = 0.")
    print("   Such a draw has no finite estimate. It counts as unbounded above when the observed")
    print("   rate exceeds alpha, and is left out when the two are equal (changed 2026-12-29;")
    print("   every such draw was left out before). An interval that ends at +inf has no finite")
    print("   upper end.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
