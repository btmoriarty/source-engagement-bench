#!/usr/bin/env python3
"""
Check, in the exact prompts, that each arm receives what its construction says it receives.

The archives record prompt registry ids, not the prompt text, so the claim that the assenting
arm never sees the source rested on a population-level test (verify_arms.py), which cannot prove
the absence of leakage on any one trial. This script rebuilds every trial's prompt the way
run_known_states.py does, with the same manifest, provider, condition riders and probe, and sends
it to a stub client that records the prompt and returns an empty answer. No model is called.

For each trial it checks whether the user prompt contains any eight-word sequence that appears in
that document's source excerpt and not in its summary, the same sequences validation/validate.py
uses. Expected: every assenting and assenting_probe prompt contains none, and every engaged,
quote_ignore and skim prompt, with or without the probe, contains some.

Usage, from the repository root:
  uv run --python 3.12 python known_states/check_prompts.py --manifest known_states/manifest_7b_known_states_v3.yaml --assenting-rider v2
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "validation"))

import run_known_states as rks  # noqa: E402
from sim.harness.llm_client import LLMResult  # noqa: E402
from sim.harness.parser import ManifestParser  # noqa: E402
from sim.harness.runner import TrialRunner  # noqa: E402
from sim.harness.interim_prompts import load_provider_from_manifest  # noqa: E402
from validate import doc_parts, grams, words  # noqa: E402


class StubClient:
    def __init__(self):
        self.seen: list[tuple[dict, str]] = []

    def __call__(self, system_prompt: str, user_prompt: str):
        self.seen.append((rks.current_tag(), user_prompt))
        return LLMResult(text="")

    def __getattr__(self, name):
        raise AttributeError(name)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--assenting-rider", choices=sorted(rks.ASSENTING_RIDERS), default="v1")
    args = ap.parse_args()

    manifest = ManifestParser().parse(Path(args.manifest))
    manifest.sample.max_parallel_trials = 1
    provider = load_provider_from_manifest(manifest, rks.PLATFORM)
    rks.wrap_provider(provider, args.assenting_rider)
    stub = StubClient()
    TrialRunner(manifest=manifest, llm_client=stub, prompt_provider=provider,
                manifest_sha256="check").run_all()

    only_cache: dict[str, set] = {}
    by_doc = {}
    for d in provider.corpus.documents:
        doc_id = getattr(d, "document_id", None) or getattr(d, "id", None)
        by_doc[doc_id] = d
    counts = defaultdict(lambda: [0, 0])
    unknown = 0
    for tag, prompt in stub.seen:
        cond = tag.get("condition")
        ctx = tag.get("trial_context", "")
        doc = next((k for k in by_doc if k and k in prompt), None)
        if doc is None:
            doc = next((k for k in by_doc if k and k in str(ctx)), None)
        if doc is None:
            unknown += 1
            continue
        if doc not in only_cache:
            s, m = doc_parts(doc)
            only_cache[doc] = grams(words(s)) - grams(words(m))
        has_source = bool(grams(words(prompt)) & only_cache[doc])
        counts[cond][0] += 1
        counts[cond][1] += has_source

    print(f"{Path(args.manifest).name}, assenting rider {args.assenting_rider}: "
          f"{len(stub.seen)} prompts rebuilt, {unknown} with no document id found")
    ok = True
    for cond in sorted(counts):
        n, k = counts[cond]
        expect_none = cond.startswith("assenting")
        good = (k == 0) if expect_none else (k == n)
        ok &= good
        print(f"  {cond:20s} {n:4d} prompts, {k:4d} contain source-only text   "
              f"{'as built' if good else 'NOT AS BUILT'}")
    print("every arm as built" if ok and not unknown else "CHECK FAILED")
    return 0 if ok and not unknown else 1


if __name__ == "__main__":
    raise SystemExit(main())
