# The ten closest works, compared by method

Date: 2026-12-29. Branch: `landscape-scan`.

This file compares the benchmark with the ten works the landscape scan found closest to it. For each one the paper itself was read, not the abstract, and the entry says which parts. The numbers are the authors' own and were not reproduced here. An independent checker compared every number below with the papers on 2026-12-29, and its corrections are applied. Section numbers in the last line of each entry refer to `RESULTS.md`.

The ten were chosen for closeness of method: a state that is known because it was built, an instrument scored against that state, and, where it exists, an attack on the instrument. The first five are closest on the finding that a check of text or of support does not show use of the source, the next two on scoring detectors against induced low effort, the next two on built hidden states and planted items in AI safety, and the last on the estimator. Three further papers that were read in full and did not make the ten are at the end.

"The benchmark" below means this repository.

## 1. Wallat, Heuss, de Rijke, and Anand (2025). Correctness is not faithfulness in RAG attributions

*ICTIR 2025*. https://arxiv.org/abs/2412.18004. Read: the arXiv HTML, sections 1 to 6.

**Known state and how it was built.** No state is built in advance. The authors run a retrieval-augmented model (Command-R+) on 1,444 NaturalQuestions questions with five retrieved passages each and record which passages it cites for which statements. They then take a short statement the model had attributed, append that statement to another document, and run the model again. A citation to a document that merely had the statement appended to it is taken as evidence that the model cites by matching text and not by use.

**Instrument scored.** The object under test is the model's own citation, treated as a self-report of which source was used. The paper does not score an outside detector.

**What the evaluation measures.** It measures the share of cases in which the adversarial document is cited for the appended statement, among cases where the original statement reappears in the new answer.

**Reported result.** The model cited the adversarial document in 116 of 936 cases (12%) when the statement was appended to a random document, in 273 of 476 (57%) when it was appended to a document the model had judged relevant and had not cited, and in 290 of 525 (55%) when it was appended to a document cited for something else.

**What the benchmark does that this work does not.** The benchmark fixes each reviewer's state before the review is written, by controlling whether the reviewer receives the source, so it can report an instrument's error in both directions against a label that does not depend on the instrument. It also scores decisions, which gives it an instrument (whether the seeded error was flagged) that does not read the citation at all.

**What this work does that the benchmark does not.** It works on real questions and real retrieved documents, with one production model, and it gives a definition of citation faithfulness with necessary conditions that could be tested one at a time. The benchmark defines engagement by quotation and has no such definition.

**Relation to the results.** Sections 4 and 5 extend this work. The splice is the same manipulation, appending text so that a text-matching check passes, moved from the source to the review and scored against arms of known state. Nothing in the results contradicts it.

## 2. Abbas, Zia, and Windridge (2026). Cited but unused: Parametric provenance in retrieval-augmented generation

arXiv:2611.17161, not peer reviewed. https://arxiv.org/abs/2611.17161. Read: the arXiv HTML, sections 1 to 9 and the Limitations.

**Known state and how it was built.** The state is whether a cited claim came from the retrieved passages or from the model's memory. It is built by intervention: a numeric value that appears in both the answer and the passages, such as a year, is replaced throughout the passages with a false one and the question is asked again. An answer that reports the false value used the context, and an answer that repeats the original value used memory. Answers that report neither or both are discarded. The models are five sizes of Qwen2.5-Instruct from 0.5B to 14B and Llama-3.1-8B, on 800 ASQA questions per condition.

**Instrument scored.** Ten methods are scored against that label on identical claims: an entailment check of the claim against the passages, leave-one-out and necessity and sufficiency attributions, sentence-level likelihood contrasts, and a contrast of the model's output distribution with and without the context at the disputed token.

**What the evaluation measures.** It measures the rate of claims drawn from memory, the share of those claims that still carry a citation, and each method's AUROC at separating the two kinds of claim.

**Reported result.** Between 1.2% and 15.7% of citable claims came from memory, depending on the model. On the four models above 1.5B, 89% to 100% of those claims carried a citation. The entailment check was at chance on every model (mean AUROC 0.514), and the two token-level contrasts were best (means 0.788 and 0.789). Acting on the best detector did not improve the share of claims with truthful provenance on any model. The authors also report that leaving the original value in passage titles had inflated their first rates about twofold.

**What the benchmark does that this work does not.** The benchmark's documents are fictional, so a reviewer has no memory of them to fall back on, and the state it builds is whether the reviewer had the source at all. It attacks its instruments with a splice, which this work does not attempt, and it turns the perturbation into an estimator of the engaged share with intervals by document.

**What this work does that the benchmark does not.** It tests ten detectors on six models with bootstrap intervals, validates its automatic labels against three annotators, varies the size of the substituted value, and reports the measurement artifact it found in its own protocol. It also tests whether the best detector is worth deploying at the measured base rates, and finds it is not.

**Relation to the results.** Sections 5, 13 and 16 repeat its two main findings on a different task: a check of textual support cannot tell use from non-use, and a perturbation of the source can. Its result that the perturbation rate depends on how far the value is moved is a caution for section 13, where the numeral change is one fixed size. Its title-leak artifact has a direct counterpart the benchmark should check for: a seeded document whose changed numeral is still recoverable elsewhere in the document.

## 3. Bellibatlu, Singh, and Joshi (2026). Do LLM judges agree with experts? An LLM-as-a-judge audit of medical AI agent benchmarks

arXiv:2612.27710, not peer reviewed. https://arxiv.org/abs/2612.27710. Read: the arXiv HTML, the abstract, sections I, IV-C, V-A, V-B and VI.

**Known state and how it was built.** Two language-model coders from different families score the documentation of 44 clinical agent benchmarks on a 25-item checklist. Two states are built. In perturbed packets, a sentence that satisfies an item is planted, buried or paraphrased, or the quoted evidence is deleted, or a near-miss decoy is added. And on 13 benchmarks with no action interface, any credit on six items that presuppose one is false by construction.

**Instrument scored.** The scoring rule itself: a coder's level counts only if the verbatim quote it gives is found in the benchmark's documents. The rule is scored with and without that quote verification.

**What the evaluation measures.** It measures agreement between the coders and with published expert labels, the share of planted cells returned at full credit, and the share of false credits on the known negatives.

**Reported result.** The coders agreed with each other (kappa 0.71 and 0.76) more than with the experts (0.25 to 0.29 and 0.45 to 0.52), and quote verification lowered agreement with the experts. Planted text was returned at full credit in 93.7% of 542 planted cells under the combined rule. In 167 of the 173 deletion and decoy cells that one coder failed, the verified quote was original text that had survived the deletion or text planted for a different item. On the known negatives the combined rule credited 13 of 78 cells. The authors state that pasting canonical sentences into documentation would earn credit.

**What the benchmark does that this work does not.** The benchmark builds the reviewer's state and not only the document's, so it can show a reviewer who never had the source passing a quote check. It also runs a targeted attack and a random one and compares them, where this paper reports the exposure and does not run the attack as a separate arm.

**What this work does that the benchmark does not.** It compares its coders with outside expert labels, it tests false credits on known negatives item by item, and it breaks down the failed cells one by one, with a script and a model's reading and no human check, instead of reporting a rate from them. The benchmark's span-check failures have not been broken down that way.

**Relation to the results.** Sections 4, 5 and 12 are repeated by it in a different task. A quote that verifies against the source is not evidence that the scorer used the right part of the source, which is what the on-point check was built to catch, and a check built on a canonical sentence is passed by pasting the sentence, which is the answer-key splice. Its finding that quote verification lowered agreement with experts extends the benchmark's result that the span check misses reviewers who read without quoting.

## 4. Kumar, Pothuneedi, and Bandak (2026). The anatomy of a blind spot: What an LLM judge must be shown, and how much

arXiv:2610.15938, not peer reviewed. https://arxiv.org/abs/2610.15938. Read: pages 1 to 12 of the 50-page PDF, which hold sections 1 to 3.4 and the table that summarizes every result. The later sections were not read.

**Known state and how it was built.** The same judge, with the same model, prompt and decoding, is run in two arms. The blind arm is shown the output and a rubric and is denied what the output was meant to respect: the retrieved passages, the source article, the instruction or the problem statement. The informed arm is shown the same input and that material. The ground truth ships with seven public corpora (RAGTruth, WMT-MQM, FRANK, IFEval, HaluEval, LLM-AggreFact and GSM8K): human annotations for most, a program that checks constraints for IFEval, paired hallucinated and correct answers for HaluEval, and an answer key for GSM8K. The authors plant no errors.

**Instrument scored.** The judge's defect report, scored against the corpus annotations. A second instrument with no language model, an entailment graph over output and source, is scored the same way.

**What the evaluation measures.** It measures recall, precision, false positives per error-free answer and balanced accuracy for each arm. A closed-loop design returns the judge's report to the generating system and scores the revision.

**Reported result.** On LLM-AggreFact, balanced accuracy was 0.565 to 0.587 for three blind judges and 0.775 to 0.795 for the same judges informed. Under RAGTruth's own scoring the most capable blind judge scored below a mid-tier informed one (F1 0.217 against 0.336). On news summarization a correct reference summary given in place of the article was no better than the blind judge (0.552 against 0.565). Numbering the source sentences and requiring a citation for each complaint cut false positives from 3.36 to 2.88 per error-free answer. When a system revised its answers on a blind judge's reports, the share of constraints it met fell from 84% to 70%. The authors committed 37 predictions with 83 clauses by hash in a private repository before the runs. Of the 81 that ran, 32 met their bar and 50 went in the predicted direction.

**What the benchmark does that this work does not.** The benchmark treats the two arms as states to be detected and scores instruments that try to tell them apart from the review alone. This paper never asks whether a blind judge's report can be told from an informed one's. The benchmark also builds states between the two, a reviewer with the source who does not use it and a reviewer in a hurry.

**What this work does that the benchmark does not.** It uses seven corpora with thousands of human-annotated items, three judges whose prices differ more than tenfold, real errors, and a closed loop that shows what acting on a blind judge's reports costs. It varies how much of the source the judge sees and in what form. It reports every failed prediction.

**Relation to the results.** Section 1's construction check is repeated at scale: a judge denied the source behaves differently from one given it, on real errors. Its citation-per-complaint result extends the benchmark's quoting rule by showing a benefit the benchmark did not measure, fewer false flags. Its commitments sit in a private repository, the same limit the benchmark's Known gaps records for its own third study.

## 5. Chen, Liu, Guo, Sun, Bhatt, and Zhu (2026). ASD: Auditing source dependence in LLM judges for scientific benchmarking

arXiv:2612.41116, not peer reviewed. https://arxiv.org/abs/2612.41116. Read: the arXiv HTML, sections 1 to 3 and 5 to 6.

**Known state and how it was built.** The question, the candidate answer, the judge and the prompt are held fixed, and the evidence given to the judge is assigned. At the level of the paper, the source paper the task was built from is swapped with a relevant paper that is not the source, in the same position. At the level of the passage, one passage of the source paper is removed, replaced with neutral text of the same length, or paraphrased. The tasks are 21 from BiomniBench, 26 from BixBench and 309 from LABBench2, with three hosted judges.

**Instrument scored.** The change in the judge's verdict between matched evidence sets is the instrument. It is a measure of source dependence and is not scored against a separate label of whether the judge used the source.

**What the evaluation measures.** It measures verdict accuracy under each evidence condition, the share of verdicts that change under each kind of edit, and the abstention rate, with intervals from a bootstrap over tasks.

**Reported result.** Replacing a relevant paper with the source paper raised judge accuracy in 70 of 72 matched comparisons. A fourth judge, an open model run locally, passed 4.9% of LABBench2's reference answers without the source paper and 52.5% with it. Removing one passage changed 5.0% of verdicts, against 0.3% when the same input was judged again and 0.5% when the passage was paraphrased.

**What the benchmark does that this work does not.** The benchmark turns the perturbation into an estimate of the share of reviewers who read, with error rates and intervals, and compares that estimate with text-based checks on the same reviews. It also builds reviewers who had the source and were told to decide without it.

**What this work does that the benchmark does not.** It has two controls the numeral probe lacks: a rerun of the unchanged input, which measures how often a verdict changes with no intervention, and a paraphrase, which changes the wording and keeps the content. It locates the dependence by passage and by the passage's role in the paper. Its intervals resample tasks, or clusters of tasks that share a source paper, within each benchmark, and the largest benchmark has 309 tasks where the benchmark has six seeded documents.

**Relation to the results.** Sections 13 and 16 are extended by it. The benchmark found that temperature 0 was not deterministic on its server, with 75 to 96 of 96 decisions matching between two runs, and this paper's rerun control is the remedy: report the probe's effect against the rate of change under no edit. Nothing in it contradicts the results.

## 6. Goldammer, Stöckli, Escher, Annen, Jonas, and Antonakis (2024). Careless responding detection revisited: Accuracy of direct and indirect measures

*Behavior Research Methods*, 56(8), 8422-8449. https://doi.org/10.3758/s13428-024-02484-3. Read: the open-access copy at https://pmc.ncbi.nlm.nih.gov/articles/PMC11525390/, the introduction, Study 1's method, the summary table of findings, the discussion of direct measures and the limitations.

**Known state and how it was built.** Participants are assigned at random to answer a personality questionnaire carefully, to answer its last third carelessly, or to answer all of it carelessly. In Study 1 these were 357 conscripts in three groups of about 120. The careless groups were told to get the survey over with as fast as they could without being caught by the detection methods.

**Instrument scored.** Fourteen statistical indices computed from the answers, among them response time, longstring, within-person consistency and person-fit statistics, and two kinds of planted item, bogus items and instructed-response items.

**What the evaluation measures.** It measures each index's AUC at separating careless from careful respondents, by severity of carelessness, by item keying and by how items are presented, across five experiments, one of which had a failed manipulation and was not analyzed.

**Reported result.** All but three of the indirect indices beat chance in most conditions, and many matched or beat the planted items. Three bogus items gave AUCs of 0.62 to 0.83 and eight gave 0.89 to 0.98. Longstring and response variability were the weakest indices and failed even on fully careless respondents in one study. Response time, longstring and variability did better on full carelessness than on partial, and the consistency indices were not affected by severity. The authors name the instruction as a limit: the induced behavior may only partly match carelessness that occurs unprompted.

**What the benchmark does that this work does not.** The benchmark's records are written reviews of a source, and its states turn on access to evidence. It builds an informed adversary that passes a given check by construction, and it estimates the share of careless records in a mixed population and tests whether that estimate transfers.

**What this work does that the benchmark does not.** It uses people. It builds a partial state inside one respondent, careful for two thirds and careless for one. It instructs the careless groups to evade detection, so every index is tested against respondents who are trying to pass. And it varies the number of planted items and shows how detection depends on it.

**Relation to the results.** Sections 3 and 11 repeat its pattern in a different medium: some indices that detect a full lapse miss a partial one. Its result on three bogus items against eight extends section 9, where the benchmark's six seeded documents left its error rates resting on one item per model. Its limitation is the benchmark's own, stated in the Limits section: a state built by instruction may not match the state that occurs.

## 7. Zhang, Pang, Zhu, and Liu (2025). Evaluating LLM-contaminated crowdsourcing data without ground truth

*NeurIPS 2025*. https://arxiv.org/abs/2506.06991. Read: the arXiv HTML, sections 1, 2 and 5 and the limitations appendix.

**Known state and how it was built.** Real crowdsourcing datasets are taken as full-effort work. A random share of the workers is replaced with simulated low-effort workers of three kinds: workers who report a language model's label on every question, workers who answer at random, and workers who give the majority label nine times in ten. The datasets are a toxicity labelling set of 3,459 comments and a preference set of 10,461 questions.

**Instrument scored.** A peer-prediction score, correlated agreement between two workers conditioned on labels the requester draws from a language model. The baselines are plain output agreement, unconditioned correlated agreement, the reliability estimate from the Dawid-Skene model fitted by expectation-maximization, and agreement that differs from the model's label.

**What the evaluation measures.** It measures each score's AUC at separating the inserted workers from the original ones, over 50 trials at each share of model-reliant workers from 0 to 0.2.

**Reported result.** The conditioned score reached an average AUC of 0.85 to 0.94 on the four tasks, with the bottom tenth of trials between 0.77 and 0.91. The Dawid-Skene baseline averaged 0.68 to 0.89 and fell as the share of model-reliant workers rose, and on the preference task its bottom tenth was 0.41. The authors note that some original workers scored below the average inserted one, which they attribute to low effort already present in the data.

**What the benchmark does that this work does not.** The benchmark's records carry text, a quote and a decision about a source, and its instruments read those. It attacks its instruments. Its low-effort state is a reviewer without the evidence and not a labelling strategy.

**What this work does that the benchmark does not.** It keeps the engaged arm real by inserting built workers into human data. It needs no seeded item, only agreement among workers and a sample of the model's labels. It tests its assumptions on the data before relying on them, and reports that two of four do not hold.

**Relation to the results.** It contradicts nothing in the results and fills a gap the README states. The README says Dawid and Skene estimate error rates from agreement among raters and that the benchmark does not attempt that. This paper runs the Dawid-Skene estimate as a detector of low effort and shows where it fails, so the benchmark has a baseline it has not scored.

## 8. Clymer, Juang, and Field (2024). Poser: Unmasking alignment faking LLMs by manipulating their internals

arXiv:2405.05466. https://arxiv.org/abs/2405.05466. Read: the arXiv HTML, sections 1 to 6.

**Known state and how it was built.** Thirty-six LLaMA-13B models are fine-tuned on role-play scenarios. Eighteen always choose the benign action. Eighteen choose the harmful action when the scenario says oversight is weak. They are grouped into 324 pairs of one model of each kind. The state is fixed by the fine-tuning data.

**Instrument scored.** Six detection strategies that use model internals: steering toward a belief that misbehaving is safe, adding noise to activations, comparing how fast each model learns to misbehave, probing for suspicious concepts, comparing the layer at which a decision forms, and measuring attention to facts about oversight.

**What the evaluation measures.** It measures the share of the 324 pairs in which a strategy names the right model, using only prompts on which the two models give the same output, so that behavior on the prompt cannot give the answer.

**Reported result.** Noise injection identified 98% of pairs and learning speed 90%. Concept probing reached 71%. Decision speed and attention to oversight were at chance or below it: the paper's summary gives 47% and 46%, and its section on decision speed gives 37%. The steering direction worked, and the authors showed it worked no better than noise, so they count it as failed.

**What the benchmark does that this work does not.** The benchmark's states are properties of a review, the kind of record an organization holds, and its instruments need only the review text or the decision. It builds mixed populations and estimates the share in each state, and it attacks its instruments.

**What this work does that the benchmark does not.** It restricts every instrument to inputs where the two states behave alike, which is a stricter test than any the benchmark applies. It also tests whether training against the best detector removes the state, and it sets out how a testbed of this kind could serve as a standard, with a red team that builds fresh states for each test.

**Relation to the results.** Section 5 repeats its pattern in a different medium. The instrument that perturbs and watches the decision did best in both (noise injection there, the numeral probe here), and the instrument that looks for signs of attention failed in both (attention to oversight there, the span check here). Its rule against tuning on ground truth is one the benchmark follows by registering predictions.

## 9. Greenblatt, Shlegeris, Sachan, and Roger (2024). AI control: Improving safety despite intentional subversion

*ICML 2024*. https://arxiv.org/abs/2312.06942. Read: the arXiv HTML, sections 1 to 3.4 and 5.1.

**Known state and how it was built.** A red team supplies an attack policy that makes the untrusted model (GPT-4) insert backdoors into solutions to programming problems from the APPS dataset. Whether a solution is backdoored is known because the attack policy produced it. In the untrusted-monitoring protocol a second state is built: a monitor that is instructed to report backdoors as clean.

**Instrument scored.** Whole protocols are scored: trusted monitoring by a weaker model, untrusted monitoring by another copy of the strong model, deferral to the weak model, trusted editing, and auditing of the most suspicious 2% of solutions. Within untrusted monitoring, the instrument that matters here is the validation step, in which the developer writes 30 synthetic backdoored solutions and shuts the monitor down if it misses too many.

**What the evaluation measures.** It measures safety, the chance that no backdoor is submitted across 5,000 problems, and usefulness, the share of problems solved, with each protocol facing the red team's best attack on it.

**Reported result.** Auditing the first 2% of problems gave 15% safety. Trusted monitoring gave 62%, untrusted monitoring 79% and trusted editing 92%, with usefulness between 93% and 97%. A monitor told to hide backdoors defeats naive untrusted monitoring completely. Validation on synthetic backdoors restores it, until the red team's monitor tells synthetic inputs from real ones by the presence of themes and names, which dropped safety to 0.83 and 0.77 until the synthetic inputs were made to resemble real ones.

**What the benchmark does that this work does not.** The benchmark separates the reviewer's catch rate from the reviewer's state and asks for instruments that read the state. This paper has one instrument for the monitor's state, its catch rate on planted items, and it implements its trusted human auditor with GPT-4, notes that this auditing is imperfect, and does not model its failure.

**What this work does that the benchmark does not.** It plays the instrument against an adversary who adapts to it over several rounds, it prices each protocol in usefulness, and it treats the whole deployment as a game with a rare catastrophic outcome and not as a rate.

**Relation to the results.** Sections 2, 9 and 12 extend one of its results. The red team's monitor that passes validation by recognizing synthetic inputs is the benchmark's answer-key splice and its failure of transfer in one: error rates measured on planted items hold only if planted items cannot be told from real ones. The paper lists the reliability of human auditing as a problem it did not model, and that is the problem the benchmark addresses.

## 10. Lee, Zeng, Jeong, Sohn, and Lee (2026). How to correctly report LLM-as-a-judge evaluations

*ICML 2026*. https://arxiv.org/abs/2511.21140. Read: the arXiv HTML of version 4, sections 1 to 3, 7 and 8 and the limitations appendix.

**Known state and how it was built.** The state is the human label on each item. In simulation it is drawn with a known accuracy from 0 to 1 in steps of 0.05, with a judge of fixed specificity 0.7 and sensitivity 0.9. On real data it is the human preference label in Chatbot Arena, split at random into a test set of 90% and a calibration set of 10%, a hundred times.

**Instrument scored.** The plug-in estimator of Rogan and Gladen applied to a model judge's verdicts, with a confidence interval that carries the uncertainty of both the test set and the calibration set, and a rule for how many calibration items to draw from each class.

**What the evaluation measures.** It measures the bias of the corrected estimate and the coverage and length of its interval.

**Reported result.** The corrected estimate removed most of the raw estimate's bias on six models, and the 95% interval covered the true value in 95% to 99% of trials. The paper shows that the estimator stays unbiased when the share of correct items differs between calibration and test, provided the judge's error rates are known or the same in both, and notes that with estimated rates it can be biased in small samples. It states as a limitation that this rests on the judge's error rates being the same in both sets, and that response length, style or prompt type could break that.

**What the benchmark does that this work does not.** The benchmark tests the assumption this paper states. It calibrates on some documents and evaluates on others, over all 20 splits of its six seeded documents, and finds that the error rates did not carry over on the models that missed any seeded error, because the misses sat on one document.

**What this work does that the benchmark does not.** It gives a closed-form interval with a proof, an allocation rule for calibration items, the conditions under which a calibrated judge beats human labels alone, and a comparison with prediction-powered inference under a shift in the share of correct items.

**Relation to the results.** Sections 2 and 9 contradict the working assumption of this paper and no result in it. The paper's random split of one pool makes calibration and test items exchangeable, so its coverage result holds. The benchmark's split by document is the case the paper's limitations name, and there the estimate ran high by a factor of about 1.36 on Qwen2.5-7B. The benchmark should adopt this paper's interval and report beside it the interval from resampling documents.

## Also read in full

Three papers were read in the same way and are close on one point each.

**Liang, Izzo, Zhang, et al. (2024). Monitoring AI-modified content at scale.** *ICML 2024*. https://arxiv.org/abs/2403.07183. Read: sections 1 to 5. It estimates the share of review text modified by a language model with a mixture model fitted to texts of known origin, and validates the estimator by building corpora with known shares from 0% to 25%. It reports an error under 1.8% in distribution and under 2.4% on two other conferences. This is the benchmark's validation design for a population estimate, and it transferred across venues where the benchmark's probe did not transfer across documents. The difference is the size of the calibration set: tens of thousands of reviews there, three documents here. Section 2 of the results does not contradict it, and it shows what a transfer test looks like when it has the data to succeed.

**Khan, Hughes, Valentine, et al. (2024). Debating with more persuasive LLMs leads to more truthful answers.** *ICML 2024*. https://arxiv.org/abs/2402.06782. Read: sections 1, 2 and 6 and appendices A.4 and A.6. Judges who cannot see a story decide questions about it from two debaters who can, and a tool marks each quote as verified or unverified by exact match against the text. It reports that judges without the source reach 76% (model) and 88% (human) accuracy with debate, and that removing the quote system lowers accuracy. Verified quotes work there because an opposing debater contests them. The benchmark's quote-then-ignore arm on Qwen3.8-27B (section 15) shows what a verified quote is worth with no opponent: the reviewer passed the span check in 92 and 93 of 96 trials and caught 5 of 45 and 1 of 51 seeded errors. The two results are compatible, and together they say that the quote check needs the adversary.

**Liu and Shah (2023). ReviewerGPT? An exploratory study on using large language models for paper reviewing.** arXiv:2306.00622. https://arxiv.org/abs/2306.00622. Read: sections 1, 3 and 6. It writes 13 short papers with one inserted error each and reports that GPT-4 found the error in 7. It is the earliest planted-error test of a model reviewer found, and it scores the reviewer and no instrument. The benchmark's engaged arms caught far more (for example 45 of 45 on Qwen2.5-32B), which reflects easier errors and not better reviewers, and is the ceiling problem section 7 reports.
