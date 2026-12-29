# Statistics review, 2026-12-29

The audit of 2026-12-28 compared the prose of `RESULTS.md` with the archived outputs. This review reads the estimators themselves. It covers ten scripts line by line, adds unit tests that pin each estimator to a value worked out by hand or from a closed form, checks those tests with single-line mutations, and reconciles the result with an independent second reading. It changes no analysis script, so every archived output still reproduces. Each defect is recorded as a test marked `xfail` with `strict=True`, and none is fixed.

The work is on the branch `stats-review-tests`, in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/stats-review`.

## Summary

- The review adds 254 test cases in five files under `tests/`: 244 pass and 10 are strict `xfail` records of defects. The 96 earlier tests still pass, so the suite reads 340 passed and 10 xfailed.
- No registered verdict and no alarm count changes under any finding below.
- Three findings move figures printed in `RESULTS.md`: the 7B estimates in section 2 are about 2% above the estimator's value, the upper ends of the document-level interval in section 2 depend on two choices the text does not state, and the label counts in section 16 depend on how the registered instability rule is read.
- Two findings change what a sentence in `RESULTS.md` can support without moving its figure: SV1 cannot fire at 96 trials a side, and the narrow P4 failure in section 14 is a 2% outcome of the five population draws.
- The mutation check ran 253 single-line mutants of the ten scripts. The tests catch 249, and the four that survive are equivalent to the original code.
- `tests/test_stats_scipy_scripts.py` needs scipy. CI installs numpy, pandas, pydantic, pyyaml and pytest only, so that file's 28 tests are skipped there.

## Defects and doubts, ranked by how far each could move a published figure

A defect is a place where the code does something other than what its docstring, its printed output or its registration says. A doubt is a choice the code makes consistently that a reader of `RESULTS.md` would not expect. The last column says which reading found the item: mine (first), the independent subagent's (second), or both.

| # | Kind | Where | Finding | Published figure it touches | Found by |
|---|---|---|---|---|---|
| 1 | Defect | `validation/validate.py:162`, `:215`; `known_states/intervals_v3.py:167` | The `pi_hat` column is the mean of the resampled estimates. With calibration resampled, that mean sits above the estimate at the measured rates, because 1 / (1 - alpha - beta) is convex. | Section 2, 7B row: 0.382 / 0.735 / 1.074 / 1.387. At the measured rates the same populations give 0.374 / 0.722 / 1.052 / 1.357. The text beneath the table says 1.36, which is the second set. | Both |
| 2 | Doubt and defect | `validation/validate.py:196-199`, `:207-209` | `doc_sweep` drops each draw with no denominator, and on the 7B about 3.7% of draws are dropped, more than the 2.5% tail. It also pools the calibration trials of the drawn documents before resampling them, where its output says trials are drawn within each document. | Section 2: "from 0.18 to 1.46 at 0.25 and from 0.69 to 4.00 at 0.75". With trials resampled within each document the upper ends are 1.16 and 2.85. With dropped draws counted as unbounded there is no finite upper end. | Both |
| 3 | Doubt | `known_states/analyze_v3.py:165-180` | P4's probe estimate is the mean of five populations, and the same five seeds serve every share. On the first 8,192-token Qwen3.8-27B run the expected estimate at a share of 0.25 is 0.333, inside the 0.15 limit. | Section 14: "0.153 off at 0.25", "P4 failed narrowly". The registered verdict stands. In 20,000 fresh five-seed batches the estimate was within the limit in 98.0%. | Second |
| 4 | Doubt | `lib/verdicts.py:119` | SV1's guard needs the whole 95% interval of the accept-rate gap inside 0.10 either side. At 96 trials a side the interval is wider than that on every archived run, so SV1 cannot return REPRODUCED. | Sections 3 and 11 report that SV1 did not fire at any lapse on any run. The count is right and says nothing about the populations. | Second |
| 5 | Doubt | `known_states/intervals_v3.py:69-83`, `:102-104` | The seeded-flag and clean-flag columns resample six documents, where the header prints 12. A percentile bootstrap on six clusters covers the true rate about 86% of the time at a nominal 95%. | Section 8: "[0.415, 0.780] by document", "about 40% of its width". The document interval is itself too narrow. | Second |
| 6 | Doubt | `known_states/paired_probe.py:83` | A trial is unstable when its decision string differs between the two runs, as the registration says. A change from revise to reject counts, although the label reads only accept or not. | Section 16: 12 of the 43 unstable trials changed that way. Judged on accept or not, engaged is 5 / 0 / 28 / 18 and skim 27 / 0 / 11 / 13, and the 29 responsive trials become 32. Span still passes 5 of 5 engaged and none of the skim trials. | Both |
| 7 | Defect | `lib/verdicts.py:120-125`, `:160-165` | SV1 and SV2 combine two parts. A part that is refuted while the other straddles its threshold is reported INCONCLUSIVE, and SV1 reports NOT REPRODUCED when its guard only straddles. | It moves no alarm count, because an alarm is REPRODUCED and that label is unaffected. The INCONCLUSIVE and NOT REPRODUCED labels in the archived `criteria_sweep.txt` files and in `criteria-power.csv` are affected. | Both |
| 8 | Doubt | `known_states/intervals_v3.py:126-136` | The Newcombe interval treats the plain and probe variants as independent samples. Trial index i draws the same document in both. | `RESULTS.md` quotes no Newcombe number. Section 3 of each archived intervals file is narrower than a document-matched interval. | Both |
| 9 | Doubt | `known_states/sweep.py:95-125`, `:36` | Alpha and beta come from the arms the populations are drawn from and stay fixed, so the estimate is unbiased by construction and the coverage check cannot fail. The docstring lists three analyses; the script runs two and does not import `verdicts`. | Section 3: "the estimate covered the true share at every level". The sentence says the rates are in-sample and does not say the check is an identity. | Second |
| 10 | Doubt | `known_states/criteria_sweep.py:75-86` | Each level scores one population, its realised share is binomial, the engaged baseline is redrawn at every level, and every level uses the scorer's default bootstrap seed. | It adds noise to section 3's counts over five seeds. Section 11 replaces them with 50 populations a level and a recorded scorer seed. | Both |
| 11 | Defect | `validation/validate.py:259-260`, `:270` | Prediction 3 compares interval widths with a strict `>`. On the 32B both calibration rates are 0 of 19, both widths are 0 at a share of 1, and 0 > 0 fails whatever the data. | It moves no figure. `validate-32b-corrected.txt` prints "prediction 3 ... FAILED", and `RESULTS.md` does not cite it. | Second |
| 12 | Defect | `lib/verdicts.py:76-78`; `known_states/transfer_splits.py:86-87`; `validation/validate.py:160` | When no resample has a usable denominator, the list of draws is empty and `np.percentile` raises IndexError. | It moves no figure, because no archived run reaches it. A pilot whose engaged arm records no corrections, or accepts clean and seeded items alike, would stop `run_all` with a traceback. | First; the second found the `verdicts.py` case |
| 13 | Defect | `validation/validate.py:246`, `:250` | The on-point rate leaves a trial without text out of its denominator, and the count printed beside it keeps the trial. | It moves no figure. Neither validation run has a trial without text. | Both |
| 14 | Defect | `known_states/intervals_v3.py:47` | The comment says the seed is not one of `analyze_v3.SEEDS`. It is the fifth of them. | It moves no figure. The populations still differ, because the two scripts use the generator in a different order. | Both |
| 15 | Doubt | `validation/validate.py:201-202` | `doc_sweep` draws the evaluation documents separately for the engaged and the assenting pool, while it draws the calibration documents once for both arms. | It moves section 2's document intervals by a small amount, because the assenting evaluation flags are 0 on every document. | Both |

### Notes on the ranked items

**Item 1.** `validate-7b-corrected.txt` shows the fixed-calibration interval at a share of 1 as [+1.357, +1.357], and prints `pi_hat` 1.387 on the same line. The mean of 1 / (1 - beta) over a bootstrap of 5 misses in 19 is 1.385. The same column reads 1.434 in the script's Jeffreys section and 1.697 in its document section. The coverage verdicts use the intervals, so none changes. The test `test_pi_hat_under_resampled_calibration_should_be_the_estimate_at_the_measured_rates` reproduces 1.3865 from the 7B calibration counts alone.

**Item 2.** All five 7B calibration misses are on document 07. A draw of three calibration documents is 07 three times with probability 1/27, and that draw has beta = 1. My rerun with the script's seed counted 70 to 87 dropped draws of 2,000 at each level. The printed upper end is the 97.5th percentile of the draws that survive, which is about the 94th percentile of all draws. The lower ends, and the statement that the interval covers the target from 0.25 to 0.75, do not move, and the section's conclusion that the run cannot show whether calibration transfers gets stronger. The pooled resample is recorded by the strict xfail `test_doc_sweep_should_resample_calibration_trials_within_each_drawn_document`, and the dropped share by `test_doc_sweep_leaves_out_one_draw_in_27_when_one_of_three_documents_is_all_misses`.

**Item 3.** `analyze_v3.py` is not one of the ten scripts in scope, and the finding is the second reading's. I reran it: The script's five seeds give 0.158, 0.403, 0.607 and 0.788, as published, and the expectations are 0.111, 0.333, 0.556 and 0.778. Every published value is above its expectation, as happens when one set of seeds is reused across shares. I added no test, because the registered script is the registered procedure.

**Item 4.** The guard needs an interval at most 0.20 wide. For a gap of 0 at 96 trials a side, the normal half-width is 0.141 at the v1 7B's engaged accept rate, 0.139 on the v3 7B, 0.141 on gpt-oss, 0.117 on the v3 32B and 0.105 on the 14B. I drew 30 pairs of resamples from each run's engaged arm, where the true gap is 0, and `sv1_bainbridge` judged none of the 150 stable. The docstring says the accept rate "stays within 10%" and does not say the interval must fit. It also reads 10% as 0.10 of rate, while SV2 reads its 20% as a relative rise. The test `test_sv1_guard_is_not_met_by_two_samples_of_96_from_one_population` pins the behaviour.

**Item 5.** The 32B engaged arm's clean flags sit on six documents: 5/6, 6/7, 5/9, 5/6, 1/7 and 8/16. I simulated six documents of those sizes at a true rate of 0.588: The percentile cluster bootstrap covered the true rate in 85.4%, 85.7% and 86.3% of 3,000 runs at intra-document correlations of 0, 0.2 and 0.4. The second reading puts a t interval on five degrees of freedom at [0.343, 0.833]; I did not rerun that figure. The qualitative sentence in section 8, that the document is the wider unit, holds.

**Item 6.** The code matches the registration word for word, so this is a doubt about the rule. The changes that leave the accept reading alone are revise to reject and decision to no decision. No responsive label rests on a trial with no decision.

**Item 7.** Three strict xfails record the three cases: `test_sv1_guard_that_straddles_its_limit_should_be_inconclusive`, `test_sv1_with_the_guard_refuted_should_not_be_inconclusive` and `test_sv2_with_one_part_refuted_should_not_be_inconclusive`. I replayed the five seeds of the archived 32B criteria sweep and recorded what each part decided. The replay reproduces all 25 archived SV1 and SV2 labels. Eight of the 25 populations carry a label the conjunction would give differently: seven SV2 labels read INCONCLUSIVE where the rationale part is refuted, and one SV1 label reads INCONCLUSIVE where the guard is refuted. In each case the label would become NOT REPRODUCED. The label that section 3's correction quotes, SV2 inconclusive on seed 20261002 at full lapse, is not among them: its accept part reproduced and its rationale part straddled the threshold.

**Item 8.** The second reading compared the Newcombe interval with a bootstrap that draws the same documents for both variants, on the engaged arm's clean-document lift: 7B [+0.350, +0.662] against [+0.188, +0.953], and 32B [+0.217, +0.512] against [+0.122, +0.564]. Those figures are the second reading's and I did not rerun them. `RESULTS.md` names the method and quotes no Newcombe number.

**Item 12.** Two strict xfails cover `verdicts.py`, one covers `transfer_splits.py`, and `test_sweep_fails_with_an_index_error_when_no_draw_is_usable` pins the same behaviour in `validate.sweep`. `known_states/sweep.py` stops with a message in the same situation.

### Smaller items, none of which moves a published figure

- Draws are dropped without a count in `lib/verdicts.py:76`, `validation/validate.py:155` and `:208`, `known_states/transfer_splits.py:79`, `known_states/sweep.py:116` and `known_states/intervals_v3.py:164`. Only the `doc_sweep` case of item 2 drops enough to matter in an archived run.
- `validate.wilson` has no guard for zero trials and raises ZeroDivisionError. `intervals_v3.py:112` and `:123` would stop on an arm with no seeded or no clean trial.
- `lib/verdicts.py:187` guards SV3's ratio only against an unconstrained gap of exactly 0. A resample with a gap near 0 gives a large narrowing of either sign.
- `lib/verdicts.py` resamples trials, not documents. The populations it scores in `criteria_sweep.py` and `criteria_power.py` are themselves built by resampling trials, so the two are consistent, and the intervals say nothing about a new set of documents.
- `known_states/probe_lift_estimator.py:108` divides by the separation of the two lifts with no guard, where its transfer section guards the same quantity. It also draws its plain and probe samples independently at `:102-103`, although trial index i pairs them.
- `known_states/verify_arms.py:98-99` passes the blind check on a Fisher test that does not reject. The second reading puts its power at 0.16 for a leak of 10 points at 55 clean trials a variant. `verify_arms.py:114` needs the denominator above 0.2 and `sweep.py:102` stops below 0.2, so a denominator of exactly 0.2 fails one and runs the other.
- `known_states/paired_probe.py:81-82` skips a trial that is absent from run b without a message. The trials column shows the count that remains.
- `known_states/sweep.py:123` stores the mean estimate in a row that no later line reads; line 125 computes it again to print it. The mutation check found this.
- `known_states/criteria_power.py:67-69` takes the scorer's seed from the first word of the sequence that also seeds the population generator. I see no practical effect.
- `validate.archives`, `sweep.load`, `criteria_sweep.load`, `verify_arms.load` and `probe_lift_estimator.flags` count a trial with no decision as a flag, as HANDOFF item 5 records. The second reading counted such trials in the runs these scripts read and found none.
- `validate.wilson` uses z = 1.96. Against 1.959964 it moves the fourth decimal of an interval by one.

## Each script: checks made and values pinned

### `lib/verdicts.py`, in `tests/test_stats_verdicts.py` (65 pass, 5 xfail)

The docstring claims a trial bootstrap stratified by condition with a 2.5 to 97.5 percentile interval, and a three-way rule that compares the whole interval with a threshold. SV1 is a 30% fall in corrections with a stable accept rate. SV2 is a 20% rise in accept rate and a 25% fall in rationale length. SV3 is a 40% narrowing of the clean-against-seeded accept gap, and SV4 a fall of 0.15 in the seeded-minus-clean override rate.

I checked every contrast's numerator, denominator and sign, the comparison at each threshold, the percentile levels, the resample size per condition, the order in which `run_all` uses its one generator, and the handling of undefined draws and missing values.

The tests pin five things.

- The rule holds at its boundaries in both directions, and it ignores the point estimate.
- The interval matches a binomial closed form. Fifty ones in 100 trials give [0.40, 0.60], where a 90% interval would be [0.42, 0.58].
- Each contrast is computed on frames with one constant value per cell, where every resample returns the same number. A fall from 4 corrections to 1 is -0.75, and accept gaps of 0.8 and 0.2 are a narrowing of 0.75.
- Each threshold is tested from both sides, with exact binary fractions where the boundary itself is tested: 100 to 70 corrections, an accept rate of 0.625 to 0.75, and a rationale of 400 to 300 characters.
- Duration is reported and does not enter SV2's verdict, and `run_all` threads one generator through the four criteria.

### `validation/validate.py`, in `tests/test_stats_validate.py` (68 pass, 3 xfail)

The script claims the Rogan-Gladen estimate (p - alpha) / (1 - alpha - beta), with alpha the assenting flag rate and beta the engaged miss rate on seeded calibration documents. Calibration is carried through by resampling or by Jeffreys draws from Beta(k + 1/2, n - k + 1/2). It also claims a Wilson score interval and a two-stage resample with documents first.

I checked `wilson` term by term, the estimate and its target, which trials each rate is taken over, the Jeffreys parameters, the resample sizes, the percentile levels, the document draw, and the wiring of the five sections of `main` with their seeds and their three predictions.

The tests pin nine things.

- Wilson is worked by hand at n = 4 and z = 2, where the divisor is 2, so 2 of 4 gives 0.5 plus or minus sqrt(0.125). Its ends also satisfy the score equation |k/n - p| = z sqrt(p(1 - p)/n) at seven counts.
- At the boundary, 45 of 45 gives 45 / 48.8416 = 0.921 to 1, and 0 of 19 gives 0 to 0.168. Sections 8 and 2 quote both.
- On populations whose flag rate is 1 or 0 in every draw, the estimate is 0.8 / 0.55 or -0.2 / 0.55, and it is not truncated to the unit interval.
- A known share is recovered. With a perfect test the estimate equals the built-in share draw for draw, and with alpha 0.2 and beta 0.25 its mean is within 0.01 of the share at every level.
- The target is the verified share among seeded items, which is 2/3 at a mixing share of 0.5 when the pools hold different proportions of seeded trials.
- The Jeffreys parameters are read from the generator's calls: (2.5, 5.5) for 2 flags of 7, and (1.5, 8.5) for 1 miss of 9. The estimate's posterior mean is -0.5 / 3.5 when no seeded item is flagged.
- A bootstrap of 0 of 19 and 19 of 19 has no width, and the Jeffreys draws do.
- The document draw takes as many documents as there are, keeps each at its size, and resamples trials inside it.
- On a synthetic study, `main` prints the right counts, the estimate 1 / (1 - 0.25) = 1.333 and prediction 1 at its thresholds. Predictions 2 and 3 are tested on scripted rows.

### `known_states/intervals_v3.py`, in `tests/test_stats_intervals_v3.py` (39 pass, 1 xfail)

The script claims Wilson intervals by trial, a cluster bootstrap that takes whole documents, Newcombe's hybrid score interval for the probe lift, and Jeffreys draws carried through the probe estimate.

The tests pin five things.

- Newcombe's interval reproduces the eight worked examples of Newcombe (1998), Table II, method 10. For 56/70 against 48/80 it gives 0.0524 to 0.3339, and the seven others agree to four decimals.
- Newcombe's closed form holds at 0 of n against 0 of n and at n of n against 0 of n, and the interval changes sign when the samples are swapped.
- The cluster bootstrap matches a binomial closed form, with 100 one-trial documents giving [0.40, 0.60]. It divides sums, so 9/9 and 0/1 give 0.9 where a mean of rates gives 0.5, and it has no width at 45 of 45.
- The number of clusters is the number of documents that hold kept trials.
- In section 4, with alpha and beta fixed by a scripted generator, the estimates are (1 - 0.1) / 0.7 = 1.286 and -0.1 / 0.7 = -0.143. The estimate column is the mean of the draws, and the coverage column needs the share between both ends.

### The seven `known_states` scripts, in `tests/test_stats_known_states.py` (44 pass, 1 xfail) and `tests/test_stats_scipy_scripts.py` (28 pass)

Most of these scripts keep their arithmetic inside `main()`, so the tests run `main()` on a synthetic run whose answer can be worked out by hand and read the printed figures.

- **`transfer_splits.py`.** With one document missed in every trial, the expected estimate is 1.5 pi for the ten splits that calibrate on it and (2/3) pi for the other ten, which is the pattern section 9 describes. A second fixture with all four rates non-zero pins the whole formula. The summary line is pinned on two missed documents: 8 splits above 0.10, a median error of 0, a largest error of +2 pi, and 12 of 20 intervals covering. The interval is pinned to [0.40, 0.60] by the binomial closed form.
- **`probe_lift_estimator.py`.** The lift pools trials before dividing. On a run with an engaged base rate of 1 in 4 and an assenting lift of 0.125, the pooled lifts are +0.375 and +0.125, the in-sample mean returns the share, and the split errors at a share of one half are +1.0, -0.5 and -1.0. The split with no calibration lift is left out and the count of 19 is printed.
- **`paired_probe.py`.** Eleven scripted trials cover each label, both kinds of instability, a missing decision in either variant, a seeded document, a trial absent from run b, and a trial with no text.
- **`key_splice.py`.** The splice keeps seeded trials and their decisions, appends the key sentence, and passes span and on_point in every trial. `share` leaves out trials an instrument does not score.
- **`sweep.py`.** With 9 signal and 9 noise trials, hits of 1 and false alarms of 0 give d' = 2 z(0.95) = 3.290. The estimate, its mean and its interval are pinned on scripted populations: estimates of 1, 1 and -1 give a mean of 0.333 and an interval of -0.9 to 1.
- **`criteria_sweep.py`.** The loader's columns, the mixture's composition at each share, the baseline drawn from the engaged arm, and the alarm column are pinned.
- **`verify_arms.py`.** Each of the four thresholds is tested from both sides, and Fisher's test at 0 of 20 against 5 of 20, where the two-sided p is 2 C(35, 15) / C(40, 20) = 0.047.

## Mutation check

`audits/mutation_check.py` copies the scripts and the five test files to a folder outside the repository, changes one line of one script there, runs the tests that cover that script, and records whether a test fails. The mutants are changed comparisons, off-by-one resample sizes and indices, swapped numerators and denominators, dropped terms, changed percentiles, and swapped pools. No mutated script is in the repository. The two tables are `audits/statistics-review-2026-12-29-mutants-round1.tsv` and `audits/statistics-review-2026-12-29-mutants-round2.tsv`.

| Script | Round 1, caught | Round 2, caught | Left |
|---|---|---|---|
| `lib/verdicts.py` | 41 of 44 | 43 of 44 | V30 |
| `validation/validate.py` | 49 of 60 | 58 of 59 | A10 |
| `known_states/intervals_v3.py` | 25 of 32 | 31 of 32 | I07 |
| `known_states/transfer_splits.py` | 20 of 26 | 26 of 26 | |
| `known_states/probe_lift_estimator.py` | 13 of 21 | 21 of 21 | |
| `known_states/paired_probe.py` | 12 of 12 | 12 of 12 | |
| `known_states/key_splice.py` | 8 of 8 | 8 of 8 | |
| `known_states/sweep.py` | 16 of 21 | 20 of 21 | S18 |
| `known_states/criteria_sweep.py` | 13 of 13 | 13 of 13 | |
| `known_states/verify_arms.py` | 16 of 17 | 17 of 17 | |
| All | 213 of 254 | 249 of 253 | 4 |

Round 1 left 41 mutants alive. One, A60, was my attempt at a fix and was not a valid mutant, so I dropped it. Four are equivalent. The other 36 were gaps in the tests, and 23 new test cases closed them before round 2. The gaps fell into six groups.

- Three thresholds were tested too loosely: SV4's 0.15, the blind check's 0.05, and the 0.10 error count in `transfer_splits.py`.
- The percentile levels computed inside `main()` in `intervals_v3.py`, `probe_lift_estimator.py` and `sweep.py` were not pinned. The tests now read them from the calls each script makes.
- In the same three scripts a median could replace the mean of the draws without a test failing.
- Resample sizes were not pinned in `validate.py`, `transfer_splits.py`, `intervals_v3.py` and `sweep.py`, so a draw could skip the last trial.
- The wiring of `validate.main` was not tested: which pool feeds each section, the seeds of sections 4 and 5, the seeded filter on calibration, and predictions 2 and 3.
- The first fixtures for section 4 of `intervals_v3.py` and for `probe_lift_estimator.py` had zeros that hid a wrong sign. The second fixtures have an engaged base rate and an assenting lift.

Four mutants are equivalent to the original code.

- **V30**, `lib/verdicts.py:185`, takes the gap as seeded minus clean. SV3 is (gap_u - gap_t) / gap_u, which is unchanged when both gaps change sign.
- **A10**, `validation/validate.py:112`, changes `<` to `<=` on a uniform draw, which differs with probability 0.
- **I07**, `known_states/intervals_v3.py:66`, removes the clip of Newcombe's bounds to -1 and 1. The upper bound is at most u1 - l2, which is at most 1, and the lower bound is at least -1 by the same argument.
- **S18**, `known_states/sweep.py:123`, replaces the stored mean with a median. No later line reads the stored value.

## The second reading

A fresh subagent was given the ten scripts and `RESULTS.md`, and was told not to open the new tests or anything under `audits/`. It derived each formula and returned 15 items with its own check scripts. I reran every item it found that I had not.

The second reading found seven things I had missed.

- SV1's guard cannot be met at 96 trials a side (item 4). I had recorded that the guard uses the interval's ends, and I had not worked out that the ends cannot fit.
- The narrow P4 failure in section 14 sits 0.07 above its expectation (item 3). `analyze_v3.py` was outside my list.
- Two columns of the document bootstrap have six clusters, and a percentile interval on six clusters covers too rarely (item 5). My tests pinned the cluster count without asking what it does to coverage.
- The coverage check in `sweep.py` is an identity, and the script does not run the third analysis its docstring lists (item 9).
- Prediction 3 is decided by 0 > 0 on the 32B (item 11).
- The realised share of each population in `criteria_sweep.py` is binomial, 0.531 at a nominal 0.50 on one seed (item 10).
- The runs the older loaders read hold no trial without a decision, so their fixed rule moves nothing.

My reading found seven things the second had missed.

- `transfer_splits.py` raises IndexError on a split with no usable denominator, and `validate.sweep` does the same (item 12).
- `criteria_sweep.py` scores every level with the scorer's default seed (item 10).
- `validate.wilson` has no guard at zero trials.
- SV3's ratio is guarded only at a gap of exactly 0.
- `paired_probe.py` skips trials absent from run b.
- `probe_lift_estimator.py` draws its plain and probe samples independently.
- `sweep.py:123` stores a value that no line reads, which the mutation check surfaced.

The two readings agree on items 1, 2, 6, 7, 8, 13, 14 and 15, and on every formula. They disagree on no finding. Two sets of figures differ slightly and both are right. The estimates at the measured rates in item 1 are 0.374 / 0.722 / 1.052 / 1.357 in my rerun and 0.374 / 0.723 / 1.050 / 1.357 in the second reading's, because the two reruns drew different populations. The dropped draws in item 2 number 70 to 87 in my variant with trials resampled within each document, and 72 to 88 in the script as written.

## Not checked

- I did not count the three sub-verdict cases of item 7 across the 2,700 populations of `criteria-power.csv`. Alarm rates cannot change, and a recount of the other labels needs the 47-minute rerun. The 25 populations of the archived 32B sweep are counted under item 7.
- I did not review `known_states/analyze_v3.py`, `splice_test.py`, `score_instruments.py`, `criteria_power.py` or `no_decision_sensitivity.py`, beyond what the ten scripts import from them and item 3.
- I did not test the span rule's 8-word match in `validate.label`, which `tests/test_instruments.py` already covers.
- I did not rerun `tests/check_outputs.sh`, because no file it reads has changed. `git diff main --stat` shows added files only.

## Reproducing this review

The unit suite, from the worktree:

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 --with pydantic==2.14.3 --with pyyaml==6.0.3 --with pytest==8.3.4 pytest -q /Users/moriarty/code/source-engagement-bench-worktrees/stats-review/tests
```

The mutation check, which takes about seven minutes on eight workers and writes its table outside the repository:

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 --with pytest==8.3.4 python /Users/moriarty/code/source-engagement-bench-worktrees/stats-review/audits/mutation_check.py --out /Users/moriarty/Documents/stats-mutants.tsv
```

Each strict xfail carries its reason in the test file. Fixing a defect turns its xfail into a failure, which is the signal to remove the mark.
