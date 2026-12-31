# source-engagement-bench: Handoff, start here

Read this before doing anything in this repo. It is the file a fresh session resumes from.

## First step: find the state (2026-12-29)

Run these three commands, then act on every row of the table that matches, from the top.

```bash
git -C /Users/moriarty/code/source-engagement-bench status -sb
git -C /Users/moriarty/code/source-engagement-bench branch --list -v
gh run list -R btmoriarty/source-engagement-bench -L 3
```

| What the commands show | What to do |
|---|---|
| `main` is ahead of `origin/main` | Give Brian the push command: `git -C /Users/moriarty/code/source-engagement-bench push origin main`. He pushes; a session never does. |
| The newest CI run is queued or in progress | Wait for it yourself: run `gh run watch <id> -R btmoriarty/source-engagement-bench --exit-status` in the background and carry on when it ends. Tell Brian only this: "CI is still running on <commit>. I am waiting on it and will go on when it ends." |
| The newest CI run failed | Read `gh run view <id> -R btmoriarty/source-engagement-bench --log-failed`, find the cause, and show Brian the fix as a diff before any commit. |
| Branches other than `main` exist | None should. The six branches of 2026-12-29 were merged into `main` in a450bd2, the branch `shared-loader-2026-12-30` in 4d6e185 and the branch `no-decision-four-scripts-2026-12-30` (tip 8500c36) in 4e5c3bc, and Brian had each of them and its worktree removed on the day it was merged. A branch that shows here is new work: read `git -C /Users/moriarty/code/source-engagement-bench log main..<branch> --oneline` and tell Brian what it holds. Merge nothing and delete nothing until he says so. |
| None of the above | Go to "Open, to pick up here" and start on item 1. |

## Where things stand (2026-12-29)

- Added 2026-12-30, later the same day. Brian asked for the no-decision option in the remaining scripts and had it merged into `main` in 4e5c3bc. Commit 7cec26e adds it to `key_splice.py`, `probe_lift_estimator.py`, `transfer_splits.py` and `criteria_power.py`, with 13 tests in `tests/test_no_decision_four_scripts.py`. Commit 8500c36 adds it to `paired_probe.py`, with five tests in `tests/test_stats_known_states.py`. `criteria_power.py` refuses the option on the archived CSV path, because that CSV holds the old rule. In `paired_probe.py` the rule reaches the labels of part 2 only, and the two comparisons between runs stay on the decisions as recorded, as the registration has them. On the archived runs every figure is the same under both rules in all five scripts. On `main` at 4e5c3bc on macOS the unit tests read 385 passed and 4 strict xfail, `tests/check_outputs.sh` matched 37 of 37, and the four manifests check. None of the five scripts is among the code a manifest hashes.

- Added 2026-12-30. Brian asked for the shared trial loader and had it merged into `main` in 4d6e185 the same day. Commit 86da980 holds the code: a new module, `lib/trial_loader.py`, reads the archived trials for the ten loaders and holds the no-decision rule and the lists of runs, and five scripts gained `--no-decision`: `intervals_v3.py`, `verify_arms.py`, `sweep.py`, `criteria_sweep.py` and `validation/validate.py`. Commit dbf7150 holds the four v3 manifests, each written from the clean tree at 86da980, and `known_states/run_manifest.py` now hashes `lib/trial_loader.py` with the other code. On `main` at 4d6e185 on macOS the unit tests read 367 passed and 4 strict xfail, `tests/check_outputs.sh` matched 37 of 37, and the four manifests check. The manifests record 86da980 and not the merge commit, and the check does not compare that field.

- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` holds sixteen results sections on Qwen2.5 7B, 14B and 32B, gpt-oss:20b and Qwen3.8-27B. Three pilots are registered and have not run: Llama-3.3-70B, gpt-oss-120b and Nemotron 3.5 Super VL 120B.
- One session on 2026-12-28 made eight commits, 8e759c2 through 7ed4a48, all pushed by Brian. They hold a numbers audit of RESULTS.md with 15 dated corrections, the README brought up to section 16, the reproduction suite extended from 25 to 36 checks, a rule and an option for trials with no decision, and two scripts that now stop with an error.
- On `main` at the merge commit a450bd2, on 2026-12-29 on macOS, the unit tests read 350 passed and 4 strict xfail, `tests/check_outputs.sh` matched 37 of 37 archived outputs, and `known_states/run_manifest.py check` passed on the four v3 manifests. Brian pushed `main` at 8b90f6e on 2026-12-29, and the CI run on it, 52641533803, succeeded on Linux: 37 `ok` lines with no `DIFF`, and 322 unit tests passed, 1 skipped and 4 xfailed.
- A full rerun of `known_states/criteria_power.py`, 2,700 populations in 47 minutes on twelve cores, matched the archived CSV and table byte for byte. The suite reruns one population per cell by default.
- Three sessions ran on the night of 2026-12-28 and each added files only: a statistics review, a numbers audit of everything outside RESULTS.md, and a landscape scan. A fourth session on 2026-12-29 drafted corrections for their confirmed findings on two branches and left fourteen questions for Brian.
- Brian answered all fourteen questions on 2026-12-29, and each answer is committed and recorded below. All of it was merged into `main` on 2026-12-29 in a450bd2, on Brian's word. Brian pushed it the same day.
- The merge was made first on a trial branch, tip 000a9c9, and that branch was then merged into `main`. On 2026-12-29, on Brian's word, the six branches were deleted with `git branch -d` and their worktrees removed. Every tip is still reachable from `main`, and `main` is the only branch.
- The skip in that CI run was the 28 tests of `tests/test_stats_scipy_scripts.py`, because the unit-test command installed no scipy. Commit 1a37b49 adds `--with scipy==1.18.1` to the command in `.github/workflows/check.yml` and in `README.md`. Brian pushed it on 2026-12-29 at 7d380a9, and the CI run on that tip, 52643729381, succeeded on Linux with 350 unit tests passed, 4 xfailed and nothing skipped, and 37 `ok` lines with no `DIFF`. Run from inside the repository on this machine, the command reads 350 passed with or without the scipy pin, because the repository's `.venv` supplies scipy.
- Commit d69178a, on 2026-12-29, replaces the README's "Related methods" with "Related work" in nine strands and 28 added references, and adds a sentence to two findings: the span check crediting a reviewer who quotes without reading repeats the citation results of Wallat et al. (2025) and Abbas et al. (2026), and calibration that does not transfer is the spectrum effect of diagnostic testing. A subagent opened a source page for each added work that day, and every link resolved. `LANDSCAPE.md` asked for both changes.

The five branches that were merged, each now deleted, with the tip that `main` contains:

| Branch | Tip | What it holds |
|---|---|---|
| `stats-review-tests` | 3b1ea28 | Ten added files. The report is `audits/statistics-review-2026-12-29.md`, with 15 ranked defects and doubts. |
| `numbers-audit-outside-results` | f53c072 | Two added files. The report is `audits/numbers-audit-outside-results-2026-12-29.md`: 19 contradicted statements, 18 figures with no source and about 50 loose wordings. |
| `landscape-scan` | 819a7c5 | `LANDSCAPE.md`, `audits/related-work-2026-12-29.md` with 357 works, and `audits/closest-comparables-2026-12-29.md`. The decision is build distinct, recorded late. |
| `corrections-2026-12-29` | 5674468 | Cut from `main`, 22 commits. It corrects wrong statements and changes nothing a script computes. `audits/corrections-summary-2026-12-29.md` lists every finding with its status. Tests on 2026-12-29: 96 passed, suite 36 of 36. |
| `stats-fixes-2026-12-29` | ecf266b | Cut from `stats-review-tests`, 14 commits beyond it. One commit per defect, each with its regenerated outputs. `audits/stats-fixes-2026-12-29.md` records each decision. Tests on 2026-12-29: 350 passed and 4 strict xfail, suite 36 of 36. |

Brian's answers to the fourteen questions, in the order of `audits/corrections-summary-2026-12-29.md`:

| Question | Answer | Where |
|---|---|---|
| 1. Four registrations of 2026-12-08 reached GitHub after their first trial | Sections 10, 14 and 15 of RESULTS.md each gain a sentence that points to the push record in `predictions/README.md`. | corrections, 6bb3c16 |
| 2. Document draws with no denominator in `validation/validate.py` | Both fixes are taken. Such a draw counts as unbounded, so the 7B document interval has no finite upper end, and the output prints the count. | stats-fixes, d505e8f |
| 3. The first Qwen3.8-27B launch | The registration gains an addendum saying its stop rule applied and was not followed, and section 10 gains a sentence. | corrections, 50c3e48 |
| 4. "Over five seeds" in P4 and S2 | It means the mean of five seeds. The docstrings and the rules file now say so, and section 4 reports the seeds one by one. | corrections, ebeac61 |
| 5. The narrow P4 failure in section 14 | One dated paragraph gives the seed draw behind it. The verdict stands. | stats-fixes, f415d7f |
| 6. The "unstable" label in section 16 | A dated sensitivity row scores a change across accept only. | stats-fixes, 06515ac |
| 7. INCONCLUSIVE labels from SV1 and SV2 | `lib/verdicts.py` and the three strict xfails stay. The Limits section gains a bullet. | stats-fixes, 46fc8bf |
| 8. Three stale outputs of the first 32B run | `verify.txt`, `sweep.txt` and `criteria_sweep.txt` are regenerated. | corrections, 634f41d |
| 9. Three v3 manifest descriptions the results corrected | The manifests stay, because each trial records its manifest's hash. The README known gaps gain a bullet. | corrections, 6853859 |
| 10. Seven smaller choices in the estimators | Two table headings are renamed and three limits are written into sections 3 and 8. The record gives the decision for items 1, 5, 8, 9, 10, 11 and 15. | stats-fixes, ecf266b |
| 11. `run_date` in the two v1 manifests | Both change from 2026-09-29 to 2026-10-01, and the README says so. | corrections, e752ea5 |
| 12. The scipy comment in `tests/check_outputs.sh` | Corrected on `main`, in the commit that adds the 37th check. | main, af2e870 |
| 13. A false sentence in this file | Removed on 2026-12-28. | main, 79f08a3 |
| 14. The 18 figures with no source | They stay as written. Figure 14 is settled by the CI log. | corrections, 5674468 |

## Already checked, do not repeat (2026-12-29)

- Every figure in RESULTS.md against the archive. The record is `/Users/moriarty/code/source-engagement-bench/audits/RESULTS-audit-2026-12-28.md`.
- The no-decision counts in every run and the verdicts each rule moves. The record is `/Users/moriarty/code/source-engagement-bench/audits/no-decision-options-2026-12-28.md`, which is untracked.
- That the default output of `analyze_v3.py`, `splice_test.py`, `score_instruments.py`, `transfer_splits.py` and `criteria_power.py` is unchanged by the edits of 2026-12-28.
- The push times of every registration, against GitHub's activity log and the local reflog. They agree.
- P4 and S2 seed by seed on every run. No P4 verdict depends on the reading, and S2 on the 7B does.
- The trial dates and the recorded manifest hash of every archived run. In the eleven v3 runs the hash matches the manifest here, and in the three runs before v3 it does not, as the README says.
- Every bench figure on Brian's plain-English page of 2026-12-25, against `README.md` and `RESULTS.md` at ceec3ea. All of them still hold. Four outside claims on that page were checked against public sources the same day, and the record is `/Users/moriarty/code/source-engagement-bench/audits/outside-claims-check-2026-12-29.md`, committed in 2218eaf.

## References (2026-12-29)

- `/Users/moriarty/code/source-engagement-bench/README.md` is the public summary. Its findings and its four practical sections cover every results section.
- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` is the full write-up with its dated corrections.
- `/Users/moriarty/code/source-engagement-bench/predictions/README.md` gives the registration rules: predictions pushed before the first trial, dated addenda for frozen files, and the rule for a trial with no decision.
- `/Users/moriarty/code/source-engagement-bench/tests/check_outputs.sh` is the reproduction suite, with 40 checks since commit 4da181c on 2026-12-31. It takes about five minutes on this machine and twelve in CI.
- `/Users/moriarty/code/source-engagement-bench/audits/corrections-summary-2026-12-29.md` lists every finding of the overnight sessions with its status.
- `/Users/moriarty/code/source-engagement-bench/audits/stats-fixes-2026-12-29.md` records each statistics fix and the option Brian chose.

## Decisions already made, do not relitigate without Brian (2026-12-29)

- 2026-12-02: A new study's predictions are committed to `predictions/` and pushed before its first trial.
- 2026-12-02: A frozen registration is never edited; a change goes in a dated addendum at the end of the file.
- 2026-12-28: The audit's findings went into RESULTS.md as dated corrections, with addenda to two registrations.
- 2026-12-28: In every registration from this date, a trial with no decision stays in the denominator and does not count as a flag, with a 10% cap per arm and the old flag rule reported beside it. Earlier registrations keep the flag rule. The three verdict scripts score the new rule with `--no-decision accept`.
- 2026-12-28: Brian sees a diff before every commit and runs every push himself.
- 2026-12-29: No threshold, registered prediction or verdict rule in `lib/verdicts.py` changes to make a result come out differently. A doubt about one is written into RESULTS.md as a dated limit.
- 2026-12-29: A manifest whose hash the trials recorded is not edited. A manifest whose hash already differs from the trials can take a factual correction, recorded in the README.
- 2026-12-29: A sentence added to RESULTS.md after a run carries a label with its date, such as "Correction (2026-12-29)" or "Limit (added 2026-12-29)".
- 2026-12-29: The allowance to run sessions to 96% of weekly use covered the night of 2026-12-28 only. The standing ceiling is 80%.

## Open, to pick up here (2026-12-29)

1. The source check of 2026-12-29 found the scan's wording ahead of its sources in two places, and `LANDSCAPE.md` still carries both. It says the span check failing both ways repeats the citation work, and the two papers support only the failure where a quote is credited without reading. It dates the spectrum effect to 1978, and the 1978 paper describes the problem while Mulherin and Miller proposed the term in 2002. The README follows the sources. Done means Brian has said whether `LANDSCAPE.md` gets a dated correction.
2. The same check found small errors in nine entries of `audits/related-work-2026-12-29.md`, and the record is unchanged. Wallat et al.: the published title is "Correctness is not faithfulness in retrieval augmented generation attributions", DOI 10.1145/3731120.3744592. Snow et al.: the title's punctuation, and "using a small gold set" is not in the abstract. McIntosh et al. (2014): the subtitle is missing. Checco et al. (2020): "examines countermeasures" is not in the abstract. Clymer et al.: the abstract says five strategies and the body six. DeMillo et al.: the indexed abstract states only the coupling effect. Parasuraman, Molloy and Singh: an abstract exists on OpenAlex, so the entry leaves the no-abstract list. Godlee et al.: "founding" is the record's judgment, and Baxt et al. appeared the same year. Niessen et al. (2016): the description could not be confirmed against an abstract, which is why the README leaves that work out. Done means the nine entries are corrected with a dated note.
3. Three strands of the README's related work are thin, and the record has unchecked candidates for each: a rater-error model beyond Dawid and Skene (Hovy et al., 2013; Raykar and Yu, 2012), a canary or proficiency-test study (Hofer and Schwaninger, 2005; Mejia et al., 2020), and a paper on the looks-good-to-me approval (Doğan and Tüzün, 2022). Each needs its source page opened before it is cited.
4. Three claims about the error-injection study of Fang and colleagues need the SSRN PDF, which refused automated loading: that early planted scores predicted later real catches, that detection did not drop within three-week periods, and that reviews got about 24% faster. The abstract and the institute's summary say higher injection lengthened review time, so the third may be wrong. Brian can open the paper at https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7108438. A September 2026 revision added three co-authors, so the five-author citation in `audits/related-work-2026-12-29.md` and `LANDSCAPE.md` matches the earlier version only. Done means Brian has read the PDF and the record carries what it says.
5. The order of further work proposed to Brian on 2026-12-29, of which he has agreed only the first step: the no-decision rule in the older scripts and one shared trial loader, done on 2026-12-30, then a larger corpus with typed errors, then existing instruments scored as they stand, then an interval comparison, then a study with human reviewers. `LANDSCAPE.md` says further building should go to those gaps and not to more models on the same documents, so the three registered pilots on larger models are Brian's call.
6. Four strict xfail tests record doubts Brian chose to leave open: three on the SV1 and SV2 labels in `tests/test_stats_verdicts.py` (question 7), and one in `tests/test_stats_intervals_v3.py` on the seed of `known_states/intervals_v3.py`, which is also one of the analysis seeds. Each fails as recorded. A strict xfail that starts passing fails the test run, so its marker comes off in the same change as the fix.
7. Brian asked on 2026-12-30 for the three regenerated outputs of the first 32B run in the reproduction suite: `verify.txt`, `sweep.txt` and `criteria_sweep.txt` under `known_states/runs/known-states-v1-32b/`. Done on 2026-12-31 in commit 4da181c: the three checks are in `tests/check_outputs.sh`, three phrases changed in `README.md` (lines 79 and 181), and the suite read 40 of 40 on macOS. `verify_arms.py` exits 1 on that run because the construction does not hold there, and the check requires that status. CI has not yet run these checks on Linux. If `git -C /Users/moriarty/code/source-engagement-bench log origin/main --oneline -1` shows 4da181c or a later commit, Brian has pushed, and `gh run list --repo btmoriarty/source-engagement-bench --limit 1` gives the result; the run should show 40 `ok` lines. If `origin/main` is still at ef21797, Brian has not pushed yet, and he runs every push himself.
8. Nine of the figures with no source can only be settled by Brian: the second-machine log, the 16-trial smoke test, the 4,000-pilot script, the private screen of 2026-12-24, the mention of Qwen2.5-72B-Instruct, the VPN drops of 2026-12-04, his requests of 2026-12-08, the v2 counts and the positive control of 2026-09-29. The 72B mention is in a frozen registration, and no manifest or run exists for that model, so it may want a dated addendum.
9. Line 170 of `/Users/moriarty/code/source-engagement-bench/README.md` holds a phrase his voice checker flags as an error. It is his sentence, so it was flagged to him and left.
10. Three untracked files are Brian's call: `/Users/moriarty/code/source-engagement-bench/audits/no-decision-options-2026-12-28.md`, `/Users/moriarty/code/source-engagement-bench/uv.lock`, and whether this file stays tracked in a public repo. It has been public since the push of 2026-12-29.
11. Two wording calls are Brian's: RESULTS.md line 3 still says every figure can be recomputed and names three models, and the docstring of `known_states/intervals_v3.py` says 8 trials per document. Changing the docstring means rewriting the four v3 manifests.
12. Done on 2026-12-30: `known_states/key_splice.py`, `probe_lift_estimator.py`, `transfer_splits.py`, `criteria_power.py` and `paired_probe.py` take `--no-decision accept`, merged into `main` in 4e5c3bc. Thirteen scripts now take the option. Two scripts in `known_states/` are left as they are by design: `pilot_check.py` scores the plain rule and `no_decision_sensitivity.py` scores both. One side effect is open: `audits/mutation_check.py` quotes lines of the analysis scripts by line number and stops when a line has moved, and its numbers have pointed at the older text since the shared loader. Brian has seen the finding, and on 2026-12-30 he said the audit stays as it is: 233 of its 253 quoted lines have moved. Brian pushed `main` at ef21797 on 2026-12-30, and the CI run on it, 52894886178, succeeded on Linux: 385 unit tests passed and 4 xfailed, and the suite printed 37 `ok` lines with no `DIFF`.
13. The internal address of the inference endpoint is in nine tracked files of this public repo, four of them frozen registrations. Brian has not ruled on it. Do not write the address into any other file.
14. Done on 2026-12-30: the shared trial loader is in `main`, and Brian had the branch `shared-loader-2026-12-30` (tip dbf7150) and its worktree removed. Brian pushed `main` at f21412f the same day, and the CI run on it, 52788819856, succeeded on Linux: 367 unit tests passed and 4 xfailed, and the suite printed 37 `ok` lines with no `DIFF`, the four manifests among them.
15. The corpus has six seeded documents, and RESULTS section 9 shows that one document per model decides every calibration result. A larger corpus needs Brian's choices on the error mechanisms before anyone drafts it.
16. Brian said on 2026-12-31 that the roadmap has to address checks in multi-agent systems, quoting this sentence: "The gap is that the bench has tested single reviewers so far, not agents working together." The repo has no roadmap file, and the order of further work is item 5 above. An entry was drafted and shown to him that day, and he has not agreed it. The draft holds three questions, each on reviewers whose state is built. Deference: a second reviewer receives the source, the summary and a first review, and the question is whether its catch rate on seeded documents falls when the first review approved without engaging. Borrowed evidence: a second reviewer can copy quotes from the first review, those quotes are in the source, and the question is whether the span check still separates an engaged second reviewer from an assenting one. Counted approvals: several reviewers report to an aggregator, and the questions are whether the probe still estimates the engaged share when the reviewers saw each other's verdicts and whether a majority of approvals hides a panel in which no reviewer engaged. The drafted steps, in order: a landscape scan of work on agents reviewing agents, recorded as a dated addition to `LANDSCAPE.md` before any design; a design note and a registration under `predictions/` before any trial; a two-reviewer chain that uses the archived reviews of the third study (the `-responses.jsonl` files under `known_states/runs/`) as the first review; then a panel with an aggregator. The draft places the work after the larger corpus of item 15, because a chain study on six seeded documents would inherit the result of RESULTS section 9. No scan, design or code exists for it yet.

## Working mirror (2026-12-29)

The public copy is https://github.com/btmoriarty/source-engagement-bench. Brian pushes; nothing else updates it. No branch other than `main` is on GitHub.
