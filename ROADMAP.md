# Roadmap

This roadmap was drafted on 2026-12-31 as a proposed order of work, and an item is agreed only where its line says so.

## Rules for every item

- A landscape scan comes before any design, and the design cites it. `LANDSCAPE.md` holds the scans.
- Predictions are registered under `predictions/` before any trial runs, and a registration takes dated addenda only.
- No threshold, registered prediction or verdict rule changes to make a result come out differently.
- Every archived output joins the reproduction suite in `tests/check_outputs.sh`.

## Done

- The reproduction suite checks 40 archived outputs byte for byte, on macOS and in CI.
- Thirteen analysis scripts score both rules for a trial with no decision, through one shared trial loader.
- `LANDSCAPE.md` holds a scan of the single-reviewer benchmark (2026-12-29) and a scan of checks between agents (2026-12-31).

## Track 1: single reviewers

The scan of 2026-12-29 says further work should go to the gaps its comparables expose, and not to more models on the same twelve documents.

1. A larger corpus with typed errors. RESULTS section 9 shows that one document per model decides every calibration result, so six seeded documents are too few. This item waits on a choice of error mechanisms.
2. Existing instruments scored as they stand: MACE and the spammer score of Raykar and Yu on the pattern of decisions, MiniCheck on the review's claims, and the comment-volume and review-time metrics that analytics products report.
3. An interval comparison: the bootstrap by document against Lang and Reiczigel, the hierarchical model of Gelman and Carpenter, and the judge-calibration intervals of Lee and colleagues.
4. A study with human reviewers, to test whether model reviewers built by instruction resemble people who assent.

## Track 2: checks between agents

Every run so far puts one reviewer in front of one summary and its source. In a multi-agent system the check is a step in a chain or a vote in a panel. Shi, Zhang and Yang (2026) report that pairs of agents accepted each other's work without the evidence in 94% of trajectories across ten models, and Arslan (2026) reports an auditing model that relayed upstream conclusions when the raw documentation would have corrected them. The Anthropic Institute reports that about a third of its agents' output tokens in October 2026 went to checks, and its page gives no rate of errors caught. The scan of 2026-12-31 found no work that scores a detector, run from outside on the reviewers' text and verdicts, against reviewers whose state was built, and this track builds that test.

1. Score the released trajectories of the peer-verification game with the benchmark's instruments. This step needs no new trials. It first confirms that the trajectories and their licence allow it.
2. Write a design note that cites the scan, and register predictions.
3. Run a two-reviewer chain on the benchmark's documents. The archived reviews of the third study serve as the first review, so the first reviewer's state is already known. The open question is borrowed evidence: a second reviewer can copy quotes from the first review, and those quotes are in the source. A drop in the second reviewer's catch rate after an assenting first review is a construction check, because others have shown deference.
4. Run a panel with an aggregator, and test whether the probe still estimates the engaged share when the reviewers saw each other's verdicts.

Steps 3 and 4 come after the larger corpus of track 1, because a chain study on six seeded documents would inherit the result of section 9. Step 1 does not depend on the corpus.

## Not planned

- More models on the same twelve documents. Three pilots are registered and have not run (Llama-3.3-70B, gpt-oss-120b and Nemotron 3.5 Super VL 120B), and running them is a separate decision.
- Training a model to check, or building an evidence ledger. Others are doing both, and the benchmark's job is to score what such work produces.
