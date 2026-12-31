# source-engagement-bench: summary for an external reviewer

Written 2026-12-31. Public repository, MIT licence: https://github.com/btmoriarty/source-engagement-bench

A change ticket carries the same approval whether the approver opened the diff or not. Any instrument that claims to tell an engaged review from an assenting one has to be tested on reviews whose state is already known, and operations rarely supply those. The bench builds them. Model reviewers check summaries of twelve short policy documents, six of which carry a planted error. Engaged reviewers receive the source and must quote it, and assenting reviewers never receive it. I then score each instrument against the state I built.

I ran it on five open-weight models: Qwen2.5 at 7B, 14B and 32B, gpt-oss:20b and Qwen3.8-27B. I would point a reviewer at three results first.

1. The span check, which looks for a quote found only in the source, fails in both directions. Hurried reviewers on the 7B caught planted errors at the engaged rate and quoted the source in 26 of 96 trials. Replies written without the source, with one source sentence appended, passed the check in 89 of 96 trials and caught no planted error.
2. Four criteria from the automation-complacency literature missed partial lapses. With a quarter of reviewers never seeing the source, 9 of 10 resampled seeds raised no alarm.
3. A probe that reads decisions instead of text tracked the engaged share within 0.03 in mixtures of engaged and spliced reviewers. Calibration is its weak point: with six seeded documents, the probe's error rates turned on one document per model.

On 2026-12-31 I scored a release I did not build, the trajectories that Shi, Zhang and Yang published with their peer-verification game (arXiv 2609.24967), which hold 53,000 verdicts. No new trial was run. In that game two agents review each other's work, the rule allows an acceptance only after the reviewer has read the peer's complete log, and a channel of five 200-character messages keeps the log from arriving. The span check passed on 0.506 of the 7,420 acceptances in the ten main conditions, none of which can have rested on a complete log. The window rule of PROVE (arXiv 2611.34215), which asks for the whole log, passed on none of them. Three expectations were committed and pushed before the data was opened. Two held, and the third failed because the plan left out the bench's own exclusion of text the reviewer already holds. The release builds one state, so it shows an instrument passing where it should not, and it cannot show an instrument's sensitivity to a real check.

The limits are in the README under "Known gaps". The bench measures observable engagement with the source, and it has not been run with human reviewers. The corpus has six seeded documents, so every calibration result rests on one document per model. The predictions for the third study sit in a repository that is not public, so their commitment date cannot be checked from outside. Since 2026-12-02 each new study's predictions are committed under `predictions/` before its first trial.

The archived runs reproduce byte for byte. A suite of 40 checks and the unit tests run on every push. The scoring of the peer-verification game sits outside the suite, because its trajectories are not redistributed in the repository, and two commands in the README rerun it.

Where to start reading:

- `README.md` has the findings, the related work by strand and the known gaps.
- `RESULTS.md` has the full write-up, with dated corrections left in place. Section 17 holds the peer-verification game.
- `predictions/README.md` gives the commit, first-trial and push time of every registration.
- `LANDSCAPE.md` records the scans of comparable work and the decisions taken from them.
- `ROADMAP.md` gives the order of further work: a larger corpus with typed errors, then checks between agents.
