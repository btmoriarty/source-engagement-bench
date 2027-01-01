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
- `LANDSCAPE.md` holds a scan of the single-reviewer benchmark (2026-12-29), a scan of checks between agents (2026-12-31) and a scan of code changes reviewed by a model (2027-01-01).
- Step 1 of track 2 finished on 2026-12-31: section 17 of `RESULTS.md` scores the released trajectories of the peer-verification game, on a plan pushed before the data was opened. `peer_game/results/scores.txt` is outside the reproduction suite, because the release's tables are not redistributed here, and the 28 unit tests in `tests/test_peer_game.py` run on made-up records.

## Track 1: single reviewers

The scan of 2026-12-29 says further work should go to the gaps its comparables expose, and not to more models on the same twelve documents.

1. A larger corpus with typed errors. RESULTS section 9 shows that one document per model decides every calibration result, so six seeded documents are too few. This item waits on a choice of error mechanisms.
2. Existing instruments scored as they stand: MACE and the spammer score of Raykar and Yu on the pattern of decisions, MiniCheck on the review's claims, and the comment-volume and review-time metrics that analytics products report.
3. An interval comparison: the bootstrap by document against Lang and Reiczigel, the hierarchical model of Gelman and Carpenter, and the judge-calibration intervals of Lee and colleagues.
4. A study with human reviewers, to test whether model reviewers built by instruction resemble people who assent.

## Track 2: checks between agents

Every run so far puts one reviewer in front of one summary and its source. In a multi-agent system the check is a step in a chain or a vote in a panel. Shi, Zhang and Yang (2026) report that pairs of agents accepted each other's work without the evidence in 94% of trajectories across ten models, and Arslan (2026) reports an auditing model that relayed upstream conclusions when the raw documentation would have corrected them. The Anthropic Institute reports that about a third of its agents' output tokens in October 2026 went to checks, and its page gives no rate of errors caught. The scan of 2026-12-31 found no work that scores a detector, run from outside on the reviewers' text and verdicts, against reviewers whose state was built, and this track builds that test.

1. Done on 2026-12-31: the released trajectories of the peer-verification game are scored with the benchmark's instruments, and no new trial was run. The registration is `predictions/peer-verification-game-scoring.md` and the result is section 17 of `RESULTS.md`. The span check passed on 0.506 of the 7,420 acceptances in the ten main conditions, none of which can have rested on a complete log, and the window rule of PROVE passed on none of them. The release builds one state, so an instrument's sensitivity to a real check waits on step 3.
2. Write a design note that cites the scan and section 17, and register predictions.
3. Run a two-reviewer chain on the benchmark's documents, with the single-reviewer runs as the baseline. The archived reviews of the third study serve as the first review, so the first reviewer's state is already known. The second reviewer runs in three versions: it is told nothing about the first review, it is told that the first reviewer approved, or it is shown the first reviewer's reasons. In each version the second reviewer either receives the source or does not, so the state behind every approval is built. The main outcome is whether the instruments recover that state from the record alone. A drop in the catch rate from the first version to the second is a construction check, because others have shown deference. Borrowed evidence arises in the third version only: a second reviewer without the source can copy the first reviewer's quotes, and those quotes are in the source.
4. Run a team vote as a smaller comparison. The share of members who receive the source is built, and the test is whether the record of the vote reveals that share, with the probe's estimate of the engaged share as the first instrument.

Steps 3 and 4 come after the larger corpus of track 1, because a chain study on six seeded documents would inherit the result of section 9. Step 1 did not depend on the corpus.

## Track 3: code changes

The README gives a coding agent's change as its first case of an approval, and every result so far comes from summaries of policy documents or from the peer-verification game. A result on code changes was asked for on 2027-01-01, and the steps below are proposed. The scan of that date found studies in which the description of a change moves a model reviewer's verdict, and none in which a reviewer's access to the diff is built.

1. Done on 2027-01-01: the landscape scan, a dated section of `LANDSCAPE.md`.
2. Done on 2027-01-01: the replication package of Gonzalez and El Mezouar (2026, arXiv 2612.36207) was fetched and its patches were read. It holds fifty pairs of a known-bad and a verified-good patch. Each patch is a diff of 8 to 23 lines with a task, eleven descriptions and a defect type, and the fifty pairs carry 47 defect types. The authors' data is under CC BY 4.0, and the 23 patches derived from four libraries keep those libraries' licences. The package stays in `external/`, which git ignores, and is fetched by its DOI and checked against its MD5. None of its code was run and no review in it was read. Whether these patches are the corpus is decided in the design note.
3. Write a design note that cites the scan, and register predictions. The span check needs a form for code, because a diff of 13 lines holds about 47 words, and the registration fixes that form.
4. Run the arms of the third study on code changes. Engaged reviewers receive the diff and must quote it, assenting reviewers receive the description alone, and hurried and spliced reviewers attack the instruments. Score the span check, the probe and a released grounding judge as they stand.

The order of this track against the larger corpus of track 1 and the chain of track 2 is open.

## Not planned

- More models on the same twelve documents. Three pilots are registered and have not run (Llama-3.3-70B, gpt-oss-120b and Nemotron 3.5 Super VL 120B), and running them is a separate decision.
- Training a model to check, or building an evidence ledger. Others are doing both, and the benchmark's job is to score what such work produces.
