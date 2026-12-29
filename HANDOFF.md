# source-engagement-bench: Handoff, start here

Read this before doing anything in this repo. It is the file a fresh session resumes from. Every path is absolute and every section is dated.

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
| Branches other than `main` exist | They come from the overnight sessions of 2026-12-28: `stats-review-tests` in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/stats-review`, `landscape-scan` in `/Users/moriarty/code/source-engagement-bench-worktrees/landscape`, and `numbers-audit-outside-results` in `/Users/moriarty/code/source-engagement-bench-worktrees/numbers-audit`. For each, read `git -C /Users/moriarty/code/source-engagement-bench log main..<branch> --oneline` and the diff, and tell Brian what it holds and whether its tests pass. Merge nothing and remove no worktree until he says so. |
| None of the above | Go to "Open, to pick up here" and start on item 1. |

## Where things stand (2026-12-28)

- `/Users/moriarty/code/source-engagement-bench/RESULTS.md` holds sixteen results sections on Qwen2.5 7B, 14B and 32B, gpt-oss:20b and Qwen3.8-27B. Three pilots are registered and have not run: Llama-3.3-70B, gpt-oss-120b and Nemotron 3.5 Super VL 120B.
- One session on 2026-12-28 made nine commits, 8e759c2 through 7ed4a48, all pushed by Brian. They hold a numbers audit of RESULTS.md with 15 dated corrections, the README brought up to section 16, the reproduction suite extended from 25 to 36 checks, a rule and an option for trials with no decision, and two scripts that now stop with an error.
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
2. Report on the overnight sessions if Brian started them. One reviews the statistics code line by line and adds unit tests, with its report at `audits/statistics-review-2026-12-29.md` on the branch `stats-review-tests`. The second runs the late landscape scan and writes `LANDSCAPE.md`, `audits/related-work-2026-12-29.md` and `audits/closest-comparables-2026-12-29.md` on the branch `landscape-scan`. The third audits every figure outside `RESULTS.md` and writes `audits/numbers-audit-outside-results-2026-12-29.md` on the branch `numbers-audit-outside-results`. Each stops if weekly plan use reaches 96%, the stop Brian set for that night on 2026-12-28, and at the weekly reset of 2026-12-29 14:00 UTC; his standing ceiling for unattended work is still 80%. Each adds files only and edits nothing that exists, so a report may list defects that nobody has fixed. Done means Brian has seen each branch's diff and test result and has said which to merge.
3. Three untracked files are Brian's call: `/Users/moriarty/code/source-engagement-bench/audits/no-decision-options-2026-12-28.md`, `/Users/moriarty/code/source-engagement-bench/uv.lock`, and whether this file stays tracked in a public repo.
4. Two wording calls are Brian's: RESULTS.md line 3 still says every figure can be recomputed and names three models, and the docstring of `known_states/intervals_v3.py` says 8 trials per document. Changing the docstring means rewriting the four v3 manifests.
5. `known_states/intervals_v3.py` and the older loaders (`validation/validate.py`, `known_states/sweep.py`, `verify_arms.py`, `criteria_sweep.py`) still score only the old no-decision rule.
6. The internal address `10.246.103.60:8000` is in nine tracked files of this public repo, four of them frozen registrations. Brian has not ruled on it.
7. The trial loader is written ten times and model tables sit in eight files. One shared module would replace them, with every suite check still byte for byte the same and the four v3 manifests rewritten. It was held back from the overnight sessions because it edits the scripts the statistics review reads.
8. The corpus has six seeded documents, and RESULTS section 9 shows that one document per model decides every calibration result. A larger corpus needs Brian's choices on the error mechanisms before anyone drafts it.

## Working mirror

The public copy is https://github.com/btmoriarty/source-engagement-bench. Brian pushes; nothing else updates it.
