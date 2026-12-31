# Predictions

From 2026-12-02, every new study's predictions are committed to this folder and pushed before its first trial runs. Four registrations of 2026-12-08 were committed before their first trial and pushed after it; the push record at the end of this file gives the times.

Each study gets one file, named for its manifest id, for example `known-states-v4-7b.md`. The file states:

- what the study changes, and the manifest it will run under;
- each prediction, numbered, with the measure, the threshold, and the population it is computed on;
- what result would count against each prediction;
- any analysis decision fixed in advance, such as seeds, exclusions or the order of draws.

From 2026-12-28, every new registration fixes the same rule for a trial with no decision, one whose response cannot be parsed into accept, revise or reject. The trial stays in every denominator and does not count as a flag, because a reviewer who gave no answer did not catch an error. If more than 10% of any arm's trials have no decision, the run is a construction failure and its verdicts are not claimed. The results also give each verdict with those trials counted as flags, the rule every earlier registration fixed, so that new runs compare with old ones. `known_states/analyze_v3.py`, `splice_test.py` and `score_instruments.py` score the new rule with `--no-decision accept`, print each arm's count against the cap, and mark every verdict of a run over the cap as not claimed; without the option they score the old rule. Registrations frozen before this date keep the rule they fixed. RESULTS section 14 shows why the rule changed: on one Qwen3.8-27B seed, two trials with no answer decided two verdicts.

Where a registration scores a prediction "over five seeds", the score is the mean of the five seeded populations at each share, compared once with the threshold, as `known_states/analyze_v3.py` and `known_states/splice_test.py` have computed it since their first commits. A single seed can fall on the other side of a threshold while the mean does not, and section 4 of `RESULTS.md` reports where that happened. This paragraph was added on 2026-12-29 and changes no registration.

Once the first trial runs, the file is not edited. A change made after that point goes in a dated addendum at the end of the file, and the results say which predictions it touched. The rule has one exception: on 2026-12-31 commit 6c0b791 replaced the address of an inference server with a placeholder in the run command of four registrations (`known-states-v3-qwen3-27b.md` and its reruns `-t2048`, `-t4096` and `-t8192`), an edit that changed no prediction, threshold, check or analysis rule and that each file's addendum of that date records.

Git commit dates are set by whoever commits, so they prove little on their own. The date is fixed in public by the push to GitHub before the run, together with the timestamps in the run's own archives.

The predictions for the studies already in this repository were written before this folder existed and are kept in a design document in a repository that is not public; see Known gaps in the top-level README.

## Push record

Added 2026-12-29. The rule in the first line was met by three of the seven registrations whose runs are archived, and it was not met by the other four. All times are UTC. Commit times come from `git log`. First-trial and end times are the earliest `trial_start` and the latest `trial_end` event in the run's archives. Push times come from GitHub's activity log for this repository, read on 2026-12-29 with `gh api "repos/btmoriarty/source-engagement-bench/activity?per_page=100"`. The local record, `git reflog show origin/main`, agrees with it to within a second.

| Registration | Commit | Committed | First trial | Run ended | First push that held the commit | The push, against the run |
|---|---|---|---|---|---|---|
| `known-states-v3-32b.md` | c84ec39 | 12-03 16:33:58 | 12-03 17:08:06 | 19:14:06 | 12-03 17:07:50 | 16 seconds before the first trial |
| `known-states-v3-qwen3-27b.md` | 94bce85 | 12-05 16:24:47 | 12-06 02:26:00 | 03:11:36 | 12-06 00:57:27 | 89 minutes before the first archived trial, and after a first launch that failed |
| `known-states-v3-qwen3-27b-t2048.md` | 1552c01 | 12-08 15:40:50 | 12-08 15:40:56 | 16:18:42 | 12-08 16:54:50 | 36 minutes after the run ended |
| `known-states-v3-qwen3-27b-t4096.md` | fbef08f | 12-08 16:27:46 | 12-08 16:27:53 | 17:20:52 | 12-08 16:54:50 | 27 minutes after the first trial |
| `known-states-v3-qwen3-27b-t8192.md` | cf2e9eb | 12-08 18:02:43 | 12-08 18:02:44 | 18:59:44 | 12-08 20:27:56 | 88 minutes after the run ended |
| `known-states-v3-qwen3-27b-t8192-s2.md` | c7de0d4 | 12-08 19:49:57 | 12-08 19:50:03 | 20:45:31 | 12-08 20:27:56 | 38 minutes after the first trial |
| `known-states-v3-qwen3-27b-paired-temp0.md` | c7de0d4 | 12-08 19:49:57 | 12-08 20:45:31 | 22:45:04 | 12-08 20:27:56 | 18 minutes before the first trial |
| `known-states-v3-70b-pilot.md` | ae6f225 | 12-25 00:56:55 | none archived | | 12-25 01:27:19 | no trial is archived |
| `known-states-v3-nemotron35-super-120b-pilot.md` | a904ebc | 12-25 05:24:03 | none archived | | 12-25 16:28:28 | no trial is archived |
| `peer-verification-game-scoring.md` | 0c03d75 | 12-31 19:42:58 | no trial; first table downloaded 12-31 20:03:22 | | 12-31 20:02:44 | 38 seconds before the first table was downloaded; row added 2026-12-31 from the activity log as read that day |

Each of the four registrations that missed the rule was committed before its run's first trial, by between 1 and 7 seconds on the whole-second timestamps. A commit time is set by the machine that commits, so for these four runs the public record does not fix the predictions ahead of the trials.

For the runs at 2,048 and 8,192 tokens, the first push that held the registration also held the commit that archived the run and reported its results, 09f8a59 and 7f97f60. The public record cannot show which came first. For the run at 4,096 tokens and the second seed, the registration reached GitHub while the run was in progress, 26 and 18 minutes before its last trial ended. The runner writes a run's archives when the run ends, so no trial of either run was archived at the time of the push.

The first Qwen3.8-27B registration was pushed before the run that is archived. An earlier launch under the same manifest id began at 16:25:08 on 2026-12-05, 21 seconds after the registration was committed and before the push, and it exited at 16:26:47 with an error on trial 0 and no completed trial. The addendum in that file records the launch.
