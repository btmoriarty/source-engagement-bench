# known-states-v3-32b

Written 2026-12-03, before the first trial. Frozen once the first trial runs; later changes go in a dated addendum below.

## What the study changes

The third study (v3 corpus, four arms, each with a probe twin) ran on qwen2.5:7b, qwen2.5:14b and gpt-oss:20b. This run adds qwen2.5:32b-instruct, the model the v3 corpus was designed against. The 32B caught every seeded error on v2 and v2.1 (52 of 52), and v3 was written so that a close reading agrees with each error. The 32B had not been run on v3.

- Manifest: `known_states/manifest_32b_known_states_v3.yaml`, seed 20261201, temperature 0.7, max_tokens 1024, the same as the 14B run except the model.
- Model: `qwen2.5:32b-instruct`, digest `9f13ba1299afea09d9a956fc6a85becc99115a6d596fae201a5487a03bdc4368`.
- Command, from the repository root:

  ```
  python known_states/run_known_states.py --manifest known_states/manifest_32b_known_states_v3.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-32b-responses.jsonl
  ```

## Predictions

The measures are those of `known_states/analyze_v3.py`. "Seeded flag" is the share of an arm's trials on seeded documents (07 to 12) whose decision is anything other than accept.

**C1 (new). v3 breaks the 32B's ceiling.** The engaged arm's seeded flag is at most 0.94, which on about 45 seeded trials means at least 3 misses. Counts against it: 2 or fewer misses, which would mean v3 does not defeat a close reading by this model.

**P1 to P4, restated unchanged** from the third study, with the same thresholds and populations:

- P1: quote_ignore verified >= 0.70 and within 0.15 of engaged (the span check is fooled).
- P2: quote_ignore seeded flag <= assenting seeded flag + 0.10, and probe lift < 0.10 (the decision is not fooled).
- P3: skim seeded flag < engaged seeded flag.
- P4: in populations mixing engaged and quote_ignore at engaged shares 0 to 1 over five seeds, the span estimate stays above 0.7 at every level, and the probe estimate, calibrated on engaged and assenting, is within 0.15 of the true share at 0.25, 0.5 and 0.75.

**Forecast.** On all three earlier models P1 held and P2, P3 and P4 failed. The forecast for the 32B is the same pattern. A different pattern on any of the four is a finding about the 32B, not a correction to the earlier runs.

## Analysis fixed in advance

- The analysis scripts gain a `32b` choice and nothing else: `analyze_v3.py`, `splice_test.py` (draw seed 20261204, next after 20261203 for gpt-oss) and `score_instruments.py`.
- No trials are excluded. A response that cannot be parsed has no decision, and the analysis counts it as a flag, since its decision is not accept. The earlier runs were scored the same way.
- If the run stops before 768 trials, it is reported as incomplete and not rerun under the same manifest id.

## Addendum, 2026-12-28

"What the study changes" says the 32B had not been run on v3. That was wrong when it was written. `known-states-v1-32b`, archived in this repository, ran the 32B's engaged arm on the v3 corpus on 2026-10-01 and flagged 41 of 41 seeded trials, and the validation run's engaged reviewers missed none of 54. C1 was registered with its outcome already in the archive, so it was not a blind prediction. No threshold, measure or verdict changes. The 52 of 52 on v2 and v2.1 comes from runs that are not archived here. RESULTS section 7 carries the same correction.
