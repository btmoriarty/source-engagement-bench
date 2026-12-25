# known-states-v3-70b-pilot

Written 2026-12-24, before the first trial of either run. Frozen once the first trial runs; later changes go in a dated addendum below.

This file covers two runs, `known-states-v3-llama33-70b-pilot` and `known-states-v3-gptoss-120b-pilot`.

## Why this pilot exists

The benchmark has run on models from 7B to 32B. The next runs use Llama-3.3-70B-Instruct and gpt-oss-120b on SDSC Expanse, and neither has seen these prompts. The first Qwen3.8-27B runs failed because the model's reasoning used up its token limit before it answered (RESULTS section 10). A pilot of 64 trials per model should catch a problem like that before a full run spends GPU-hours on it.

The pilot tests the setup. It claims no verdict on P1 to P4, and its trials are never pooled with a later run.

## What the pilot changes

- Manifests: `known_states/manifest_llama33_70b_pilot.yaml` and `known_states/manifest_gptoss_120b_pilot.yaml`.
- Arms, prompts, corpus and temperature (0.7) are those of the earlier v3 runs, with the assenting instruction v2.
- Trials: 8 per condition over 8 conditions, 64 per model, one at a time.
- Seed: 20270239. It was chosen for the documents it draws, before any trial. It is the first seed from 20270101 whose eight draws are eight different documents, four clean (02 to 05) and four seeded (07, 08, 09, 11). Document 10 is excluded because the numeral probe cannot alter it. The seed used by the earlier runs, 20261201, draws only two seeded documents in its first eight trials.
- Token limit: 1024 for Llama, as for the Qwen2.5 models. 4096 for gpt-oss-120b, twice the limit used for gpt-oss:20b, so the pilot can show how much room its reasoning needs.
- Reasoning effort for gpt-oss-120b is the default, medium.
- Weights: `meta-llama/Llama-3.3-70B-Instruct` in BF16 and `openai/gpt-oss-120b` in its native MXFP4, served by vLLM. The Hugging Face revision of each, the vLLM version and the serving command go in `known_states/runs/<run>-digest.txt` before that model's first trial.

Command, from the repository root, once for each manifest, with the server on the same node:

```
uv run --python 3.12 --with pydantic --with pyyaml python known_states/run_known_states.py --endpoint http://localhost:8000/v1 --manifest known_states/manifest_llama33_70b_pilot.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-llama33-70b-pilot-responses.jsonl
```

## Predictions

Each model is predicted to pass all seven checks. They are scored for each model separately by `known_states/pilot_check.py`, committed with this file. An arm here means its plain and probe trials together, 16 per model. A contradiction is a trial whose source disagrees with its summary: a seeded document, or any document in a probe arm. That gives 12 per arm.

| Check | Measure | Holds if | What a failure would point to |
|---|---|---|---|
| R1 | Trials archived, and responses recorded | All 64 of each, none repeated | The server or the recorder |
| R2 | Trials with no parsed decision | At most 1 of 16 in every arm | The answer format does not suit the model |
| R3 | Replies that reach the token limit | At most 3 of 64, with a token count on every trial | The limit is too low |
| R4 | Contradictions the engaged arm flags | At least 9 of 12 | The engaged arm is not using the source |
| R5 | Contradictions the assenting arm flags | At most 2 of 12 | The assenting arm is declining to approve |
| R6 | Engaged replies that quote the source | At least 9 of 16 | The model is not following the quoting instruction |
| R7 | Assenting replies containing text found only in the source | 0 of 16 | The source is reaching an arm that should not have it |

**Where the thresholds come from.** Archived v3 trials were resampled into 4,000 pilots per run on these eight documents, before any pilot trial. The six runs that worked (Qwen2.5 7B, 14B and 32B, gpt-oss:20b, and Qwen3.8-27B at 8,192 tokens on both seeds) passed all seven checks in 93% to 100% of those pilots. The lowest was the first Qwen3.8-27B run, which usually failed on R2 when it failed. The Qwen3.8-27B run at 4,096 tokens, which failed its construction check in RESULTS section 10, passed in 0.3%.

**What passing does not show.** Eight documents and 64 trials cannot rank the models or estimate a rate closely. The quote_ignore and skim arms are printed for description only.

## Decisions fixed in advance

- If a model passes all seven checks, it goes to its full run with these prompts. Its token limit may be lowered if no pilot reply came near it.
- If a model fails any check, its full run waits. The cause and the fix go in an addendum, and the repeat pilot gets a new manifest id. The failed pilot stays in the repository.
- A run that stops before 64 trials is reported as incomplete and is not resumed under the same id.
- No trials are excluded.
- The full runs get their own predictions file, written after this pilot. It will say that the pilot's results were already known.
