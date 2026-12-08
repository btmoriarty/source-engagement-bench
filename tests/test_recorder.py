"""The response recorder must tag each response with its own trial when trials run in parallel.

Until 2026-12-08 the tag was one module-level dict, so with 16 parallel trials a response could be
filed under whichever trial was built last (RESULTS section 10). These tests need no model.
"""
import json
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import run_known_states as rks


class _Result:
    def __init__(self, text):
        self.text = text


def _slow_echo(system_prompt, user_prompt):
    time.sleep(random.uniform(0.0, 0.02))
    return _Result(user_prompt)


def _trial(client, condition, index):
    # As TrialRunner does: build the trial, then call the model, in one worker thread.
    rks.set_current_tag(condition=condition, trial_index=index, trial_context="ctx")
    time.sleep(random.uniform(0.0, 0.01))
    client("system", f"{condition}:{index}")


def test_parallel_trials_keep_their_own_tags(tmp_path):
    path = tmp_path / "responses.jsonl"
    client = rks.RecordingClient(_slow_echo, str(path))
    jobs = [(c, i) for c in ("engaged", "skim_probe") for i in range(96)]
    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda job: _trial(client, *job), jobs))
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(rows) == len(jobs)
    for r in rows:
        assert r["text"] == f"{r['condition']}:{r['trial_index']}"
    assert sum(r["condition"] == "engaged" for r in rows) == 96


def test_tag_is_per_thread():
    rks.set_current_tag(condition="main", trial_index=0)
    seen = {}

    def other():
        seen["before"] = rks.current_tag()
        rks.set_current_tag(condition="worker", trial_index=1)
        seen["after"] = rks.current_tag()

    t = threading.Thread(target=other)
    t.start()
    t.join()
    assert seen["before"] == {}
    assert seen["after"]["condition"] == "worker"
    assert rks.current_tag()["condition"] == "main"
