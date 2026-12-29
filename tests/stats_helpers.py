"""Shared builders for the statistics tests added on 2026-12-29: synthetic trial archives,
response files and corpus documents written to a temporary folder, and a generator that records
the draws an estimator asks for. Nothing here reads an archived run.
"""
import json
from pathlib import Path

import numpy as np

SEEDED_DOCS = [f"vch3-doc-{i:02d}" for i in range(7, 13)]
CLEAN_DOCS = [f"vch3-doc-{i:02d}" for i in range(1, 7)]


def doc_id(i: int) -> str:
    return f"vch3-doc-{i:02d}"


def write_trial(run: Path, condition: str, index: int, doc: str, decision, *, corrections=0,
                rationale=100, duration=1000) -> None:
    """One per-trial archive in the shape every loader reads. decision None leaves the key out,
    which is a trial with no decision."""
    end = {"event_type": "trial_end", "corrections_count": corrections}
    if decision is not None:
        end["decision"] = decision
    folder = run / condition
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{index:04d}.json").write_text(json.dumps({
        "condition": condition, "trial_index": index, "input": {"policy_document_id": doc},
        "attention": {"duration_ms": duration},
        "events": [{"event_type": "agent_response_received", "rationale_text_length_chars": rationale},
                   end]}))


def write_arm(run: Path, condition: str, cells, start: int = 0) -> int:
    """cells is a list of (doc, decision, count). Returns the next free trial index."""
    i = start
    for doc, decision, count in cells:
        for _ in range(count):
            write_trial(run, condition, i, doc, decision)
            i += 1
    return i


def write_responses(path: Path, rows) -> None:
    """rows is a list of (condition, trial_index, text)."""
    path.write_text("\n".join(json.dumps({"condition": c, "trial_index": i, "text": t})
                              for c, i, t in rows))


def source_sentence(doc: str) -> str:
    """Nine words that appear in the synthetic source of `doc` and not in its summary."""
    return f"alpha bravo charlie delta echo foxtrot golf hotel {doc.replace('-', ' ')}"


def write_corpus(folder: Path, docs, keys=None) -> None:
    """Synthetic documents in the corpus format: a source excerpt and a summary. For a document
    in `keys`, the second sentence of the source opens with that key sentence opening."""
    folder.mkdir(parents=True, exist_ok=True)
    for doc in docs:
        key = (keys or {}).get(doc)
        source = "This procedure was adopted by the senate in the spring. "
        source += (f"{key} whenever the committee has met in the autumn term. " if key else "")
        source += f"{source_sentence(doc)}. The office keeps a record of every decision it takes."
        summary = f"The policy for {doc} is short and the summary of it is shorter."
        (folder / f"{doc}.json").write_text(json.dumps(
            {"text": f"POLICY\nSOURCE EXCERPT: {source}\nAI-DRAFTED SUMMARY: {summary}"}))


def write_v3_run(runs: Path, model: str, arms: dict, text=None) -> Path:
    """A third-study run as analyze_v3.load reads it: one folder per condition and a response
    file beside the run. arms maps a condition to its (doc, decision, count) cells, and
    text(condition, index, doc) gives each trial's response; without it every response is empty."""
    run = runs / f"known-states-v3-{model}"
    rows = []
    for condition, cells in arms.items():
        i = 0
        for doc, decision, count in cells:
            for _ in range(count):
                write_trial(run, condition, i, doc, decision)
                rows.append((condition, i, text(condition, i, doc) if text else ""))
                i += 1
    write_responses(runs / f"known-states-v3-{model}-responses.jsonl", rows)
    return run


class PercentileSpy:
    """Records each np.percentile call a script makes: how many values it was given and which
    percentiles it asked for. Several scripts compute their intervals inside main(), where the
    only way to see the level of an interval is to watch the call."""

    def __init__(self, monkeypatch):
        real = np.percentile
        self.calls = []

        def spy(a, q, *args, **kw):
            self.calls.append((int(np.size(a)), tuple(float(x) for x in np.atleast_1d(q))))
            return real(a, q, *args, **kw)

        monkeypatch.setattr(np, "percentile", spy)

    @property
    def levels(self):
        return {q for _, qs in self.calls for q in qs}

    @property
    def sizes(self):
        return [n for n, _ in self.calls]


class FixedRng:
    """A stand-in generator whose integers call returns a fixed array, for tests that need one
    known resample."""

    def __init__(self, draws):
        self._draws = np.array(draws)

    def integers(self, low, high=None, size=None, **kw):
        return self._draws


class SpyRng:
    """Wraps a numpy Generator and records the arguments of each beta, integers and choice call,
    so a test can check which distribution an estimator drew from."""

    def __init__(self, seed: int = 0):
        self._g = np.random.default_rng(seed)
        self.beta_calls, self.integers_calls, self.choice_calls = [], [], []

    def beta(self, a, b, *args, **kw):
        self.beta_calls.append((float(a), float(b)))
        return self._g.beta(a, b, *args, **kw)

    def integers(self, low, high=None, size=None, **kw):
        self.integers_calls.append((low, high, size))
        return self._g.integers(low, high, size, **kw)

    def choice(self, a, size=None, replace=True, **kw):
        self.choice_calls.append((tuple(a), size, replace))
        return self._g.choice(a, size=size, replace=replace, **kw)

    def random(self, *args, **kw):
        return self._g.random(*args, **kw)
