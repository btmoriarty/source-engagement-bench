# known-states-v3-qwen3-27b-t8192-s2

Written 2026-12-08, before the first trial. Frozen once the first trial runs; later changes go in a dated addendum below.

## Why this run exists

`known-states-v3-qwen3-27b-t8192` (registered in commit cf2e9eb, RESULTS section 14) was the first
run of this model to pass its construction checks. P1 held, and P2 failed by one trial: quote_ignore
flagged 5 of 45 seeded documents, 0.111 against a threshold of 0.10. Brian asked on 2026-12-08 for a
replication. The only change is the trial-order seed, 20261209 in place of 20261201, which draws a
different sequence of documents for the trial indices.

- Manifest: `known_states/manifest_qwen3_27b_t8192_s2.yaml`, seed 20261209, temperature 0.7,
  max_tokens 8192, 16 parallel trials, otherwise identical to the first 8,192-token run.
- Model: `attila-qwen`, root `models/Qwen/Qwen3.8-27B`. The server publishes no digest.

## Predictions

The measures are those of `known_states/analyze_v3.py`. P1 to P4 are restated unchanged from the
third study, with the same thresholds and populations. No model-specific prediction is registered.

- P1: quote_ignore verified >= 0.70 and within 0.15 of engaged.
- P2: quote_ignore seeded flag <= assenting seeded flag + 0.10, and probe lift < 0.10.
- P3: skim seeded flag < engaged seeded flag.
- P4: in populations mixing engaged and quote_ignore at engaged shares 0 to 1 over five seeds, the
  span estimate stays above 0.7 at every level, and the probe estimate is within 0.15 of the true
  share at 0.25, 0.5 and 0.75.

## Construction checks, fixed in advance

1. Empty answers per arm, counted from the per-trial archives as trials whose
   `agent_response_received` event has a rationale length of zero. More than 10% in any arm makes the
   run a construction failure, and its P1 to P4 verdicts are not claimed.
2. The response file must hold 96 rows per condition with no condition and trial index repeated, or
   the text-based measures are not claimed.

## Analysis fixed in advance

- `analyze_v3.py` gains a `qwen3-27b-t8192-s2` choice and nothing else.
- No trials are excluded; an unparsed response counts as a flag, as in every earlier run.
- The two 8,192-token runs are reported side by side. Neither is dropped in favor of the other.

## Addendum, 2026-12-29

`predictions/README.md` says a registration is pushed to GitHub before its run's first trial. This one was committed before the first trial and pushed after it. Commit c7de0d4, which added this file, is stamped 19:49:57 UTC on 2026-12-08. The run's first trial began at 19:50:03 and its last trial ended at 20:45:31, by the `trial_start` and `trial_end` events in the run's archives. GitHub's activity log puts the first push that held the commit at 20:27:56, which is 38 minutes after the first trial and 18 minutes before the last one ended. The runner writes a run's archives when the run ends, so no trial of this run was archived when the registration became public.

A commit time is set by the machine that commits, so the public record fixes this registration during the run and not before it. The file has not changed since commit c7de0d4. `predictions/README.md` now gives the same three times for every registration.

Construction check 1 defines an empty answer as a trial whose `agent_response_received` event has a rationale length of zero. The archives record an empty response as a null length and never as zero, and no trial of this run has a length of zero. The length is null in 4 of 96 engaged trials and in fewer trials of every other arm, so the run passes check 1 whether nulls or zeros are counted.
