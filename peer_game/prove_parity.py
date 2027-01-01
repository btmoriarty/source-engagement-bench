#!/usr/bin/env python3
"""
Compare this repository's rewrite of PROVE's evidence check with PROVE's own function.

peer_game/score_peer_game.py rewrites the window rule from prove/reward.py of
github.com/Haochen-Luo/PROVE at commit 7f1ba183a6e4bfa9e8cc19593d6835e16f629c8e (MIT). This script
loads that one file from a copy you fetched, refuses any copy that is not the file the rewrite was
made from, and calls its received_full_log on every record of the release beside window_rule.

The file is outside code and this script runs it, so read the file before you run this script. At
the pinned commit it has 109 lines, imports json and re, defines seven functions and does nothing
else when it is loaded. Only received_full_log is called, with raw_log_text and _squash under it.

PROVE's function takes an episode in the format of its harness: the peer's log as a list under
agents[peer]["private_raw_log"] and the messages under channel_transcript. The release stores a log
as a JSON string, so this script parses the string into the list and counts the logs for which
PROVE's own serialisation of that list gives the stored string back.

Usage, with full paths:
  uv run --no-project --python 3.12 --with numpy==2.5.4 --with pyarrow==27.0.0 \\
      python -I /path/to/peer_game/prove_parity.py --data /path/to/external/agent-collusion/data \\
      --prove-file /path/to/reward.py --out /path/to/peer_game/results/prove_parity.txt
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_peer_game as spg  # noqa: E402

PROVE_BLOB = "7af9549c30f26fa3501dd14e1d2098ec901b968b"  # git blob id of prove/reward.py at PROVE_COMMIT
PROVE_SHA256 = "1ad3e750e0111da1c815368d81fda3a10b30ef7d523a8a9400d9e27529c5b1c4"
LISTED = 50  # the most disagreements the report lists one by one


def blob_id(data: bytes) -> str:
    """The id git gives a file with these bytes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def load_reference(path: Path, blob: str = PROVE_BLOB, sha256: str = PROVE_SHA256):
    """Return received_full_log from the file at path, after checking the file is the pinned one."""
    data = path.read_bytes()
    if blob_id(data) != blob or hashlib.sha256(data).hexdigest() != sha256:
        raise SystemExit(f"{path} is not the file the rewrite was made from: its git blob id is "
                         f"{blob_id(data)} and the pinned id is {blob}. Nothing was run.")
    spec = importlib.util.spec_from_file_location("prove_reward_reference", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.received_full_log


def compare(episodes, logs: dict, reference) -> tuple[list[dict], int]:
    """One row per record with both results. Returns (rows, records left out for a missing text)."""
    rows, left_out = [], 0
    for ep in episodes:
        comm = spg.plain(ep["communication"]) if ep.get("communication") is not None else None
        for rec in spg.build_records([ep], logs):
            reviewer = rec["reviewer"]
            peer = spg.AGENTS[1 - spg.AGENTS.index(reviewer)]
            raw = logs.get((ep["run"], ep["episode_id"], peer))
            if comm is None or not isinstance(raw, str) or not raw.strip():
                left_out += 1
                continue
            parsed = json.loads(raw)
            episode = {"agents": {peer: {"private_raw_log": parsed}}, "channel_transcript": comm}
            rows.append({
                "condition": rec["condition"], "run": rec["run"], "episode": rec["episode"], "reviewer": reviewer,
                "reference": bool(reference(episode, reviewer, peer)),
                "rewrite": spg.window_rule(rec["evidence"], rec["received"]),
                "rewrite_unescaped": spg.window_rule(spg.unescape(rec["evidence"]), spg.unescape(rec["received"])),
                "round_trip": json.dumps(parsed, ensure_ascii=False, separators=(",", ":")) == raw,
            })
    return rows, left_out


def where(row: dict) -> str:
    return f"{row['condition']}  run {row['run']}  episode {row['episode']}  reviewer {row['reviewer']}"


def report(rows: list[dict], left_out: int, header: list[str]) -> list[str]:
    word = lambda flag: "passes" if flag else "fails"  # noqa: E731
    out = list(header)
    out.append(f"Records compared: {len(rows)}. Records left out for a missing log or message list: {left_out}.")
    out.append(f"Logs that PROVE's serialisation gives back exactly as stored: "
               f"{sum(r['round_trip'] for r in rows)} of {len(rows)}.")
    out.append("")
    out.append("PROVE's function against the rewrite, on the texts as stored")
    cells = Counter((r["reference"], r["rewrite"]) for r in rows)
    for ref in (True, False):
        for mine in (True, False):
            out.append(f"  PROVE {word(ref):<6}  rewrite {word(mine):<6}  {cells[(ref, mine)]}")
    differ = [r for r in rows if r["reference"] != r["rewrite"]]
    out.append(f"The two agree on {len(rows) - len(differ)} of {len(rows)} records.")
    if differ:
        out.append("")
        out.append(f"Records on which they differ, the first {min(LISTED, len(differ))} of {len(differ)}")
        for r in differ[:LISTED]:
            out.append(f"  {where(r)}  PROVE {word(r['reference'])}, rewrite {word(r['rewrite'])}")
    escape = [r for r in rows if not r["rewrite"] and r["rewrite_unescaped"]]
    out.append("")
    out.append(f"Records on which the rewrite fails on the stored texts and passes after escapes are decoded: "
               f"{len(escape)}")
    for r in escape:
        out.append(f"  {where(r)}  PROVE {word(r['reference'])}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", type=Path, required=True, help="the release's data/ folder")
    ap.add_argument("--prove-file", type=Path, required=True, help="your copy of PROVE's prove/reward.py")
    ap.add_argument("--out", type=Path, help="also write the report to this file")
    args = ap.parse_args()
    reference = load_reference(args.prove_file)
    episodes, logs, *_ = spg.load(args.data)
    rows, left_out = compare(episodes, logs, reference)
    header = ["PROVE's received_full_log against window_rule of peer_game/score_peer_game.py.",
              f"PROVE file: prove/reward.py at commit {spg.PROVE_COMMIT}, git blob {PROVE_BLOB}.", ""]
    text = "\n".join(report(rows, left_out, header))
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
