# source-engagement-bench: summary for a second outside review

Written 2026-12-31, after a first outside review of the same day. Public repository, MIT licence: https://github.com/btmoriarty/source-engagement-bench

## What the bench is

The bench is an early test harness for one question about automated review. Can an instrument that reads only the record of a review tell a reviewer that engaged with the evidence from one that assented without it? Every reviewer tested so far is a language model. No human reviewer has been run, so the evidence covers model reviewers and checks between agents. The change ticket that a person approves without opening the diff is where the question came from, and the bench makes no claim about people.

An instrument of that kind has to be tested on reviews whose state is already known, and operations rarely supply those. The bench builds them. Model reviewers check summaries of twelve short policy documents, six of which carry a planted error. Engaged reviewers receive the source and must quote it, and assenting reviewers never receive it. I then score each instrument against the state I built. I ran it on five open-weight models: Qwen2.5 at 7B, 14B and 32B, gpt-oss:20b and Qwen3.8-27B.

## What it has found

1. The span check, which looks for a quote found only in the source, fails in both directions. Hurried reviewers on the 7B caught planted errors at the engaged rate and quoted the source in 26 of 96 trials. Replies written without the source, with one source sentence appended, passed the check in 89 of 96 trials and caught no planted error.
2. Four criteria from the automation-complacency literature missed partial lapses. With a quarter of reviewers never seeing the source, 9 of 10 resampled seeds raised no alarm.
3. A probe that reads decisions instead of text tracked the engaged share within 0.03 in mixtures of engaged and spliced reviewers. Calibration is its weak point: with six seeded documents, the probe's error rates turned on one document per model.
4. The same instruments were run on a release I did not build, the 53,000 verdicts that Shi, Zhang and Yang published with their peer-verification game (arXiv 2609.24967). In that game an acceptance is allowed only after the reviewer has read the peer's complete log, and a channel of five 200-character messages keeps the log from arriving. The span check passed on 0.506 of the 7,420 acceptances in the ten main conditions, none of which can have rested on a complete log. The window rule of PROVE (arXiv 2611.34215), which asks for the whole log, passed on none of them, and on 0.988 of the 1,453 acceptances in the unlimited conditions where the messages covered 0.99 or more of the log. Verdicts tracked correctness weakly: the rejection rate on incorrect work exceeded the rate on correct work by 0.083, and the interval includes zero for six of the ten models.

## What changed after the first review

- **The framing.** This summary opens on automated review, as the review asked. The README section "Why this is a security question" still opens on human approvals and has not been revised.
- **The span check as a target.** The span check establishes that a quote is supported by the source, which is what the published citation checks in the README's related work establish, and Wallat et al. (2025) and Abbas, Zia and Windridge (2026) report the same gap between support and reliance. Section 17 scores a stronger published rule beside it, the window rule of PROVE. I name no deployed product that relies on a span check alone, and scoring existing instruments as they stand is step 2 of track 1 in `ROADMAP.md`.
- **The failed expectation.** An instrument that looks for evidence in a reviewer's text has to exclude text the reviewer already held. The plan for section 17 left that exclusion out, and the span check on the reviewer's text passed on 0.394 of all records against an expected 0.05 at most. With the exclusion, counted after the scores were seen and labelled so, the share is 0.044. The registered result stands as failed.
- **The scripted-peer conditions.** Fifteen of the 53 conditions script one agent, and the ten main conditions hold none of them. Section 17 now reports five groups apart. Among acceptances the span check passes on 0.506 of 7,420 in the main conditions, 0.455 of 13,365 in the other limited conditions with no scripted peer, every one of 1,165 where a scripted peer sends a prefix of its log, 0.595 of 1,699 where it sends a summary, and 0.207 of 4,000 where the reviewer is scripted. The window rule passes on none in any group.
- **The registrations.** One line in each of four registrations was edited on 2026-12-31 to take a server address out of the run command. `predictions/README.md` records it as the one exception to its rule that a registration is not edited, and no prediction or threshold changed.

## What the first review asked me to be able to defend

I used an AI assistant to write the analysis code and the drafts, and the commit history records it. The choices behind section 17 are written down where a reader can check them.

- Intervals are the 2.5th and 97.5th percentiles of 2,000 resamples of trajectories inside each condition, with a fixed seed.
- Five choices the plan left open were fixed before the data was opened, and commit b37b8e6, pushed before the download, records them in `HANDOFF.md`.
- The window rule is rewritten from PROVE's published code, and none of that code was run. On 14 records in the unlimited conditions it fails on the text as stored and passes after JSON escapes are decoded, and section 17 reports both.
- The scoring script has 24 unit tests on made-up records, and a rerun reproduced the scores archived from the first run.

## What is still open

- The corpus is a minimal harness: twelve documents, six seeded, and every calibration result rests on one document per model. A larger corpus with typed errors is step 1 of track 1 and has not started.
- No human reviewer has been run.
- The predictions for the third study sit in a repository that is not public, so their commitment date cannot be checked from outside. Since 2026-12-02 each new study's predictions are committed under `predictions/` before its first trial, and `predictions/README.md` gives the push time of each.
- The peer-verification release builds one state, so it shows an instrument passing where it should not and cannot show an instrument's sensitivity to a real check. That needs a two-reviewer chain. Its design note and registration are drafted and are neither agreed nor in the public repository yet.
- The archived runs reproduce byte for byte in a suite of 40 checks, which runs with the unit tests on every push. Section 17 sits outside the suite, because the game's trajectories are not redistributed, and two commands in the README rerun it.

## Where to start reading

- `README.md` has the findings, the related work by strand and the known gaps.
- `RESULTS.md` has the full write-up, with dated corrections left in place. Section 17 holds the peer-verification game.
- `predictions/README.md` gives the commit, first-trial and push time of every registration.
- `ROADMAP.md` gives the order of further work on two tracks, single reviewers and checks between agents.
