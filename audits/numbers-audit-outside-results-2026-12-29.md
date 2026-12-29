# Numbers audit outside RESULTS.md, 2026-12-29

Audited at commit 73d2998 of 2026-12-28, on the branch `numbers-audit-outside-results`, in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/numbers-audit`. The audit added this file and `audits/numbers_audit_recount.py`. It changed no existing file.

This is a working copy. Scope item 1, `README.md`, is complete below. Scope items 2 to 5 are in progress and their sections are not yet written.

## Method

The method is that of `audits/RESULTS-audit-2026-12-28.md`. Every checkable figure was traced to an archived output under `known_states/runs/` or `validation/runs/`, to the code, or to `git log`. Where no output states a figure, it was recounted from the per-trial archives with `audits/numbers_audit_recount.py`, which only reads. Each statement was classed as matched, contradicted, untraceable or loosely worded.

Every command the README prints was run, with the interpreter it names, in a throwaway clone of this branch outside the repository, and each output was compared with its archive by `diff`. No trial was run and no model was called. `known_states/criteria_power.py` was not rerun in full; the suite's one population per cell was.

Every non-match below was confirmed by hand against the file and line quoted. The commands that show each one are given beside it. All of them run from the repository root, and `UV` stands for `uv run --no-project --python 3.12 --with numpy==2.5.4 python`.

## Figures checked

Numerals were counted by a regular expression. Words that carry a count, such as "every", "none" and "first", were checked by hand and are not in the tally.

| File | Numerals | Contradicted | Untraceable | Loose |
|---|---|---|---|---|
| `README.md` | 309 | 5 | 4 | 7 |

## README.md

### The commands the README prints

All 23 commands in "Reproduce the analysis from the archived runs" exited with status 0. The 21 that print an analysis matched their archives byte for byte: the three files the first command rebuilds against `known_states/runs/known-states-v2-32b-outputs/`, both `validate.py` outputs, and the 18 outputs of commands 4 to 21. Line 76 says each of the four v3 scripts also takes `--model gptoss` and `--model 32b`. The five of those combinations that the block does not print were run as well, and they matched.

The unit-test command on line 81 reported 96 passed. `bash tests/check_outputs.sh` printed 36 lines beginning `ok` and no other line, and exited 0 after 301 seconds, which agrees with "36 checks as of 2026-12-28" on line 78. `known_states/run_manifest.py check` printed "manifest matches" for 7b, 14b, gptoss and 32b in the untouched worktree.

One command does more than the section's heading suggests. `known_states/run_manifest.py write --model 32b`, the 22nd command of the block, rewrote the tracked file `known_states/runs/known-states-v3-32b-manifest.json` in the clone. Two lines changed: `commit.head` went from 9a53069 to 73d2998 and `commit.clean` from false to true. A reader who pastes the block ends with a modified archive file, and the README does not say so. It is listed under loose wording below.

### Statements the archives contradict

| Line | README.md says | The archive says | Command |
|---|---|---|---|
| 19 | "a quarter of reviewers who never see the source can narrow it by only about a quarter, so at that share the criterion cannot fire." | SV3 fired at a lapse of 0.25 in 2 of the 300 populations of section 11: population 14 on `known-states-v2-32b` and population 31 on `known-states-v3-14b` (`known_states/runs/criteria-power.csv` lines 616 and 1533; `criteria-power.txt` lines 22 and 46 show 0.02). Each population draws its assenting share at random, and those two drew 31 and 27 assenting trials of 96. `RESULTS.md` line 33 says the same thing. | `awk -F, '$2==0.25 && $12=="REPRODUCED"' known_states/runs/criteria-power.csv` |
| 105 | "The gpt-oss:20b run allows 2048 tokens per response, not 1024 as in every Qwen run." | Six of the seven Qwen3.8-27B runs allow more than 1,024: one at 2,048, one at 4,096 and four at 8,192 (`known_states/manifest_qwen3_27b_*.yaml`, and `max_tokens` in every trial archive). The sentence was true of the Qwen2.5 runs when it was written. | `$UV audits/numbers_audit_recount.py timeline` |
| 109 | "The manifests here differ from those originals ... The recorded hashes will not match these files." | True of five runs: `known-states-v1-7b`, `known-states-v1-32b`, `known-states-v2-32b-assenting` and the two validation runs. In all eleven v3 runs the SHA-256 recorded in every trial equals the SHA-256 of the manifest file in the repository. | `$UV audits/numbers_audit_recount.py manifests` |
| 20 | "Six predictions were committed before the runs." | Four were. `RESULTS.md` line 66 opens "Because prompting could not build that reviewer" and says the two splice predictions "were committed before any splice was computed". S1 and S2 were therefore written after the prompted arms had run and their results were known. The design document is not public, so neither date can be checked from here. | `sed -n 66p RESULTS.md` |
| 104 | The provenance manifest records "every script that turns those trials into an archived output, and each archived output." | Each manifest lists seven code files and four outputs (analysis, instruments, intervals, splice). Five later scripts read the same trials and write archived outputs that no manifest lists: `key_splice.py`, `probe_lift_estimator.py`, `transfer_splits.py`, `criteria_power.py` and `no_decision_sensitivity.py`, with `key-splice.txt`, `probe-lift-estimator.txt`, `transfer-splits.txt`, `criteria-power.txt` and `.csv`, and `no-decision-sensitivity.txt`. | `grep -n '"path"' known_states/runs/known-states-v3-32b-manifest.json` |

### Figures with no source in the repository

- Line 19: "9 of 10 resampled seeds" and "7 of 10". The 32B half of each is in the archive: no alarm in 5 of 5 seeds at a quarter and at a half (`known_states/runs/known-states-v2-32b-outputs/criteria_sweep.txt`, the rows at 0.75 and 0.50). The 7B half, an alarm in 1 of 5 and 3 of 5, has no archived output, and line 103 says the 7B seeds were not recorded. The 2026-12-28 audit listed the same two 7B counts for `RESULTS.md` line 36.
- Line 19: the thresholds "were committed on 2026-07-02". The design document is in a repository that is not public, as the README says in the same sentence.
- Line 74: the second machine. Commit 1c578d6 exists, is dated 2026-12-03, and `tests/check_outputs.sh` at that commit ran 25 checks, so three of the sentence's figures match. Nothing in the repository records the run itself, the CPython 3.12.3 or the GCC 13.3.0. The development interpreter is CPython 3.12.11 on arm64, as stated.
- Line 105: "In a 16-trial smoke test at 1024, one response came back empty". No archive, log or manifest note holds the smoke test. The change to 2,048 is in commit baa086f, 7 seconds before the run's first trial.

### Loose wording

- Line 18: "the 7B interval covers the target at every level". `RESULTS.md` line 27 says "at every level from 0.25 to 0.75", and `validation/runs/validate-7b-corrected.txt` lines 48 and 52 mark coverage at 0 and 1 as "n/a".
- Line 18: "a steady factor of about 1.36". The factor 1/(1 - 0.263) is 1.36, and the estimates in `validate-7b-corrected.txt` lines 16 to 19 are 1.38 to 1.39 times their targets. The 2026-12-28 audit noted the same wording in `RESULTS.md` line 24.
- Line 104: "each v3 run also carries a provenance manifest". Four of the eleven v3 runs have one: 7b, 14b, gptoss and 32b. The seven Qwen3.8-27B runs have none, and `run_manifest.py` does not accept them.
- Lines 46 to 72: the block is headed "Reproduce the analysis from the archived runs", and its 22nd command rewrites a tracked manifest, as described above.
- Line 35: "the generator". `corpus_hard/` holds two, `build_corpus.py` and `build_corpus_v3.py`, and the first writes a corpus, `corpus_hard_v1`, that is not in the repository.
- Line 40: the list of unit tests leaves out `tests/test_fail_loudly.py`, added in commit 7ed4a48 after the row was written.
- Line 20: skim reviewers "caught seeded errors at the engaged rate". On the 7B they matched it, 38 of 45 against 38 of 45. On the 14B they exceeded it, 45 of 45 against 44 of 45.

### Matched in full

Every count, rate and interval in "What it found" for sections 4 to 16 of `RESULTS.md` matched the archived outputs, apart from the items above. So did the seeds, model tags, parallelism and token limits of "Rerun the trials" against the 19 manifests, the six arms and four models of "Test an instrument", the 36 checks, the 2,700 populations, the GitHub Action, and commit 1963bce, which is the parent of the commit that sorted the trial files.

Two counts that no archived output states were recounted. On the 7B, skim reviewers quoted the key sentence in 19 of the 38 seeded trials they flagged (line 21). At 1,024, 2,048 and 4,096 tokens, 91, 78 and 38 of 96 engaged trials returned no decision (line 28).

## Commands

`audits/numbers_audit_recount.py` takes one word and prints one recount: `timeline`, `no-decision`, `no-decision-where`, `docs`, `skim-key`, `responses`, `paired-rules` or `manifests`. For example:

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py timeline
```

## Usage

Weekly plan use for all models read 75% before the audit started.
