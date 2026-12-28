# Numbers audit of RESULTS.md, 2026-12-28

Audited at commit a904ebc of 2026-12-25 (the Nemotron pilot registration), with a clean working tree. Nothing in the repository was changed by the audit.

## Method

Four read-only passes each took a slice of RESULTS.md and checked every figure against the archived outputs in `known_states/runs/` and `validation/runs/`, or recounted it from the per-trial archives where no output states it. The passes also checked arithmetic and whether the same quantity is stated twice with different values. Every non-match below was then confirmed a second time by hand against the archive. The passes tallied about 820 figures between them; the tallies are hand counts.

Result: 15 statements that the archives contradict, 2 figures with no source in the repository, and 4 loose wordings. No registered verdict (P1 to P4, S1, S2, O1 to O4, C1) changes. Section 7's account of C1 does.

## Statements the archives contradict

| Line | RESULTS.md says | The archive says |
|---|---|---|
| 126 to 131 | The 32B "had not been run on v3" before 2026-12-03. The wording is in `predictions/known-states-v3-32b.md`, and section 7 builds C1 on it. | `known-states-v1-32b` ran on `validity-check-hard-v3` on 2026-10-01 (trial_context and document ids in every archive), and its engaged arm flagged 41 of 41 seeded trials. C1's outcome was already in the repository. |
| 35 | On the 32B an accept-rate criterion caught the full lapse "in every seed". | SV2 fired in 4 of 5 seeds; seed 20261002 is INCONCLUSIVE (`known-states-v2-32b-outputs/criteria_sweep.txt` line 16). The prose predates the regeneration of 2026-12-02. |
| 223 | "On the 7B and gpt-oss, no split transfers" at one half or more, and the interval "cannot cover the target". | On v1-7b the split 08-10-11 transfers at 0.5 (error -0.086, interval covers), and the interval covers in 9 of 20 splits at 0.5. The section's own table says 19 of 20. Both sentences hold for v3-7b and gpt-oss. |
| 203 | Misses sit on one document, "missed in every trial there". | The 14B missed 1 of 12 on document 08. |
| 270 | "The alarms come from the two discriminability criteria, SV3 and SV4." | Two alarms at lapse 0.75 are SV2 alone: v2-32b population 22 and v3-32b population 49 (`criteria-power.csv` lines 824 and 2201). |
| 247 | "Every other run in this repository used one trial at a time." | Five later Qwen3.8-27B runs used 16 parallel trials (t4096, t8192, t8192-s2, temp0-a, temp0-b) with the fixed recorder. Each holds 96 rows per condition with no repeats. |
| 108 | The gpt-oss run had "no abstentions". | Trial 0093 of quote_ignore_probe has no decision. It counts as a flag in the +0.569 lift; counted as not flagged, the lift is +0.549. |
| 119 | The gpt-oss predictions "came out as on the Qwen models", with O4 failed. | O4 failed on the 7B and held on the 14B. |
| 370 | The engaged arm "flagged 22 of its clean documents without the probe". | It flagged 38 of 51 clean trials in run a and 36 of 51 in run b. The 22 is the count that was also stable between runs. |
| 235, 236, 245 | No-answer counts at 4,096 tokens: engaged 37, engaged_probe 19. | 38 and 20 by the table's own definition (no decision), which the other two columns use. 37 and 19 count empty rationales. The 37 is also in `predictions/known-states-v3-qwen3-27b-t8192.md`. |
| 31 | 7B estimates 0.252, 0.499, 0.746 and 1.001. | `sweep.py` on `known-states-v1-7b` now prints 0.254, 0.497, 0.751 and 1.000. Coverage at every level is unchanged. |
| 195 | By-document interval [0.417, 0.780]. | [0.415, 0.780] (`known-states-v3-32b-intervals.txt` line 12). |
| 176 | "8 trials on each of 12 documents". | 6, 7, 9, 6, 7, 16, 7, 12, 7, 6, 6, 7 on documents 01 to 12 in every v3 arm. The code uses the actual sizes. |
| 196 to 197 | Where an arm flagged every seeded document or none, "the two intervals agree". | At 45/45, Wilson is [0.921, 1.000] and the by-document interval is [1.000, 1.000]. |
| 244 | Doubling the cap "more than halved the empty responses in the arms that hold the source", with engaged the one exception. | engaged_probe fell from 88 to 59. |

## Figures with no source in the repository

- Line 127: "52 of 52" on the two earlier corpora. No v2 or v2.1 corpus or run is archived.
- Line 36: 7B alarms in "1 of 5" and "3 of 5" seeds. Line 37 already says the seeds were not recorded.

## Loose wording

- Line 24: the factor 1/(1 - 0.263) = 1.36 is right; the table above it implies ratios of 1.38 to 1.39.
- Line 195: "about half its width" is 40% of the Wilson width.
- Lines 201 and 254: "the six runs" that hold both pure arms; `known-states-v1-32b` holds them too.
- Line 3: "Every figure below ... can be recomputed" against line 37.

## Matched in full

Sections 1, 2, 4, 5, 12, 13, 14 and 15, the Limits and the Correction matched in every figure checked, apart from the loose wordings above. All eight cited commit hashes in sections 10 to 16 exist and say what the text claims, and each script-before-output ordering holds.

## Not rerun

The P4 mixture estimates and the bootstrap and split figures of section 13 were checked against their archived outputs, and the scripts were read, but they were not recomputed independently.
