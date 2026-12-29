# source-engagement-bench: Handoff, start here

Read this before doing anything in this repo. It is the file a fresh session resumes from.

## First step: find the state (2026-12-28)

Run these three commands, then act on the first row of the table that matches.

```bash
git -C /Users/moriarty/code/source-engagement-bench status -sb
git -C /Users/moriarty/code/source-engagement-bench branch --list
gh run list -R btmoriarty/source-engagement-bench -L 3
```

| What the commands show | What to do |
|---|---|
| `tests/check_outputs.sh` and `README.md` are modified and uncommitted | The 37th suite check, for `known_states/check_prompts.py`, is waiting for Brian's OK. Show him `git -C /Users/moriarty/code/source-engagement-bench diff` and ask whether to commit. Do not redo the work. |
| `main` is ahead of `origin/main` | Give Brian the push command: `git -C /Users/moriarty/code/source-engagement-bench push origin main`. He pushes; a session never does. |
| The newest CI run is queued or in progress | Wait for it yourself: run `gh run watch <id> -R btmoriarty/source-engagement-bench --exit-status` in the background and carry on when it ends. Tell Brian only this: "CI is still running on <commit>. I am waiting on it and will go on when it ends." |
| The newest CI run failed | Read `gh run view <id> -R btmoriarty/source-engagement-bench --log-failed`, find the cause, and show Brian the fix as a diff before any commit. |
| Branches other than `main` exist | They come from the overnight sessions of 2026-12-28: `stats-review-tests` in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/stats-review`, `landscape-scan` in `/Users/moriarty/code/source-engagement-bench-worktrees/landscape`, `numbers-audit-outside-results` in `/Users/moriarty/code/source-engagement-bench-worktrees/numbers-audit`, and two branches of drafted corrections from 2026-12-29, `corrections-2026-12-29` in `/Users/moriarty/code/source-engagement-bench-worktrees/corrections` and `stats-fixes-2026-12-29` in `/Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes`. For each, read `git -C /Users/moriarty/code/source-engagement-bench log main..<branch> --oneline` and the diff, and tell Brian what it holds and whether its tests pass. Merge nothing and remove no worktree until he says so. |
| None of the above | Go to "Open, to pick up here" and start on item 1. |

## Where things stand (2026-12-28)

- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` holds sixteen results sections on Qwen2.5 7B, 14B and 32B, gpt-oss:20b and Qwen3.8-27B. Three pilots are registered and have not run: Llama-3.3-70B, gpt-oss-120b and Nemotron 3.5 Super VL 120B.
- One session on 2026-12-28 made eight commits, 8e759c2 through 7ed4a48, all pushed by Brian. They hold a numbers audit of RESULTS.md with 15 dated corrections, the README brought up to section 16, the reproduction suite extended from 25 to 36 checks, a rule and an option for trials with no decision, and two scripts that now stop with an error.
- The unit tests number 96 and pass. `tests/check_outputs.sh` matched 36 of 36 archived outputs on macOS, and CI matched 36 of 36 on Linux at commit 9a53069.
- A full rerun of `known_states/criteria_power.py`, 2,700 populations in 47 minutes on twelve cores, matched the archived CSV and table byte for byte. The suite reruns one population per cell by default.

## Already checked on 2026-12-28, do not repeat

- Every figure in RESULTS.md against the archive. The record is `/Users/moriarty/code/source-engagement-bench/audits/RESULTS-audit-2026-12-28.md`.
- The no-decision counts in every run and the verdicts each rule moves. The record is `/Users/moriarty/code/source-engagement-bench/audits/no-decision-options-2026-12-28.md`, which is untracked.
- That the default output of `analyze_v3.py`, `splice_test.py`, `score_instruments.py`, `transfer_splits.py` and `criteria_power.py` is unchanged by the day's edits.

## References (2026-12-28)

- `/Users/moriarty/code/source-engagement-bench/README.md` is the public summary. Its findings and its four practical sections cover every results section.
- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` is the full write-up with its dated corrections.
- `/Users/moriarty/code/source-engagement-bench/predictions/README.md` gives the registration rules: predictions pushed before the first trial, dated addenda for frozen files, and the rule for a trial with no decision.
- `/Users/moriarty/code/source-engagement-bench/tests/check_outputs.sh` is the reproduction suite. It takes about five minutes on this machine and twelve in CI.

## Decisions already made (do not relitigate without Brian)

- 2026-12-02: A new study's predictions are committed to `predictions/` and pushed before its first trial.
- 2026-12-02: A frozen registration is never edited; a change goes in a dated addendum at the end of the file.
- 2026-12-28: The audit's findings went into RESULTS.md as dated corrections, with addenda to two registrations.
- 2026-12-28: In every registration from this date, a trial with no decision stays in the denominator and does not count as a flag, with a 10% cap per arm and the old flag rule reported beside it. Earlier registrations keep the flag rule. The three verdict scripts score the new rule with `--no-decision accept`.
- 2026-12-28: Brian sees a diff before every commit and runs every push himself.

## Open, to pick up here (2026-12-28)

1. Commit the 37th suite check once Brian approves it. It reruns `known_states/check_prompts.py` on seven manifests and matched `known_states/runs/check-prompts.txt` byte for byte on 2026-12-28. Done means it is committed, pushed by Brian, and green in CI.
2. Brian decides what to do with the three overnight branches. All three sessions ran on the night of 2026-12-28 and finished at 82% weekly use. Each added files only, and no defect any of them found has been fixed. Nothing is merged or pushed.
   - `stats-review-tests`, tip 3b1ea28, ten added files. The unit suite there reads 340 passed and 10 strict xfail, rerun from this checkout on 2026-12-28. The report is `audits/statistics-review-2026-12-29.md`, with 15 ranked defects and doubts. The first two would move figures in section 2 of `RESULTS.md`: `validation/validate.py` line 162 prints the mean of the resampled estimates as the point estimate, and lines 196 to 209 drop document draws and pool calibration trials across documents.
   - `numbers-audit-outside-results`, tip f53c072, two added files. The report is `audits/numbers-audit-outside-results-2026-12-29.md`: 19 contradicted statements, 18 untraceable figures and about 50 loose wordings in about 1,840 figures. Its first finding is that four registrations of 2026-12-08 (t2048, t4096, t8192 and t8192-s2) reached GitHub after their first trial, although each was committed before it. GitHub's own activity log, read on 2026-12-28 with `gh api repos/btmoriarty/source-engagement-bench/activity`, gives the same push times as the local record: 16:54:50, 18:02:03 and 20:27:56 UTC. `README.md` and `predictions/README.md` say each registration is pushed before its run.
   - `landscape-scan`, tip 819a7c5, three added files: `LANDSCAPE.md`, `audits/related-work-2026-12-29.md` with 357 works, and `audits/closest-comparables-2026-12-29.md`. The decision is build distinct, recorded late, with two findings to be written as repeats of known results: the span check failing both ways, and calibration that does not transfer across documents.
   - `corrections-2026-12-29`, tip 1163f58, cut from `main`: twelve commits that correct wrong statements and change nothing a script computes, plus `audits/corrections-summary-2026-12-29.md`, which lists every finding with its status and fourteen questions for Brian. The first commit, b3a719b, adds a push record to `predictions/README.md` and an addendum to each of the four registrations of 2026-12-08; the diff of each registration is additions only. The unit tests there read 96 passed, rerun from this checkout on 2026-12-29.
   - `stats-fixes-2026-12-29`, tip c6d4efb, cut from `stats-review-tests`: nine commits, one per defect, each with its regenerated outputs and a drafted correction, and `audits/stats-fixes-2026-12-29.md` with the options left to Brian. Two commits move published figures, both in section 2 of `RESULTS.md`: b8907d9 changes the 7B estimates from 0.382 / 0.735 / 1.074 / 1.387 to 0.374 / 0.722 / 1.050 / 1.357, and d890244 changes the upper ends of the document interval from 1.46 and 4.00 to 1.16 and 2.85. No threshold, registered prediction or verdict changes. The unit tests there read 347 passed and 4 strict xfail and the reproduction suite read 36 of 36, rerun from this checkout on 2026-12-29.
   - The two correction branches conflict with each other in `RESULTS.md` and in the four v3 manifests. Merge one, then the other, resolve `RESULTS.md` by hand and rewrite the manifests with `known_states/run_manifest.py write`. The uncommitted suite sentence in `README.md` applies cleanly on top of `corrections-2026-12-29`.
   Done means Brian has seen each branch's diff and has said which to merge and which findings to correct.
3. Three untracked files are Brian's call: `/Users/moriarty/code/source-engagement-bench/audits/no-decision-options-2026-12-28.md`, `/Users/moriarty/code/source-engagement-bench/uv.lock`, and whether this file stays tracked in a public repo.
4. Two wording calls are Brian's: RESULTS.md line 3 still says every figure can be recomputed and names three models, and the docstring of `known_states/intervals_v3.py` says 8 trials per document. Changing the docstring means rewriting the four v3 manifests.
5. `known_states/intervals_v3.py` and the older loaders (`validation/validate.py`, `known_states/sweep.py`, `verify_arms.py`, `criteria_sweep.py`) still score only the old no-decision rule.
6. The internal address `10.246.103.60:8000` is in nine tracked files of this public repo, four of them frozen registrations. Brian has not ruled on it.
7. The trial loader is written ten times and model tables sit in eight files. One shared module would replace them, with every suite check still byte for byte the same and the four v3 manifests rewritten. It was held back from the overnight sessions because it edits the scripts the statistics review reads.
8. The corpus has six seeded documents, and RESULTS section 9 shows that one document per model decides every calibration result. A larger corpus needs Brian's choices on the error mechanisms before anyone drafts it.

## Working mirror

The public copy is https://github.com/btmoriarty/source-engagement-bench. Brian pushes; nothing else updates it.
