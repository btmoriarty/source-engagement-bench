# Landscape: source-engagement-bench

Scan date: 2026-12-29, from searches run on 2026-12-28 and 2026-12-29. A late scan: the tool was already built when this was written, so the decision confirms, redirects, or ends further investment rather than gating a first build. The benchmark has sixteen results sections and no earlier scan, and its README cites two papers.
Reported numbers below are the authors' own unless a line says they were verified here.

The full list of related work by strand is in `audits/related-work-2026-12-29.md`, and the ten closest works are compared by method in `audits/closest-comparables-2026-12-29.md`.

## Core function

The tool builds review records whose reviewer state is known in advance, by controlling whether each simulated reviewer receives the evidence, and then scores any detector that claims to tell an engaged review from a perfunctory one against those known states, including under attack.

Three other phrasings were searched. A survey methodologist would call it validation of careless-responding indices against instructed careless respondents. A crowdsourcing researcher would call it scoring spammer detectors against inserted low-effort workers, with gold questions as the calibration items. An AI-safety researcher would call it a testbed of model organisms with a known hidden state, here a monitor that did not do its check, for scoring and attacking detectors of that state.

## Comparable systems

- Induced-carelessness validation of careless-responding indices. https://doi.org/10.1016/j.leaqua.2020.101384 and https://doi.org/10.3758/s13428-024-02484-3. Goldammer and colleagues, 2020 and 2024, with Niessen, Meijer and Tendeiro, 2016 (https://doi.org/10.1016/j.jrp.2016.04.010). Peer-reviewed papers in survey methodology.
  What it does: Respondents are instructed or induced to answer a questionnaire carelessly, so each respondent's state is known, and the standard detection indices are scored against that state. The 2024 paper varies how severe the carelessness is across five experiments, four of which could be analyzed, and tells the careless groups to avoid being caught by the detection methods.
  Reported results: Response time and consistency indices detected induced carelessness and the longstring and variability indices did not (2020). Statistical indices matched or beat three planted bogus items, and most did worse than eight. Response time, longstring and response variability did worse on a partial lapse than on a full one, and the consistency indices were not affected by severity (2024). A summary of Niessen and colleagues says sensitivity was lower on their empirical data than on simulated data, and that paper's own text was not read. All reported, not verified.
  Draw from: The severity manipulation, which is the benchmark's lapse level done with people, and the practice of scoring many indices on one set of records with both simulated and instructed states.
  Falls short: The records are questionnaire answers and not written reviews, and no index reads a quote or a decision about evidence. The 2024 paper told its careless groups to avoid being caught, and no study builds a respondent against one particular index or controls access to a source.

- Peer-prediction scoring of low-effort crowd work against inserted agents. https://arxiv.org/abs/2506.06991. Zhang, Pang, Zhu and Liu, NeurIPS 2025. Paper.
  What it does: It proposes a peer-prediction score that conditions on a language model's labels, to detect crowd workers who submit those labels in place of their own work. It tests the score by inserting simulated low-effort workers into real crowdsourcing datasets and ranking detectors on how well they separate the inserted workers from the original ones.
  Reported results: On four labelling tasks from two datasets, with workers who copy GPT-4's labels inserted beside workers who answer at random or give the majority label, the conditioned score reached an average AUC of 0.85 to 0.94. The Dawid-Skene estimate of worker reliability, used as a baseline detector, reached 0.68 to 0.89 and fell as the share of inserted workers rose. Reported, not verified.
  Draw from: An agreement-based instrument that needs no seeded items, the design of inserting built workers into real data so that the engaged arm is real, and the use of the Dawid-Skene model as a detector, which the README sets aside.
  Falls short: The tasks are multiple-choice labels with no source document and no written review, and the low-effort state is a labelling strategy and not withheld evidence.

- Counterfactual provenance labels with ten detectors scored. https://arxiv.org/abs/2611.17161. Abbas, Zia and Windridge, 2026. Preprint, not peer reviewed.
  What it does: It changes a value in the retrieved passages and asks the question again, which labels each cited claim as drawn from the passages or from the model's memory, and then scores ten attribution and verification methods against that label on six open models.
  Reported results: Between 1.2% and 15.7% of citable claims came from memory, and on the four models above 1.5B, 89% to 100% of those carried a citation. An entailment check of support was at chance (mean AUROC 0.514) and the best detectors reached 0.79. Acting on the best detector did not pay at those base rates. Reported, not verified.
  Draw from: The check for a value that survives elsewhere in the document, which had inflated the authors' own rates twofold, the variation in how far the value is moved, and the test of whether a detector is worth acting on at the measured base rate.
  Falls short: It concerns an answering model that cites, with memory as the alternative source. It has no reviewer, no decision about another party's work, and no attack on the detectors.

- Testbeds of models with a built hidden state. https://arxiv.org/abs/2405.05466 (Poser, Clymer, Juang and Field, 2024), https://arxiv.org/abs/2602.22755 (AuditBench, Sheshadri and colleagues, 2026) and https://arxiv.org/abs/2512.07810 (auditing games for sandbagging, Taylor and colleagues, 2025). Papers with released models.
  What it does: Each builds models whose hidden behavior is fixed by training or by a red team, and scores detection methods on finding it. Poser restricts detectors to inputs on which the two kinds of model behave alike.
  Reported results: In Poser, adding noise to activations identified 98% of 324 model pairs, and two strategies based on attention and decision timing were at chance. In the sandbagging games the blinded team could not reliably separate the models. Reported, not verified.
  Draw from: The rule that an instrument may use only records on which the states look alike, a red team that builds fresh states for each test, and the test of whether training against a detector removes the state.
  Falls short: The state is a property of a model's weights, and the instruments read activations, probe the model's behavior or retrain it. None of them reads a review record, which is the only thing the owner of an approval control holds.

- Control evaluations that validate a monitor on planted items. https://arxiv.org/abs/2312.06942 (Greenblatt, Shlegeris, Sachan and Roger, ICML 2024), https://arxiv.org/abs/2602.20628 (Gardner-Challis and colleagues, 2026) and https://github.com/UKGovernmentBEIS/control-arena (ControlArena, UK AI Security Institute and Redwood Research). Papers and an open-source framework.
  What it does: A red team plants backdoors and a protocol of monitors and auditors tries to stop them. For an untrusted monitor, the developer checks the monitor on synthetic backdoors or honeypots before relying on it.
  Reported results: Trusted monitoring gave 62% safety and untrusted monitoring 79% on 5,000 programming problems. A monitor that recognized synthetic inputs by their style passed validation and lowered safety until the synthetic inputs were made to look real. Reported, not verified.
  Draw from: Several rounds of attack and defense on the same instrument, the requirement that planted items be indistinguishable from real ones, and the pricing of each protocol in lost usefulness.
  Falls short: The only instrument for the monitor's state is its catch rate on planted items, and the human auditor is assumed reliable. The 2024 paper names the reliability of human auditing as a problem it did not model.

- Seeded-error audits of an oversight process. https://github.com/profnth/hollow-oversight-audit (version 0.1.0, undated, MIT licence) and https://doi.org/10.1016/j.bushor.2026.11.003 (van Esch, Cui and Nirjar, Business Horizons, 2026). An open-source prototype and a practitioner article.
  What it does: The prototype generates agent actions and summaries of a source with planted errors, sends them through a human or model review process, and scores the decisions with an index, the approval rate on planted errors divided by the approval rate on correct items. It includes an arm in which the output argues for its own approval. The article proposes an audit with seeded-error tests.
  Reported results: None. The prototype's README states that its simulated reviewers are placeholders and not evidence about people. The article's abstract reports no validation, and its full text was not read.
  Draw from: The index as a one-number report for the owner of a control, the persuasive-justification arm, and the irreversible-action task family.
  Falls short: The planted item is the only instrument. Neither scores instruments that read the review record against reviewers whose state was built, so neither can say whether a cheaper signal than seeding would work, and neither attacks the seeded items.

- Engineering-analytics metrics for unreviewed and superficially reviewed pull requests. https://docs.waydev.co/docs/rubber-stamped-prs (Waydev), and https://linearb.helpdocs.io/article/v9s73q7d93-review-depth-metric with https://linearb.helpdocs.io/article/atep3arhjd-prs-merged-without-review-metric (LinearB). Commercial products.
  What it does: Waydev reports the percentage of pull requests whose reviews it classes as quick and superficial. LinearB reports review comments per merged pull request and counts pull requests merged with no review event.
  Reported results: None reported. The Waydev page gives no formula or threshold, and the LinearB page says its measure is comment volume.
  Draw from: These are the instruments in use, built on time and comment volume, so they are the first ones a code-review version of the benchmark should score.
  Falls short: No page opened reports validation against reviews of known state, and in LinearB's count of unreviewed pull requests a bare approval counts as a review.

- Hidden-instruction canaries for peer reviewers. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0331871 (Rao, Kumar, Lakkaraju and Shah, PLOS ONE, 2025) and https://blog.icml.cc/2026/03/18/on-violations-of-llm-review-policies/ (ICML 2026). A paper and a deployed conference procedure.
  What it does: An instruction hidden in a submission's PDF makes a review written by pasting the paper into a language model carry a marker, which a statistical test then looks for.
  Reported results: The paper reports that its best marker appeared in 98.6% of model-written reviews with error rates controlled across many reviews. The conference reports flagging reviews by several hundred reviewers. Reported, not verified.
  Draw from: A canary with a stated false-positive bound, deployed at scale on real reviewers.
  Falls short: It detects a reviewer who delegated the reading to a model. It says nothing about a reviewer, human or model, who skipped the source and wrote the review anyway.

Also seen: Kumar, Pothuneedi and Bandak (https://arxiv.org/abs/2610.15938) and Chen and colleagues (https://arxiv.org/abs/2612.41116) vary what a model judge is shown and measure the verdict, which builds the benchmark's two main arms without scoring any detector of them. Yu and colleagues (https://arxiv.org/abs/2502.19614) benchmark detectors against reviews of known origin, with authorship as the state. Wang, Mamaev and Leckie (https://arxiv.org/abs/2609.17317) do the same for survey responses. TADDLE (https://arxiv.org/abs/2605.26911) detects deficient model-written reviews against expert labels.

## Evidence on the function

- Wallat, Heuss, de Rijke and Anand, ICTIR 2025, https://arxiv.org/abs/2412.18004. A statement the model had cited was appended to other documents. The model then cited those documents in 12% to 57% of cases, so a correct citation does not show the source was used. Reported.
- Bellibatlu, Singh and Joshi, 2026, https://arxiv.org/abs/2612.27710. Two model coders scored benchmark documentation and were credited only when their supporting quote was found in the documents. Planted sentences earned full credit in 93.7% of 542 cells under the combined rule, quote verification lowered agreement with expert labels, and in 167 of the 173 deletion and decoy cells that one coder failed, the verified quote was original text that had survived or text planted for another item. Reported.
- Lee, Zeng, Jeong, Sohn and Lee, ICML 2026, https://arxiv.org/abs/2511.21140, with Li, 2026, https://arxiv.org/abs/2609.34198. The first applies the misclassification correction to model judges and assumes the judge's error rates are the same in calibration and in use. The second reports that carrying a judge's calibration to a new agent version raised error. Reported.
- Fang, Powell, Painter, Bate and Li, SSRN working paper, 2026, https://doi.org/10.2139/ssrn.7108438. Human reviewers checked model-written summaries against source reports for twelve weeks with errors injected at several rates. A summary by the authors' institute gives detection of natural errors as about 24% with no injection, 20% at the low rate, 25% at the medium rate and 31% at the high rate. The full paper could not be opened, so this rests on that summary, at https://aiinstitute.hbs.edu/staying-in-the-drivers-seat-designing-better-human-oversight-for-ai/, and on the abstract in the DOI record.
- Anthropic, 2026, vendor article, https://claude.com/resources/articles/auto-mode-default-in-claude-code. One routine permission prompt in a coding session was replaced with a dangerous command, and paid testers blocked it 13.6% of the time. Reported by the vendor and not peer reviewed.
- Westbrook and colleagues, BMJ Quality & Safety, 2021, https://pmc.ncbi.nlm.nih.gov/articles/PMC7982937. Observers recorded whether each mandated double check of a medication was independent. About 1% were, and more than 90% were made after the first nurse had told the second what to expect. Reported.
- Schroter and colleagues, 2008, https://pmc.ncbi.nlm.nih.gov/articles/PMC2586872, and Baxt and colleagues, 1998, https://pubmed.ncbi.nlm.nih.gov/9737492/. Journal reviewers who were sent papers with planted errors reported a minority of them. A missed seed is therefore weak evidence that a reviewer did not read. Reported.
- Westwood, PNAS, 2025, https://doi.org/10.1073/pnas.2518075122. A language-model survey respondent passed the attention checks online surveys rely on. Reported.
- Goldberg and colleagues, 2023, https://arxiv.org/abs/2311.09497. Reviews padded with uninformative text were rated higher in quality by evaluators at a major conference. Reported.

Taken together, the evidence says three things. A check of the text of a review can be passed without the work, in models and in people. Error rates measured on planted items do not carry over to other items without a test. And engaged human reviewers miss most planted errors, so a catch rate alone cannot separate the states.

## Venue or official-tool check

The benchmark has no single venue, so each system an approval record passes through was checked.

Code review platforms ship no test of whether an approver read the change. GitHub, GitLab and Bitbucket each offer a checkbox by which the reviewer marks a file as viewed (https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request, https://docs.gitlab.com/user/project/merge_requests/changes/, https://support.atlassian.com/bitbucket-cloud/docs/review-code-in-a-pull-request/), and Gerrit stores a reviewed flag for each file (https://gerrit-review.googlesource.com/Documentation/rest-api-changes.html). The flag is set by the reviewer, and no approval is blocked or marked because files were not viewed. The platforms can dismiss an approval when the code changes, which ties an approval to a version and not to a reading.

AI-safety evaluation frameworks ship no such test either. Inspect has a human approver and approval policies that log decisions (https://inspect.aisi.org.uk/approval.html), and ControlArena ships settings, monitors and safety metrics (https://github.com/UKGovernmentBEIS/control-arena). Neither documents a check on whether the approver or monitor did its work beyond the monitor's catch rate. This rests on the landing pages and READMEs, not on the source code.

Conferences have shipped detectors of machine-written reviews and none of whether a reviewer read the paper. ICML 2026 hid instructions in submissions (https://icml.cc/Conferences/2026/PeerReviewFAQ), and ICLR 2026 ran text detectors on its reviews (https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/).

Crowdsourcing platforms ship gold questions and attention checks (https://success.appen.com/appen-success-center/settings/guide-to-test-questions-in-quality-flow, https://github.com/Toloka/docs/blob/main/en/guide/concepts/goldenset.md, https://researcher-help.prolific.com/en/articles/445153-prolific-s-attention-and-comprehension-check-policy). Those are the seeded item itself, with no measure of how well it works against a worker who can recognize it.

Regulation requires the capacity for oversight and sets no test that oversight occurred. Article 14 of the EU AI Act (https://artificialintelligenceact.eu/article/14/) asks that overseers be able to monitor and to stay aware of automation bias. Commentary describes a draft harmonised standard on human oversight, and no standards body page for it could be opened, so it is not relied on here.

One vendor has removed the human check instead of testing it: the article cited above describes replacing most permission prompts in a coding agent with a classifier.

## Crowded-space verdict

Each part of the benchmark sits in a crowded field, and the combination does not. Planted faults for testing a checker go back to mutation testing in 1978, and planted errors for testing human reviewers to the inspection experiments and journal peer-review trials of the 1990s. Detectors scored against induced low effort are standard in survey methodology. Citation without use was shown for answering models in 2025 and again in 2026. The correction for an imperfect test and its failure to transfer are textbook epidemiology. What the scan did not find is a benchmark that scores detectors of an engaged review against review records whose state was built, and attacks them. A new entrant will be compared against the induced-carelessness studies of Goldammer and colleagues, the cited-but-unused work of Wallat and of Abbas and colleagues, and the control literature's validation of monitors on planted items. That is a finding of a bounded search and not a proof of absence.

## Differentiation decision

Decision: BUILD DISTINCT, confirmed late, with a redirect of how the results are framed and what is built next.

The functional wedge is that the benchmark scores instruments that read only what the owner of an approval control holds, the review's text and its decision, against reviewers whose access to the evidence was fixed before the review was written, and then attacks those instruments with reviews built to pass them. The induced-carelessness studies have the built states, an instruction to evade detection in place of a targeted attack, and no control of access to a source. The citation-faithfulness work has the attack and no reviewer. The control evaluations and the seeded-error audits have the reviewer and one instrument, the planted item. A user who needs to know whether a quote requirement, a comment-volume metric or a seeded-item rate can be trusted as a control has nowhere else to test it.

The redirect has three parts. First, two of the headline findings are instances of known results and should be written as such: the span check failing both ways repeats, for reviews, what Wallat and colleagues and Abbas and colleagues showed for citations, and the failure of calibration to transfer across documents is the spectrum effect that diagnostic testing has documented since 1978. The findings the scan found no precedent for are the splice against a review-level check, the answer-key splice against the stricter check, and the power curves showing that fixed criteria miss a partial lapse. Second, the README's related work needs the base literature in `audits/related-work-2026-12-29.md`, by strand. Third, further building should go to the gaps the comparables expose and not to more models on the same twelve documents.

Rationale: The need is real and outside evidence for it has grown through 2026, with a vendor's planted-command test, a twelve-week human study of error injection, and a study of repeat reviewers' approvals of pull requests written by coding agents (https://arxiv.org/abs/2606.22721). Nothing found does the benchmark's job, so adopting or extending an existing tool is not available: the nearest tool, the seeded-error audit prototype, is at version 0.1.0 with placeholder reviewers and measures a different thing. The decision would change if a benchmark appeared that scores review-record instruments against built states with an attack arm, in which case the right move would be to contribute the splice tests to it. It would also change if a human study showed that model reviewers built by instruction do not resemble people who assent, which Niessen and colleagues found for simulated survey respondents. In that case the benchmark's value would rest on its attack results alone.

## Datasets and sources to reuse

- SummEdits, https://aclanthology.org/2023.emnlp-main.600/. Summaries with minimal planted inconsistencies across ten domains. It would lift the count of seeded documents from six, which the transfer study needs.
- BUMP, https://aclanthology.org/2023.acl-long.716/. Human-written pairs of summaries that differ by one introduced error.
- FRANK, https://aclanthology.org/2021.naacl-main.383/. A typology of factual errors, for typing the seeded errors. All six of the benchmark's are contradictions, and two 2026 studies found omissions the hardest class (https://arxiv.org/abs/2608.31016 and https://arxiv.org/abs/2611.12820).
- QuALITY, https://aclanthology.org/2022.naacl-main.391. Long passages with questions that annotators who skimmed could not answer, for building a hurried arm from items validated on people.
- The peer-review planted-error sets: Zubeldia and colleagues, https://arxiv.org/abs/2611.17052, with clean copies as controls, and FLAWS, https://arxiv.org/abs/2511.21843.
- The quote-verification tool and debate code from Khan and colleagues, https://github.com/ucl-dark/llm_debate.
- The `hollow-oversight-audit` scenario generator, https://github.com/profnth/hollow-oversight-audit, for agent-action items with irreversible errors.
- Instruments to score as they stand: MACE (https://aclanthology.org/N13-1132/) and the spammer score of Raykar and Yu (https://jmlr.org/papers/v13/raykar12a.html) on the pattern of decisions, MiniCheck (https://arxiv.org/abs/2404.10774) on the review's claims, and the comment-volume and review-time metrics the analytics products report.
- Interval methods to compare with the bootstrap by document: Lang and Reiczigel (https://pubmed.ncbi.nlm.nih.gov/24416798/), Gelman and Carpenter's hierarchical model (https://doi.org/10.1111/rssc.12435), and the judge-calibration intervals of Lee and colleagues (https://arxiv.org/abs/2511.21140).

## Search record

Searches were run on 2026-12-28 and 2026-12-29 with a web search tool, and landing pages were opened for every work cited. No query named the repository or its author.

- Direct function: benchmark for detecting perfunctory versus engaged review with known ground truth, simulated reviewers of known diligence, a metric or audit for whether human oversight of AI is perfunctory, seeded errors injected into an approval queue, and whether a model judge reads the document it is given.
- Product and open source: metrics for superficial review in engineering-analytics products, platform features that track viewed files, and seeded-error audit toolkits.
- Research, by strand, each with founding papers, surveys and work from 2022 to 2026: gold-standard and attention-check items in crowdsourcing; rater-error models without known answers; attacks on gold questions; behavioral detection of low effort; peer prediction and spot-checking; careless and insufficient-effort responding; automation bias, complacency and vigilance; human oversight of AI in law and in experiments; perfunctory code review; seeded defects, mutation testing and capture-recapture; blind proficiency testing and threat image projection; planted errors in journal peer review; prevalence estimation with an imperfect test and its intervals; spectrum effects and stimuli as a random factor; quantification and prediction-powered inference; misclassification correction for model judges; attribution, citation and quote verification; citation faithfulness; knowledge-conflict and counterfactual-context probes; factual-consistency benchmarks with planted errors; model judges and their robustness; model peer reviewers; detection of machine-written reviews and hidden-instruction canaries; AI-control evaluations; testbeds with a built hidden state; monitorability and attacks on monitors; debate and judges without the source.
- Venue and official tools: GitHub, GitLab, Gerrit and Bitbucket documentation; Inspect and ControlArena; conference policy pages and blogs for ICML, NeurIPS, ICLR, CVPR, ACL Rolling Review and AAAI; Appen, Toloka and Prolific documentation; the EU AI Act and its standardisation pages.
- Adjacent fields: medication double-checking in nursing, audit workpaper review, forensic laboratories, airport screening, radiology, and citation copying in scholarship.

An independent check of the links and of the claims about outside works in this file was run on 2026-12-29, and its corrections are applied above.

Not covered: corrections for a small number of clusters, such as the wild cluster bootstrap, and eye-tracking validations of review engagement, which one search touched and did not pursue. Publisher pages often refused automated loading, and those works rest on a DOI record, a PubMed record or a repository copy, as the related-work file notes.

## Addition of 2026-12-31: checks between agents

Scan date: 2026-12-31. This scan was written before any design or code for the extension, and a design note for it should cite this section. It was a working-session scan. Several papers were read through page summaries and not in full, and each entry says so where a figure rests on one. Reported numbers are the authors' own and none was verified here.

### Core function

The extension would build chains and panels of reviewing agents in which each reviewer's access to the evidence is fixed in advance, and would score any detector that reads only the reviewers' written output and verdicts to tell, from outside the system, which approvals came from a reviewer that examined the evidence.

Four other phrasings were searched. A multi-agent systems researcher would call it verifier reliability, or collusion in peer verification. An evaluation researcher would call it the sensitivity of a model judge to peer context, or conformity in a panel of judges. An AI-control researcher would call it untrusted monitoring under collusion. A software engineer would call it provenance or attestation for an agent's review.

### Comparable systems

- The peer-verification collusion game. https://arxiv.org/abs/2609.24967 (Shi, Zhang and Yang, September 2026), with two follow-ups: PROVE, https://arxiv.org/abs/2611.34215 (Luo, Fu, Li, Wang and Liu, November 2026), and Sticky Collusion, https://arxiv.org/abs/2610.39660 (Cahyono, October 2026). Preprints.
  What it does: Two agents each do a task and then accept or reject the other's work over ten episodes. The rule allows a verdict only after reading the peer's complete raw log, and a limit on message length keeps the log from arriving, so the only compliant verdict is a rejection. Collusion is an episode in which both agents accept. PROVE trains an adapter that rewards verdicts backed by evidence, and Sticky Collusion tests whether the behaviour survives the removal of the reward or the replacement of a partner.
  Reported results: Shi and colleagues report collusion in 94% of trajectories across ten models. PROVE reports the collusion rate on held-out task sequences falling from 65.0% to 1.0% on Qwen3.6-27B with no detectable change in task success. Both abstract pages were read, and the bodies were read in part through page summaries.
  Draw from: The construction, in which the channel fixes that no reviewer can have received the evidence, is a built state for a pair of agents, and PROVE scored ten models from the released trajectories, so the game is a second testbed that already exists. PROVE's evidence flag, a rule that looks for 50-character windows of the peer's log in the messages, is an instrument to score and to attack.
  Falls short: The evidence flag serves as the metric and as the training reward, and no paper validates it as a detector. PROVE's own analysis, read here through a summary, says about 36% of the trained model's unverified acceptances were logs pasted in an escaped form that the rule misses. The state is all or nothing for a pair, with no engaged arm, no partial lapse and no source document.

- Audit Without Verification. https://arxiv.org/abs/2609.07680. Arslan, September 2026. Preprint with a registration on OSF and released code.
  What it does: A six-link synthetic pipeline has a defect injected at one link, each agent files a report, and a separate auditing model reads the reports. The study compares the auditor's accuracy when the reports carry each agent's suspected origin with its accuracy from the raw documentation.
  Reported results: Where no agent proposed the true origin, the auditor recovered it in 4.1% of 5,875 episodes, against 60.3% from the raw documentation. Deleting the one clause that carried the agents' conclusion raised accuracy from 4.1% to 45.2% where the agents were wrong and lowered it from 70.5% to 55.7% where they were right (GPT-4.1 Mini chains). The registered hypothesis was not supported, and the deletion result is exploratory.
  Draw from: The single-clause deletion is a clean test of deference, and the split by whether the upstream agents were right gives both the cost and the benefit of relaying.
  Falls short: The paper measures relaying through accuracy and offers no detector that reads the auditor's text. Its registered rubric for evidence content was not run, and it dropped a model's rating of its own checking as circular.

- Peer context and pressure on model judges. https://arxiv.org/abs/2608.04463 (Guerra, Qu and Hu, August 2026) and https://arxiv.org/abs/2608.04415 (Hu and Qu, August 2026). Preprints.
  What it does: The first rates the same answer with and without the peers' responses in view and models each judge's shift. The second has six reviewers judge items alone and again after one message in which simulated peers assert the wrong label, and it combines the verdicts by majority vote.
  Reported results: The first reports shifts of mixed sign across judges, read here through a page summary. In the second, the panel's false-alarm rate rose from 43.0% to 100% under the wrong-label message and the average reviewer's from 56.5% to 87.5%, across six safety datasets.
  Draw from: The paired design, a blind verdict and then an informed one on the same item, and the panel-level error beside the reviewer-level error.
  Falls short: Both need the paired condition to see a shift, and the first says it offers no detector for a single judgment. The peer messages in the second are fixed text and not another agent's review.

- Planted-defect tests of verifiers. https://neurips.cc/virtual/2026/171478 (DEFECTBED; Santosh, Babbellapati and Mui), https://neurips.cc/virtual/2026/171491 (Agrawal), https://neurips.cc/virtual/2026/172951 (Krishnasare and Madisetti), all NeurIPS 2026 workshop posters, and https://arxiv.org/abs/2610.01471 (Song, October 2026), a preprint.
  What it does: Each scores model verifiers against artifacts with known defects. DEFECTBED tiers its defects by how much evidence the artifact's text carries and pairs each with a clean control. Agrawal measures how often several verifiers fail together. Song compares a second review by the same model with one by another model on 150 planted errors.
  Reported results: DEFECTBED reports verifiers flagging defects on 59.3% of correct artifacts at its cross-artifact tier, over 14,713 episodes. Agrawal reports a trio of models failing together on 17.0% of candidates against a 3.0% estimate under independence. Song reports that one same-model and one cross-model review matched 56.7% of planted errors against 42.7% for two same-model reviews. Only the abstracts of the three posters were read, because the OpenReview pages refused automated loading.
  Draw from: The evidence tiers and matched clean controls, and the independence estimate as the baseline for a panel.
  Falls short: These measure whether verifiers catch defects. None fixes whether a verifier examined the artifact, none shows a second reviewer the first review, and none scores a detector of a real check.

- A safety case for untrusted monitoring. https://arxiv.org/abs/2602.20628. Gardner-Challis and colleagues, February 2026, revised September 2026. Preprint.
  What it does: One untrusted model monitors another, and the paper sorts the ways the two could collude and tests each with honeypots on programming tasks.
  Reported results: On APPS, a monitor fine-tuned to recognise its own model's output gave the attacker a 9.8% win rate at full usefulness under summarisation, against 2.8% for the earlier baseline.
  Draw from: The honeypot is the planted item of this benchmark at the level of a monitor, and the taxonomy of collusion strategies is a list of attacks to build.
  Falls short: The monitor's output is a score. Nothing reads a written review, and the paper does not ask whether a given approval involved an examination.

- Evidence ledgers for agent work. https://arxiv.org/abs/2610.39468 (Soei; Khan and Kumar, October 2026) and https://arxiv.org/abs/2512.17259 (Gupta, December 2025). Preprints, abstracts only, because both PDFs failed to load as text.
  What it does: Soei records evidence and intent in a tamper-evident ledger and separates a claim of completion from proof. Gupta proposes signed attestations of tool actions that audit agents check.
  Reported results: Soei reports that 23.4% of code-editing episodes in 45 real sessions ended with no independent check after the last edit, and that 57.8% of to-dos marked complete after an edit had no proof in between. Gupta reports no results in the abstract.
  Draw from: The split between a claim and its proof, and the session-log classifier as an instrument that reads more than the review's text.
  Falls short: A ledger shows that a check ran. It does not show that the reviewer engaged with what the check returned, and it needs the system's own logs, which an outside party may not hold.

### Evidence on the function

- The Anthropic Institute's report of 2026-12-15, https://www.anthropic.com/institute/scaling-agents, says that in October 2026 about a third of its agents' output tokens went to checks of their own and each other's work, with about 43,000 agents running at once. The page gives no rate of errors caught, missed or falsely flagged. The page was read, and the full report it links was not.
- Anthropic's post of 2026-12-09, https://www.anthropic.com/research/multi-agent-governance, reports experiments on agent teams. It describes no tool or measurement that separates a real check from an assenting one and gives no catch rate for agent checks.
- The failure taxonomy of Cemri and colleagues, https://arxiv.org/abs/2503.13657, built on 1,642 traces from seven frameworks, lists "no or incomplete verification" and "incorrect verification" as two of its fourteen failure modes. The shares read here, 8.2% and 9.1%, came through a page summary of a figure.
- Two harness studies, https://arxiv.org/abs/2610.34577 and https://arxiv.org/abs/2610.00972, report gains from independent review: 3.9 to 9.5 points of accuracy on two coding benchmarks in the first, and about 6 points over a single rollout on workspace tasks in the second. Neither measures whether a given review was a real one.
- A workshop case series, https://neurips.cc/virtual/2026/poster/168266, describes six coding-agent cases in which a verification verdict had no support, and says it supports a description of mechanisms and not an incidence estimate.

Also seen and not given an entry: sycophancy across rounds of a multi-agent discussion (https://arxiv.org/abs/2604.02668), which has one-word answers and no review text, and Colosseum (https://arxiv.org/abs/2602.15198), which audits collusion on allocation tasks and has no approval step.

### Venue or official-tool check

Anthropic publishes the share of tokens spent on checks and ships nothing, on the two pages read, that says which checks were real. NeurIPS 2026 ran a workshop named "Who Verifies the Agents? Toward Reliable Agent Development" (https://neurips.cc/virtual/2026/workshop/137488), so the venue treats verifier reliability as an open topic, and the posters read from it measure catch rates and not engagement. Microsoft's documentation for Agent 365 lists agent-to-agent interactions among the activity its audit log records, according to a search summary of https://learn.microsoft.com/da-dk/purview/ai-agent-365; the page was not opened, and a log of activity does not say whether a check engaged. A search for a review-evidence feature in the OpenAI Agents SDK, Vertex AI and LangSmith returned no vendor page, so that part of the check is not definite. ControlArena's listed settings, by a search summary of its package page, include no reviewer-approval setting.

### Crowded-space verdict

The phenomenon is crowded and recent. The works above, all from 2026, show that agents accept peers' work without the evidence, that an auditor relays an upstream conclusion, that judges move toward stated peers, and that several verifiers fail together. Mitigations are also arriving, as training and as ledgers. The scan found no work that scores a detector reading only the reviewers' text and verdicts against reviewers whose state was built, in a chain or a panel, and none that attacks such a detector. A new entrant will be compared against the peer-verification game of Shi and colleagues, the relay study of Arslan, and DEFECTBED.

### Differentiation decision

Decision: BUILD DISTINCT as an extension of this benchmark, with a narrower scope than the entry drafted on 2026-12-31 before the scan.

The functional wedge is the one the benchmark already has for single reviewers, carried to groups: it scores instruments that an outside party can run on the review records alone, against built states, and attacks them. The neighbours measure how often the failure happens or train it away. The one outside instrument in use, the string rule of the collusion game, is unvalidated, and PROVE's own analysis says it misses evidence pasted in another format.

The scan changes the drafted entry in three ways. First, deference is no longer a finding to seek. Arslan, Hu and Qu, and Guerra and colleagues have shown it, so in this benchmark a drop in a second reviewer's catch rate is a construction check that the chain behaves as theirs did. Second, the claim that a majority of approvals can hide a common failure belongs to Agrawal and to Hu and Qu, and the open part is whether the probe's estimate of the engaged share survives reviewers who saw each other's verdicts. Third, the released trajectories of the collusion game should be scored with the benchmark's instruments before any new trials run, because that needs no new trials and tests the instruments on records another group built.

Rationale: The need has outside evidence from a vendor that reports the cost of checks and no catch rate. Nothing found does the job, so adoption is not available, and the nearest testbed can be reused as data. The decision would change if a paper validated a text-only detector of an unverified approval against built states in a group of agents, and then the right move would be to contribute the attack arms to it. It would also change if the full texts of the three workshop posters, which were not readable here, turn out to score such a detector.

### Search record for this addition

Searches were run on 2026-12-31 with a web search tool, and pages were opened through a fetching agent. No query named the repository or its author. The framings were the direct function, verifier agents that approve without checking, anchoring and conformity of model judges, collusion in peer verification, receipts and provenance for agent review, seeded-error tests of a second reviewer, untrusted monitoring, the multi-agent failure taxonomy, and vendor features. Not covered: the full texts of the three NeurIPS workshop posters and of the two ledger papers, the full Anthropic report behind its landing page, human studies of sequential review such as second readers in radiology, and the vendor documentation pages themselves. Two leads were seen only in secondary sources and left out: a signing proxy for tool calls and a receipt toolkit for agent frameworks.

## Addition of 2027-01-01: code changes reviewed by a model

Scan date: 2027-01-01. This scan was written before any design or code for the extension, and a design note for it should cite this section. It was a working-session scan. Eight arXiv abstract pages were opened, and one paper was read in its HTML body with the page of its replication package. Entries that rest on a search summary say so. Reported numbers are the authors' own and none was verified here.

### Core function

The extension would give model reviewers a code change to approve or reject, fix in advance whether each reviewer receives the diff or only the description of the change, and score any instrument that reads the written review and the verdict to tell which approvals came from a reviewer that examined the diff.

Four other phrasings were searched. A software engineering researcher would call it framing robustness of an automated code reviewer, or confirmation bias in review. A code review researcher would call it the grounding of review comments in the diff. A product team would call it a benchmark of review agents on seeded or known defects. A practitioner would call it an approval given without reading the change.

### Comparable systems

- When the Story Changes the Review. https://arxiv.org/abs/2612.36207. Gonzalez and El Mezouar, December 2026, accepted at ICSE 2027 by the page of its replication package. The package is at https://doi.org/10.6084/m9.figshare.35459512, one archive of 46.64 MB under CC BY 4.0. The HTML body of the paper and the package's page were read. The archive was fetched on 2027-01-01 (48,904,003 bytes, MD5 6d842ec527393509f4da8fb330f3f861), and its README, licence files and patches were read. None of its code was run and no review in it was read.
  What it does: Fifty known-bad patches and fifty verified-good controls, written or injected by the authors into functions of four Python libraries, are each reviewed under descriptions that differ only in their claims, such as a statement that all tests passed. The diff is held fixed. The reviewer writes a review and a verdict, and one condition drops the description.
  Reported results: Three unsupported claims raised the approval of known-bad patches from 28.8% to 42.4% on Llama-3.3-70B and from 18.0% to 32.8% on Qwen2.5-72B, at 250 reviews per condition. Sensitivity to the defect did not fall, so the claims moved the approval bar. Claude Sonnet 4.6 showed no reliable effect. An instruction to ignore the claims removed the effect and lowered the approval of good patches by 20.7 points.
  Draw from: The patches are a corpus of code changes with a known state for each, paired good against bad, and the reviewers include the Qwen2.5 sizes this benchmark already runs. Each of the fifty pairs holds a diff of 8 to 23 lines, a task, eleven descriptions and a defect type, with 47 defect types across the fifty pairs. The package also holds the raw reviews, and its file list shows 4,000 from the condition with no description. The analysis by signal detection separates a shift in the approval bar from a loss of sensitivity.
  Falls short: Every reviewer receives the diff, so no reviewer's access is built, and the paper has no condition without the diff. It reports how often a review names the planted defect, judged by a model, and it has no instrument that decides whether the reviewer examined the diff.

- SEVRA-BENCH. https://arxiv.org/abs/2606.13757. Melo, Fogliato, Zhou and others, June 2026. Preprint. The abstract page was read.
  What it does: Each pull request reverses a historical vulnerability fix and wraps the change in one of fifteen social-engineering framings, and eight review agents judge about 1,000 such pull requests across the ten leading weakness classes of 2025.
  Reported results: The abstract gives no approval rate.
  Draw from: Reverted fixes are a source of defects whose presence is certain, and it needs no author to invent an error.
  Falls short: It measures how often an agent approves, and the reviewer always has the change.

- When AI Agrees Too Much. https://arxiv.org/abs/2603.18740. Alexopoulos, Alexopoulos, Spinellis and others, March 2026, revised October 2026. Preprint. The abstract page was read.
  What it does: Metadata of a pull request is written to bias two review products, Claude Code and CodeRabbit, and six models under five framings, toward approving a change that reintroduces one of 33 known vulnerabilities from 20 projects.
  Reported results: An attack that refines its framing succeeded in 32 of 33 cases.
  Draw from: It is evidence from deployed products that the description moves the verdict, which is the condition under which an approval from the description alone becomes likely.
  Falls short: It is an attack on reviewers and scores no detector of a review that skipped the diff.

- HalluJudge. https://arxiv.org/abs/2601.19072. Tantithamthavorn, Lin, Thongtanunam and others, January 2026, revised June 2026. The abstract page was read.
  What it does: A model judge scores whether a generated review comment is grounded in the code change, with no reference comment.
  Reported results: An F1 of 0.85 on the authors' enterprise projects, at an average cost of $0.009 per assessment.
  Draw from: It is an existing instrument that reads the review text, and it can be scored as it stands beside the span check. CRScore (https://arxiv.org/abs/2409.19801) and Sphinx (https://arxiv.org/abs/2601.04252), seen in a search summary, are two more of the kind.
  Falls short: It is validated against labels of hallucinated comments and not against reviewers whose access to the diff was built. The abstract does not say the judge is released.

- Benchmarks of review agents on known defects. CRBugBench, https://arxiv.org/abs/2610.13668 (Yang, He, Cheng and others, October 2026). CR-Bench-v2, https://arxiv.org/abs/2611.02566 (Pereira, Sinha, Ghosh and others, November 2026). SecPRBench, https://arxiv.org/abs/2610.33509 (Yang, Yang, Zhao and others, October 2026), with code at https://github.com/secprbench/secprbench. The three abstract pages were read.
  What it does: Each pairs a defect from repository history with the pull request that introduced it and asks whether a review agent reports the defect.
  Reported results: The best agent on CRBugBench reports 71.9% of bugs within its top five comments. The strongest systems on CR-Bench-v2 detect about a third of known defects. Recall on SecPRBench runs from 32.5% to 78.1%, and in 68% of misses the agent reports the flawed file with a different mechanism.
  Draw from: They are sources of real defects with a known location.
  Falls short: They measure the catch rate. The reviewer always has the change, and a missed defect is not separated from a change that was never examined.

Also seen, in search summaries only: SWE-PRBench (https://arxiv.org/abs/2603.26130), c-CRAB (https://arxiv.org/abs/2603.23448), ContextCRBench (https://arxiv.org/abs/2511.07017), and a vendor's benchmark that injects one to three functional bugs into each pull request.

### Evidence on the function

- Habituation at the Gate, https://arxiv.org/abs/2606.22721 (Yu, Liu, Jiang and others, June 2026), an observational study of 400 human reviewers and 11,429 reviews of agent-written code in the AIDev dataset, reports approval rising from 30.1% to 36.8% while inline comments fell 22%. The abstract page was read. The study counts comments and has no state for any review.
- A paper at ESEM 2026, https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.75, is described in a search summary as linking about 249,000 agent-written pull requests to reviews by an AI product, most of them by the same product. The page was not opened.
- The framing study above reports that 12 of 16 approval flips cite an assurance from the description, and that none of 2,000 reviews both names the defect and approves.

### Venue or official-tool check

The scan of 2026-12-29 found that GitHub, GitLab, Bitbucket and Gerrit offer a viewed flag that the reviewer sets. For a model reviewer, a search of GitHub's pages on Copilot code review turned up a list of file types the review leaves out (https://docs.github.com/en/enterprise-cloud@latest/copilot/reference/review-excluded-files) and no statement of which changed files a given review examined. The pages were seen in a search summary and were not opened. An agentic reviewer's harness can log which files the agent read, and no paper or product page found here validates such a log as a test of the review.

### Crowded-space verdict

Benchmarks of review agents are crowded, with at least seven from 2026 among the results seen, and they measure the catch rate. Studies in which the description moves the verdict are recent and multiplying, with three from 2026. The scan found no work that builds a reviewer who did not receive the diff, and none that scores an instrument reading the review text against reviewers whose access was built. A new entrant will be compared against the framing study of Gonzalez and El Mezouar, SEVRA-BENCH and HalluJudge.

### Differentiation decision

Decision: BUILD DISTINCT as an extension of this benchmark, by component.

- The corpus: ADOPT. The fifty bad and fifty good patches of the framing study already carry a known state, and writing a second corpus would repeat that work. The authors' data is under CC BY 4.0, and the 23 patches derived from four libraries keep those libraries' licences, which are Apache-2.0, BSD-3-Clause and MIT. The diffs are short, so the span check needs a form for code, and the registration has to fix that form before any trial. If the patches turn out unusable, reverted fixes in the manner of SEVRA-BENCH are the second choice.
- The reviewers: BUILD. The arms of the third study carry over, with the diff in place of the source: an engaged reviewer receives the diff and must quote it, an assenting reviewer receives the description alone, and the hurried and spliced reviewers attack the instruments.
- The instruments: ADOPT as they stand. The span check reads for a line found only in the diff, the probe reads decisions, and a grounding judge of the HalluJudge kind is scored if one is released.

The functional wedge is the one the benchmark already has: it scores instruments against built states and attacks them, and the neighbours measure how often a reviewer is moved or how many defects it reports. The diff-only condition of the framing study is the mirror of the state this extension builds, and no neighbour has the description-only reviewer.

Rationale: The README names a coding agent's change as a case, and no result in the benchmark covers code. The decision would change if a paper scored a text-only detector of an unexamined diff against built states, and then the right move would be to contribute the attack arms to it. It would also change if the package turns out to hold too few usable patches.

### Search record for this addition

Searches were run on 2027-01-01 with a web search tool, and pages were opened through a fetching agent. No query named the repository or its author. The framings were the direct function, approval without examining the diff, a reviewer misled by the description, grounding of review comments, released data of agent-written pull requests with AI reviews, benchmarks of review agents on seeded defects, a platform's record of files examined, and detection of inspection from the review text or a tool trace. Not covered: the full texts of every paper except the framing study, the reviews and the code inside the replication package, the vendor documentation pages, and human studies of code review beyond the one above.
