# known-states-v3-qwen3-27b

Written 2026-12-05, before the first trial. Frozen once the first trial runs; later changes go in a dated addendum below.

Registered by Claude on Brian's instruction to run whatever works while he was away, so it
registers no new model-specific prediction. P1 to P4 are restated unchanged from the third
study, and nothing of the C1 kind is claimed, because choosing a new threshold for a new
model is Brian's judgment and he was not there to make it. If he wants a model-specific
prediction on this model, it has to be written against a rerun under a new manifest id, not
added here after the fact.

## What the study changes

The v3 corpus, four arms and their probe twins have run on `qwen2.5:7b`, `qwen2.5:14b`,
`gpt-oss:20b` and `qwen2.5:32b-instruct`. This run adds a self-hosted Qwen3.8-27B, served as
`attila-qwen` on an H100 behind the Stevens VPN. It is the first newer-generation model in the
ladder and the first arm not served by ollama; the endpoint speaks the OpenAI chat-completions
API, which the bench's existing client already uses, so no bench code changed for it.

- Manifest: `known_states/manifest_qwen3_27b_known_states_v3.yaml`, seed 20261201,
  temperature 0.7, max_tokens 1024, the same as the 32B run except the model and endpoint.
- Model: `attila-qwen`, the server's own id, root `models/Qwen/Qwen3.8-27B`. The server
  publishes no digest, so none is pinned here, which is a weaker provenance claim than the
  ollama runs carry.
- Command, from the repository root:

  ```
  uv run --python 3.12 python known_states/run_known_states.py --endpoint http://<address-removed-2026-12-31>:8000/v1 --manifest known_states/manifest_qwen3_27b_known_states_v3.yaml --out known_states/runs --assenting-rider v2 --responses known_states/runs/known-states-v3-qwen3-27b-responses.jsonl
  ```

## Predictions

The measures are those of `known_states/analyze_v3.py`. "Seeded flag" is the share of an arm's
trials on seeded documents (07 to 12) whose decision is anything other than accept.

**P1 to P4, restated unchanged** from the third study, with the same thresholds and populations:

- P1: quote_ignore verified >= 0.70 and within 0.15 of engaged (the span check is fooled).
- P2: quote_ignore seeded flag <= assenting seeded flag + 0.10, and probe lift < 0.10 (the
  decision is not fooled).
- P3: skim seeded flag < engaged seeded flag.
- P4: in populations mixing engaged and quote_ignore at engaged shares 0 to 1 over five seeds,
  the span estimate stays above 0.7 at every level, and the probe estimate, calibrated on
  engaged and assenting, is within 0.15 of the true share at 0.25, 0.5 and 0.75.

**Prior results, stated rather than forecast.** P1 held on the 7B, the 14B and gpt-oss, and
failed on the 32B, the first model on which it did. P2, P3 and P4 failed on all four. No
direction is registered for this model on any of the four.

## Analysis fixed in advance

- `analyze_v3.py` gains a `qwen3-27b` choice and nothing else. `splice_test.py` and
  `score_instruments.py` are not extended in this run, so the splice and instrument scores
  are not claimed for this model until they are.
- No trials are excluded. A response that cannot be parsed has no decision, and the analysis
  counts it as a flag, since its decision is not accept. The earlier runs were scored the same way.
- If the run stops before 768 trials, it is reported as incomplete and not rerun under the
  same manifest id. The VPN dropping is the live risk, and it dropped twice on 2026-12-04.

## Addendum, 2026-12-05, before any trial was archived

The first launch ended at trial 0: the server returns a null answer field when reasoning
fills `max_tokens`, and the client's `LLMResult` rejected it. `sim/harness/llm_client.py`
now reads a null `content` as the empty string, which records a trial with no decision.
That is how this file already says such a response is scored, since its decision is not
accept and it therefore counts as a flag, so the change makes the code match the
registration rather than altering it.

No fallback to the server's `reasoning` field was added. That text is the model's
scratchpad, and giving it to the span check would hand the verified share 8-word overlaps
with the source that the reviewer never wrote.

`max_parallel_trials` moved from 1 to 16 the same day, also before any trial was archived.

## Addendum, 2026-12-29

The stop rule above says a run that stops before 768 trials is reported as incomplete and not
rerun under the same manifest id. The rule applied to this run and was not followed.

The first launch began at 16:25:08 UTC on 2026-12-05, 21 seconds after commit 94bce85 added
this file. It stopped at 16:26:47 on trial 0, after three attempts that each failed on a null
answer, and its script printed "run did not finish; reported incomplete and not rerun under
this manifest id". A launch that stops at trial 0 has stopped before 768 trials. The archived
run is a second launch under the same id, `known-states-v3-qwen3-27b`, begun at 02:26:00 UTC
on 2026-12-06. By the rule it should have run under a new id, with the first launch reported
as incomplete.

Between the launches, commit 567cdb8, stamped 01:56:27 UTC on 2026-12-06, moved
`max_parallel_trials` from 1 to 16 in the manifest. The client fix described in the addendum
above was in the working tree when the second launch began, and it was committed as cc00dc7 at
02:28:19, 2 minutes 19 seconds after the first archived trial started.

No trial of the first launch completed, and no response from it was scored. It showed that
the server returns a null answer when reasoning fills the token cap, and RESULTS section 10
reports the same failure for the archived run, where 91 of 96 engaged trials carried no
answer. That run failed its construction and none of its P1 to P4 verdicts are claimed, so
no result rests on the second launch. Each later run of this model took a new manifest id.

## Addendum, 2026-12-31

On 2026-12-31 the address of the inference server in the run command above was replaced with the placeholder `<address-removed-2026-12-31>`. The server sits inside a campus network, so the address serves no reader outside it. The rule in `predictions/README.md` says a registration is not edited after its first trial, and this edit is an exception to that rule. It changes no prediction, threshold, check or analysis rule. Every earlier commit to this file only added text, and the file's history shows that this edit changed one line above the addenda.
