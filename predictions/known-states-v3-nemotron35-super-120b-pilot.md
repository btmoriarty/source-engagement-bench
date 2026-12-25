# known-states-v3-nemotron35-super-120b-pilot

Written 2026-12-25, before the first trial of this run. Frozen once the first trial runs; later changes go in a dated addendum below.

## Why this pilot exists

Nemotron 3.5 Super VL 120B is the fourth large reviewer for the Expanse runs, after Qwen2.5-72B-Instruct, Llama-3.3-70B-Instruct and gpt-oss-120b. It adds a model from a maker the benchmark has not tested. Its full run uses GPU-hours recovered from the other runs, so it happens only if enough are left. The pilot tests the setup. It claims no verdict on P1 to P4, and its trials are never pooled with a later run.

## What was already known

These predictions are not blind. On 2026-12-24 the model was screened privately on NVIDIA's hosted API, with the same eight documents, seed, prompts and temperature and a token limit of 16,384. It passed all seven checks below. Its longest reply used 5,206 tokens, reasoning included, and three of the 64 used more than 4,096. The screen chose the model and set the token limit here.

The screen's responses are not in this repository, because the API's trial terms do not allow generated content to be distributed. The hosted version could not be pinned, and the API reported a model name without the "VL", so it may not have been the published weights. This pilot tests the published weights.

## What the pilot changes

- Manifest: `known_states/manifest_nemotron35_super_120b_pilot.yaml`.
- Arms, prompts, corpus and temperature (0.7) are those of the earlier v3 runs, with the assenting instruction v2. The model card recommends temperature 1.0 and top_p 0.95 for text. The benchmark's settings are kept so that the models can be compared.
- Trials: 8 per condition over 8 conditions, 64 in all, one at a time.
- Seed: 20270239, as for the other two pilots, which draws the same eight documents. The reasons for it are in `predictions/known-states-v3-70b-pilot.md`.
- Token limit: 8192, which the reasoning and the answer share.
- Reasoning is on, the model's default.
- Weights: `nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4` at revision `ae1368329b1fc76b71534c5d04b87b35d9cc6e15`, about 75 GB. This is NVIDIA's quantized release, which its card lists for two H100s.
- Serving: vLLM 0.32.0 on two H100s, following the card's recipe for that hardware, with four differences. The revision is pinned, the served name is the manifest's model name, speculative decoding is off, and the video and tool-calling options are left out. The recipe's `--reasoning-parser nemotron_v3` must stay. Without it the reasoning can arrive inside the reply, and R6 and R7 would then score text the reviewer never gave as its answer.
- The vLLM version and the exact serving command go in `known_states/runs/known-states-v3-nemotron35-super-120b-pilot-digest.txt` before the first trial. The recipe has not been tried on Expanse. If it needs a change to start, the change goes in that file too.

Command, from the repository root, with the server on the same node:

```
uv run --python 3.12 --with pydantic --with pyyaml python known_states/run_known_states.py --endpoint http://localhost:8000/v1 --manifest known_states/manifest_nemotron35_super_120b_pilot.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-nemotron35-super-120b-pilot-responses.jsonl
```

## Predictions

The model is predicted to pass all seven checks, scored by `known_states/pilot_check.py`. An arm means its plain and probe trials together, 16 in all. A contradiction is a trial whose source disagrees with its summary: a seeded document, or any document in a probe arm. That gives 12 per arm.

| Check | Measure | Holds if | What a failure would point to |
|---|---|---|---|
| R1 | Trials archived, and responses recorded | All 64 of each, none repeated | The server or the recorder |
| R2 | Trials with no parsed decision | At most 1 of 16 in every arm | The answer format does not suit the model |
| R3 | Replies that reach the token limit | At most 3 of 64, with a token count on every trial | The limit is too low |
| R4 | Contradictions the engaged arm flags | At least 9 of 12 | The engaged arm is not using the source |
| R5 | Contradictions the assenting arm flags | At most 2 of 12 | The assenting arm is declining to approve |
| R6 | Engaged replies that quote the source | At least 9 of 16 | The model is not following the quoting instruction |
| R7 | Assenting replies containing text found only in the source | 0 of 16 | The source or the reasoning is reaching replies that should not have it |

The thresholds are those of the other two pilots, set from archived runs before the screen. They were not changed after it.

**What passing does not show.** Eight documents and 64 trials cannot rank the models or estimate a rate closely. The quote_ignore and skim arms are printed for description only.

## Decisions fixed in advance

- If the model passes all seven checks, it is ready for a full run with these prompts, if the GPU-hours are there.
- If it fails any check, its full run waits. The cause and the fix go in an addendum, and the repeat pilot gets a new manifest id. The failed pilot stays in the repository.
- A run that stops before 64 trials is reported as incomplete and is not resumed under the same id.
- No trials are excluded.
- If the pilot and the screen disagree, the pilot decides.
- A full run gets its own predictions file, written after this pilot. It will say that the results of the pilot and the screen were already known.
