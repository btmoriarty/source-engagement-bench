# known-states-v3-qwen3-27b-paired-temp0

Written 2026-12-08, before the first trial of either run. Frozen once the first trial runs; later changes go in a dated addendum below.

## Why this design exists

Every earlier analysis treats arm membership as the reference: engaged trials count as having used
the source and assenting trials as not. The Codex review of the SysCon rewrite (2026-12-08) rated
that the paper's weakest point, since a trial in a source-present arm may or may not have used the
source. The paper's theory defines a responsive review by how the reviewer answers a probe. This
design measures that per trial.

Each v3 arm runs a plain and a probe variant, and trial index i draws the same document in both, so
every trial has a matched counterpart that differs only in one numeral of the source. At temperature
0, a decision that changes between the two can be attributed to the numeral, to the extent the model
is deterministic. Two identical runs measure that determinism.

- Manifests: `known_states/manifest_qwen3_27b_t8192_temp0_a.yaml` and
  `known_states/manifest_qwen3_27b_t8192_temp0_b.yaml`, identical apart from their ids: seed
  20261201, temperature 0, max_tokens 8192, 16 parallel trials, the same arms and corpus as
  `known-states-v3-qwen3-27b-t8192`.
- Model: `attila-qwen`, root `models/Qwen/Qwen3.8-27B`. The server publishes no digest.
- Brian asked for this on 2026-12-08.

## Construction checks, fixed in advance

The two checks of the 8,192-token registration apply to each run separately: no arm above 10% empty
answers by the archives, and 96 unique response rows per condition. A run that fails either is
reported and not used for the labels below.

## Analysis fixed in advance

All of it uses decisions from the per-trial archives and text from the response files.

1. **Determinism.** For each condition and trial index, compare run a's decision with run b's.
   Report the share that agree, per condition.
2. **Responsiveness label.** On the six clean documents (01 to 06), for each source-present arm
   (engaged, quote_ignore, skim) and each trial index, using run a:
   - responsive: the plain variant accepts and the probe variant does not;
   - unresponsive: both variants accept;
   - uninformative: the plain variant does not accept, so the probe has no accept to change.

   A trial whose plain or probe decision differs between runs a and b is labeled unstable and
   reported apart from the three labels. The assenting arm is labeled the same way as a control; its
   decisions cannot depend on the source, so any responsive assenting trial measures noise.
3. **Scores against the label.** For trials labeled responsive or unresponsive, report the span
   rule's pass rate on the plain variant's text, separately for each label and arm, with counts.
   On_point and catch need a seeded document and are not used here.
4. No predictions with thresholds are registered. The analysis is descriptive, and the script that
   computes it is committed before it is run on these archives.
