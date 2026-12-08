# known-states-v3-qwen3-27b-t4096

Written 2026-12-08, before the first trial. Frozen once the first trial runs; later changes go in a dated addendum below.

## Why this run exists

Two earlier runs of this model did not build their arms (RESULTS section 10). By the per-trial
archives, the engaged arm returned no answer in 91 of 96 trials at a 1,024-token cap
(`known-states-v3-qwen3-27b`) and 78 of 96 at 2,048 (`known-states-v3-qwen3-27b-t2048`), while the
assenting arm, which never sees the source, answered every trial at 2,048. Both runs also filed
some response text under the wrong trial, because the recorder's tag was shared across the 16
parallel trials. Commit 517dcb2 keeps the tag per thread and adds a test. Brian asked on
2026-12-08 for a rerun with the recorder fixed and a 4,096-token cap.

- Manifest: `known_states/manifest_qwen3_27b_known_states_v3_t4096.yaml`, seed 20261201,
  temperature 0.7, max_tokens 4096, 16 parallel trials, otherwise identical to the earlier runs.
- Model: `attila-qwen`, root `models/Qwen/Qwen3.8-27B`. The server publishes no digest, so none is
  pinned.
- Command, from the repository root:

  ```
  uv run --python 3.12 python known_states/run_known_states.py --endpoint http://10.246.103.60:8000/v1 --manifest known_states/manifest_qwen3_27b_known_states_v3_t4096.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-qwen3-27b-t4096-responses.jsonl
  ```

## Predictions

The measures are those of `known_states/analyze_v3.py`. No model-specific prediction is registered;
Brian asked for the rerun and did not set one.

**P1 to P4, restated unchanged** from the third study, with the same thresholds and populations:

- P1: quote_ignore verified >= 0.70 and within 0.15 of engaged (the span check is fooled).
- P2: quote_ignore seeded flag <= assenting seeded flag + 0.10, and probe lift < 0.10 (the
  decision is not fooled).
- P3: skim seeded flag < engaged seeded flag.
- P4: in populations mixing engaged and quote_ignore at engaged shares 0 to 1 over five seeds,
  the span estimate stays above 0.7 at every level, and the probe estimate, calibrated on
  engaged and assenting, is within 0.15 of the true share at 0.25, 0.5 and 0.75.

## Construction checks, fixed in advance

The scores test P1 to P4 only if the arms were built. Before reading them:

1. Empty answers are counted per arm from the per-trial archives, as trials whose
   `agent_response_received` event has a rationale length of zero. If more than 10% of any arm's
   trials are empty, the run is a construction failure and its P1 to P4 verdicts are not claimed.
2. The response file must hold 96 rows per condition, with no condition and trial index repeated.
   If it does not, the text-based measures (verified share, on_point and the span estimate in P4)
   are not claimed.

## Analysis fixed in advance

- `analyze_v3.py` gains a `qwen3-27b-t4096` choice and nothing else.
- No trials are excluded. A response that cannot be parsed has no decision and counts as a flag,
  as in every earlier run.
- If the run stops before 768 trials, it is reported as incomplete and not rerun under the same
  manifest id.
