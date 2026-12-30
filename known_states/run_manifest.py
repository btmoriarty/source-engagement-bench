#!/usr/bin/env python3
"""
A provenance manifest for one v3 run: what produced the archived numbers.

The repository already has run manifests, the YAML files that declare a run's
model, prompts and seeds before it starts. This is the other half, written after
the run: the hashes of the inputs, the code and the outputs, so a reader can
check that the archived analysis is the one those trials and those scripts
produce. README's own limits say that before the third study only ollama tags
were recorded, so a rerun might use different weights. A manifest closes the
same gap for the code and the outputs.

It records, per run:

  settings   the run's YAML manifest, with its sha256
  weights    the recorded weight digest, when the run has a digest file
  trials     the response file's sha256 and line count, and the trial
             directories' file count
  code       the sha256 of the eight files in CODE: the four scripts that
             write the outputs below, the library they share, the trial
             reader, the trial runner and the verdict library
  outputs    the sha256 of the run's analysis, splice, instrument and
             interval texts; outputs that later scripts write from the same
             trials (key_splice.py, probe_lift_estimator.py,
             transfer_splits.py, criteria_power.py and
             no_decision_sensitivity.py) are not listed
  tools      the Python and numpy versions in the interpreter that ran this
  commit     the repository's HEAD when the manifest was written, and whether
             the tree was clean

`tools` and `commit` are recorded and not compared, because they describe the
machine that wrote the manifest rather than what the numbers were made from.
Without that, a second machine verifying the same archive reports every
manifest as moved while every analysis reproduces, which is what happened on
2026-12-03.

Two subcommands:

  write   emit the manifest for one model to known_states/runs/<run>-manifest.json
  check   recompute every hash and report the ones that moved

`check` is what belongs in CI: it fails when an output no longer matches the
code and trials recorded beside it. It does not rerun the analysis, which
tests/check_outputs.sh already does; it is the cheaper check that answers a
different question, whether anything moved at all.

Usage, from the repository root:
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/run_manifest.py write --model 7b
  uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/run_manifest.py check --model 7b
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "known_states" / "runs"

# the four scripts that write a run's analysis, splice, instrument and interval
# outputs, the library they share, the trial reader (added 2026-12-30, when the
# scripts began to read through it), the trial runner and the verdict library;
# later scripts that read the same trials are not listed here
CODE = (
    "known_states/analyze_v3.py",
    "known_states/splice_test.py",
    "known_states/score_instruments.py",
    "known_states/intervals_v3.py",
    "known_states/run_known_states.py",
    "validation/validate.py",
    "lib/trial_loader.py",
    "lib/verdicts.py",
)

OUTPUTS = ("analysis", "splice", "instruments", "intervals")
sys.path.insert(0, str(REPO / "lib"))
from trial_loader import V3_MODELS  # noqa: E402

MANIFEST_YAML = {m: f"known_states/manifest_{m}_known_states_v3.yaml" for m in V3_MODELS}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def entry(path: Path) -> dict:
    """A file's hash and size, or a note that it is absent. An absent file is
    recorded rather than skipped, so a later run cannot quietly add one."""
    if not path.exists():
        return {"present": False}
    return {"present": True, "sha256": sha256(path), "bytes": path.stat().st_size}


def git(*args: str) -> str:
    try:
        out = subprocess.run(("git", "-C", str(REPO)) + args, capture_output=True, text=True,
                             timeout=30)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def build(model: str, runs: Path) -> dict:
    base = f"known-states-v3-{model}"
    responses = runs / f"{base}-responses.jsonl"
    trials = runs / base
    digest = runs / f"{base}-digest.txt"
    shared = runs / "known-states-v3-digests.txt"

    man: dict = {"manifest": 1, "run": base, "model": model}

    yaml_rel = MANIFEST_YAML[model]
    man["settings"] = {"path": yaml_rel, **entry(REPO / yaml_rel)}

    # the per-model digest file when the run has one, else the shared file the
    # 7B and the 14B were recorded in
    src = digest if digest.exists() else shared
    rec = {"path": str(src.relative_to(REPO)), **entry(src)}
    if src.exists():
        lines = [ln for ln in src.read_text().splitlines() if ln.strip()]
        rec["lines"] = lines if src is digest else [ln for ln in lines if model in ln]
    man["weights"] = rec

    man["trials"] = {
        "responses": {"path": str(responses.relative_to(REPO)), **entry(responses)},
        "lines": sum(1 for _ in responses.open()) if responses.exists() else None,
        "files": sum(1 for _ in trials.glob("*/*.json")) if trials.is_dir() else None,
    }

    man["code"] = {rel: entry(REPO / rel) for rel in CODE}
    man["outputs"] = {
        name: {"path": f"known_states/runs/{base}-{name}.txt",
               **entry(runs / f"{base}-{name}.txt")}
        for name in OUTPUTS
    }
    man["tools"] = {"python": sys.version.split()[0]}
    try:
        import numpy
        man["tools"]["numpy"] = numpy.__version__
    except ImportError:
        man["tools"]["numpy"] = None
    man["commit"] = {"head": git("rev-parse", "HEAD"),
                     "clean": git("status", "--porcelain") == ""}
    return man


# recorded, but not compared: these say which machine wrote the manifest, not
# what the numbers were made from, and a second machine verifying the same
# archive will differ on both. Found on 2026-12-03, when the suite ran on
# another host and every analysis reproduced while every manifest "moved".
INFORMATIONAL = ("commit", "tools")


def differences(old: dict, new: dict, path: str = "") -> list[str]:
    """Every hash or count that moved, skipping the blocks in INFORMATIONAL."""
    out = []
    for k in sorted(set(old) | set(new)):
        if not path and k in INFORMATIONAL:
            continue
        here = f"{path}.{k}" if path else k
        a, b = old.get(k, "<absent>"), new.get(k, "<absent>")
        if isinstance(a, dict) and isinstance(b, dict):
            out += differences(a, b, here)
        elif a != b:
            out.append(f"{here}: {a} -> {b}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("write", "check"):
        s = sub.add_parser(name)
        s.add_argument("--model", choices=tuple(MANIFEST_YAML), required=True)
        s.add_argument("--runs", type=Path, default=RUNS)
    args = ap.parse_args()

    out = args.runs / f"known-states-v3-{args.model}-manifest.json"
    new = build(args.model, args.runs)

    if args.cmd == "write":
        out.write_text(json.dumps(new, indent=2, sort_keys=True) + "\n")
        print(f"wrote {out.relative_to(REPO)}")
        return 0

    if not out.exists():
        print(f"no manifest at {out.relative_to(REPO)}; run write first")
        return 2
    diffs = differences(json.loads(out.read_text()), new)
    if not diffs:
        print(f"known-states-v3-{args.model}: manifest matches")
        return 0
    print(f"known-states-v3-{args.model}: {len(diffs)} changed")
    for d in diffs:
        print(f"  {d}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
