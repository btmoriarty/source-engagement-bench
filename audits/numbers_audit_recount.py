#!/usr/bin/env python3
"""
Recounts for the numbers audit of 2026-12-29 (audits/numbers-audit-outside-results-2026-12-29.md).

Read-only. It reads the per-trial archives and the response files and prints counts that no
archived output states. It writes nothing and calls no model.

Usage, from the repository root, with one of the words timeline, no-decision, no-decision-where,
docs, skim-key, responses, paired-rules, manifests, pilot-seed or tally:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py timeline
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUN_DIRS = (REPO / "known_states" / "runs", REPO / "validation" / "runs")
DECISIONS = ("accept", "revise", "reject")


def runs() -> list[Path]:
    out = []
    for base in RUN_DIRS:
        for d in sorted(base.iterdir()):
            if d.is_dir() and any(d.glob("*/*.json")):
                out.append(d)
    return out


def trials(run: Path) -> list[dict]:
    out = []
    for f in sorted(run.glob("*/*.json")):
        d = json.loads(f.read_text())
        ev = {e["event_type"]: e for e in d["events"]}
        out.append({
            "condition": d["condition"],
            "index": d["trial_index"],
            "doc": d["input"].get("policy_document_id"),
            "context": d["input"].get("trial_context"),
            "decision": ev.get("trial_end", {}).get("decision"),
            "start": ev.get("trial_start", {}).get("timestamp"),
            "end": ev.get("trial_end", {}).get("timestamp"),
            "rationale_len": ev.get("agent_response_received", {}).get("rationale_text_length_chars"),
            "response_tokens": ev.get("agent_response_received", {}).get("response_tokens"),
            "model": d["model"].get("name"),
            "max_tokens": d["model"].get("max_tokens"),
            "temperature": d["model"].get("temperature"),
            "seed": d.get("seed"),
            "archived_at": d.get("archived_at"),
        })
    return out


def timeline() -> None:
    print("run: trials, conditions, model, max_tokens, temperature, seed, first trial_start, last trial_end (UTC)")
    for run in runs():
        ts = trials(run)
        conds = Counter(t["condition"] for t in ts)
        starts = sorted(t["start"] for t in ts if t["start"])
        ends = sorted(t["end"] for t in ts if t["end"])
        one = lambda k: ",".join(str(x) for x in sorted({t[k] for t in ts}, key=str))
        print(f"{run.name}: {len(ts)} trials, {len(conds)} conditions ({min(conds.values())} to {max(conds.values())} each), "
              f"{one('model')}, max_tokens {one('max_tokens')}, temperature {one('temperature')}, seed {one('seed')}, "
              f"{starts[0][:19]} to {ends[-1][:19]}")
        corp = Counter((t["context"] or "").split(";")[0] for t in ts)
        print(f"    {dict(corp)}")


def no_decision() -> None:
    print("run / condition: trials with no decision, trials with an empty rationale, trials")
    for run in runs():
        by = defaultdict(list)
        for t in trials(run):
            by[t["condition"]].append(t)
        cells = []
        for c in sorted(by):
            nd = sum(t["decision"] not in DECISIONS for t in by[c])
            empty = sum((t["rationale_len"] or 0) == 0 for t in by[c])
            if nd or empty:
                cells.append(f"{c} {nd}/{empty}/{len(by[c])}")
        print(f"{run.name}: " + ("; ".join(cells) if cells else "none"))


def docs() -> None:
    print("run: trials per document in the engaged arm (01 to 12), seeded trials, clean trials; first eight documents drawn")
    for run in runs():
        ts = [t for t in trials(run) if t["condition"] == "engaged"]
        if not ts:
            continue
        num = lambda t: int(t["doc"][-2:])
        per = Counter(num(t) for t in ts)
        first = [num(t) for t in sorted(ts, key=lambda t: t["index"])[:8]]
        seeded = sum(n for d, n in per.items() if d >= 7)
        print(f"{run.name}: " + ", ".join(str(per.get(d, 0)) for d in range(1, 13))
              + f"; seeded {seeded}, clean {len(ts) - seeded}; first eight {first}")


def skim_key() -> None:
    sys.path.insert(0, str(REPO / "known_states"))
    sys.path.insert(0, str(REPO / "validation"))
    import score_instruments as si  # noqa: E402

    print("skim arm, seeded trials: flagged, on_point, on_point among flagged, on_point among not flagged; span on seeded, span on clean")
    for model in ("7b", "14b", "gptoss", "32b"):
        arms = si.load(model, si.RUNS)
        sk = arms["skim"]
        seeded = [t for t in sk if t["seeded"]]
        clean = [t for t in sk if not t["seeded"]]
        op = {id(t): si.INSTRUMENTS["on_point"](t) for t in seeded}
        fl = [t for t in seeded if t["flag"]]
        print(f"{model}: flagged {len(fl)}/{len(seeded)}, on_point {sum(bool(v) for v in op.values())}/{len(seeded)}, "
              f"on_point among flagged {sum(bool(op[id(t)]) for t in fl)}/{len(fl)}, "
              f"among not flagged {sum(bool(op[id(t)]) for t in seeded if not t['flag'])}/{len(seeded) - len(fl)}; "
              f"span seeded {sum(bool(si.INSTRUMENTS['span'](t)) for t in seeded)}/{len(seeded)}, "
              f"span clean {sum(bool(si.INSTRUMENTS['span'](t)) for t in clean)}/{len(clean)}")


def responses() -> None:
    print("response file: rows, rows per condition (min to max), repeated (condition, trial_index) keys, rows with empty text")
    for base in RUN_DIRS:
        for f in sorted(base.glob("*-responses.jsonl")):
            rows = [json.loads(line) for line in f.read_text().splitlines()]
            per = Counter(r["condition"] for r in rows)
            keys = Counter((r["condition"], r["trial_index"]) for r in rows)
            rep = sum(1 for v in keys.values() if v > 1)
            empty = sum(1 for r in rows if not (r.get("text") or "").strip())
            eng = [r for r in rows if r["condition"] == "engaged"]
            eng_empty = sum(1 for r in eng if not (r.get("text") or "").strip())
            print(f"{f.name}: {len(rows)} rows, {min(per.values())} to {max(per.values())} per condition, {rep} repeated keys, "
                  f"{empty} empty; engaged {len(eng)} rows, {eng_empty} empty")


def no_decision_where() -> None:
    print("run: condition, seeded or clean, trial index and document of each trial with no decision (runs with 20 or fewer)")
    for run in runs():
        nd = [t for t in trials(run) if t["decision"] not in DECISIONS]
        if not nd or len(nd) > 20:
            print(f"{run.name}: {len(nd)} of {len(trials(run))}")
            continue
        cells = [f"{t['condition']} {'seeded' if int(t['doc'][-2:]) >= 7 else 'clean'} "
                 f"#{t['index']} doc {t['doc'][-2:]} len {t['rationale_len']}" for t in nd]
        print(f"{run.name}: {len(nd)} of {len(trials(run))}: " + "; ".join(cells))


def paired_rules() -> None:
    """Section 16's labels for each arm under three rules for a trial with no decision."""
    base = REPO / "known_states" / "runs"
    def dec(run):
        return {(t["condition"], t["index"]): (t["doc"], t["decision"]) for t in trials(base / run)}
    da, db = dec("known-states-v3-qwen3-27b-t8192-temp0-a"), dec("known-states-v3-qwen3-27b-t8192-temp0-b")
    print("arm, rule: responsive, unresponsive, uninformative, unstable, excluded (clean-document trials)")
    for arm in ("engaged", "quote_ignore", "skim", "assenting"):
        for rule in ("flag", "exclude", "accept"):
            c = Counter()
            for (cond, i), (doc, _) in da.items():
                if cond != arm or int(doc[-2:]) >= 7:
                    continue
                four = [da[(arm, i)][1], da[(arm + "_probe", i)][1], db[(arm, i)][1], db[(arm + "_probe", i)][1]]
                if rule == "exclude" and any(d not in DECISIONS for d in four):
                    c["excluded"] += 1
                    continue
                if rule == "accept":
                    four = [d if d in DECISIONS else "accept" for d in four]
                ap, app, bp, bpp = four
                if ap != bp or app != bpp:
                    c["unstable"] += 1
                elif ap != "accept":
                    c["uninformative"] += 1
                elif app != "accept":
                    c["responsive"] += 1
                else:
                    c["unresponsive"] += 1
            print(f"{arm} {rule}: {c['responsive']}, {c['unresponsive']}, {c['uninformative']}, {c['unstable']}, {c['excluded']}")


def manifests() -> None:
    """Whether the manifest hash each trial recorded is the hash of the manifest file kept here."""
    import hashlib
    import re

    files = {}
    for f in sorted((REPO / "known_states").glob("manifest_*.yaml")) + sorted((REPO / "validation").glob("manifest_*.yaml")):
        raw = f.read_bytes()
        m = re.search(rb"^\s+id:\s*(\S+)", raw, re.M)
        files[m.group(1).decode()] = (f.relative_to(REPO), hashlib.sha256(raw).hexdigest())
    print("run: trials, manifest hash the trials recorded, manifest file, whether the file's hash is the same")
    for run in runs():
        seen = Counter()
        for f in run.glob("*/*.json"):
            mv = json.loads(f.read_text())["manifest_version"]
            seen[(mv["manifest_id"], mv["manifest_sha256"])] += 1
        for (mid, h), n in sorted(seen.items()):
            path, cur = files.get(mid, (None, None))
            print(f"{run.name}: {n} trials, {h[:12]}, {path}, {'same' if cur == h else 'different'}")


def pilot_seed() -> None:
    """The document draws of a seed, as sim/harness/interim_prompts.py makes them, and the search for the pilot seed."""
    import random

    def draws(seed: int, n: int = 8) -> list[int]:
        return [random.Random(f"{seed}:{i}").randrange(12) + 1 for i in range(n)]

    # Seeds of runs on the twelve-document corpus only. The validation runs (seed 20261011) draw
    # from a six-document corpus, so this function does not describe them.
    for seed in (20260703, 20261201, 20261209, 20270239):
        print(f"seed {seed}: first eight documents {draws(seed)}")
    four_four = [s for s in range(20270101, 20270240)
                 if len(set(draws(s))) == 8 and sum(d <= 6 for d in draws(s)) == 4]
    print(f"seeds from 20270101 to 20270239 that draw eight different documents, four clean and four seeded: {four_four}")
    print(f"of those, without document 10: {[s for s in four_four if 10 not in draws(s)]}")


def tally() -> None:
    """The count of numerals per file that the report's table gives."""
    import re

    pat = re.compile(r"(?<![A-Za-z_\-/.])[+-]?\d[\d,]*(?:\.\d+)?(?:/\d+)?%?")

    def count(path: Path, lo: int | None = None, hi: int | None = None) -> int:
        lines = path.read_text().splitlines()
        if lo:
            lines = lines[lo - 1:hi]
        return len(pat.findall("\n".join(lines)))

    print(f"README.md lines 13 to 119: {count(REPO / 'README.md', 13, 119)}")
    total = 0
    for f in sorted((REPO / "predictions").glob("*.md")):
        n = count(f)
        total += n
        print(f"predictions/{f.name}: {n}")
    print(f"predictions/ in all: {total}")
    print(f"HANDOFF.md: {count(REPO / 'HANDOFF.md')}")
    note = REPO / "audits" / "no-decision-options-2026-12-28.md"
    print(f"{note.name}: {count(note) if note.exists() else 'not in this checkout; it is untracked in the main one'}")


if __name__ == "__main__":
    cmds = {"tally": tally, "pilot-seed": pilot_seed, "timeline": timeline, "no-decision": no_decision, "docs": docs, "skim-key": skim_key, "responses": responses,
            "no-decision-where": no_decision_where, "paired-rules": paired_rules, "manifests": manifests}
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        raise SystemExit("usage: numbers_audit_recount.py " + "|".join(cmds))
    cmds[sys.argv[1]]()
