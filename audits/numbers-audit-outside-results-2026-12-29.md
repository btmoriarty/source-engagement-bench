# Numbers audit outside RESULTS.md, 2026-12-29

Audited at commit 73d2998 of 2026-12-28, on the branch `numbers-audit-outside-results`, in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/numbers-audit`. The audit added this file and `audits/numbers_audit_recount.py`. It changed no existing file.

Result: 19 statements that the archive, the code or git contradicts, 18 figures with no source in the repository, and about 50 loose wordings, across the files outside `RESULTS.md`. A statement that several files repeat is counted once in these totals and once for each file in the table below. No registered verdict is affected. Every command the README prints ran, and every analysis among them reproduced its archive.

## The findings that mislead most

1. **The push before the first trial.** `predictions/README.md` lines 3 and 16 and `README.md` lines 41 and 106 say each registration is pushed before its run, and `HANDOFF.md` lines 41 and 46 repeat the rule. By this clone's push record, four of the eight registered runs with trials were first pushed after the first trial: the Qwen3.8-27B runs at 2,048, 4,096 and 8,192 tokens and the second seed. For two of them the registration and the results became public in the same push. A fifth, the first Qwen3.8-27B run, was pushed before its archived launch and after an earlier launch that failed on trial 0. Every registration was committed before the first trial of its run, by as little as one second. GitHub's record was not queried and is the authority.
2. **"The 32B was not run on v3."** The statement the 2026-12-28 audit corrected in `RESULTS.md` survives in `corpus_hard/corpus_hard_v3_key.md` lines 14 to 15, in the generator that writes it, and in `known_states/manifest_32b_known_states_v3.yaml` line 5.
3. **A registered stop rule.** The first Qwen3.8-27B registration says a run that stops before 768 trials is "not rerun under the same manifest id". A first launch failed on trial 0, and the archived run is a second launch under the same id. Whether a launch with no completed trial falls under the rule is a judgment for Brian.
4. **"Their outputs were regenerated."** `README.md` line 111 says this of four scripts. Three archived outputs of the first 32B run, in `known_states/runs/known-states-v1-32b/`, were not, and two of them no longer match what the scripts print.
5. **"At that share the criterion cannot fire."** `README.md` line 19 and `RESULTS.md` line 33 say this of SV3 at a lapse of one quarter. It fired there in 2 of 300 archived populations. Those two populations drew 31 and 27 assenting trials of 96, more than a quarter.
6. **The interval seed.** `known_states/intervals_v3.py` line 47 says its seed is not one of `analyze_v3.SEEDS`. It is the fifth of them.
7. **What a manifest proves.** `README.md` line 109 says the hashes recorded in the trials will not match the manifests, which is false for all eleven v3 runs. Line 104 says a provenance manifest lists every script and output, and five scripts and their outputs are missing. The four manifests record a commit at which three of the scripts they hash had different content; each manifest does flag the tree as not clean.
8. **"Not 1024 as in every Qwen run."** `README.md` line 105 says this of the token limit, and six Qwen3.8-27B runs allow more.
9. **Stale docstrings.** `known_states/sweep.py` says it runs three analyses and runs two. `known_states/transfer_splits.py` says it covers every run with both arms and covers 6 of 13. `corpus_hard/build_corpus_v3.py` describes facts in different paragraphs of sources that have one paragraph.
10. **"Nine commits."** `HANDOFF.md` line 27 counts nine from 8e759c2 through 7ed4a48, and git counts eight.

Two loose wordings sit close to verdicts. P4 and S2 are scored on the mean of five resampled populations, which no docstring or registration says, and S2 on the 7B holds on the mean and not on every seed. `README.md` line 20 says six predictions were committed before the runs, where `RESULTS.md` says four before any trial and two before any splice was computed.

The sections below give each of these with its file, line and command, and the smaller findings beside them.

## Method

The method is that of `audits/RESULTS-audit-2026-12-28.md`. Every checkable figure was traced to an archived output under `known_states/runs/` or `validation/runs/`, to the code, or to `git log`. Where no output states a figure, it was recounted from the per-trial archives with `audits/numbers_audit_recount.py`, which only reads. Each statement was classed as matched, contradicted, untraceable or loosely worded.

Every command the README prints was run, with the interpreter it names, in a throwaway clone of this branch outside the repository, and each output was compared with its archive by `diff`. No trial was run and no model was called. `known_states/criteria_power.py` was not rerun in full; the suite's one population per cell was.

Five read-only passes each took a slice: the README, the registrations, the scripts in `known_states/`, the remaining files, and agreement across documents. Two more passes then swept what the first five had read lightly: the YAML manifests, run scripts, logs and corpus, and each script's behavior against its docstring. Their findings were treated as leads. Every non-match below was confirmed by hand against the file and line quoted, and a lead that could not be reproduced was dropped. The count of dropped leads is at the end. Last, two passes tried to disprove this report line by line. They raised 28 points about its citations, counts and classifications, and nearly all led to a correction.

The commands that show each finding run from the repository root. `UV` stands for `uv run --no-project --python 3.12 --with numpy==2.5.4 python`, and `RECOUNT` for `$UV audits/numbers_audit_recount.py`.

## Figures checked

Numerals were counted by the regular expression in `audits/numbers_audit_recount.py tally`. Words that carry a count, such as "every", "none" and "first", were checked by hand and are not in the tally. In the `predictions/` row the second contradicted statement is the stop rule, which has its own heading.

| File | Numerals | Contradicted | Untraceable | Loose |
|---|---|---|---|---|
| `README.md` | 309 | 6 | 4 | 16 |
| `predictions/` (ten files) | 517 | 2 | 6 | 8 |
| Scripts (20 files) | about 260, by hand | 5 | 3 | 17 |
| `HANDOFF.md` | 115 | 2 | 4 | 5 |
| `audits/no-decision-options-2026-12-28.md` | 120 | 0 | 0 | 1 |
| Four provenance manifests | 68, by hand | 0 | 0 | 2 |
| `corpus_hard/`, the YAML manifests, the run scripts and the logs | about 450, by hand | 5 | 2 | 3 |

## README.md

### The commands the README prints

All 23 commands in "Reproduce the analysis from the archived runs" exited with status 0. The 21 that print an analysis matched their archives byte for byte: the three files the first command rebuilds against `known_states/runs/known-states-v2-32b-outputs/`, both `validate.py` outputs, and the 18 outputs of commands 4 to 21. Line 76 says each of the four v3 scripts also takes `--model gptoss` and `--model 32b`. The five of those combinations that the block does not print were run as well, and they matched.

The unit-test command on line 81 reported 96 passed. `bash tests/check_outputs.sh` printed 36 lines beginning `ok` and no other line, and exited 0 after 301 seconds, which agrees with "36 checks as of 2026-12-28" on line 78. `known_states/run_manifest.py check` printed "manifest matches" for 7b, 14b, gptoss and 32b in the untouched worktree.

One command does more than the section's heading suggests. `known_states/run_manifest.py write --model 32b`, the 22nd command of the block, rewrote the tracked file `known_states/runs/known-states-v3-32b-manifest.json` in the clone. Two lines changed: `commit.head` went from 9a53069 to 73d2998 and `commit.clean` from false to true. A reader who pastes the block ends with a modified archive file, and the README does not say so. It is listed under loose wording below.

### Statements the archives contradict

| Line | README.md says | The archive says | Command |
|---|---|---|---|
| 41, 106 | Predictions are "committed and pushed before its first trial". | Four of the eight registered runs that have trials were first pushed after their first trial, by this clone's push record. The table under "Dates and commit order" in the next section gives each time. | `git reflog show origin/main --date=iso-strict` |
| 19 | "a quarter of reviewers who never see the source can narrow it by only about a quarter, so at that share the criterion cannot fire." | SV3 fired at a lapse of 0.25 in 2 of the 300 populations of section 11: population 14 on `known-states-v2-32b` and population 31 on `known-states-v3-14b` (`known_states/runs/criteria-power.csv` lines 616 and 1533; `criteria-power.txt` lines 22 and 46 show 0.02). Each population draws its assenting share at random, and those two drew 31 and 27 assenting trials of 96. `RESULTS.md` line 33 says the same thing. | `awk -F, '$2==0.25 && $12=="REPRODUCED"' known_states/runs/criteria-power.csv` |
| 105 | "The gpt-oss:20b run allows 2048 tokens per response, not 1024 as in every Qwen run." | Six of the seven Qwen3.8-27B runs allow more than 1,024: one at 2,048, one at 4,096 and four at 8,192 (`known_states/manifest_qwen3_27b_*.yaml`, and `max_tokens` in every trial archive). The sentence was true of the Qwen2.5 runs when it was written. | `$RECOUNT timeline` |
| 111 | Of `validate.py`, `sweep.py`, `criteria_sweep.py` and `verify_arms.py`: "The scripts now sort the files, and their outputs were regenerated." | The three outputs archived in `known_states/runs/known-states-v1-32b/` were last written in c36e8b4 on 2026-11-10 and were not regenerated. A rerun of `criteria_sweep.py` on that run gives SV4 INCONCLUSIVE at a share of 0.00 where the archive has REPRODUCED, and a footer of "75% to 25%" where the archive has "100% to 25%". A rerun of `sweep.py` differs from the archived `sweep.txt` in the third decimal of every row. `verify.txt` matches apart from a first line that is a message from uv. The suite does not check these three files. | `uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 python known_states/criteria_sweep.py --run known_states/runs/known-states-v1-32b \| diff - known_states/runs/known-states-v1-32b/criteria_sweep.txt` |
| 109 | "The manifests here differ from those originals ... The recorded hashes will not match these files." | True of five runs: `known-states-v1-7b`, `known-states-v1-32b`, `known-states-v2-32b-assenting` and the two validation runs. In all eleven v3 runs the SHA-256 recorded in every trial equals the SHA-256 of the manifest file in the repository. | `$RECOUNT manifests` |
| 104 | The provenance manifest records "every script that turns those trials into an archived output, and each archived output." | Each manifest lists seven code files and four outputs (analysis, instruments, intervals, splice). Five later scripts read the same trials and write archived outputs that no manifest lists: `key_splice.py`, `probe_lift_estimator.py`, `transfer_splits.py`, `criteria_power.py` and `no_decision_sensitivity.py`. The docstring of `known_states/run_manifest.py` makes the same claim on lines 19 to 20 and 58 to 59. | `grep -n '\.py"' known_states/runs/known-states-v3-32b-manifest.json` |

### Figures with no source in the repository

- Line 19: "9 of 10 resampled seeds" and "7 of 10". The 32B half of each is in the archive: no alarm in 5 of 5 seeds at a quarter and at a half (`known_states/runs/known-states-v2-32b-outputs/criteria_sweep.txt`, the rows at 0.75 and 0.50). The 7B half, an alarm in 1 of 5 and 3 of 5, has no archived output, and line 103 says the 7B seeds were not recorded. The 2026-12-28 audit listed the same two 7B counts for `RESULTS.md` line 36.
- Line 19: The thresholds "were committed on 2026-07-02". The design document is in a repository that is not public, as the README says in the same sentence. `lib/verdicts.py` line 5 and `known_states/criteria_power.py` line 5 repeat the date, and the first commit here is c36e8b4 of 2026-11-10.
- Line 74: The sentence about the second machine is traceable in part. Commit 1c578d6 exists, is dated 2026-12-03, and `tests/check_outputs.sh` at that commit ran 25 checks, so three of the sentence's figures match. The only record of the run itself, the CPython 3.12.3 and the GCC 13.3.0 is the message of commit e2ac25d, which added the sentence. No log of the run is kept. The development interpreter is CPython 3.12.11 on arm64, as stated.
- Line 105: "In a 16-trial smoke test at 1024, one response came back empty". No archive, log or manifest note holds the smoke test. The change to 2,048 is in commit baa086f, 7 seconds before the run's first trial.

### Loose wording

- Line 18: "the 7B interval covers the target at every level". `RESULTS.md` line 27 says "at every level from 0.25 to 0.75", and `validation/runs/validate-7b-corrected.txt` lines 48 and 52 mark coverage at 0 and 1 as "n/a".
- Lines 18 and 110: "a steady factor of about 1.36". The factor 1/(1 - 0.263) is 1.36, and the estimates in `validate-7b-corrected.txt` lines 16 to 19 are 1.38 to 1.39 times their targets. The 2026-12-28 audit noted the same wording in `RESULTS.md` line 24.
- Line 22: gpt-oss came closer to ignoring the source "than either Qwen model did". Four Qwen models are now in the README. The Qwen3.8-27B reviewers of line 28 flagged 5 of 45 and 1 of 51 seeded documents, fewer than gpt-oss's 23 of 45.
- Line 24: "Resampling documents in place of trials widens the intervals." On the 32B the by-document interval is narrower than the Wilson interval in 7 of the 12 cells of `known_states/runs/known-states-v3-32b-intervals.txt` and wider in 5. Five of the seven narrower cells are proportions of 0 or 1, where resampling documents gives no width at all. Among the seven cells strictly between 0 and 1, the by-document interval is wider in 5. The two intervals the README then quotes match.
- Line 27: "across the 20 ways of choosing three clean documents". The 14B has 19, as `known_states/runs/probe-lift-estimator.txt` lines 32 to 34 show and `RESULTS.md` says. "On every model" in the same bullet is four of the five models; the estimator was not run on Qwen3.8-27B.
- Line 104: "each v3 run also carries a provenance manifest". Four of the eleven v3 runs have one: 7b, 14b, gptoss and 32b. The seven Qwen3.8-27B runs have none, and `run_manifest.py` does not accept them.
- Line 105: "the run had no empty responses". No gpt-oss response is empty. Trial 93 of quote_ignore_probe used all 2,048 tokens and returned 33 characters and no decision, which is the failure the larger limit was set to prevent. `RESULTS.md` section 6 carries a correction on the same trial.
- Line 106: `intervals_v3.py` "was added on 2026-12-03, after every v3 run". The date is right. Seven v3 runs on Qwen3.8-27B followed between 2026-12-06 and 2026-12-08, and the script does not accept them.
- Line 107: "Dependencies were unpinned when the trials ran". `pyproject.toml` has carried the pins since the first commit, c36e8b4 of 2026-11-10. Five runs predate it, and eleven ran in December.
- Line 111: "The bootstrap estimates moved in the third decimal". Between commits 1963bce and 934b904 the 7B point estimates moved by up to 0.009 and the interval ends by up to 0.06 (1.056 to 1.118 at a share of 1 in the secondary table, and 1.123 to 1.073 at one half in the main one). The alarm counts match the sentence.
- Lines 46 to 72: The block is headed "Reproduce the analysis from the archived runs", and its 22nd command rewrites a tracked manifest, as described above.
- Lines 40 and 78: `check_outputs.sh` "reruns every analysis". `known_states/check_prompts.py` has an archived output, `check-prompts.txt`, that the suite does not check; `HANDOFF.md` line 17 says that check is waiting. The list of unit tests on line 40 leaves out `tests/test_fail_loudly.py`, added in commit 7ed4a48.
- Line 20: "Six predictions were committed before the runs." `RESULTS.md` words it differently: line 43 says four "were committed before any trial ran", and line 66 says the two splice predictions "were committed before any splice was computed", in a paragraph that opens "Because prompting could not build that reviewer". The predictions are in a document that is not public, so no date can be checked. The script that scores the splice was first committed in 4ae8686 at 04:27 UTC on 2026-12-02, 96 minutes after the last trial of the 7B and 14B runs.
- Line 20: The probe "tracked the true engaged share within 0.03" in mixtures with spliced reviewers. That is the mean of five resampled populations at each share, as it is in `RESULTS.md`. On the 7B the single populations are off by up to 0.20: at a share of 0.75 the five estimates are 0.748, 0.773, 0.947, 0.625 and 0.806.
- Line 35: "the generator". `corpus_hard/` holds two, `build_corpus.py` and `build_corpus_v3.py`, and the first writes a corpus, `corpus_hard_v1`, that is not in the repository.
- Line 20: Skim reviewers "caught seeded errors at the engaged rate". On the 7B they matched it, 38 of 45 against 38 of 45. On the 14B they exceeded it, 45 of 45 against 44 of 45.

### Matched in full

Every count, rate and interval in "What it found" for sections 4 to 16 of `RESULTS.md` matched the archived outputs, apart from the items above. So did the seeds, model tags, parallelism and token limits of "Rerun the trials" against the 19 manifests, the six arms and four models of "Test an instrument", the 36 checks, the 2,700 populations, the GitHub Action, and commit 1963bce, which is the parent of the commit that sorted the trial files.

Two counts that no archived output states were recounted. On the 7B, skim reviewers quoted the key sentence in 19 of the 38 seeded trials they flagged (line 21). At 1,024, 2,048 and 4,096 tokens, 91, 78 and 38 of 96 engaged trials returned no decision (line 28).

## predictions/

### Dates and commit order

Every file's "Written" date equals the local date of the commit that added it; the table below is in UTC, where two of those commits fall on the next day. The five commits the registrations cite exist and do what the files say: 94bce85, 4c96bc1, 517dcb2, fbef08f and cf2e9eb. So do c7de0d4 and 9e6fd64, which `RESULTS.md` and the paired-probe script's history give for the last two registrations. Three registrations changed after their first commit, and each change only appended an addendum: `known-states-v3-32b.md` and `known-states-v3-qwen3-27b-t8192.md` in 8e759c2, and `known-states-v3-qwen3-27b.md` in cc00dc7. The rules file, `predictions/README.md`, changed twice on 2026-12-28, in 9a53069 and 3c077b2, when the rule for a trial with no decision was added. The sections of `RESULTS.md` that the registrations cite existed under those numbers when each was written.

Each registration was committed before the first trial of its run, by as little as one second. Four were not pushed before the first archived trial, by the record this clone keeps of its own pushes. A fifth, the first Qwen3.8-27B run, was pushed before its archived launch and after an earlier launch that failed on trial 0. All times are UTC.

| Registration | Commit | First trial | Run ended | First push that held it | Pushed |
|---|---|---|---|---|---|
| 32b (c84ec39) | 12-03 16:33:58 | 17:08:06 | 19:14:06 | 17:07:50 | 16 seconds before the first trial |
| qwen3-27b (94bce85) | 12-05 16:24:47 | 12-06 02:26:00 | 03:11:36 | 12-06 00:57:28 | before the first archived trial; a first launch on 12-05 at 16:25:08 came before the push and failed at trial 0 |
| t2048 (1552c01) | 12-08 15:40:50 | 15:40:56 | 16:18:42 | 16:54:50 | 36 minutes after the run ended |
| t4096 (fbef08f) | 12-08 16:27:46 | 16:27:53 | 17:20:52 | 16:54:50 | 27 minutes into the run |
| t8192 (cf2e9eb) | 12-08 18:02:43 | 18:02:44 | 18:59:44 | 20:27:57 | 88 minutes after the run ended |
| t8192-s2 (c7de0d4) | 12-08 19:49:57 | 19:50:03 | 20:45:31 | 20:27:57 | 38 minutes into the run |
| temp0 a and b (c7de0d4) | 12-08 19:49:57 | 20:45:31 | 22:45:04 | 20:27:57 | before the first trial |
| 70b-pilot (ae6f225) | 12-25 00:56:55 | none archived | | 12-25 01:27:20 | no trial is archived |
| nemotron pilot (a904ebc) | 12-25 05:24:03 | none archived | | 12-25 16:28:28 | no trial is archived |

The pushes that first held the t2048 and t8192 registrations also held the commits that archived those runs' results, 09f8a59 and 7f97f60. In those two cases the registration and its outcome became public together.

Three limits apply to this table. Commit dates are set by whoever commits, as `predictions/README.md` line 16 says. The push record is `git reflog show origin/main`, which is local to this clone, can be edited, and would not show a push made from another clone. GitHub's own record of the repository is the authority, and this audit did not query it. The gaps of 1 to 7 seconds between commit and first trial leave little room for a push in between.

```bash
git reflog show origin/main --date=iso-strict
git merge-base --is-ancestor cf2e9eb 367d515; echo $?
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py timeline
```

### Statements the archives contradict

| File and line | The file says | The archive says |
|---|---|---|
| `predictions/README.md` 3 and 16 | Predictions are "committed to this folder and pushed before its first trial runs", and "The date is fixed in public by the push to GitHub before the run". | The table above. The promise held for the 32B, the archived launch of the first Qwen3.8-27B run and the two temperature-0 runs, and not for the runs at 2,048, 4,096 and 8,192 tokens or the second seed. `README.md` lines 41 and 106 and `HANDOFF.md` lines 41 and 46 repeat it. `RESULTS.md` line 134 claims a push only for the 32B, and that one held. |

The two addenda of 2026-12-28 match the archive in every figure: 41 of 41 on 2026-10-01 and none missed of 54 in the 32B file, and 37 empty responses against 38 trials with no decision in the 8,192-token file.

### A registered stop rule and the first launch

`known-states-v3-qwen3-27b.md` lines 57 to 58 register this rule: "If the run stops before 768 trials, it is reported as incomplete and not rerun under the same manifest id." The first launch under this id began at 16:25:08 UTC on 2026-12-05, 21 seconds after the registration was committed, and exited at 16:26:47 with an error on trial 0. Its script printed "run did not finish; reported incomplete and not rerun under this manifest id" (`known_states/run_h100_arm_2026-12-05.sh` line 40). The archived run is a second launch under the same id, begun at 02:26:00 UTC on 2026-12-06. The addendum on line 62 records the first launch and does not mention the rule. No trial of the first launch completed, so whether the rule applied to it is a judgment for Brian. The log is `known_states/h100_arm_2026-12-05.log` in the main checkout, which `.gitignore` line 8 keeps out of git.

### Figures with no source in the repository

- `known-states-v3-70b-pilot.md` line 43: Thresholds from "4,000 pilots per run", passed in "93% to 100%" by the six runs that worked and in "0.3%" by the 4,096-token run. No script, seed or output for the resampling is in the repository.
- `known-states-v3-nemotron35-super-120b-pilot.md` line 11: The private screen of 2026-12-24, its 16,384-token limit, the longest reply of 5,206 tokens and the three of 64 over 4,096. Line 13 says the responses are not in the repository. The revision hash, "about 75 GB" and vLLM 0.32.0 on lines 23 and 24 are facts about other parties' releases and were not looked up.
- The same file, line 7: "the fourth large reviewer for the Expanse runs, after Qwen2.5-72B-Instruct, Llama-3.3-70B-Instruct and gpt-oss-120b". No manifest, pilot or registration for a Qwen2.5-72B exists, and lines 20 and 47 of the file speak of "the other two pilots".
- `known-states-v3-qwen3-27b.md` line 58: The VPN "dropped twice on 2026-12-04". No log of it is kept. "The first launch ended at trial 0" on line 62 does have a source, the git-ignored log described under the stop rule above.
- Five files say "Brian asked on 2026-12-08", and `known-states-v3-qwen3-27b-paired-temp0.md` line 8 cites a Codex review of that date. Neither is recorded here.
- `known-states-v3-32b.md` line 7: "52 of 52" on v2 and v2.1. The file's addendum already says those runs are not archived.

### Loose wording

- `known-states-v3-qwen3-27b.md` lines 60 and 73: The addendum is headed "before any trial was archived". That is true as worded, because the runner writes every archive when the run ends, at 03:11:36 UTC. The commit that carries the addendum and the client fix, cc00dc7, is stamped 02:28:19 UTC, 2 minutes 19 seconds after the archived run's first trial began. The run of record therefore started from an uncommitted working tree. The manifest's description says the change to 16 parallel trials came "the same day ... before any trial ran, so nothing was frozen when it changed". The change is commit 567cdb8, stamped 01:56:27 UTC on 2026-12-06, nine and a half hours after the first launch had sent trial 0 three times and exited. No trial had completed or been archived.
- `t4096` lines 44 to 45, `t8192` lines 43 to 44 and `t8192-s2` lines 31 to 32: An empty answer is a trial "whose `agent_response_received` event has a rationale length of zero". No trial in any run has a length of zero. The archives record an empty response as null, in 809 trials. Counting nulls gives the figures the results report; counting zeros would pass every run.
- `predictions/README.md` line 5: "Each study gets one file, named for its manifest id". Two of the nine registrations cover two manifests each under a name that is neither id: `known-states-v3-70b-pilot.md` for `known-states-v3-llama33-70b-pilot` and `known-states-v3-gptoss-120b-pilot`, and `known-states-v3-qwen3-27b-paired-temp0.md` for the runs `temp0-a` and `temp0-b`.
- `predictions/README.md` line 12: Counting a trial with no decision as a flag is "the rule every earlier registration fixed". Six of the nine earlier registrations state it. The paired-probe registration states no rule in words, though its labels and `known_states/paired_probe.py` line 17 apply it. The two pilot registrations state none, and their scorer, `known_states/pilot_check.py` line 60, does not count such a trial as a caught error. `known_states/analyze_v3.py` line 46 and `known_states/no_decision_sensitivity.py` line 5 use the same "every".
- `known-states-v3-qwen3-27b-t2048.md` line 8: "78 of 81 engaged" responses without answer text. That is the count in the first run's response file, which filed some rows under the wrong trial. The archives give 91 of 96, the figure the 4,096-token registration uses for the same arm. `known_states/manifest_qwen3_27b_known_states_v3_t2048.yaml` line 5 repeats 78 of 81.
- `known-states-v3-70b-pilot.md` line 43: "The lowest was the first Qwen3.8-27B run". Among the six runs the sentence is about, that is the first seed at 8,192 tokens. Every other file uses "the first run" for the run at 1,024 tokens.
- `t8192-s2` line 9 and `t8192` lines 10 to 11: "5 of 45 seeded documents" and "all 41 seeded documents it answered on". The corpus has six seeded documents; 45 and 41 are trials. The counts match the archive.
- `known-states-v3-qwen3-27b-paired-temp0.md` lines 13 to 14: "every trial has a matched counterpart that differs only in one numeral of the source". On document 10 the probe changes nothing, so six of the 96 trial indices have an identical counterpart. Document 10 is seeded, and the labels use clean documents only, so no label is affected.

### Matched in full

Seeds, temperatures, token limits, model names and parallelism in every registration equal the manifests and the trial archives, and the manifest each registration names is byte for byte the one its run recorded. The background figures in the rerun registrations match: the 0.948 abstention rate, 91 and 78 of 96, 88 of 96 with 41 accepted, and 5 of 45. The pilot seed claim reproduces. Seed 20270239 draws documents 04, 02, 11, 09, 08, 05, 03 and 07, and it is the first seed from 20270101 whose eight draws are eight different documents, four clean and four seeded, with no document 10. The registration's sentence holds only with the exclusion of document 10 that its next sentence gives; without it, seeds 20270147, 20270204 and 20270226 come first. Seed 20261201 draws two seeded documents in its first eight trials, in three of them. Document 10 is the one document the probe cannot alter, as line 18 of the pilot registration says: the nine logs kept for runs on seed 20261201, which draws document 10 six times, each count 24 unprobed probe trials, and 28 in the run on seed 20261209, which draws it seven times, and no other document fits both counts.

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py pilot-seed
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py responses
```

## Scripts: docstrings, comments and printed labels

The scope is `known_states/*.py` (17 files), `validation/validate.py`, `lib/verdicts.py` and `tests/check_outputs.sh`. About 260 stated figures were checked against the code beneath them, the archived output each script writes, and `git log`. The count is a hand tally by the passes that read these files.

Nothing was wrong in `check_prompts.py`, `key_splice.py`, `paired_probe.py`, `pilot_check.py` or `verify_arms.py`. Every threshold a docstring in `lib/verdicts.py` states equals the constant the code uses, with the one loose wording below.

Each "committed before its output" claim holds by commit date. Four docstrings make it, with gaps of 34 seconds (`transfer_splits.py`), 37 seconds (`key_splice.py`), 48 seconds (`probe_lift_estimator.py`) and 43 minutes (`criteria_power.py`). `README.md` line 106 makes it for three more scripts, with gaps of 16 seconds (`splice_test.py`), 18 seconds (`score_instruments.py`) and 89 minutes (`analyze_v3.py`). For `criteria_power.py` the script was committed in 93452df at 10:31:16 and its output in 844c629 at 11:14:34 on 2026-12-08, local time, and `HANDOFF.md` line 29 gives 47 minutes for a full run.

### Statements the code or the archive contradicts

| File and line | The file says | The code or the archive says |
|---|---|---|
| `known_states/intervals_v3.py` 47 | `SEED = 20261205  # not one of analyze_v3.SEEDS, so no population here repeats one of its draws` | `known_states/analyze_v3.py` line 43 is `SEEDS = (20261201, 20261202, 20261203, 20261204, 20261205)`, and it read the same at 877225a, the commit that added `intervals_v3.py`. The seed is the fifth of them. The four archived interval outputs print `seed 20261205` on line 1. |
| `known_states/sweep.py` 9 to 11 | "Three analyses run on the same populations", the first being the paper's own criteria, "through `verdicts.py` unchanged". | The script runs two: signal detection and the estimator. It never imports `verdicts`; line 36 only builds a path. `criteria_sweep.py` is the script that runs the criteria. |
| `known_states/transfer_splits.py` 8 to 9 | The script runs "on every run that holds engaged and assenting arms on all six seeded documents". | `RUN_NAMES` on lines 47 to 48 lists six. Thirteen archived runs hold both arms on documents 07 to 12: five of the six listed, `known-states-v1-32b`, and the seven Qwen3.8-27B runs. When the docstring was committed, on 2026-12-08, two such runs were already archived and left out: `known-states-v1-32b` and the first Qwen3.8-27B run. The 2026-12-28 audit found "the six runs" loose in `RESULTS.md`; here the word is "every". |
| `tests/check_outputs.sh` 11 | "criteria_power.py scores with lib/verdicts.py, which needs pandas and scipy as well." | `lib/verdicts.py` imports numpy and pandas only. scipy is imported by `known_states/sweep.py` line 68 and `known_states/verify_arms.py` line 33, which `analyze_32b_v2.sh` runs under the same variable. |
| `known_states/run_manifest.py` 116 to 117 | "the shared file the first three models were recorded in" | `known_states/runs/known-states-v3-digests.txt` holds two lines, for the 7B and the 14B. gpt-oss and the 32B each have their own digest file. |

```bash
grep -n '^SEEDS' known_states/analyze_v3.py; sed -n 47p known_states/intervals_v3.py
grep -n 'verdicts' known_states/sweep.py
grep -rn 'scipy' known_states/*.py validation/*.py lib/*.py
git show 877225a^:tests/check_outputs.sh | grep -n 'check "'
```

### Figures with no source in the repository

- `known_states/analyze_v3.py` lines 3 to 4: "the predictions committed before any run (2026-12-01)". The predictions are in a design document that is not public. In this repository P1 to P4 first appear in 866cb25, stamped 2026-12-02 01:21:52 UTC, which is 67 seconds after the first v3 trial began (01:20:45 UTC) and 24 minutes before the 7B run ended. The script does predate every result.
- `known_states/run_known_states.py` lines 77 to 78 cite the same private document. Three more lines state a commitment that nothing here records: `known_states/sweep.py` line 22, "The prediction, fixed before the run"; `known_states/splice_test.py` line 15, "committed 2026-12-01 before any splice was computed"; and `known_states/score_instruments.py` lines 21 and 49 to 50. For the last, git does show the key sentences for documents 07 to 09 in the script's first commit, 5fc7aa5, 18 seconds before its first output.
- `validation/validate.py` line 133, "Corrected 2026-10-01", and line 32, "Fixed before any response existed". `known_states/run_known_states.py` line 166, "Added 2026-10-01". The first commit here is c36e8b4 of 2026-11-10 and already holds all three. The validation trials ran from 23:27 UTC on 2026-10-01 to 00:00 UTC on 2026-10-02, so a correction dated 2026-10-01 is more likely a local date.

### Loose wording

- `known_states/analyze_v3.py` lines 19 to 22 and `known_states/splice_test.py` lines 17 to 20: P4 and S2 are stated "(five seeds)", and the six registrations say "over five seeds". The code compares the mean of the five populations with each threshold (`analyze_v3.py` lines 176 to 179, `splice_test.py` lines 104 to 107), and no text says so. One verdict depends on the reading. S2 on the 7B is HELD on the means. Seed by seed, the span estimate at a share of 1.00 is 0.667 on seed 20261204, under 0.7, and the probe estimate is 0.181 off at 0.50 and 0.197 off at 0.75 on seed 20261203. On the 14B, gpt-oss and the 32B every seed passes S2, and P4 on the second 8,192-token seed passes on every seed.
- `known_states/transfer_splits.py` line 20: "covers: whether that interval contains pi". The comparison on line 90 is inclusive, and three rows of `known_states/runs/transfer-splits.txt` marked "yes" have an interval end equal to pi without rounding: lines 13, 23 and 41. The summary's 17, 9 and 1 of 20 on `known-states-v1-7b`, which `RESULTS.md` section 9 reports, would be 16, 7 and 1 under a strict comparison.
- `known_states/criteria_power.py` line 10: "A lapse of L means a share L of the mixture's trials come from the assenting arm". Line 70 draws each trial from the assenting arm with probability L. At a lapse of 0.25 the 300 archived populations hold between 10 and 36 assenting trials of 96. `RESULTS.md` section 11 uses the same sentence.
- `validation/validate.py` line 269 scores "covers the target at every level" over all five levels, and at 0 and 1 the interval has no width and equals its target (`validation/runs/validate-32b-corrected.txt` lines 15 and 19). Sections 4 and 5 of the same script mark those two levels "n/a". No verdict changes without them.
- `known_states/intervals_v3.py` line 4 and `README.md` line 106: "after every v3 run", covered above.
- `known_states/intervals_v3.py` lines 17 to 18: "Several of the proportions in the 32B run are 0/96, 45/45 or 96/96". The 32B Wilson table has 0/96 once, 45/45 twice and no 96/96.
- `known_states/intervals_v3.py` line 20 and the printed header "12 documents": The cluster bootstrap resamples the documents that hold kept trials, so the seeded-flag and clean-flag columns each resample six.
- `known_states/probe_lift_estimator.py` line 129, printed as line 27 of the archived output: "transfer over 20 clean-document splits". The 14B rows beneath it show 19, because line 125 drops a split with no calibration lift. Line 21 says "For each v3 model" and the script covers four of the five.
- `known_states/criteria_sweep.py` lines 92 to 94, printed in the archived output: "A row reading 'no' is the original check failing to report a population in which 75% to 25% of the reviewers never saw the source." The row at an engaged share of 1.00 reads "no" in all five seeds, and every reviewer in it saw the source.
- `known_states/run_known_states.py` line 65: "The 7B ran on v1." That holds for `known-states-v1-7b`. `known-states-v3-7b` ran on the second instruction, as `known_states/runs/check-prompts.txt` line 15 shows. Line 3, "construct the two arms", predates the four arms the script has built since 2026-12-01.
- `known_states/transfer_splits.py` lines 6 to 7: "Section 5 of validation/validate.py showed that all five 7B calibration misses sat on document 07". The count is right, and it is `transfer_splits.py` itself that prints it. Section 5 of `validate.py` prints an interval and no count by document.
- `known_states/run_manifest.py` line 16 calls the weight-digest block "model". Its key is `weights`; the key `model` holds the short name.
- `tests/check_outputs.sh` lines 55 to 56: The manifests "record the hashes of the settings, the trials, the analysis code and the archived outputs". For the trials a manifest hashes the response file and counts the trial files. The per-trial archives, which hold the decisions, are not hashed.
- `tests/check_outputs.sh` line 2: "Rerun every analysis from the archived runs". Three sets of archived outputs have no check: `known_states/runs/check-prompts.txt`; `verify.txt`, `sweep.txt` and `criteria_sweep.txt` in `known_states/runs/known-states-v1-32b/`; and `validation/runs/validate-7b.txt` and `validate-32b.txt`, the earlier outputs the README says are kept. `known_states/runs/criteria-power.txt` is compared only when all 50 populations are rerun.
- `known_states/intervals_v3.py` lines 9 to 10: "the thirteen v3 checks keep reproducing". At the parent of 877225a the suite ran thirteen unconditional checks. Twelve were v3 checks, three scripts on four models, and the thirteenth was `validate 7b`, which belongs to the validation study.
- `lib/verdicts.py` lines 102 to 103: SV1 holds "WHILE accept rate stays within 10%". The 30% beside it is a relative change. The 10% is an absolute difference of accept rates, 0.10 on line 119, and that line also requires both ends of the difference's bootstrap interval to lie within 0.10. SV1 returned REPRODUCED in none of the 2,700 archived populations.
- `validation/validate.py` lines 302 to 303, printed in both corrected outputs: Calibration and evaluation documents are "drawn with replacement, then trials within each". The evaluation side does that. The calibration side pools the trials of the three drawn documents and resamples the pool (lines 195 to 199).

## HANDOFF.md

### Statements git contradicts

| Line | HANDOFF.md says | Git or the file says |
|---|---|---|
| 27 | "One session on 2026-12-28 made nine commits, 8e759c2 through 7ed4a48". | `git rev-list --count 8e759c2^..7ed4a48` prints 8. The ninth commit of that session is 0d55ee4, which added `HANDOFF.md` and comes after 7ed4a48. |
| 3 | "Every path is absolute and every section is dated." | Relative paths are on lines 17, 28, 29, 35, 46, 54, 55, 57 and 58, for example `tests/check_outputs.sh` and `known_states/check_prompts.py`. The headings on lines 44 and 63 carry no date. |

### Figures with no source in the repository

- Line 28: "CI matched 36 of 36 on Linux at commit 9a53069". The record is on GitHub, and this audit did not query it. The first half of the sentence, 36 of 36 on macOS, was reproduced here.
- Line 29: A full rerun of `criteria_power.py`, "2,700 populations in 47 minutes on twelve cores", matched byte for byte. No log of it is kept. It was not rerun, as instructed.
- Line 42: The suite takes "twelve in CI". The "about five minutes on this machine" matched: 301 seconds.
- Line 54: The pending check of `check_prompts.py` "matched `known_states/runs/check-prompts.txt` byte for byte on 2026-12-28". The check is uncommitted in the main checkout and was not run here.

### Loose wording

- Line 27: "a numbers audit of RESULTS.md with 15 dated corrections". `RESULTS.md` holds 8 paragraphs headed "Correction (2026-12-28)". Fifteen is the audit's count of contradicted statements.
- Line 56: "Three untracked files are Brian's call", followed by two untracked files and `HANDOFF.md` itself, which is tracked.
- Line 58: The scripts that "still score only the old no-decision rule". The list leaves out `known_states/probe_lift_estimator.py` (line 61) and `known_states/paired_probe.py` (lines 85 and 87), which write the same rule inline.
- Line 59: The internal address "is in nine tracked files". With `HANDOFF.md`, which this line adds, it is in ten.
- Line 61: "one document per model decides every calibration result". `RESULTS.md` section 9 says that of the models that missed at all. Both 32B runs missed nothing and transferred at every split.

Lines 41 and 46 restate the rule that predictions are pushed before the first trial. What the push record shows is under `predictions/` above.

### Matched

These figures matched: the three commit hashes, the three branches and worktree paths, sixteen results sections, three pilots with no run directory, 25 to 36 checks, 96 unit tests, three scripts with `--no-decision`, seven manifests in `check-prompts.txt`, and ten copies of the trial loader.

## audits/no-decision-options-2026-12-28.md

The file is untracked and was read from the main checkout. Every count in it was recounted from the trial archives and matched. The Qwen2.5 and validation runs hold 3,648 trials and none without a decision. gpt-oss holds 1. The two seeds at 8,192 tokens hold 11 and 6, and the two temperature-0 runs 9 and 4, each split by arm and by seeded or clean document as the note's table gives them. The three failed runs hold 462, 244 and 83. Every figure in "What each rule moves" that the sensitivity output holds matches it, on lines 26 to 28 and 31 to 33 of `known_states/runs/no-decision-sensitivity.txt`.

Two rows that no archived output holds were recomputed. The gpt-oss clean lift is +0.569, +0.563 and +0.549 under the three rules. The engaged labels of section 16 are 5, 22 and 24 under the registered rule; 5, 22 and 17 with 7 excluded; and 7, 22 and 22 with no decision counted as an accept. The 49 unresponsive quote_ignore trials and the 24 responsive skim trials hold no trial without a decision.

One wording is loose. Line 7 says "Ten analysis loaders set `flag = decision != "accept"`", and line 8 says `pilot_check.py` "does the opposite". `pilot_check.py` is one of the ten, and its line 45 sets the same flag before line 61 leaves undecided trials out of its count.

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py no-decision-where
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py paired-rules
```

## The provenance manifests

`known_states/run_manifest.py check` printed "manifest matches" and exited 0 for each of 7b, 14b, gptoss and 32b. Each manifest records 768 trial files and 768 response lines, and each run directory holds 768. Every recorded SHA-256, for the settings file, the digest file, the response file, seven scripts and four outputs, equals the file on disk. The weight digests equal the three digest files line for line.

A reader could take one thing wrongly. All four manifests record `commit.head` as 9a53069 with `commit.clean` false. Three of the seven script hashes they record are not those of 9a53069: `analyze_v3.py`, `score_instruments.py` and `splice_test.py` match the tree at 3c077b2, the next commit, which is the one that carries the manifests. The `clean: false` flag says the tree was dirty, and `check` does not compare the block. A reader who checks out the recorded head to find the recorded code gets different files for those three scripts.

What the manifests cover is narrower than `README.md` line 104 and `run_manifest.py` lines 19 to 20 say, as listed under the README above. It is also wider in one respect. Two of the seven hashed files, `known_states/run_known_states.py` and `lib/verdicts.py`, are imported by none of the four scripts whose outputs a manifest lists, so a change to either moves a manifest without moving any number in it. The library the four share is `validation/validate.py`.

## The corpus, the YAML manifests, the run scripts and the logs

A further pass read the 19 YAML manifests, the eight shell scripts and eight logs in `known_states/`, the corpus key, both generators, the 18 corpus documents, the unit tests and the CI file. All 16 archived runs equal their manifests in conditions, trials per condition, model, token limit, temperature and seed. The start and end times in the log of the 8,192-token run are within a second of its archives. The six files in `validation/corpus_eval/` are identical to their namesakes in `corpus_hard/corpus_hard_v3/`. The pass reported that `build_corpus_v3.py` regenerates the twelve documents and that the key matches every seeded document; of those, this audit confirmed by hand only the key's statements on documents 08 and 11. The statements in these files that the 2026-12-28 audit had corrected elsewhere are in the next section.

| File and line | The file says | The documents or the archive say |
|---|---|---|
| `corpus_hard/build_corpus_v3.py` 19 to 22 | The derived value "has to be computed from two facts in different paragraphs", and "the source defines a term in one paragraph and uses it in another". | Every source excerpt in `corpus_hard/corpus_hard_v3/` is one paragraph. In document 08 the two facts are in neighbouring sentences, and in document 09 the definition is the first sentence and the first deadline is the next. |

Loose wording:

- `corpus_hard/build_corpus_v3.py` lines 30 to 31: The clean documents are "written to the same length and density, so nothing about size ... marks a document as seeded". The clean sources run 195, 163, 153, 142, 146 and 142 words, and the seeded ones 161, 135, 142, 131, 132 and 131. Five of the six seeded files are smaller than every clean file.
- `tests/test_no_decision.py` line 3 repeats "the rule every registration before 2026-12-28 fixed", and `.github/workflows/check.yml` line 15 repeats "Reproduce every analysis from the archived runs". Both wordings are covered above.
- `pyproject.toml` lines 15 and 16 pin `requests` and `openai`. No Python file in the repository imports either.

One figure has no source. `corpus_hard/build_corpus.py` lines 7 to 9 cite "The 2026-09-29 positive control" with a "catch rate 1.000". No archive, corpus or script for it is in the repository.

## Agreement across documents

### README.md against RESULTS.md

Every figure in "What it found" and "Known gaps" was paired with its counterpart in `RESULTS.md`, about 65 pairings by hand tally. In all but six, the two files give the same figure with the same denominator, run, model and condition. The six that differ are already listed under the README:

| README line | README.md | RESULTS line | RESULTS.md |
|---|---|---|---|
| 18 | covers "at every level" | 27 | "at every level from 0.25 to 0.75" |
| 20 | "Six predictions were committed before the runs" | 43, 66 | four "before any trial ran"; two "before any splice was computed" |
| 22 | "than either Qwen model did" | 344, 364 | Qwen3.8-27B at 5 of 45 and 1 of 51 |
| 27 | "the 20 ways" | 325 | "13 of 19" for the 14B |
| 105 | "not 1024 as in every Qwen run" | 254, 338 | 2,048, 4,096 and 8,192 for Qwen3.8-27B |
| 111 | "no coverage verdict, prediction or alarm count changed" | 39 | SV2 "read 5 of 5 before that change and reads 4 of 5 after it" |

On line 111 the count of seeds with any alarm did not change at any share, so the README sentence holds as it is most naturally read. SV2's own count changed twice: from 5 to 4 seeds at full lapse, and from 0 to 2 at a lapse of three quarters.

Ten README figures in those lines have no counterpart in `RESULTS.md`. Six traced to the code, the manifests or git and matched. The other four are the smoke test, the manifests of line 104, the hash sentence on line 109 and "moved in the third decimal", all listed above.

### The registrations against RESULTS.md

Every threshold, count, seed, token limit, commit hash and run id that a registration and its section of `RESULTS.md` both state is the same: sections 7, 10, 14, 15 and 16 against the nine registrations. The verdicts `RESULTS.md` reports are the ones the archived analyses print, and each applies the criterion the registration fixed. "P2 failed narrowly" in section 14 is 5 of 45, or 0.111, against a limit of 0.10, and 4 of 45 would have held.

Dates agree, with one difference of calendar. The first Qwen3.8-27B run is dated 2026-12-05 in `run_date` of its manifest, and `RESULTS.md` line 254 says it "finished on 2026-12-06". The run began at 02:26 and ended at 03:11 UTC on 2026-12-06, which is the evening of 2026-12-05 in local time. `RESULTS.md` section 4 dates the third study to 2026-12-01, which is local time for trials stamped 2026-12-02 UTC. Sections 15 and 16 label their times UTC, and sections 4 and 10 carry no label.

### Statements the 2026-12-28 audit corrected that survive elsewhere

| Corrected in RESULTS.md | Where the old statement survives |
|---|---|
| Section 7: the 32B "had not been run on v3". | `corpus_hard/corpus_hard_v3_key.md` lines 14 to 15: "The 32B was not run on v3, so whether it misses these errors is untested; v3 ran on the 7B, the 14B and gpt-oss:20b." `corpus_hard/build_corpus_v3.py` lines 450 to 451 write that sentence. `known_states/manifest_32b_known_states_v3.yaml` line 5 says the 32B "had not run on" the corpus. The archive holds 41 of 41 on 2026-10-01, 54 of 54 in the validation run and 45 of 45 on 2026-12-03, and v3 has since run on Qwen3.8-27B as well. |
| Section 10: 37 of 96 engaged trials at 4,096 tokens. | `known_states/manifest_qwen3_27b_known_states_v3_t8192.yaml` line 5: "the engaged arm left 37 of 96 trials without an answer". The registration has its addendum; the manifest has none. |
| Section 10: "Every other run in this repository used one trial at a time." | Line 3 of `known_states/run_h100_arm_2026-12-05.sh` and of the three `run_h100_arm_t*_2026-12-08.sh` scripts: "8 conditions x 96 trials = 768 serial calls." Each of the four manifests sets 16 parallel trials. The line was true of the first script when it was committed, because the manifest then set one trial at a time; the three later scripts copied it after their manifests said 16. |
| Section 3: the regenerated criteria sweep. | `README.md` line 111, covered above. |
| Section 7: "52 of 52" has no archive. | `corpus_hard/build_corpus_v3.py` lines 5 and 445 and `corpus_hard/corpus_hard_v3_key.md` line 8. Lines 9 to 11 and 445 of the generator and line 8 of the key say the 32B flags "about 62 percent of faithful summaries", and line 11 of the generator cites `probe_v2_1_rationales.txt`, which is not in the repository. The nearest archived figure is 35 of 55, or 0.636, on the v3 corpus. |

The two manifests in this table cannot be corrected in place. Every trial of each run records the SHA-256 of its manifest, and those hashes match the files today.

No other file holds an uncorrected figure. A search of the tracked files outside the two `runs/` folders, `RESULTS.md` and `audits/` found none of 0.252, 0.746, 1.001, 0.417, "in every seed", "no abstentions", "22 of its clean" or "cannot cover".

One more date disagrees with the archive. `known_states/manifest_7b_known_states.yaml` and `known_states/manifest_32b_known_states.yaml` give `run_date: 2026-09-29` on line 11. The trials archived under those ids ran on 2026-10-01. `README.md` line 109 says these manifests were rewritten, and the three pilot manifests carry a placeholder of 2027-01-01.

```bash
sed -n '14,15p' corpus_hard/corpus_hard_v3_key.md
grep -n 'serial calls' known_states/*.sh
grep -n 'run_date' known_states/manifest_*.yaml validation/manifest_*.yaml
```

## Found in passing in RESULTS.md

`RESULTS.md` was outside this audit's scope. Four things in it came up while other files were traced, and none was in the 2026-12-28 audit.

- Line 33: SV3's 40% narrowing "cannot be reached at a quarter". It was reached in 2 of 300 populations, as listed under the README.
- Line 165: The 32B's skim reviewers "quoted the source in 7 of 45 seeded trials". Seven is the count that quoted the key sentence. By the span check, the measure behind the 7B's 22 of 45 in the same write-up, the count is 8 of 45. On the 14B both measures give 6. The gap of 0.844 that follows is right, because it uses on_point. `$RECOUNT skim-key` shows both counts.
- Line 183: `intervals_v3.py` was added "after every v3 run", the wording covered above.
- Line 272: "the empty counts above come from the archives". The table counts trials with no decision. The two counts differ in five cells besides the two the correction on line 277 names: at 1,024 tokens engaged_probe 88 and 87, quote_ignore 58 and 56, quote_ignore_probe 68 and 65, and skim 73 and 72; at 2,048 tokens quote_ignore 19 and 18. No arm changes sides of the 10% limit. `$RECOUNT no-decision` shows both counts for every arm.

## Commands

`audits/numbers_audit_recount.py` takes one word and prints one recount: `timeline`, `no-decision`, `no-decision-where`, `docs`, `skim-key`, `responses`, `paired-rules`, `manifests`, `pilot-seed` or `tally`. For example:

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 python audits/numbers_audit_recount.py timeline
```

## Leads dropped

Fifteen leads from the passes were dropped. Five were not reproduced by hand or rested on a guess: a usage line in `known_states/sweep.py` that was not run as written; the phrase "From 2026-12-02" in `predictions/README.md`, which the file's last line already qualifies; the count of "eight files" with model tables in `HANDOFF.md` line 60, which depends on what counts as a table; a re-creation of the pilot threshold resampling under an assumed sampling scheme; and a claim that SV1 cannot fire at 96 trials a side, tested on nine populations only. Ten were too slight to report, such as a count described as a share in one docstring and the display names of two manifests.

## Not checked

- No request was made to GitHub, so push times rest on the local record and the CI results in `HANDOFF.md` are untraced.
- `known_states/criteria_power.py` was not rerun in full. The suite's 54 rows matched the archived CSV.
- The two citations under "Related methods" in the README and the releases the Nemotron registration describes were not looked up. Neither has a source in the repository.
- The assenting instruction that the five runs of 2026-10-01 used was not checked. The archives do not record it, and those runs have no log.
- The design rules in the docstring of `corpus_hard/build_corpus.py` were not checked, because the corpus it writes is not in the repository.

## Usage

Weekly plan use for all models read 75% before the audit started, 77% after scope item 1, 78% after scope items 2 to 5, and 82% when the checking passes had finished. The stop Brian set was 96%.
