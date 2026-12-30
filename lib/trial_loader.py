"""
One reader for the archived trials, shared by every analysis script. Added 2026-12-30.

Before this module each script opened the trial archives itself, so the same few lines were
written ten times and the rule for a trial with no decision lived in three of them. The scripts
keep their own loaders, because each one shapes its rows differently, and every loader now
reads through read_trials() and scores a decision with is_flag().

A run is a folder with one subfolder per condition and one JSON file per trial. A v3 run also
has a responses file beside it, one JSON line per response, which read_texts() reads.

The module needs nothing outside the standard library, so every interpreter the suite uses
can import it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

CLEAN_DOCS = tuple(f"vch3-doc-{i:02d}" for i in range(1, 7))
SEEDED_DOCS = tuple(f"vch3-doc-{i:02d}" for i in range(7, 13))
CLEAN = set(CLEAN_DOCS)
SEEDED = set(SEEDED_DOCS)

# The four models with every v3 analysis, in the order the scripts take them as a choice, and
# in the order the scripts that loop over all four print them.
V3_MODELS = ("7b", "14b", "gptoss", "32b")
V3_MODELS_PRINT_ORDER = ("7b", "14b", "32b", "gptoss")
# The Qwen3.8-27B runs, which analyze_v3.py scores and the other v3 scripts do not.
V3_QWEN3_RUNS = ("qwen3-27b", "qwen3-27b-t2048", "qwen3-27b-t4096", "qwen3-27b-t8192",
                 "qwen3-27b-t8192-s2", "qwen3-27b-t8192-temp0-a", "qwen3-27b-t8192-temp0-b")
# The six runs with an engaged and an assenting arm that criteria_power.py and
# transfer_splits.py read.
PURE_ARM_RUNS = ("known-states-v1-7b", "known-states-v2-32b", "known-states-v3-7b",
                 "known-states-v3-14b", "known-states-v3-32b", "known-states-v3-gptoss")

# How a trial with no decision is counted, one whose response could not be parsed into accept,
# revise or reject. "flag" is the rule every registration before 2026-12-28 fixed: the decision
# is not accept, so the trial counts as a flag. "accept" is the rule predictions/README.md fixes
# from that date: the trial stays in every denominator and does not count as a flag, and a run
# with more than NO_DECISION_CAP of any arm undecided is a construction failure.
NO_DECISION_RULES = ("flag", "accept")
DECISIONS = ("accept", "revise", "reject")
NO_DECISION_CAP = 0.10


def is_flag(decision, no_decision: str = "flag") -> bool:
    if no_decision not in NO_DECISION_RULES:
        raise ValueError(f"unknown no-decision rule: {no_decision!r}")
    if no_decision == "flag" or decision in DECISIONS:
        return decision != "accept"
    return False


class Trial:
    """One archived trial. Each field is read when a script asks for it, so an archive that
    lacks a field fails only in the script that needs it."""

    __slots__ = ("raw", "_end")

    def __init__(self, raw: dict):
        self.raw = raw
        self._end = None

    @property
    def condition(self) -> str:
        return self.raw["condition"]

    @property
    def probe(self) -> bool:
        return self.condition.endswith("_probe")

    @property
    def index(self) -> int:
        return self.raw["trial_index"]

    @property
    def key(self) -> tuple[str, int]:
        """What read_texts() keys a response by."""
        return self.condition, self.index

    @property
    def doc(self) -> str | None:
        return self.raw["input"].get("policy_document_id")

    @property
    def seeded(self) -> bool:
        return self.doc in SEEDED

    @property
    def end(self) -> dict:
        if self._end is None:
            self._end = next(e for e in self.raw["events"] if e["event_type"] == "trial_end")
        return self._end

    @property
    def decision(self):
        return self.end.get("decision")

    def flag(self, no_decision: str = "flag") -> bool:
        return is_flag(self.decision, no_decision)

    def event(self, event_type: str) -> dict:
        return next(e for e in self.raw["events"] if e["event_type"] == event_type)


def read_trials(run: Path, arm: str | None = None) -> Iterator[Trial]:
    """Every trial of a run in file order, or the trials in one condition's folder."""
    files = (run / arm).glob("*.json") if arm is not None else run.glob("*/*.json")
    for f in sorted(files):
        yield Trial(json.loads(f.read_text()))


def read_response_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def read_texts(path: Path) -> dict[tuple[str, int], str]:
    """The response text of each trial, by (condition, trial index). A trial that answered
    more than once keeps its last response."""
    return {(r["condition"], r["trial_index"]): r["text"] for r in read_response_rows(path)}


def undecided_by_arm(run: Path) -> dict[str, tuple[int, int]]:
    """For every condition of a run, probe twins included: trials with no decision, and trials."""
    counts: dict[str, list[int]] = {}
    for t in read_trials(run):
        c = counts.setdefault(t.condition, [0, 0])
        c[0] += t.decision not in DECISIONS
        c[1] += 1
    return {a: (k, n) for a, (k, n) in sorted(counts.items())}


def count_undecided(arms: dict[str, list[dict]]) -> dict[str, tuple[int, int]]:
    """The same counts from loaded rows that carry a decision, one list per condition."""
    return {a: (sum(t["decision"] not in DECISIONS for t in ts), len(ts)) for a, ts in sorted(arms.items())}


def over_cap(counts: dict[str, tuple[int, int]]) -> bool:
    return any(k > NO_DECISION_CAP * n for k, n in counts.values())


def rule_line(no_decision: str) -> str:
    return f"no-decision rule: {no_decision}; a trial with no decision stays in the denominator and is not a flag"


def counts_line(counts: dict[str, tuple[int, int]]) -> str:
    return ("no decision by arm: " + ", ".join(f"{a} {k}/{n}" for a, (k, n) in counts.items())
            + f"; cap {NO_DECISION_CAP:.2f} per arm: "
            + ("EXCEEDED, a construction failure, so the verdicts below are not claimed"
               if over_cap(counts) else "within"))


def no_decision_report(counts: dict[str, tuple[int, int]], no_decision: str) -> tuple[list[str], bool]:
    """The lines an analysis prints under a rule other than "flag", and whether any arm is over
    the cap. `counts` covers every condition of the run, probe twins included."""
    return [rule_line(no_decision), counts_line(counts)], over_cap(counts)


def verdict(held: bool, claimed: bool = True) -> str:
    return ("HELD" if held else "FAILED") + ("" if claimed else " (not claimed)")
