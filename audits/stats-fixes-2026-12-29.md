# Statistics fixes, 2026-12-29

This file records what was done with the 15 ranked items of `audits/statistics-review-2026-12-29.md`. The work is on the branch `stats-fixes-2026-12-29`, cut from `stats-review-tests`, in the worktree `/Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes`. Nothing is pushed or merged. Every commit is a draft for Brian to take or leave by itself.

Each item was reproduced before anything was changed. Code was drafted only where the script contradicted its own output or docstring and one fix followed from that. Where two methods are both defensible, nothing was changed and the options are listed below. No threshold, registered prediction or verdict rule was changed, no model was called, and `known_states/criteria_power.py` was not rerun in full.

## Result

- Four items are fixed in code: 1, 2 (the defect half), 12 and 13.
- One item is stated as a limit in `RESULTS.md` with no code change: 4.
- Three printed labels are corrected in archived outputs: the probe-lift header, the criteria-sweep footer and the cluster count of item 5.
- Nine items are left for Brian with options: 3, 5, 6, 7, 8, 9, 10, 11 and 15, and the open halves of 1, 2 and 12.
- Item 14 is a comment and belongs to the corrections branch.
- No registered verdict, prediction or alarm count changes under any commit.
- Two reported findings did not reproduce as worded: SV1 can fire at 96 trials a side, though seldom (item 4), and prediction 3 on the 32B fails at a share of one half as well, so a looser comparison would not change its printed result (item 11).

## The 15 items

| # | Review's kind | Reproduced | Status | Commit |
|---|---|---|---|---|
| 1 | Defect | Yes | Fixed in `validation/validate.py` sections 2, 3 and 5. The Jeffreys columns are left for Brian. | b8907d9 |
| 2 | Doubt and defect | Yes, to the third decimal | The pooled resample is fixed. The dropped draws are stated as a limit and left for Brian. | d890244 |
| 3 | Doubt | Yes, 98.1% against the review's 98.0% | Left for Brian. | |
| 4 | Doubt | In part | Limit stated in `RESULTS.md` section 11. The review said SV1 cannot fire; it can, in 0 to 1.5% of same-population pairs. | 82525e3 |
| 5 | Doubt | Yes, 85.7% coverage | The cluster count is now printed. The interval method is left for Brian. | 700d431 |
| 6 | Doubt | Yes, exactly | Left for Brian. | |
| 7 | Defect | By the three strict xfails, which still fail as recorded | Left for Brian: it changes verdict labels, and the archive needs the 47-minute run. | |
| 8 | Doubt | By reading the code; the review's figures were not rerun | Left for Brian. | |
| 9 | Doubt | By reading the code | Left for Brian. The docstring half belongs to the corrections branch. | |
| 10 | Doubt | By reading the code | Left for Brian. | |
| 11 | Defect | In part | Left for Brian. The comparison is 0 > 0 at a share of 1, as reported. It also fails at one half. | |
| 12 | Defect | Yes | Fixed in `lib/verdicts.py` and `known_states/transfer_splits.py`. The same case in `validate.sweep` is left for Brian. | 3b59d04 |
| 13 | Defect | Yes | Fixed. | 946c90c |
| 14 | Defect | Yes | Not touched here. The comment is corrected on `corrections-2026-12-29`. | |
| 15 | Doubt | By reading the code | Left for Brian. | |

Two more commits change printed labels that the numbers audit listed as loose wording: 9263519 for `known_states/probe_lift_estimator.py` and c687fc5 for `known_states/criteria_sweep.py`.

## Published figures that move

Only items 1 and 2 move a figure that `RESULTS.md` or `README.md` prints. Both are in `RESULTS.md` section 2, and each has a paragraph beginning `**Correction (2026-12-29).**` beneath the bullets of that section. `README.md` prints none of these figures; its "about 1.36" on lines 18 and 110 already matches the corrected value.

| Item | Where | Old | New |
|---|---|---|---|
| 1 | `RESULTS.md` section 2, table, 7B estimate at 0.25 / 0.5 / 0.75 / 1 | 0.382 / 0.735 / 1.074 / 1.387 | 0.374 / 0.722 / 1.050 / 1.357 |
| 2 | `RESULTS.md` section 2, last bullet, upper end of the 7B document interval at 0.25 | 1.46 | 1.16 |
| 2 | `RESULTS.md` section 2, last bullet, upper end of the 7B document interval at 0.75 | 4.00 | 2.85 |

The review gave 1.052 for the third estimate of item 1. That came from its own rerun with other populations. On the populations the script itself draws, the value is 1.050.

Figures that move in an archived output and are not printed in `RESULTS.md` or `README.md`, all in `validation/runs/validate-7b-corrected.txt`:

| Item | Section of the output | Old | New |
|---|---|---|---|
| 1 | 3, `pi_hat` at 0.25 / 0.5 / 0.75 / 1 | 0.346 / 0.690 / 1.038 / 1.380 | 0.341 / 0.678 / 1.019 / 1.357 |
| 1 | 5, `pi_hat` at 0.25 / 0.5 / 0.75 / 1 | 0.472 / 0.928 / 1.322 / 1.697 | 0.372 / 0.721 / 1.048 / 1.357 |
| 2 | 5, interval at 0.25 | [+0.181, +1.458] | [+0.181, +1.163] |
| 2 | 5, interval at 0.50 | [+0.428, +3.241] | [+0.431, +2.100] |
| 2 | 5, interval at 0.75 | [+0.687, +3.999] | [+0.688, +2.854] |
| 2 | 5, interval at 1.00 | [+1.000, +4.667] | [+1.000, +3.500] |

`validation/runs/validate-32b-corrected.txt` is byte for byte the same after every commit. The three label commits change one line of `known_states/runs/probe-lift-estimator.txt`, five footer lines of `known_states/runs/known-states-v2-32b-outputs/criteria_sweep.txt`, and add one line to each of the four `known-states-v3-*-intervals.txt` files. No number in those files changes.

## Left for Brian, most consequential first

### Item 2, the dropped draws

Decided by Brian on 2026-12-29: count a dropped draw as an unbounded estimate and print the count beside each interval. The commit after d890244 that carries this decision changes section 5 of both validation outputs. In `RESULTS.md` section 2 the 7B document interval has no finite upper end at any share from 0.25 to 1, and its lower ends read 0.18, 0.43 and 0.69. The figures given for item 2 under "Published figures that move" are those of d890244 and are superseded by that commit. The options as first written follow.

A draw that takes document 07 three times has a miss rate of 1 and no estimate. The script leaves it out, 70 to 87 of 2,000 draws at each level, and prints the 97.5th percentile of the rest. The correction paragraph of commit d890244 states that.

| Option | Effect on `RESULTS.md` section 2 |
|---|---|
| Leave the script and keep the stated limit. | The upper ends stay 1.16 and 2.85, with the sentence that says what they are. |
| Count a dropped draw as an unbounded estimate. | The 7B interval has no finite upper end at any share from 0.25 to 1. The lower ends stay 0.18, 0.43 and 0.69, and the coverage verdicts do not change. |
| Print the number of dropped draws beside each interval and keep the percentile of the rest. | No figure moves. The output of section 5 gains a column. |

### Item 6, the instability rule of section 16

The registration calls a trial unstable when its decision string differs between the two runs. Twelve of the 43 unstable engaged and skim trials changed only between revise, reject and no decision.

| Option | Effect on section 16 |
|---|---|
| Keep the registered rule and say nothing more. | None. |
| Keep the registered rule and add the accept-or-not reading as a sensitivity row. | The label table gains a second set: engaged 5 responsive, 0 unresponsive, 28 uninformative and 18 unstable, against 5, 0, 22 and 24; skim 27, 0, 11 and 13, against 24, 0, 8 and 19. The responsive trials go from 29 to 32. The review reports that span still passes 5 of 5 engaged and none of the skim trials; that last count was not rerun here. |

### Item 3, the narrow P4 failure of section 14

The script's five seeds give a probe estimate of 0.403 at a share of 0.25, which is 0.153 from the share against a limit of 0.15. The expected estimate is 0.333, which is 0.083 from the share. In 20,000 fresh batches of five populations the estimate was within the limit in 98.1%. The registered verdict stands under either option.

| Option | Effect on section 14 |
|---|---|
| Leave the text. | None. |
| Add a sentence that the failure is one of about 2% of seed draws and that the expected estimate passes. | "P4 failed narrowly" keeps its verdict and gains that context. No figure moves. |

### Item 7, the labels SV1 and SV2 give when one part is refuted

Decided by Brian on 2026-12-29: `lib/verdicts.py` stays as it is and the three strict xfails stay as the record. `RESULTS.md` gains a bullet in its Limits, and `audits/stats_fixes_item7_labels.py` replays the archived 32B sweep: all 25 populations match the archive, and 8 carry a label the conjunction would give as NOT REPRODUCED, seven under SV2 and one under SV1. The options as first written follow.

An alarm is REPRODUCED, and that label is unaffected, so no alarm count can change. The INCONCLUSIVE and NOT REPRODUCED labels in `known_states/runs/criteria-power.csv` and in the archived criteria sweeps would change.

| Option | Effect |
|---|---|
| Leave `lib/verdicts.py`. | The three strict xfails stay as the record of the defect. |
| Report NOT REPRODUCED when either part is refuted, and INCONCLUSIVE when SV1's guard only straddles its limit. | By the review's replay, 8 of the 25 labels in the archived 32B sweep change to NOT REPRODUCED. `criteria-power.csv` has to be regenerated with the full 47-minute run, which this session was told not to start. No alarm rate or published count changes. |

### Decided on 2026-12-29 for items 1, 5, 8, 9, 10, 11 and 15

Brian's decisions on question 10 of `audits/corrections-summary-2026-12-29.md`. Items 5 and 8 each get a sentence in `RESULTS.md` section 8, and item 9 gets one in section 3. For item 1 the column of the two Jeffreys tables is renamed, to `mean est` in `validation/validate.py` and `mean of draws` in `known_states/intervals_v3.py`, and no number changes. Items 10, 11 and 15 are left as they are. The options as first written follow.

### Item 5, six clusters in the document intervals of section 8

A percentile bootstrap on six documents of the 32B's sizes covered a true rate of 0.588 in 85.7% of 3,000 runs at a nominal 95%. Section 8 quotes [0.415, 0.780] by document and "about 40% of its width".

| Option | Effect on section 8 |
|---|---|
| Leave the method and add a sentence that the document interval is itself too narrow with six clusters. | No figure moves. |
| Replace the percentile interval with a t interval on five degrees of freedom. | The review's second reading puts it at [0.343, 0.833]; that figure was not rerun here. The "40% of its width" sentence would be recomputed. |

### Item 1, the Jeffreys columns

`validation/validate.py` section 4 and `known_states/intervals_v3.py` section 4 still print the mean of their Jeffreys draws under the same column heading. A test in the review pins that as the posterior mean of the estimate. `RESULTS.md` prints none of those values.

| Option | Effect |
|---|---|
| Leave them. | The column means two things in one output: the estimate at the measured rates in sections 2, 3 and 5, and a posterior mean in section 4. |
| Print the estimate at the measured rates there too. | Section 4 of `validate-7b-corrected.txt` goes from -0.039 / 0.362 / 0.741 / 1.097 / 1.434 to about 1.357 times each target. All four intervals outputs change in their last table. No published figure moves. |
| Keep the number and rename the column in section 4. | Only the headings change. |

### Item 11, prediction 3 on the 32B

The comparison is strict, and at a share of 1 both widths are 0. On the 32B the propagated interval is also narrower than the fixed one at a share of one half, 0.255 against 0.258, because both calibration rates are 0 of 19 and the two intervals differ only by population noise. The archived output would print FAILED under `>=` as well. `RESULTS.md` does not cite prediction 3.

| Option | Effect |
|---|---|
| Leave it. | None. |
| Print "not decidable" for prediction 3 when both calibration rates are at 0 or 1. | One line of `validate-32b-corrected.txt` changes. No published figure moves. |

### Items 8, 9, 10 and 15

- **Item 8.** The Newcombe interval treats the plain and probe variants as independent, and trial index i draws the same document in both. `RESULTS.md` quotes no Newcombe number. The options are to leave it with a sentence in section 8, or to replace it with a bootstrap that draws the same documents for both variants, which widens section 3 of each intervals output.
- **Item 9.** `known_states/sweep.py` takes alpha and beta from the arms it mixes, so the estimate centres on the true share by construction. The option is a sentence in `RESULTS.md` section 3 saying the coverage there is a check of the construction and not of the estimator. No figure moves.
- **Item 10.** `known_states/criteria_sweep.py` scores one population per level with a binomial share and the scorer's default seed. Section 11 already replaces those counts with 50 populations a level. The option is to leave it.
- **Item 15.** `doc_sweep` draws the evaluation documents separately for the engaged and assenting pools. Drawing them once for both would move the document intervals of section 2 by a small amount that was not computed here, because the assenting evaluation flags are 0 on every document.

### Smaller open halves

- **Item 12.** `validation/validate.py` `sweep` still raises IndexError when no draw is usable, and a passing test of the review pins that. The options are to stop with a message, as `known_states/sweep.py` does, or to print an empty row.
- **Item 13.** The count now leaves out a seeded trial without text, as the rate does. The other consistent reading keeps the trial in both and counts it as off point. No archived run has such a trial.
- **Item 14.** After the comment is corrected, the strict xfail `test_the_seed_should_not_be_one_of_the_analysis_seeds` still fails as recorded, because it tests the seed and not the comment. It can be rewritten or removed when the corrections branch is merged.

## Checks

- Unit tests at the tip: 347 passed and 4 strict xfails. The four are the three of item 7 and the one of item 14.
- `bash tests/check_outputs.sh` printed 36 lines beginning `ok` and exited 0 at each of the commits b8907d9, 3b59d04, 946c90c, d890244, 9263519, c687fc5 and 700d431. The first ran in the worktree. The others ran in throwaway clones of the branch at that commit, so that work could go on in the worktree. Commit 82525e3 changes `RESULTS.md` and adds one file under `audits/`, and its scripts and archives are those of d890244.
- `known_states/run_manifest.py check` printed "manifest matches" for 7b, 14b, gptoss and 32b after every commit that rewrote the manifests. Only the hash and byte count of the edited script or regenerated output and the recorded head moved.
- `voicelint.py`, `structlint.py` and `pherkad.py check` report no error or warning on `RESULTS.md`.

## Merging with the corrections branch

Both branches rewrite the four provenance manifests, so they will conflict there. After merging both, run `known_states/run_manifest.py write` for each of 7b, 14b, gptoss and 32b and then `check`. This branch does not add a 2026-12-29 line to the closing "Correction" section of `RESULTS.md`, to keep that paragraph free for the corrections branch.

## Commands

The three check scripts only read. Each takes the worktree path as its first argument.

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 python /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes/audits/stats_fixes_item4_sv1.py /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes
```

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 python /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes/audits/stats_fixes_item2_docsweep.py /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes 7b
```

```bash
uv run --no-project --python 3.12 --with numpy==2.5.4 python /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes/audits/stats_fixes_item3_item5.py /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes
```

The second script reproduces the figures of item 2 as they stood before commit d890244, and the fixed script now prints its "within" rows. It needs `known_states/runs/known-states-v2-32b/` for the 32B, which `bash /Users/moriarty/code/source-engagement-bench-worktrees/stats-fixes/known_states/analyze_32b_v2.sh` rebuilds.
