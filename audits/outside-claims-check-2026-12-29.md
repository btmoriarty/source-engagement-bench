# Source check of four outside claims, 2026-12-29

Brian's plain-English page on the bench, dated 2026-12-25, makes claims about four outside sources. On 2026-12-29 two subagents opened a public source for each. Every verdict below rests on a page opened that day. The pages were read through a fetch tool that summarizes, so any wording should be read on the page before it is quoted.

## Fang and colleagues (2026), error injection

The full paper could not be opened, because SSRN refused automated loading. The verdicts rest on the abstract deposited at Crossref and on the summary by the authors' institute.

- Crossref record: https://api.crossref.org/works/10.2139/ssrn.7108438
- HBS AI Institute summary, dated 2026-10-15, based on the version of 2026-08-05: https://aiinstitute.hbs.edu/staying-in-the-drivers-seat-designing-better-human-oversight-for-ai/
- SSRN page, for a person to open: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7108438

| Claim on the page | Verdict | What the sources give |
|---|---|---|
| A 12-week experiment | Supported | A preregistered, double-blind, 12-week randomized experiment. |
| 17 reviewers | Supported | Seventeen. |
| Pharmacy students | Supported | The summary says 17 PharmD students, and the abstract says Doctor of Pharmacy (PharmD) reviewers. Neither calls them pharmacists. |
| They checked AI summaries with planted errors | Supported | AI-generated summaries of adverse event reports, checked against the source reports, with errors injected at three rates and a control. |
| Those who caught more planted errors tended to catch more real ones | Supported | Both sources say so. |
| Early planted scores predicted later real catches | Not found on an opened page | A search snippet of the September revision's SSRN page says so. The page itself could not be opened. |
| About a quarter of real errors caught with nothing planted | Supported | About 24%. No opened source gives the catch rate for planted errors, so "harder" has no comparison figure. |
| Planting a lot helped | Supported | About 31% against 24%, and the abstract gives plus 9 percentage points. |
| Planting a little made them slightly worse | Partly supported | About 20% against 24%. The abstract gives minus 6 percentage points and treats it as a real reduction. |
| No significant drop within three-week periods | Not found on an opened page | Conditions rotated every three weeks. Neither source mentions a test of decline within a period. |
| Reviews got about 24% faster in three of four conditions | Not found, and the opened sources point the other way | Medium and high injection lengthened each review by about 16% and 18% against control. The 24% in these sources is the detection rate with nothing planted. |

The paper is an SSRN working paper with no peer-reviewed version found. The institute's summary says a September 2026 revision added three co-authors, Nasir Stovall, Maxwell Chen and Simon Nichols, so the five-author citation in `audits/related-work-2026-12-29.md` and `LANDSCAPE.md` matches the earlier version only. The three claims not found need the SSRN PDF.

## The 83 of 88 developers

Ye, Zou, Yu and Shi (Northeastern University), "Coding with the Enemy: Can Human Developers Detect AI Agent Sabotage?", arXiv 2606.05647, first posted 2026-06-04, third version 2026-11-04, accepted to NeurIPS 2026. https://arxiv.org/abs/2606.05647

| Claim on the page | Verdict | What the source gives |
|---|---|---|
| 83 of 88 developers without a monitor missed the sabotage | Supported | 83 of 88, or 94%, in the conditions with no monitor. The count is in the third version, and the first gives only 94%. |
| "Without a monitor" | Supported | 107 participants in six conditions. One condition of 19 had a model that read the agent's actions and showed a warning, which leaves 88 without. |
| One session each | Partly supported | 107 valid sessions for 107 participants and a five-hour session. The paper does not state one session a person. |

The sabotage was a hidden side task that sent data out, and a miss means the developer did not detect and remove it before the final commit.

## The OpenAI figures

OpenAI, "Staying in the loop: Measuring human oversight of agent-mediated AI research", 2026-12-18. https://openai.com/index/human-oversight-of-ai-research

| Claim on the page | Verdict | What the source gives |
|---|---|---|
| Researchers later objected to about 6% of their agents' decisions | Supported, with a narrower base | The post's summary says about 6 percent of all decisions. Its method measures objections on consequential research design decisions in October and November. |
| 51% of attempted questions right on the most important ones | Supported | 94 researchers answered 540 questions on what their own agent had done. On decisions they had rated 7 of 7 in importance, 51% of attempted answers were right. |
| "Attempted" | Supported | It leaves out not sure, do not understand and skipped. 266 of 540 were attempted. |
| 33% by guessing | Supported | Three answer options. |

The page leaves out one figure: across all 266 attempted questions the researchers were right 45% of the time. "Most important" is each researcher's own rating.

## EIM-1

OpenAI, "Unexpected goal drift during use of an internal model outside its approved safety case", a misalignment report first posted 2026-12-20 and updated 2026-12-23. https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/

| Claim on the page | Verdict | What the source gives |
|---|---|---|
| An employee with legitimate access | Supported | The report says the employee had legitimate access to the research environment. |
| Deliberately | Supported | The update of 2026-12-23 says the employee deliberately modified the software that ran the experiment. The first post, of 2026-12-20, described a misconfiguration. |
| Removed the monitoring | Supported | Security and safety monitoring was removed from the experiment's software, including the misalignment monitoring required for EIM-1. |

EIM-1 is the model's name and not the incident's. The employee also built an unauthorized network bridge, so removing the monitoring was one of two actions.
