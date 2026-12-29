# Corrections drafted from the two overnight reports, 2026-12-29

Two reports were written on the night of 2026-12-28 and fixed nothing: `audits/numbers-audit-outside-results-2026-12-29.md` on the branch `numbers-audit-outside-results`, and `audits/statistics-review-2026-12-29.md` on the branch `stats-review-tests`. This file records what was done with each of their findings on 2026-12-29. Every finding was reproduced before it was touched. Nothing is merged and nothing is pushed.

| Branch | Worktree | Cut from | Holds |
|---|---|---|---|
| `corrections-2026-12-29` | `/Users/moriarty/code/source-engagement-bench-worktrees/corrections` | `main` at 79f08a3 | Part A: statements that were wrong, with no change to what any script computes |
| `stats-fixes-2026-12-29` | `/Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes` | `stats-review-tests` at 3b1ea28 | Part B: defects in what the scripts compute, one commit each |

## Counts

| Class | In the reports | Corrected here | Already corrected on `main` | Reproduced and left for Brian | Not reproduced |
|---|---|---|---|---|---|
| Contradicted statements, numbers audit | 19 | 13 | 1 | 5 | 0 |
| Figures with no source, numbers audit | 18 | 0 | 0 | 18, of which 2 were traced to GitHub | 0 |
| Loose wordings, numbers audit | about 50 | 11 | 0 | the others, listed below | 0 |
| Found in passing in `RESULTS.md` | 4 | 3 | 0 | 1 | 0 |
| Ranked items, statistics review | 15 | 4 fixed in code and 1 stated as a limit on `stats-fixes-2026-12-29`, 1 comment corrected here | 0 | 9, with options | 0; items 4 and 11 reproduced in part |

Part B also corrects three printed labels in archived outputs. No registered verdict, prediction or alarm count changes on either branch.

## Questions for Brian, most consequential first

Questions 2, 5, 6, 7 and 10 come from Part B, and `audits/stats-fixes-2026-12-29.md` on that branch gives the options for each in full.

1. **The push record.** Commit b3a719b says what happened run by run and adds an addendum to each of the four registrations of 2026-12-08. `RESULTS.md` never claimed a push for those four runs, so it has no wrong sentence and is unchanged. Should sections 10, 14 and 15 of `RESULTS.md` each carry one sentence that points to the push record?
2. **Section 2's 7B figures.** Commits b8907d9 and d890244 on `stats-fixes-2026-12-29` move four estimates and two interval ends in `RESULTS.md` section 2, listed under "Published figures that move" below. Take both, one or neither? With either version of the document interval, 70 to 87 of 2,000 draws at each level have no estimate and are left out, which is more than the 2.5% tail. Should the text keep the finite upper ends with that limit stated, as d890244 drafts it, or say the interval has no finite upper end?
3. **The registered stop rule.** `predictions/known-states-v3-qwen3-27b.md` says a run that stops before 768 trials is "not rerun under the same manifest id". The first launch began at 16:25:08 UTC on 2026-12-05, failed on trial 0 at 16:26:47 with no completed trial, and printed that it would not be rerun under the id. The archived run is a second launch under the same id. Does a launch with no completed trial fall under the rule? If it does, the registration needs an addendum that says the rule was not followed.
4. **P4 and S2 are scored on the mean of five populations.** The registrations say "over five seeds", and the code compares the mean with each threshold. S2 on the 7B holds on the mean and not on every seed, and a rerun here with the script's own code confirms the audit's figures. At a share of 1.00 the span estimate is 0.719, 0.750, 0.719, 0.667 and 0.771 over the five seeds, against a floor of 0.7, and its mean is 0.725. The probe estimate on seed 20261203 is 0.681 at a share of 0.50 and 0.947 at 0.75, each more than 0.15 off, and the means are 0.522 and 0.780. Should the docstrings of `known_states/analyze_v3.py` and `known_states/splice_test.py` say "the mean of five", and should `RESULTS.md` report the per-seed outcome?
5. **The narrow P4 failure of section 14 (item 3).** The five seeds give 0.403 at a share of 0.25, which is 0.153 off against a limit of 0.15. The expected estimate is 0.333, and 98.1% of 20,000 fresh five-seed batches pass. The registered verdict stands. Should section 14 say the failure is one of about 2% of seed draws?
6. **The instability rule of section 16 (item 6).** The registered rule counts a change from revise to reject as unstable, and 12 of the 43 unstable trials changed only that way or to no decision. On accept or not, engaged reads 5 / 0 / 28 / 18 against 5 / 0 / 22 / 24, skim reads 27 / 0 / 11 / 13 against 24 / 0 / 8 / 19, and the responsive trials go from 29 to 32. Should section 16 carry that as a sensitivity row beside the registered labels?
7. **The labels SV1 and SV2 give when one part is refuted (item 7).** A fix changes INCONCLUSIVE and NOT REPRODUCED labels, moves no alarm count, and needs the 47-minute rerun of `criteria_power.py` to regenerate `criteria-power.csv`. Fix it and run that, or leave the three strict xfails as the record?
8. **Three stale outputs.** `verify.txt`, `sweep.txt` and `criteria_sweep.txt` in `known_states/runs/known-states-v1-32b/` date from 2026-11-10 and no longer match a rerun. The README now says so. Should they be regenerated, which changes one SV4 label at a share of 0.00 and the third decimal of the sweep, or kept as they are?
9. **Three YAML manifests that cannot be edited.** `manifest_32b_known_states_v3.yaml` says the 32B "had not run on" the v3 corpus, `manifest_qwen3_27b_known_states_v3_t8192.yaml` says 37 of 96 trials were left "without an answer", and `manifest_qwen3_27b_known_states_v3_t2048.yaml` repeats "78 of 81". Every trial of each run records the hash of its manifest, so an edit breaks the match. Is a note in the README's known gaps enough?
10. **Smaller choices in the estimators.** Item 5: section 8's document interval rests on six clusters and covered 85.7% of the time at a nominal 95% in simulation; add a sentence, or change the method? Item 1: two Jeffreys tables still print the mean of their draws under the same heading. Item 11: prediction 3 on the 32B prints FAILED on a comparison of 0 with 0, and it also fails at one half. Items 8, 9, 10 and 15 are doubts with a one-sentence option each.
11. **The run date in two older manifests.** `manifest_7b_known_states.yaml` and `manifest_32b_known_states.yaml` give `run_date: 2026-09-29`, and the trials archived under those ids ran on 2026-10-01. These two files were already rewritten, so their hashes do not match the trials. Should the date change to 2026-10-01?
12. **A comment in `tests/check_outputs.sh`.** Line 11 says `lib/verdicts.py` needs pandas and scipy. It imports numpy and pandas; scipy is needed by `sweep.py` and `verify_arms.py`. The file has uncommitted edits in the main checkout, so it was left alone here.
13. **`HANDOFF.md` line 3.** It says every path is absolute and every section is dated. The file holds relative paths such as `tests/check_outputs.sh`, and the headings "Decisions already made" and "Working mirror" carry no date. The count of commits on line 27 was already corrected on `main`.
14. **The 18 figures with no source.** Each is listed below with what would settle it. None could be corrected from the repository.

## Numbers audit: the 19 contradicted statements

| # | Where | The statement | How it was re-verified | Status |
|---|---|---|---|---|
| 1 | `README.md` 41 and 106, `predictions/README.md` 3 and 16 | Each registration is pushed before its first trial. | Commit times from `git log`, trial times from the archives, push times from GitHub's activity log and from `git reflog show origin/main`. Four registrations of 2026-12-08 were pushed after the first trial. | Corrected, b3a719b |
| 2 | `README.md` 19, `RESULTS.md` section 3 | SV3 cannot fire at a lapse of one quarter. | `criteria-power.csv` holds two of 300 populations at 0.25 where SV3 reproduced. | Corrected, c32e017 |
| 3 | `README.md` 105 | Every Qwen run allows 1,024 tokens. | `max_tokens` in the 19 YAML manifests. | Corrected, 3387221 |
| 4 | `README.md` 111 | The outputs of four scripts were regenerated. | `git log` on the three files; a rerun of `sweep.py` and `criteria_sweep.py` on the run differs from the archive. | Corrected, f722815; question 8 |
| 5 | `README.md` 109 | The manifest hashes recorded in the trials will not match the files here. | SHA-256 of every YAML manifest against the hash in every trial: 5 runs differ, 11 match. | Corrected, a2214cc |
| 6 | `README.md` 104, `known_states/run_manifest.py` docstring | A provenance manifest lists every script and output. | The manifest's file list and `CODE` in `run_manifest.py`. | Corrected, a2214cc |
| 7 | `predictions/known-states-v3-qwen3-27b.md` 57 to 58 | The stop rule. | The git-ignored log of the first launch in the main checkout. | Left, question 3 |
| 8 | `known_states/intervals_v3.py` 47 | The seed is not one of `analyze_v3.SEEDS`. | `SEEDS` in `analyze_v3.py`. | Corrected, 3feaac1 |
| 9 | `known_states/sweep.py` 9 to 11 | Three analyses run, the first through `verdicts.py`. | The script's imports and body. | Corrected, f5d1b8a |
| 10 | `known_states/transfer_splits.py` 8 to 9 | The script covers every run with both arms. | `RUN_NAMES`, and the arms and seeded documents of every archived run. | Corrected, f5d1b8a |
| 11 | `tests/check_outputs.sh` 11 | `lib/verdicts.py` needs scipy. | The imports of `lib/verdicts.py`. | Left, question 12 |
| 12 | `known_states/run_manifest.py` 116 to 117 | The shared digest file holds the first three models. | The file holds two lines, for the 7B and the 14B. | Corrected, a2214cc |
| 13 | `HANDOFF.md` 27 | Nine commits from 8e759c2 through 7ed4a48. | `main` already reads eight. | Already corrected on `main` |
| 14 | `HANDOFF.md` 3 | Every path is absolute and every section is dated. | The file's paths and headings. | Left, question 13 |
| 15 | `corpus_hard/build_corpus_v3.py` 19 to 22 | Two facts sit in different paragraphs of the source. | Every source excerpt in `corpus_hard/corpus_hard_v3/` is one paragraph. | Corrected, 94b3101 |
| 16 | `corpus_hard/corpus_hard_v3_key.md` 14 to 15 and the generator; `manifest_32b_known_states_v3.yaml` 5 | The 32B was not run on v3. | Recount from the archives: 41 of 41, 45 of 45 and 54 of 54. The edited generator still writes the 12 documents and the key byte for byte. | Key and generator corrected, 94b3101; the manifest is left, question 9 |
| 17 | `manifest_qwen3_27b_known_states_v3_t8192.yaml` 5 | 37 of 96 engaged trials without an answer. | The archives give 37 empty responses and 38 trials with no decision. | Left, question 9 |
| 18 | Line 3 of four `run_h100_arm` scripts | 768 serial calls. | Each manifest sets 16 parallel trials. | Corrected, f5d1b8a |
| 19 | `manifest_7b_known_states.yaml` and `manifest_32b_known_states.yaml` 11 | `run_date: 2026-09-29`. | The archived trials ran on 2026-10-01. | Corrected to 2026-10-01 on 2026-12-29 after question 11, with a sentence in the README known gaps |

## The push record, as confirmed

All times are UTC on 2026-12-08. GitHub's activity log and the local reflog agree to within a second. The audit's gaps of one to seven seconds between commit and first trial are right.

| Registration | Committed | First trial | Run ended | First push that held it | Results in the same push |
|---|---|---|---|---|---|
| t2048, 1552c01 | 15:40:50 | 15:40:56 | 16:18:42 | 16:54:50 | Yes, 09f8a59 |
| t4096, fbef08f | 16:27:46 | 16:27:53 | 17:20:52 | 16:54:50 | No, the run was 27 minutes in |
| t8192, cf2e9eb | 18:02:43 | 18:02:44 | 18:59:44 | 20:27:56 | Yes, 7f97f60 |
| t8192-s2, c7de0d4 | 19:49:57 | 19:50:03 | 20:45:31 | 20:27:56 | No, the run was 38 minutes in |

The push at 18:02:03 came 40 seconds before the t8192 registration was committed and did not hold it. The 32B registration was pushed 16 seconds before its first trial, and the paired-probe registration 18 minutes before its first trial.

## Numbers audit: the 18 figures with no source

| # | Where | The figure | What would settle it |
|---|---|---|---|
| 1 | `README.md` 19 | "9 of 10" and "7 of 10" seeds; the 7B half has no archived output. | A rerun of the 7B criteria sweep with recorded seeds, or a sentence that gives the 32B half only. |
| 2 | `README.md` 19, `lib/verdicts.py` 5, `criteria_power.py` 5 | Thresholds "committed on 2026-07-02" in a repository that is not public. | A hash or dated excerpt of the design document. |
| 3 | `README.md` 74 | The run on a second machine, CPython 3.12.3 and GCC 13.3.0. | A kept log of that run. |
| 4 | `README.md` 105 | The 16-trial smoke test at 1,024 tokens. | The smoke test's archive, if it exists. |
| 5 | `predictions/known-states-v3-70b-pilot.md` 43 | Thresholds from "4,000 pilots per run". | The resampling script and its seed. |
| 6 | `predictions/known-states-v3-nemotron35-super-120b-pilot.md` 11 | The private screen of 2026-12-24 and its token counts. | The screen's responses. |
| 7 | The same file, 7 | "after Qwen2.5-72B-Instruct"; no manifest or registration exists for that model. | Brian's recollection of whether a 72B run was planned. |
| 8 | `predictions/known-states-v3-qwen3-27b.md` 58 | The VPN "dropped twice on 2026-12-04". | A log, or nothing. |
| 9 | Five registrations | "Brian asked on 2026-12-08", and a Codex review of that date. | Nothing in the repository can. |
| 10 | `predictions/known-states-v3-32b.md` 7, `build_corpus_v3.py` 5 and 445, the key 8 | "52 of 52" on v2 and v2.1, "about 62 percent", and `probe_v2_1_rationales.txt`. | The earlier runs' archives. The nearest archived figure is 35 of 55 on v3. |
| 11 | `known_states/analyze_v3.py` 3 to 4 | Predictions "committed before any run (2026-12-01)". In this repository P1 to P4 first appear in 866cb25, 67 seconds after the first v3 trial began. | The private design document's history. |
| 12 | `run_known_states.py` 77 to 78, `sweep.py` 22, `splice_test.py` 15, `score_instruments.py` 21 and 49 to 50 | Commitments "fixed before the run". | The same. |
| 13 | `validation/validate.py` 32 and 133, `run_known_states.py` 166 | "Corrected 2026-10-01", "Fixed before any response existed". The first commit here is of 2026-11-10. | History from before the repository. |
| 14 | `HANDOFF.md` 28 | "CI matched 36 of 36 on Linux at commit 9a53069". | Settled on 2026-12-29: the log of that commit's workflow run, 52416665388, shows 36 `ok` lines and no `DIFF`, and GitHub shows the run as a success. |
| 15 | `HANDOFF.md` 29 | The full `criteria_power.py` rerun in 47 minutes. | A kept log. It was not rerun. |
| 16 | `HANDOFF.md` 42 | The suite takes "twelve in CI". | Traced: the run at 9a53069 took 12 minutes on GitHub. |
| 17 | `HANDOFF.md` 54 | The 37th check matched on 2026-12-28. | Committing the check. |
| 18 | `corpus_hard/build_corpus.py` 7 to 9 | "The 2026-09-29 positive control" with a catch rate of 1.000. | The control's archive. |

## Numbers audit: loose wordings

Corrected, each where the archive or `RESULTS.md` gives one reading:

| Where | Was | Now | Commit |
|---|---|---|---|
| `README.md` 18 | covers the target "at every level" | "at every level from 0.25 to 0.75" | d3d6acb |
| `README.md` 20 | "Six predictions were committed before the runs." | Four before any trial ran and two before any splice was computed. | d3d6acb |
| `README.md` 22 | "than either Qwen model did" | "than any Qwen2.5 model did" | d3d6acb |
| `README.md` 27 | "on every model"; "the 20 ways" | the four models it was run on; 19 on the 14B | d3d6acb |
| `README.md` 104 | "each v3 run also carries a provenance manifest" | the 7B, 14B, gpt-oss and 32B runs | a2214cc |
| `README.md` 106, `intervals_v3.py` 4, `RESULTS.md` section 8 | added "after every v3 run" | after the four v3 runs archived by then | 3feaac1, 2d20191 |
| `README.md` 111 | "moved in the third decimal" | point estimates by up to 0.009, interval ends by up to 0.06 | f722815 |
| `RESULTS.md` section 7 | the 32B's skim reviewers "quoted the source in 7 of 45" | "quoted the key sentence in 7 of 45" | 2d20191 |
| `run_manifest.py` 16 | the weight block is called "model" | "weights" | a2214cc |
| `RESULTS.md` section 11, `criteria_power.py` 10 | a lapse of L is "a share L of the mixture's trials" | Each trial comes from the assenting arm with probability L; at one quarter the populations hold 10 to 36 assenting trials of 96. | daab6d6 |
| Registrations t4096, t8192, t8192-s2 | an empty answer has "a rationale length of zero" | An addendum paragraph: the archives hold null and never zero. | 92dd8c6 |

Left as written, because the reading is Brian's to choose or the file is frozen:

- `README.md`: "a steady factor of about 1.36" on lines 18 and 110, which Part B item 1 bears on; "Resampling documents in place of trials widens the intervals" on line 24; "the run had no empty responses" on line 105; "Dependencies were unpinned when the trials ran" on line 107; "reruns every analysis" on lines 40 and 78, beside the suite sentence that was not to be touched; the 22nd command of the reproduce block, which rewrites a tracked manifest; "tracked the true engaged share within 0.03" on line 20, a mean of five populations; "the generator" on line 35; "at the engaged rate" on line 20.
- `predictions/README.md`: "named for its manifest id" on line 5, and "the rule every earlier registration fixed" on line 12. Six of the nine registrations state the rule in words.
- Frozen registrations: "before any trial was archived" in the first Qwen3.8-27B addendum; "78 of 81" in the t2048 file; "The lowest was the first Qwen3.8-27B run" in the 70B pilot; "45 seeded documents" where 45 are trials; "differs only in one numeral" in the paired-probe file.
- Scripts whose printed text is in an archived output, which is Part B's: `probe_lift_estimator.py` 129, `criteria_sweep.py` 92 to 94, `validation/validate.py` 302 to 303, and the "12 documents" header of `intervals_v3.py`.
- Other docstrings and comments: `analyze_v3.py` 19 to 22 and `splice_test.py` 17 to 20 on five seeds, which is question 4; `transfer_splits.py` 6 to 7 and 20; `validate.py` 269; `intervals_v3.py` 9 to 10, 17 to 18 and 20; `probe_lift_estimator.py` 21; `run_known_states.py` 3 and 65; `tests/check_outputs.sh` 2 and 55 to 56; `lib/verdicts.py` 102 to 103; `build_corpus_v3.py` 30 to 31; `tests/test_no_decision.py` 3; `.github/workflows/check.yml` 15; `pyproject.toml` 15 and 16.
- `HANDOFF.md` lines 27, 56, 58, 59 and 61, and line 7 of `audits/no-decision-options-2026-12-28.md`, which is untracked in the main checkout.
- `RESULTS.md` section 10: "the empty counts above come from the archives", where the table counts trials with no decision and five cells differ by one to three from the count of empty responses. No arm changes sides of the 10% limit by the audit's recount, which was not re-run here.

## Statistics review: the 15 ranked items

The fixes are on `stats-fixes-2026-12-29`, one commit per item. Each commit holds the code, the regenerated archives, the rewritten manifests, the strict `xfail` turned into a passing test, and a dated paragraph in `RESULTS.md` where a published figure moves.

| # | The finding | Reproduced | Status | Commit |
|---|---|---|---|---|
| 1 | `validation/validate.py` printed the mean of the resampled estimates as the point estimate. | Yes | Fixed in sections 2, 3 and 5 of the script. The two Jeffreys tables are left, question 10. | b8907d9 |
| 2 | `doc_sweep` pooled the calibration trials where its output says they are resampled within each document, and it drops draws with no estimate. | Yes | The pooled resample is fixed. The dropped draws are stated as a limit and left, question 2. | d890244 |
| 3 | P4's narrow failure in section 14 is an outcome of the five seeds. | Yes, 98.1% against the review's 98.0% | Left, question 5 |  |
| 4 | SV1 cannot fire at 96 trials a side. | In part: it can, in 0 to 1.5% of pairs drawn from one population | Stated as a limit in `RESULTS.md` section 11, with the criterion as registered. | 82525e3 |
| 5 | Two columns of the document bootstrap resample six documents under a header that says 12. | Yes | The cluster count is now printed. The method is left, question 10. | 700d431 |
| 6 | The instability rule counts a change from revise to reject. | Yes, exactly | Left, question 6 |  |
| 7 | SV1 and SV2 report INCONCLUSIVE when one part is refuted. | By the three strict xfails | Left, question 7 |  |
| 8 | The Newcombe interval treats paired variants as independent. | By reading the code | Left, question 10 |  |
| 9 | The coverage check in `sweep.py` cannot fail. | By reading the code | Left, question 10. The docstring half is corrected here in f5d1b8a. |  |
| 10 | `criteria_sweep.py` scores one population per level. | By reading the code | Left, question 10 |  |
| 11 | Prediction 3 compares 0 with 0 on the 32B. | In part: it also fails at one half, so a looser comparison prints the same result | Left, question 10 |  |
| 12 | An empty list of draws raises IndexError. | Yes | Fixed in `lib/verdicts.py` and `transfer_splits.py`; an undefined interval reads as INCONCLUSIVE under the existing rule. `validate.sweep` is left. | 3b59d04 |
| 13 | The on-point count and its rate use different denominators. | Yes | Fixed | 946c90c |
| 14 | The seed comment in `intervals_v3.py`. | Yes | Corrected on this branch | 3feaac1 |
| 15 | `doc_sweep` draws evaluation documents separately for the two pools. | By reading the code | Left, question 10 |  |

Two more commits on that branch correct printed labels the numbers audit listed: 9263519 for the probe-lift header, which said 20 splits above rows that show 19, and c687fc5 for the criteria-sweep footer. The last commit, c6d4efb, adds `audits/stats-fixes-2026-12-29.md` and three read-only check scripts.

## Published figures that move if Part B is merged

All are in `RESULTS.md` section 2, on the 7B. `README.md` prints none of them, and its "about 1.36" already matches the corrected value.

| Commit | Where | Old | New |
|---|---|---|---|
| b8907d9, item 1 | Table, 7B estimate at 0.25 / 0.5 / 0.75 / 1 | 0.382 / 0.735 / 1.074 / 1.387 | 0.374 / 0.722 / 1.050 / 1.357 |
| d890244, item 2 | Last bullet, upper end of the document interval at 0.25 | 1.46 | 1.16 |
| d890244, item 2 | Last bullet, upper end of the document interval at 0.75 | 4.00 | 2.85 |

The intervals of the first row, every coverage verdict and the 32B row are unchanged. `validation/runs/validate-7b-corrected.txt` also moves in values that are not published, which the record file on that branch lists. `validate-32b-corrected.txt` is byte for byte the same. The three label commits change one line of `probe-lift-estimator.txt`, the footer of one `criteria_sweep.txt`, and add one line to each of the four intervals outputs, with no number changed.

## Checks

On `corrections-2026-12-29`: 96 unit tests pass, and `tests/check_outputs.sh` prints 36 lines beginning `ok` and exits 0 at the last commit that changes a script. On `stats-fixes-2026-12-29` at c6d4efb: 347 unit tests pass with 4 strict xfails, three for item 7 and one for item 14, and the suite prints 36 lines beginning `ok` and exits 0.

## Manifests on the corrections branch

The provenance manifests were rewritten once, in 3feaac1, after the comment at `known_states/intervals_v3.py` line 47 changed. In each of the four, the bytes and sha256 of `intervals_v3.py` and the recorded head moved and nothing else. `run_manifest.py check` reports "manifest matches" for all four.

## Merging the two branches

A trial merge of the two branches, made in memory with `git merge-tree`, conflicts in five files. Four are the provenance manifests, which both branches rewrite: after merging both, run `known_states/run_manifest.py write` for 7b, 14b, gptoss and 32b, then `check`. The fifth is `RESULTS.md` section 11, where each branch adds a paragraph after the correction of 2026-12-28; both paragraphs stay. After the merge the strict xfail `test_the_seed_should_not_be_one_of_the_analysis_seeds` still fails as recorded, because it tests the seed and not the comment, and it can be rewritten or removed then.

One more step follows the merge. On 2026-12-29 this branch regenerated `verify.txt`, `sweep.txt` and `criteria_sweep.txt` in `known_states/runs/known-states-v1-32b/` (question 8). Commit c687fc5 on `stats-fixes-2026-12-29` changes the footer that `known_states/criteria_sweep.py` prints, so after both branches are merged that run's `criteria_sweep.txt` has to be regenerated once more. The reproduction suite does not check the three files, so nothing else will report the difference.

## Seen in passing

GitHub shows three failed workflow runs, on the pushes of 2026-12-08 at 21:02 and 22:53 UTC and of 2026-12-25 at 00:53 UTC. They were not examined.
