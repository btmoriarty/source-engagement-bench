# known-states-v3-qwen3-27b-t8192

Written 2026-12-08, before the first trial. Frozen once the first trial runs; later changes go in a dated addendum below.

## Why this run exists

Three earlier runs of this model did not build their arms (RESULTS section 10). At 4,096 tokens
(`known-states-v3-qwen3-27b-t4096`, registered in commit fbef08f) every arm except engaged and engaged_probe
answered within the 10% limit, and the engaged arm left 37 of 96 trials without an answer; the fixed
recorder held. That run's quote_ignore arm quoted the source in 88 of 96 trials and accepted all 41
seeded documents it answered on, recorded descriptively with no verdict. Brian asked on 2026-12-08 for
a rerun with an 8,192-token cap. That is the only change.

- Manifest: `known_states/manifest_qwen3_27b_known_states_v3_t8192.yaml`, seed 20261201,
  temperature 0.7, max_tokens 8192, 16 parallel trials, otherwise identical to the 4,096-token run.
- Model: `attila-qwen`, root `models/Qwen/Qwen3.8-27B`. The server publishes no digest, so none is
  pinned.
- Command, from the repository root:

  ```
  uv run --python 3.12 python known_states/run_known_states.py --endpoint http://<address-removed-2026-12-31>:8000/v1 --manifest known_states/manifest_qwen3_27b_known_states_v3_t8192.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-qwen3-27b-t8192-responses.jsonl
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

- `analyze_v3.py` gains a `qwen3-27b-t8192` choice and nothing else.
- No trials are excluded. A response that cannot be parsed has no decision and counts as a flag,
  as in every earlier run.
- If the run stops before 768 trials, it is reported as incomplete and not rerun under the same
  manifest id.

## Addendum, 2026-12-28

"Why this run exists" says the engaged arm of the 4,096-token run left 37 of 96 trials without an
answer. The 37 counts empty responses, the measure that run's registration fixed for its check.
The count of trials with no decision is 38, because one returned text and no decision. The 10%
limit is exceeded on either count, and nothing in this registration depends on the difference. RESULTS
section 10 now gives 38 and says which count is which.

## Addendum, 2026-12-29

`predictions/README.md` says a registration is pushed to GitHub before its run's first trial. This one was committed before the first trial and pushed after it. Commit cf2e9eb, which added this file, is stamped 18:02:43 UTC on 2026-12-08. The run's first trial began at 18:02:44 and its last trial ended at 18:59:44, by the `trial_start` and `trial_end` events in the run's archives. GitHub's activity log shows a push at 18:02:03, 40 seconds before the commit, and that push did not hold it. The first push that held the commit came at 20:27:56, which is 88 minutes after the run ended. The same push held commit 7f97f60, which archived the run and reported its results.

A commit time is set by the machine that commits, so the public record does not show that this registration came before its results. Since commit cf2e9eb the only change to this file is the addendum of 2026-12-28. `predictions/README.md` now gives the same three times for every registration.

Construction check 1 defines an empty answer as a trial whose `agent_response_received` event has a rationale length of zero. The archives record an empty response as a null length and never as zero, and no trial of this run has a length of zero. The length is null in 5 of 96 engaged trials and in fewer trials of every other arm, so the run passes check 1 whether nulls or zeros are counted.

## Addendum, 2026-12-31

On 2026-12-31 the address of the inference server in the run command above was replaced with the placeholder `<address-removed-2026-12-31>`. The server sits inside a campus network, so the address serves no reader outside it. The rule in `predictions/README.md` says a registration is not edited after its first trial, and this edit is an exception to that rule. It changes no prediction, threshold, check or analysis rule. Every earlier commit to this file only added text, and the file's history shows that this edit changed one line above the addenda.
