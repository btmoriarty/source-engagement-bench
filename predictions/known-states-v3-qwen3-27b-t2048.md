# known-states-v3-qwen3-27b-t2048

Written 2026-12-08, before the first trial. Frozen once the first trial runs; later changes go in a dated addendum below.

## Why this run exists

The first run of this model, `known-states-v3-qwen3-27b` (registered in commit 94bce85, archived in
commit 4c96bc1), did not build its arms. Most responses carried no answer text, 78 of 81 engaged
among them, the engaged arm abstained in 0.948 of trials, and no engaged trial passed the span
check. Its manifest capped responses at 1,024 tokens, which a reasoning model can spend before it
answers; gpt-oss:20b needed 2,048 for the same reason. Brian asked on 2026-12-08 for a rerun with a
2,048-token cap. That is the only change.

- Manifest: `known_states/manifest_qwen3_27b_known_states_v3_t2048.yaml`, seed 20261201,
  temperature 0.7, max_tokens 2048, 16 parallel trials, otherwise identical to the first run.
- Model: `attila-qwen`, root `models/Qwen/Qwen3.8-27B`. The server publishes no digest, so none is
  pinned.
- Command, from the repository root:

  ```
  uv run --python 3.12 python known_states/run_known_states.py --endpoint http://<address-removed-2026-12-31>:8000/v1 --manifest known_states/manifest_qwen3_27b_known_states_v3_t2048.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-qwen3-27b-t2048-responses.jsonl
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

## Construction check, fixed in advance

The scores test P1 to P4 only if the arms were built. Before reading them, the archive is checked
for responses without answer text per arm. If more than 10% of any arm's responses are empty, the
run is reported as a construction failure, as the first run was, and its P1 to P4 verdicts are not
claimed.

## Analysis fixed in advance

- `analyze_v3.py` gains a `qwen3-27b-t2048` choice and nothing else.
- No trials are excluded. A response that cannot be parsed has no decision and counts as a flag,
  as in every earlier run.
- If the run stops before 768 trials, it is reported as incomplete and not rerun under the same
  manifest id.

## Addendum, 2026-12-29

`predictions/README.md` says a registration is pushed to GitHub before its run's first trial. This one was committed before the first trial and pushed after it. Commit 1552c01, which added this file, is stamped 15:40:50 UTC on 2026-12-08. The run's first trial began at 15:40:56 and its last trial ended at 16:18:42, by the `trial_start` and `trial_end` events in the run's archives. GitHub's activity log puts the first push that held the commit at 16:54:50, which is 36 minutes after the run ended. The same push held commit 09f8a59, which archived the run and reported its results.

A commit time is set by the machine that commits, so the public record does not show that this registration came before its results. The file has not changed since commit 1552c01. `predictions/README.md` now gives the same three times for every registration.

## Addendum, 2026-12-31

On 2026-12-31 the address of the inference server in the run command above was replaced with the placeholder `<address-removed-2026-12-31>`. The server sits inside a campus network, so the address serves no reader outside it. The rule in `predictions/README.md` says a registration is not edited after its first trial, and this edit is an exception to that rule. It changes no prediction, threshold, check or analysis rule. Every earlier commit to this file only added text, and the file's history shows that this edit changed one line above the addenda.
