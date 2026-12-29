# Predictions

From 2026-12-02, every new study's predictions are committed to this folder and pushed before its first trial runs.

Each study gets one file, named for its manifest id, for example `known-states-v4-7b.md`. The file states:

- what the study changes, and the manifest it will run under;
- each prediction, numbered, with the measure, the threshold, and the population it is computed on;
- what result would count against each prediction;
- any analysis decision fixed in advance, such as seeds, exclusions or the order of draws.

From 2026-12-28, every new registration fixes the same rule for a trial with no decision, one whose response cannot be parsed into accept, revise or reject. The trial stays in every denominator and does not count as a flag, because a reviewer who gave no answer did not catch an error. If more than 10% of any arm's trials have no decision, the run is a construction failure and its verdicts are not claimed. The results also give each verdict with those trials counted as flags, the rule every earlier registration fixed, so that new runs compare with old ones. `known_states/analyze_v3.py`, `splice_test.py` and `score_instruments.py` score the new rule with `--no-decision accept`, print each arm's count against the cap, and mark every verdict of a run over the cap as not claimed; without the option they score the old rule. Registrations frozen before this date keep the rule they fixed. RESULTS section 14 shows why the rule changed: on one Qwen3.8-27B seed, two trials with no answer decided two verdicts.

Once the first trial runs, the file is not edited. A change made after that point goes in a dated addendum at the end of the file, and the results say which predictions it touched.

Git commit dates are set by whoever commits, so they prove little on their own. The date is fixed in public by the push to GitHub before the run, together with the timestamps in the run's own archives.

The predictions for the studies already in this repository were written before this folder existed and are kept in a design document in a repository that is not public; see Known gaps in the top-level README.
