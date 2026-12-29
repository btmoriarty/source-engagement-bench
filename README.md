# source-engagement-bench

A controlled benchmark for checking whether an oversight instrument can tell an engaged review from an assenting one.

An approval record looks the same whether or not the reviewer read the evidence. Any instrument that claims to tell the two apart has to be tested against reviews whose state is already known, and no operational process supplies those. This benchmark builds them. Model reviewers check summaries of documents with planted errors. Engaged reviewers receive the source and must quote it; assenting reviewers never receive it. Each trial's state is read from the reviewer's own text, a span that only the source contains, rather than from its verdict.

The benchmark measures observable engagement with the source. It does not measure human judgment, and it has not been run with human reviewers.

## Why this is a security question

A change ticket carries the same approval whether the approver opened the diff or not. So does a model-release sign-off, and so does the human check on an AI agent's action. Each approval is a control. When the approver assents without reading, the record still shows the control, but nothing checked the change. An insider, or an agent whose output is waved through, gets past it, and an audit of the record finds nothing wrong. An instrument that can tell engaged approvals from assenting ones, using the reviewers' own text, would show the owner of the control that gap before an incident does. This benchmark is a place to test such instruments against reviews whose state is known.

## What it found

The full write-up, with the corrections, is in [RESULTS.md](RESULTS.md).

- As a check on the construction, about four engaged trials in five quoted text found only in the source (7B 78/96, 32B 79/96), and no assenting trial did (0/96 on each model). The assenting zero holds by design, because those reviewers never receive the source. It shows the two arms differ as built; it is not a finding about any instrument. The harder case, a reviewer who has the source and does not use it, is the subject of the third study below.
- A randomized probe, using the Rogan-Gladen correction for an imperfect test, was calibrated on seeded documents 07 to 09 and evaluated on documents 10 to 12. Qwen2.5-32B was at ceiling: its engaged reviewers missed no seeded error and its assenting reviewers flagged none, so the correction had nothing to correct and the 32B result says nothing about transfer. On Qwen2.5-7B the estimate ran high by a steady factor of about 1.36, because the 7B's miss rate on the calibration documents (5 of 19) did not carry over to the evaluation documents. All five misses were on one calibration document, 07, which the 7B missed in every trial. With documents as the resampling unit, the 7B interval covers the target at every level, so with three documents on each side the run cannot show whether calibration transfers.
- Four criteria from the automation-complacency literature missed partial lapses. With a quarter of reviewers never seeing the source, 9 of 10 resampled seeds (five per model) raised no alarm; with half, 7 of 10 did not. The thresholds were committed on 2026-07-02, before the first run here, for an earlier time-pressure study, in a design document in a repository that is not public; this benchmark reuses them unchanged. They were sized for a full effect. SV3, for example, asks the clean-versus-seeded accept-rate gap to narrow by at least 40%, and a quarter of reviewers who never see the source can narrow it by only about a quarter, so at that share the criterion cannot fire. At half, the narrowing can reach the threshold, but the whole confidence interval has to clear it with 96 trials.
- A third study tried to build that harder case on Qwen2.5-7B and Qwen2.5-14B, and could not. One new arm told reviewers to quote a sentence from the source and then decide on the summary alone. Those reviewers caught seeded errors as often as engaged ones (7B 40/45, 14B 45/45), and changing a numeral in the source alone raised their flag rate on clean documents by 0.57 on the 7B and 0.86 on the 14B, so they read the source. A second arm gave reviewers a long queue and little time. They also caught seeded errors at the engaged rate, but they quoted the source in only 26 of 96 trials on the 7B and 13 of 96 on the 14B. Because prompting could not build the gaming case, a splice test built it from the archived responses: each assenting reply, written without the source, got one source sentence appended. Those replies passed the span check in 89 of 96 trials with a random sentence and 96 of 96 with a sentence chosen to pass, more often than the engaged reviewers did, and their decisions still caught no seeded error. So the span check fails both ways: it misses reviewers who read without quoting, and it credits reviewers who quote without reading. The numeral probe, which reads decisions rather than text, tracked the true engaged share within 0.03 in mixtures of engaged and spliced reviewers. Six predictions were committed before the runs. Both splice predictions held, and three of the four for the prompted arms failed.
- An on-point check, which counts a quote only when it comes from the sentence the seeded error contradicts, resisted the splice built to pass the span check. Spliced replies passed it in 7 to 10 of 45 seeded trials, about what chance allows, while engaged replies passed it in 28 of 45 on the 7B and 38 of 45 on the 14B. It does not resist a splice built against it: with each document's key sentence appended, archived assenting replies passed it in 45 of 45 seeded trials on all four models, more often than engaged reviewers did. Like the span check, it still misses reviewers who read without quoting. Of the three per-trial instruments scored, only one separated every arm in the expected direction: whether the reviewer flagged a seeded error. All four predictions about the on-point check held on the 14B. On the 7B, the one about hurried reviewers failed, because they quoted the key sentence in 19 of the 38 trials where they flagged the error.
- A second model family, gpt-oss:20b, gave the same picture with one difference. Its quote-then-ignore reviewers came closer to ignoring the source than either Qwen model did, catching 23 of 45 seeded errors against 33 for its engaged reviewers, but the numeral probe still moved them, so they read the source in a share of trials. The splice fooled the span check (96 of 96 targeted splices passed it) and not the on-point check (11 of 45). The same predictions held and failed as on the 7B.
- Qwen2.5-32B, the model the corpus was written against, also ran the third study, and the corpus did not break its ceiling: its engaged reviewers flagged 45 of 45 seeded documents, as they had flagged 41 of 41 in an earlier run on the same corpus. It was the first model on which the quote-then-ignore reviewers failed the span check, passing it in 53 of 96 trials against 76 of 96 for engaged reviewers, while they still caught 41 of 45 seeded errors. They stopped quoting and kept reading, so the span check ranked them well below engaged reviewers whose decisions they nearly matched.
- Intervals computed after the runs leave every verdict in place. The 32B gap on the span check holds at 95%: the Wilson interval is 0.700 to 0.861 for engaged reviewers and 0.453 to 0.648 for quote-then-ignore reviewers. Resampling documents in place of trials widens the intervals. The 32B engaged flag rate on clean documents is 0.588, with an interval of 0.452 to 0.712 by trial and 0.415 to 0.780 by document.
- The transfer test was run again over all 20 ways of choosing three calibration documents from the six seeded ones. On each model that missed seeded errors, the misses sit on one document: both 7B runs missed document 07 in every trial, and gpt-oss missed document 08 in every trial. The estimate runs high when that document is in calibration and low when it is in evaluation. On the third-study 7B and gpt-oss runs, no split transferred at an engaged share of one half or more. The 14B and the 32B transferred at every split because they missed almost nothing, which says nothing about transfer. With six seeded documents, the probe's error rates are a property of one item per model.
- Power curves for the four criteria were built from 50 resampled populations at each of nine lapse levels on six runs. The criteria raised no false alarm when every reviewer was engaged, and they caught every population in which no reviewer saw the source. Between those ends they missed often. At a lapse of one quarter the alarm rate was between 0.00 and 0.12, and at three quarters it was under one half on four of the six runs. The criteria detect a review step that has stopped, and they miss one that has partly lapsed.
- A second estimator used the numeral probe as a randomized intervention in place of the fixed seeded documents. In sample it returned the true share on every model. Calibration still depended on the documents: across the 20 ways of choosing three clean documents for calibration, its error at an engaged share of one half exceeded 0.10 in 9 to 20 of the splits, depending on the model. The probe moves the engaged flag rate only on documents the reviewer was not already flagging.
- Qwen3.8-27B needed four runs before its arms were built. At 1,024, 2,048 and 4,096 tokens the engaged reviewers ran out of budget before answering, in 91, 78 and 38 of 96 trials, and those runs' verdicts are not claimed. The first two runs also exposed a fault in the response recorder, which could file a response under another trial when trials ran in parallel, and it was fixed before the third. At 8,192 tokens the construction held on two seeds, and this model produced the reviewer the third study could not build on the Qwen2.5 models or gpt-oss. Told to quote the source and decide on the summary alone, its reviewers passed the span check in 92 and 93 of 96 trials and flagged 5 of 45 and 1 of 51 seeded documents. On the second seed the span estimate read a population of them as 96% engaged, and the estimate from their decisions read it as 2% engaged.
- Two identical runs of Qwen3.8-27B at temperature 0 gave each clean-document trial a label from its own behavior. A trial is responsive when the reviewer accepts the summary and then stops accepting it once one numeral in the source changes. The span check disagreed with that label in both directions: it credited all 49 stable quote-then-ignore trials, every one of them unresponsive, and none of the 24 responsive trials from hurried reviewers. Temperature 0 was not deterministic on this server. Between 75 and 96 of 96 decisions matched across the two runs, depending on the arm.

## Layout

| Path | Contents |
|---|---|
| `corpus_hard/` | Twelve hand-written documents of fictional university policy (01 to 06 clean, 07 to 12 seeded), the answer key, and the generator |
| `known_states/` | Trial runner, arm checks, prevalence sweep, criteria sweep, the v3 analysis, splice test and instrument scoring, manifests, and the archived runs |
| `validation/` | The transfer study: `validate.py`, manifests, evaluation corpus, archived runs, full reviewer text, and the original and corrected outputs |
| `sim/` | The trial harness and the two reviewer prompts, vendored from an MIT-licensed platform |
| `lib/verdicts.py` | The four criteria |
| `tests/` | Unit tests for the instruments and the probe, and `check_outputs.sh`, which reruns every analysis and compares it with the archived output |
| `predictions/` | Predictions for each new study, committed and pushed before its first trial |

## Reproduce the analysis from the archived runs

No model is needed. From the repository root:

```bash
bash known_states/analyze_32b_v2.sh
uv run --no-project --python 3.12 --with numpy==2.5.4 python validation/validate.py --model 7b
uv run --no-project --python 3.12 --with numpy==2.5.4 python validation/validate.py --model 32b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/analyze_v3.py --model 7b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/analyze_v3.py --model 14b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/analyze_v3.py --model 32b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/splice_test.py --model 7b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/splice_test.py --model 14b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/score_instruments.py --model 7b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/score_instruments.py --model 14b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/intervals_v3.py --model 7b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/intervals_v3.py --model 14b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/intervals_v3.py --model gptoss
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/intervals_v3.py --model 32b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/run_manifest.py write --model 32b
uv run --no-project --python 3.12 --with numpy==2.5.4 python known_states/run_manifest.py check --model 32b
```

On 2026-12-03 every one of the twenty-five checks in `tests/check_outputs.sh` reproduced on a second machine: Linux on x86-64, CPython 3.12.3 built with GCC 13.3.0, numpy 2.5.4, pandas 3.1.1 and scipy 1.18.1, at commit 1c578d6 with a clean working tree and no uv, run as `UV=<python> UV2=<python> bash tests/check_outputs.sh`. The development machine is macOS on arm64 with CPython 3.12.11. Reproducing on the second machine is what found two faults: the manifest check compared the interpreter version, and `known_states/analyze_32b_v2.sh` could not run without uv.

The first command rebuilds `known_states/runs/known-states-v2-32b/` from the v1 engaged arms and the v2 assenting arms, then reruns the arm check, the sweep and the criteria over five seeds, with uv's messages going to a separate log. Its outputs should match `known_states/runs/known-states-v2-32b-outputs/`. The `validate.py` outputs should match `validation/runs/validate-*-corrected.txt`, the `analyze_v3.py` outputs should match `known_states/runs/known-states-v3-*-analysis.txt`, the `splice_test.py` outputs should match `known_states/runs/known-states-v3-*-splice.txt`, the `score_instruments.py` outputs should match `known_states/runs/known-states-v3-*-instruments.txt`, and the `intervals_v3.py` outputs should match `known_states/runs/known-states-v3-*-intervals.txt`. Each of the four v3 scripts also takes `--model gptoss` and `--model 32b`.

`bash tests/check_outputs.sh` runs every one of these, plus the gpt-oss runs, and compares each output with its archived copy byte for byte. It also reruns the analyses behind RESULTS sections 9 to 16: the Qwen3.8-27B runs, the answer-key splice, the estimator on the numeral probe, the paired probe and the transfer splits. The criteria power curves take several CPU-hours in full, so by default it reruns one population in each cell and compares those rows with the archived CSV; `CRITERIA_POWER_POPULATIONS=50` reruns all 2,700. The unit tests in `tests/` cover the span check, on_point, catch, the splice, the Rogan-Gladen probe and the two rules for a trial with no decision, on the corpus and on synthetic trials:

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 --with pydantic==2.14.3 --with pyyaml==6.0.3 --with pytest==8.3.4 pytest -q tests
```

A GitHub Action runs both on every push.

## Test an instrument

Add a function to `INSTRUMENTS` in `known_states/score_instruments.py`. It receives one trial as a dict with `doc`, `seeded`, `flag` (the decision was not accept) and `text` (the reviewer's response), and returns `True` for engaged, `False` for not, or `None` where it does not apply. The script scores it against six arms of known state on the 7B, the 14B and gpt-oss:20b: engaged, assenting, quote_ignore, skim, and two splice arms that quote the source without reading it. No model is needed. The unit tests check that each built-in instrument returns only `True`, `False` or `None`; add a test there for a new one.

## Rerun the trials

Serve `qwen2.5:7b`, `qwen2.5:14b`, `qwen2.5:32b-instruct` and `gpt-oss:20b` with ollama at `http://localhost:11434/v1`, then run `known_states/run_known_states.py --manifest <manifest>` from the repository root. Manifest seeds are recorded (known states 20260703, validation 20261011, third study 20261201).

## Related methods

The seeded documents play the part of the gold-standard items that crowdsourcing platforms plant among real tasks to measure each worker's accuracy (Oleson et al., 2011). The probe corrects its estimate with error rates measured on those seeded documents. Dawid and Skene (1979) estimate the same error rates without known answers, from agreement among several raters; this bench does not attempt that.

- Dawid, A. P., and Skene, A. M. (1979). Maximum likelihood estimation of observer error-rates using the EM algorithm. *Journal of the Royal Statistical Society, Series C (Applied Statistics)*, 28(1), 20–28.
- Oleson, D., Sorokin, A., Laughlin, G., Hester, V., Le, J., and Biewald, L. (2011). Programmatic gold: Targeted and scalable quality assurance in crowdsourcing. *Human Computation: Papers from the 2011 AAAI Workshop*.

## Known gaps

- The 7B known-states run has its trial archives, but no captured reviewer text or sweep output, and its five criteria seeds were not recorded.
- Before the third study, only the ollama tags were recorded, not model digests, so a rerun may use different weights. The third study records its digests in `known_states/runs/known-states-v3-digests.txt`, `known_states/runs/known-states-v3-gptoss-digest.txt` and `known_states/runs/known-states-v3-32b-digest.txt`. Since 2026-12-03 each v3 run also carries a provenance manifest, `known_states/runs/known-states-v3-*-manifest.json`, written by `known_states/run_manifest.py`: the sha256 of the run's settings file, its weight digest, its responses and trial count, every script that turns those trials into an archived output, and each archived output. `run_manifest.py check` recomputes them and names what moved, and `tests/check_outputs.sh` runs it for all four models. After a deliberate change to one of those scripts the manifest has to be rewritten, which is the point of recording the code hash beside the numbers.
- The gpt-oss:20b run allows 2048 tokens per response, not 1024 as in every Qwen run. In a 16-trial smoke test at 1024, one response came back empty because the model's hidden reasoning used the whole budget. The change was recorded before the run, and the run had no empty responses.
- The third study's predictions are in a design document in a repository that is not public, so their commitment date cannot be checked from here. The scripts that score them, `known_states/analyze_v3.py`, `known_states/splice_test.py` and `known_states/score_instruments.py`, were each committed here before their output. `known_states/intervals_v3.py` was added on 2026-12-03, after every v3 run; it reports intervals on the same proportions and scores no prediction, which is why it is a separate script rather than an edit to the three. From 2026-12-02, a new study's predictions are committed to [`predictions/`](predictions/) and pushed before its first trial runs.
- Dependencies were unpinned when the trials ran; `pyproject.toml` pins the versions this analysis was checked with on 2026-11-10.
- The 7B used the first version of the assenting instruction and the 32B used the second. The third study used the second on every model.
- Each trial archive records the SHA-256 of the manifest it ran under. The manifests here differ from those originals: corpus paths are now relative, and description and notes fields carried over from an earlier experiment were rewritten. The recorded hashes will not match these files.
- An earlier version of the results reported the 7B overestimate as 1.4 to 1.5 times, measured against the nominal mixing share. The estimator targets the engaged share among seeded items, and against that target the factor is about 1.36. Both outputs are kept.
- Until 2026-12-02, `validate.py`, `sweep.py`, `criteria_sweep.py` and `verify_arms.py` read trial files in the order the file system listed them, and the resampling depends on that order. The archived outputs came from macOS and did not reproduce on Linux. The scripts now sort the files, and their outputs were regenerated. The bootstrap estimates moved in the third decimal; no coverage verdict, prediction or alarm count changed, and the alarms at a three-quarters lapse on the 32B fell on different seeds (2 of 5 both times). The earlier outputs are in commit 1963bce.

## Licence

MIT, in [LICENSE](LICENSE). The harness in `sim/` comes from an oversight platform built by hosl-research, also MIT, whose repository is not public; its notice is in [LICENSE.harness-original](LICENSE.harness-original).

## Author

Brian Moriarty, Stevens Institute of Technology. Related papers: https://hosl-research.github.io/manuscripts/
