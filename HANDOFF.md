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
| Branches other than `main` exist | Six branches remain from 2026-12-29, and all of their work has been in `main` since the merge commit a450bd2. Their worktrees are under `/Users/moriarty/code/source-engagement-bench-worktrees/`. Confirm it with `git -C /Users/moriarty/code/source-engagement-bench branch --no-merged main`, which should print nothing. Remove no branch and no worktree until Brian says so. |
| None of the above | Go to "Open, to pick up here" and start on item 1. |

## Where things stand (2026-12-29)

- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` holds sixteen results sections on Qwen2.5 7B, 14B and 32B, gpt-oss:20b and Qwen3.8-27B. Three pilots are registered and have not run: Llama-3.3-70B, gpt-oss-120b and Nemotron 3.5 Super VL 120B.
- One session on 2026-12-28 made eight commits, 8e759c2 through 7ed4a48, all pushed by Brian. They hold a numbers audit of RESULTS.md with 15 dated corrections, the README brought up to section 16, the reproduction suite extended from 25 to 36 checks, a rule and an option for trials with no decision, and two scripts that now stop with an error.
- On `main` at the merge commit a450bd2, on 2026-12-29 on macOS, the unit tests read 350 passed and 4 strict xfail, `tests/check_outputs.sh` matched 37 of 37 archived outputs, and `known_states/run_manifest.py check` passed on the four v3 manifests. The newest CI run, at the pushed tip 7ed4a48, shows 96 unit tests passed and 36 `ok` lines with no `DIFF` on Linux, from before the 37th check and the merge.
- A full rerun of `known_states/criteria_power.py`, 2,700 populations in 47 minutes on twelve cores, matched the archived CSV and table byte for byte. The suite reruns one population per cell by default.
- Three sessions ran on the night of 2026-12-28 and each added files only: a statistics review, a numbers audit of everything outside RESULTS.md, and a landscape scan. A fourth session on 2026-12-29 drafted corrections for their confirmed findings on two branches and left fourteen questions for Brian.
- Brian answered all fourteen questions on 2026-12-29, and each answer is committed and recorded below. All of it was merged into `main` on 2026-12-29 in a450bd2, on Brian's word. `main` is not pushed yet.
- The merge was made first on `trial-merge-2026-12-29`, tip 000a9c9, in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/trial-merge`, and that branch was then merged into `main`. Outside this file, `main` equals the trial branch.
- CI's unit-test step installs no scipy, so it will skip the 28 tests in `tests/test_stats_scipy_scripts.py`. With CI's packages and no scipy the unit tests read 322 passed, 1 skipped and 4 strict xfail on 2026-12-29. On this machine the repository's `.venv` supplies scipy when a command runs from inside the repository, which is why the same command reads 350 passed here.

The five branches, all merged into `main`, each still in its own worktree under `/Users/moriarty/code/source-engagement-bench-worktrees/`:

| Branch | Worktree | Tip | What it holds |
|---|---|---|---|
| `stats-review-tests` | `stats-review` | 3b1ea28 | Ten added files. The report is `audits/statistics-review-2026-12-29.md`, with 15 ranked defects and doubts. |
| `numbers-audit-outside-results` | `numbers-audit` | f53c072 | Two added files. The report is `audits/numbers-audit-outside-results-2026-12-29.md`: 19 contradicted statements, 18 figures with no source and about 50 loose wordings. |
| `landscape-scan` | `landscape` | 819a7c5 | `LANDSCAPE.md`, `audits/related-work-2026-12-29.md` with 357 works, and `audits/closest-comparables-2026-12-29.md`. The decision is build distinct, recorded late. |
| `corrections-2026-12-29` | `corrections` | 5674468 | Cut from `main`, 22 commits. It corrects wrong statements and changes nothing a script computes. `audits/corrections-summary-2026-12-29.md` lists every finding with its status. Tests on 2026-12-29: 96 passed, suite 36 of 36. |
| `stats-fixes-2026-12-29` | `stats-fixes` | ecf266b | Cut from `stats-review-tests`, 14 commits beyond it. One commit per defect, each with its regenerated outputs. `audits/stats-fixes-2026-12-29.md` records each decision. Tests on 2026-12-29: 350 passed and 4 strict xfail, suite 36 of 36. |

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

## References (2026-12-29)

- `/Users/moriarty/code/source-engagement-bench/README.md` is the public summary. Its findings and its four practical sections cover every results section.
- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` is the full write-up with its dated corrections.
- `/Users/moriarty/code/source-engagement-bench/predictions/README.md` gives the registration rules: predictions pushed before the first trial, dated addenda for frozen files, and the rule for a trial with no decision.
- `/Users/moriarty/code/source-engagement-bench/tests/check_outputs.sh` is the reproduction suite, with 37 checks. It takes about five minutes on this machine and twelve in CI.
- `/Users/moriarty/code/source-engagement-bench-worktrees/corrections/audits/corrections-summary-2026-12-29.md` lists every finding of the overnight sessions with its status.
- `/Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes/audits/stats-fixes-2026-12-29.md` records each statistics fix and the option Brian chose.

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

1. Brian pushes `main`, which holds the merge in a450bd2 and the 37th suite check in af2e870. CI has run neither on Linux. Done means the push is made and the CI run shows 37 `ok` lines.
2. Brian decides whether CI's unit-test line in `.github/workflows/check.yml` and the same command on line 81 of `README.md` gain `--with scipy==1.18.1`, so that CI runs the 28 scipy tests it would otherwise skip. Done means he has seen the one-line diff and said yes or no.
3. Brian decides when the six merged branches and their worktrees are removed. No session removes them without his word.
4. Four strict xfail tests record doubts Brian chose to leave open: three on the SV1 and SV2 labels in `tests/test_stats_verdicts.py` (question 7), and one in `tests/test_stats_intervals_v3.py` on the seed of `known_states/intervals_v3.py`, which is also one of the analysis seeds. Each fails as recorded. A strict xfail that starts passing fails the test run, so its marker comes off in the same change as the fix.
5. Brian may want the three regenerated outputs of the first 32B run added to the reproduction suite. They are `verify.txt`, `sweep.txt` and `criteria_sweep.txt` under `known_states/runs/known-states-v1-32b/`.
6. Nine of the figures with no source can only be settled by Brian: the second-machine log, the 16-trial smoke test, the 4,000-pilot script, the private screen of 2026-12-24, the mention of Qwen2.5-72B-Instruct, the VPN drops of 2026-12-04, his requests of 2026-12-08, the v2 counts and the positive control of 2026-09-29. The 72B mention is in a frozen registration, and no manifest or run exists for that model, so it may want a dated addendum.
7. Line 104 of `/Users/moriarty/code/source-engagement-bench/README.md` holds a phrase his voice checker flags as an error. It is his sentence, so it was flagged to him and left.
8. Three untracked files are Brian's call: `/Users/moriarty/code/source-engagement-bench/audits/no-decision-options-2026-12-28.md`, `/Users/moriarty/code/source-engagement-bench/uv.lock`, and whether this file stays tracked in a public repo.
9. Two wording calls are Brian's: RESULTS.md line 3 still says every figure can be recomputed and names three models, and the docstring of `known_states/intervals_v3.py` says 8 trials per document. Changing the docstring means rewriting the four v3 manifests.
10. `known_states/intervals_v3.py` and the older loaders (`validation/validate.py`, `known_states/sweep.py`, `verify_arms.py`, `criteria_sweep.py`) still score only the old no-decision rule.
11. The internal address of the inference endpoint is in nine tracked files of this public repo, four of them frozen registrations. Brian has not ruled on it. Do not write the address into any other file.
12. The trial loader is written ten times and model tables sit in eight files. One shared module would replace them, with every suite check still byte for byte the same and the four v3 manifests rewritten. It was held back because it edits the scripts the statistics review reads.
13. The corpus has six seeded documents, and RESULTS section 9 shows that one document per model decides every calibration result. A larger corpus needs Brian's choices on the error mechanisms before anyone drafts it.

## Working mirror (2026-12-29)

The public copy is https://github.com/btmoriarty/source-engagement-bench. Brian pushes; nothing else updates it. No branch other than `main` is on GitHub.
