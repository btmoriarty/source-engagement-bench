# Related work the README does not cite, by strand

Date: 2026-12-29. Branch: `landscape-scan`.

The README's "Related methods" section cites two papers: Dawid and Skene (1979) and Oleson et al. (2011). This file lists, by strand, the works a reader of each literature would expect to see beside them. Each entry gives the citation, a link, one sentence on what the work does, and one sentence on how the benchmark differs from it or what the benchmark should take from it. The scan that produced the list is recorded in `LANDSCAPE.md`, and the ten closest works are compared in detail in `audits/closest-comparables-2026-12-29.md`.

Every entry was found by web search on 2026-12-28 or 2026-12-29 and a page for it was opened. Where a publisher refused automated loading, the entry rests on a DOI, PubMed or repository record for the same work. Preprints from 2026 are not peer reviewed unless a venue is given. Works that could not be verified are listed at the end and are not cited above it.

## Gold-standard items and attention checks in crowdsourcing

- Snow, O'Connor, Jurafsky, and Ng (2008). Cheap and fast, but is it good? Evaluating non-expert annotations for natural language tasks. *EMNLP 2008*, 254-263. https://aclanthology.org/D08-1027/
  Does: It compares non-expert annotations with expert gold labels on five tasks and corrects for annotator bias using a small gold set.
  Benchmark: It is the precedent for calibrating annotators against gold items and correcting with what the gold shows.
- Kittur, Chi, and Suh (2008). Crowdsourcing user studies with Mechanical Turk. *CHI 2008*, 453-456. https://doi.org/10.1145/1357054.1357127
  Does: It shows that adding questions with verifiable answers to a subjective task cut the rate of gamed responses.
  Benchmark: The verifiable question is the ancestor of the rule that an engaged reviewer must quote the source.
- Le, Edmonds, Hester, and Biewald (2010). Ensuring quality in crowdsourced search relevance evaluation: The effects of training question distribution. *SIGIR 2010 Workshop on Crowdsourcing for Search Evaluation*. https://ai.ischool.utexas.edu/cse2010/materials/leetal.pdf
  Does: It shows that the mix of answers among inserted gold questions changes worker accuracy on the real ones.
  Benchmark: The benchmark fixes its mix at six seeded and six clean documents and does not vary it.
- Downs, Holbrook, Sheng, and Cranor (2010). Are your participants gaming the system? Screening Mechanical Turk workers. *CHI 2010*, 2399-2402. https://doi.org/10.1145/1753326.1753688
  Does: It uses screening questions to identify workers who answer without attending to the task.
  Benchmark: It labels effort with a check item, and the benchmark sets effort by construction and then asks whether a check item finds it.
- Liu, Cai, Wang, Ma, and Li (2025). Incentivizing high-quality human annotations with golden questions. arXiv:2505.19134. https://arxiv.org/abs/2505.19134
  Does: It analyzes gold questions as a contract between a requester and annotators and sets criteria for choosing them.
  Benchmark: Its criteria, that a gold item has a certain answer and looks like a real item, are tests the benchmark's seeded documents should be shown to pass.
- Hettiachchi, Schaekermann, McKinney, and Lease (2021). The challenge of variable effort crowdsourcing and how visible gold can help. *Proceedings of the ACM on Human-Computer Interaction*, 5(CSCW2). https://arxiv.org/abs/2105.09457
  Does: It shows that accuracy falls on items that take more effort and that showing workers which items are gold helps.
  Benchmark: The effort an item demands is a confound for the benchmark's catch rates, as its one always-missed document on each model shows.
- Prolific (2025). Prolific's attention and comprehension check policy. Help centre. https://researcher-help.prolific.com/en/articles/445153-prolific-s-attention-and-comprehension-check-policy
  Does: It states which attention and comprehension checks researchers may use and when a failed check justifies rejecting a submission.
  Benchmark: Platform practice checks attention to the task and does not check whether a source was consulted.
- Toloka (undated). Control tasks. Documentation. https://github.com/Toloka/docs/blob/main/en/guide/concepts/goldenset.md
  Does: It describes control tasks with known answers and the rules that score and ban workers on them.
  Benchmark: It is deployed practice for the rate at which known items are mixed into real work.
- Appen (undated). Guide to test questions in Quality Flow. Documentation. https://success.appen.com/appen-success-center/settings/guide-to-test-questions-in-quality-flow
  Does: It describes hidden and quiz-mode test questions and the accuracy thresholds applied to contributors.
  Benchmark: It is the current form of the product Oleson et al. described.

## Rater-error models without known answers

- Sheng, Provost, and Ipeirotis (2008). Get another label? Improving data quality and data mining using multiple, noisy labelers. *KDD 2008*, 614-622. https://doi.org/10.1145/1401890.1401965
  Does: It studies when buying repeated labels from noisy labelers improves data and model quality.
  Benchmark: It is background on what an estimate of reviewer quality is for.
- Whitehill, Wu, Bergsma, Movellan, and Ruvolo (2009). Whose vote should count more: Optimal integration of labels from labelers of unknown expertise. *NeurIPS 2009*. https://proceedings.neurips.cc/paper/2009/hash/f899139df5e1059396431415e770c6dd-Abstract.html
  Does: It infers labels, labeler ability and item difficulty jointly.
  Benchmark: Its item-difficulty term is what the benchmark's probe lacks, and the one hard document per model shows why it matters.
- Raykar, Yu, Zhao, et al. (2010). Learning from crowds. *Journal of Machine Learning Research*, 11, 1297-1322. https://jmlr.org/papers/v11/raykar10a.html
  Does: It learns a classifier, the hidden true labels and each annotator's sensitivity and specificity together.
  Benchmark: It estimates the same two error rates as the probe, from agreement among annotators and not from seeded items.
- Welinder, Branson, Perona, and Belongie (2010). The multidimensional wisdom of crowds. *NeurIPS 2010*. https://papers.nips.cc/paper/4074-the-multidimensional-wisdom-of-crowds
  Does: It models each annotator by competence, expertise and bias in a latent space.
  Benchmark: It shows that reviewer behavior need not lie on one axis from engaged to assenting, which the hurried arm also showed.
- Ipeirotis, Provost, and Wang (2010). Quality management on Amazon Mechanical Turk. *KDD Workshop on Human Computation 2010*, 64-67. https://doi.org/10.1145/1837885.1837906
  Does: It separates a worker's systematic bias from random error when scoring worker quality.
  Benchmark: A strict reviewer who flags clean documents is biased and engaged, and the benchmark's clean-document flag rates show such reviewers.
- Karger, Oh, and Shah (2014). Budget-optimal task allocation for reliable crowdsourcing systems. *Operations Research*, 62(1), 1-24. https://arxiv.org/abs/1110.3564
  Does: It gives a task-assignment and inference algorithm with guarantees on the redundancy needed for a target error.
  Benchmark: It is the reference for how many reviews per item a given reliability needs.
- Raykar and Yu (2012). Eliminating spammers and ranking annotators for crowdsourced labeling tasks. *Journal of Machine Learning Research*, 13, 491-518. https://jmlr.org/papers/v13/raykar12a.html
  Does: It defines a spammer as an annotator who labels without regard to the item and gives a score that ranks annotators by distance from that behavior.
  Benchmark: Its spammer is the benchmark's assenting reviewer, and its score is an instrument the benchmark should run.
- Hovy, Berg-Kirkpatrick, Vaswani, and Hovy (2013). Learning whom to trust with MACE. *NAACL-HLT 2013*, 1120-1130. https://aclanthology.org/N13-1132/
  Does: It fits an unsupervised model of whether each annotator is answering or guessing and shows that a few control items improve it.
  Benchmark: It is a ready baseline to score on the benchmark's arms, with and without the seeded documents as controls.
- Passonneau and Carpenter (2014). The benefits of a model of annotation. *Transactions of the ACL*, 2, 311-326. https://aclanthology.org/Q14-1025/
  Does: It shows that agreement statistics do not establish label quality and that a probabilistic model of annotation does better.
  Benchmark: It supports scoring against known states instead of against agreement among reviewers.
- Zheng, Li, Li, Shan, and Cheng (2017). Truth inference in crowdsourcing: Is the problem solved? *Proceedings of the VLDB Endowment*, 10(5), 541-552. https://www.vldb.org/pvldb/vol10/p541-zheng.pdf
  Does: It benchmarks seventeen truth-inference algorithms on common datasets, with and without gold tasks.
  Benchmark: It is the model for a comparative table of instruments, which scores recovery of the truth where the benchmark scores detection of effort.
- Paun, Carpenter, Chamberlain, Hovy, Kruschwitz, and Poesio (2018). Comparing Bayesian models of annotation. *Transactions of the ACL*, 6, 571-585. https://aclanthology.org/Q18-1040/
  Does: It compares six annotation models on datasets with different shares of spamming annotators.
  Benchmark: It offers baselines and a comparison protocol across spam levels, which correspond to the benchmark's lapse levels.

## Attacks on quality control, and gaming by workers

- Checco, Bates, and Demartini (2018). All that glitters is gold: An attack scheme on gold questions in crowdsourcing. *HCOMP 2018*. https://eprints.whiterose.ac.uk/130654/
  Does: It shows that colluding workers can identify which tasks are gold questions because a small gold set repeats.
  Benchmark: It is the direct precedent for attacking a quality control, and it finds the gold where the answer-key splice forges the evidence of reading.
- Checco, Bates, and Demartini (2020). Adversarial attacks on crowdsourcing quality control. *Journal of Artificial Intelligence Research*, 67, 375-408. https://doi.org/10.1613/jair.1.11332
  Does: It gives the full attack on gold questions, evaluates it on real task data and examines countermeasures.
  Benchmark: It shows that six seeded documents reused across thousands of trials are exposed to the same attack.
- Eickhoff and de Vries (2013). Increasing cheat robustness of crowdsourcing tasks. *Information Retrieval*, 16(2), 121-137. https://doi.org/10.1007/s10791-011-9181-9
  Does: It studies how task design makes cheating less attractive before any filter is applied.
  Benchmark: Requiring a quote is a design of this kind, and the splice measures how much it buys.
- Gadiraju, Kawase, Dietze, and Demartini (2015). Understanding malicious behavior in crowdsourcing platforms: The case of online surveys. *CHI 2015*, 1631-1640. https://eprints.whiterose.ac.uk/id/eprint/95877/
  Does: It classifies untrustworthy workers into types by their behavior and proposes a measure of malicious activity.
  Benchmark: Its types name more states than the benchmark builds, among them workers who answer fast and workers who tailor answers to pass checks.
- Veselovsky, Horta Ribeiro, Cozzolino, Gordon, Rothschild, and West (2025). Prevalence and prevention of large language model use in crowd work. *Communications of the ACM*, 68(3), 42-47. https://arxiv.org/abs/2310.15683
  Does: It estimates how many crowd workers use language models and tests requests and copy-paste barriers as deterrents.
  Benchmark: It measures a prevalence and then an intervention on it, the second of which the benchmark does not attempt.
- Xu and Malkin (2026). A penny for your prompts: Experiments detecting and mitigating LLM usage by survey respondents. *SOUPS 2026*. https://arxiv.org/abs/2607.00403
  Does: It measures language-model use by survey respondents across platforms and tests mitigations.
  Benchmark: It shows that what a detector can see depends on what the platform logs, which bounds any instrument that reads only the review.
- Westwood (2025). The potential existential threat of large language models to online survey research. *PNAS*, 122(47), e2518075122. https://doi.org/10.1073/pnas.2518075122
  Does: It shows that an autonomous language-model respondent passes the attention checks and quality checks that online surveys rely on.
  Benchmark: It is the survey field's version of the splice result: passing the check no longer shows the state the check was built to detect.

## Detecting low-effort work from behavior, and requiring rationales

- Rzeszotarski and Kittur (2011). Instrumenting the crowd: Using implicit behavioral measures to predict task performance. *UIST 2011*, 13-22. https://doi.org/10.1145/2047196.2047199
  Does: It logs how workers interact with a task and predicts the quality of their output from those traces.
  Benchmark: It is the founding behavioral instrument, validated against output quality, and the benchmark records no behavior beyond the review text.
- Kazai and Zitouni (2016). Quality management in crowdsourcing using gold judges behavior. *WSDM 2016*, 267-276. https://doi.org/10.1145/2835776.2835835
  Does: It uses the recorded behavior of trusted judges as the reference for detecting poor work by others.
  Benchmark: Its trusted judges are the benchmark's engaged arm used as a reference.
- Goyal, McDonnell, Kutlu, Elsayed, and Lease (2018). Your behavior signals your reliability: Modeling crowd behavioral traces to ensure quality relevance annotations. *HCOMP 2018*. https://mattlease.com/papers/goyal-hcomp18.pdf
  Does: It predicts the correctness of relevance labels from annotators' behavioral traces.
  Benchmark: Its target is the label's accuracy, and the benchmark's target is whether the work behind the label was done.
- Pei, Yang, Chen, and Yue (2021). Quality control in crowdsourcing based on fine-grained behavioral features. *Proceedings of the ACM on Human-Computer Interaction*, 5(CSCW2). https://doi.org/10.1145/3479586
  Does: It predicts answer quality from behavioral features recorded for each unit of a task.
  Benchmark: It is a further family of instruments that a version of the benchmark with logged behavior could score.
- McDonnell, Lease, Kutlu, and Elsayed (2016). Why is that relevant? Collecting annotator rationales for relevance judgments. *HCOMP 2016*, 139-148. https://mattlease.com/papers/mcdonnell-hcomp16.pdf
  Does: It requires relevance judges to copy the passage of the document that supports each judgment and finds that the rationales improve quality at little cost in time.
  Benchmark: It is the founding work for requiring a reviewer to quote the source, and the splice tests the evidence that requirement produces.

## Peer prediction and spot-checking

- Prelec (2004). A Bayesian truth serum for subjective data. *Science*, 306(5695), 462-466. https://doi.org/10.1126/science.1102081
  Does: It scores an answer by how much more common it is than respondents predicted, which rewards truthful answers when no ground truth exists.
  Benchmark: It is the founding method for eliciting effort without known answers, the route the benchmark does not take.
- Miller, Resnick, and Zeckhauser (2005). Eliciting informative feedback: The peer-prediction method. *Management Science*, 51(9), 1359-1373. https://doi.org/10.1287/mnsc.1050.0379
  Does: It scores each report against a peer's report so that honest reporting is an equilibrium.
  Benchmark: It gives reviewers a reason to engage, and the benchmark measures whether they did.
- Dasgupta and Ghosh (2013). Crowdsourced judgement elicitation with endogenous proficiency. *WWW 2013*. https://arxiv.org/abs/1303.0799
  Does: It gives a mechanism across many tasks that penalizes agreement reached without effort.
  Benchmark: Blind agreement is the assenting reviewer's behavior, and the mechanism's score could be run as an instrument on the benchmark's arms.
- Shnayder, Agarwal, Frongillo, and Parkes (2016). Informed truthfulness in multi-task peer prediction. *EC 2016*. https://arxiv.org/abs/1603.03151
  Does: It gives the correlated agreement mechanism, under which uninformed strategies earn less than truthful reporting.
  Benchmark: It is the standard mechanism of this kind and a second agreement-based instrument to score.
- Gao, Wright, and Leyton-Brown (2019). Incentivizing evaluation with peer prediction and limited access to ground truth. *Artificial Intelligence*, 275, 618-638. Preprint, under an earlier title, at https://arxiv.org/abs/1606.07042
  Does: It shows that evaluators can coordinate on a cheap signal under peer prediction and that spot-checking against ground truth holds up better.
  Benchmark: It is the theoretical case for seeded items over agreement, which is the benchmark's choice.
- Zarkoob, Fu, and Leyton-Brown (2020). Report-sensitive spot-checking in peer-grading systems. *AAMAS 2020*. https://arxiv.org/abs/1906.05884
  Does: It makes the chance of a spot check depend on the grade reported, which lowers the checking needed.
  Benchmark: It bears on where to place seeded items when they are scarce.
- Zarkoob, d'Eon, Podina, and Leyton-Brown (2023). Better peer grading through Bayesian inference. *AAAI 2023*, 37(5), 6137-6144. https://arxiv.org/abs/2209.01242
  Does: It models graders who submit uninformative grades and estimates how likely each grader is to be one.
  Benchmark: It estimates disengagement from a latent model and is a comparator for the benchmark's corrected estimate.
- Lu, Xu, Zhang, Kong, and Schoenebeck (2024). Eliciting informative text evaluations with large language models. *EC 2024*. https://arxiv.org/abs/2405.15077
  Does: It extends peer prediction to written reviews by using a language model to predict one review from another, and tests the score on reviews of built quality levels.
  Benchmark: It scores free-text reviews against built effort levels, with authorship by a weaker model standing in for low effort.
- Zhang, Pang, Zhu, and Liu (2025). Evaluating LLM-contaminated crowdsourcing data without ground truth. *NeurIPS 2025*. https://arxiv.org/abs/2506.06991
  Does: It gives a peer-prediction score conditioned on a language model's labels to detect workers who submit those labels, and tests it by inserting simulated low-effort workers.
  Benchmark: It builds a known split of effort and ranks detectors against it, and the comparison is in the closest-comparables file.

## Surveys of annotation quality control

- Daniel, Kucherbaev, Cappiello, Benatallah, and Allahbakhsh (2018). Quality control in crowdsourcing: A survey of quality attributes, assessment techniques, and assurance actions. *ACM Computing Surveys*, 51(1), 7. https://arxiv.org/abs/1801.02546
  Does: It gives a taxonomy of quality attributes, the techniques that assess them and the actions that assure them.
  Benchmark: It is the standard survey and the one citation the README most needs beside Oleson et al.
- Chai, Sun, and Zhang (2024). Quality control in open-ended crowdsourcing: A survey. arXiv:2412.03991. https://arxiv.org/abs/2412.03991
  Does: It surveys quality control for tasks whose output is free text or another open form.
  Benchmark: A written review is open-ended output, so this is the survey closest to the benchmark's task.
- Klie, Eckart de Castilho, and Gurevych (2024). Analyzing dataset annotation quality management in the wild. *Computational Linguistics*, 50(3), 817-866. https://aclanthology.org/2024.cl-3.1/
  Does: It audits how several hundred dataset papers managed annotation quality and how often they did it wrongly.
  Benchmark: It documents what practice looks like and is the reference for the claim that operational processes do not supply known states.
- Karpinska, Akoury, and Iyyer (2021). The perils of using Mechanical Turk to evaluate open-ended text generation. *EMNLP 2021*, 1265-1285. https://aclanthology.org/2021.emnlp-main.97/
  Does: It shows that crowd workers who pass standard qualification filters fail to tell model-written stories from human-written ones.
  Benchmark: It is evidence that a qualification filter is no proof of engaged judging.

## Careless and insufficient-effort responding in surveys

This is the field that has done the most to score detectors of low effort against respondents whose low effort was instructed or induced. The benchmark's method is this field's method applied to reviews.

- Krosnick (1991). Response strategies for coping with the cognitive demands of attitude measures in surveys. *Applied Cognitive Psychology*, 5(3), 213-236. https://doi.org/10.1002/acp.2350050305
  Does: It proposes satisficing, in which a respondent gives an acceptable answer in place of the best one when the best one costs too much effort.
  Benchmark: It is the theory under which a perfunctory review is a matter of degree, which the benchmark's two-state design does not represent.
- Oppenheimer, Meyvis, and Davidenko (2009). Instructional manipulation checks: Detecting satisficing to increase statistical power. *Journal of Experimental Social Psychology*, 45(4), 867-872. https://doi.org/10.1016/j.jesp.2009.03.009
  Does: It introduces a planted instruction that only a participant who reads the instructions will follow and shows that screening on it raises statistical power.
  Benchmark: It is the standard planted item for detecting a participant who did not read, and the seeded document is the same device for a reviewer.
- Meade and Craig (2012). Identifying careless responses in survey data. *Psychological Methods*, 17(3), 437-455. https://doi.org/10.1037/a0028085
  Does: It compares many indices of careless responding on the same data and with simulated careless respondents, and recommends which to use together.
  Benchmark: It is the standard comparison of several detectors on one set of records, which the benchmark's instrument table repeats for reviews.
- Huang, Curran, Keeney, Poposki, and DeShon (2012). Detecting and deterring insufficient effort responding to surveys. *Journal of Business and Psychology*, 27(1), 99-114. https://doi.org/10.1007/s10869-011-9231-8
  Does: It compares detection indices and tests whether a warning reduces low-effort responding.
  Benchmark: It validates detectors under a manipulated condition, and it tests a deterrent, which the benchmark does not.
- Berinsky, Margolis, and Sances (2014). Separating the shirkers from the workers? Making sure respondents pay attention on self-administered surveys. *American Journal of Political Science*, 58(3), 739-753. https://doi.org/10.1111/ajps.12081
  Does: It shows that screener questions reveal inattention, that several screeners do better than one, and that passing them is related to who the respondent is.
  Benchmark: It warns that removing flagged reviewers changes the population left, which bears on any use of the benchmark's instruments to filter.
- DeSimone, Harms, and DeSimone (2015). Best practice recommendations for data screening. *Journal of Organizational Behavior*, 36(2), 171-181. https://doi.org/10.1002/job.1962
  Does: It sorts screening techniques into direct, archival and statistical kinds and shows that each catches a different form of low effort.
  Benchmark: It supports the benchmark's result that one instrument misses what another catches.
- Curran (2016). Methods for the detection of carelessly invalid responses in survey data. *Journal of Experimental Social Psychology*, 66, 4-19. https://doi.org/10.1016/j.jesp.2015.07.006
  Does: It reviews the available detection methods and recommends applying several in sequence.
  Benchmark: It is the standard catalog of indices, several of which have a direct analogue for review text.
- Niessen, Meijer, and Tendeiro (2016). Detecting careless respondents in web-based questionnaires: Which method to use? *Journal of Research in Personality*, 63, 1-11. https://doi.org/10.1016/j.jrp.2016.04.010
  Does: It compares detection methods on simulated data and on web-questionnaire data in which some respondents were instructed to answer quickly.
  Benchmark: It scores detectors on both simulated and instructed states, and its lower sensitivity on people than in simulation is the objection a benchmark of simulated reviewers should expect.
- Goldammer, Annen, Stöckli, and Jonas (2020). Careless responding in questionnaire measures: Detection, impact, and remedies. *The Leadership Quarterly*, 31(4), 101384. https://doi.org/10.1016/j.leaqua.2020.101384
  Does: It induces careless responding by instruction and tests which of seven indices detect it.
  Benchmark: It scores detectors against induced states as the benchmark does, and the 2024 paper that follows it is compared in the closest-comparables file.
- Goldammer, Stöckli, Escher, Annen, Jonas, and Antonakis (2024). Careless responding detection revisited: Accuracy of direct and indirect measures. *Behavior Research Methods*, 56(8), 8422-8449. https://doi.org/10.3758/s13428-024-02484-3
  Does: It runs five experiments that vary how severe the induced carelessness is and compares planted items with fourteen statistical indices.
  Benchmark: It shows detector accuracy falling with the severity of the lapse, which is the survey field's version of the benchmark's power curves, and the comparison is in the closest-comparables file.
- Ward and Meade (2023). Dealing with careless responding in survey data: Prevention, identification, and recommended best practices. *Annual Review of Psychology*, 74, 577-596. https://doi.org/10.1146/annurev-psych-040422-045007
  Does: It reviews how to prevent, detect and report careless responding.
  Benchmark: It is the current review to cite for the strand.
- Welz and Alfons (2023). When respondents don't care anymore: Identifying the onset of careless responding. arXiv:2303.07167. https://arxiv.org/abs/2303.07167
  Does: It locates the point in a questionnaire at which a respondent turns careless, with control of false positives.
  Benchmark: It treats a lapse that begins partway through, which the benchmark's long-queue arm could be analyzed for.
- Wang, Mamaev, and Leckie (2026). Towards detecting AI-assisted responses in online surveys. arXiv:2609.17317, accepted at EMNLP 2026. https://arxiv.org/abs/2609.17317
  Does: It builds a benchmark of survey responses produced under known strategies of language-model use and scores detectors on it.
  Benchmark: It is a benchmark of detectors with states known by construction, on authorship where the benchmark is on effort.
- Panda, Chona, Das, et al. (2026). The race between agentic AI capabilities and data quality control in online surveys. arXiv:2608.28597. https://arxiv.org/abs/2608.28597
  Does: It tests whether language-model agents pass survey attention checks, including by reading page metadata instead of content.
  Benchmark: It shows a check passed without reading the content, by a shortcut that knows where the check is, which is the answer-key splice.

## Automation bias, complacency and vigilance

- Bainbridge (1983). Ironies of automation. *Automatica*, 19(6), 775-779. https://doi.org/10.1016/0005-1098(83)90046-8
  Does: It argues that automating a task leaves the human operator with the monitoring work people do worst.
  Benchmark: It is the origin of the argument that a residual review step degrades.
- Parasuraman, Molloy, and Singh (1993). Performance consequences of automation-induced "complacency". *International Journal of Aviation Psychology*, 3(1), 1-23. https://doi.org/10.1207/s15327108ijap0301_1
  Does: It shows that operators detect fewer automation failures when the automation's reliability is constant than when it varies.
  Benchmark: It measures complacency by detection of planted failures, which is the benchmark's seeded-error catch rate.
- Singh, Molloy, and Parasuraman (1993). Automation-induced "complacency": Development of the complacency-potential rating scale. *International Journal of Aviation Psychology*, 3(2), 111-122. https://doi.org/10.1207/s15327108ijap0302_2
  Does: It develops an attitude scale for a person's potential for complacency toward automation.
  Benchmark: It is a self-report instrument, a kind the benchmark does not score.
- Parasuraman and Riley (1997). Humans and automation: Use, misuse, disuse, abuse. *Human Factors*, 39(2), 230-253. https://doi.org/10.1518/001872097778543886
  Does: It reviews how people use, overuse and underuse automation and what follows from each.
  Benchmark: Its category of misuse is the frame for a review that has lapsed.
- Mosier, Skitka, Heers, and Burdick (1998). Automation bias: Decision making and performance in high-tech cockpits. *International Journal of Aviation Psychology*, 8(1), 47-63. https://doi.org/10.1207/s15327108ijap0801_3
  Does: It studies errors of omission and commission that arise when automated cues replace a pilot's own information seeking.
  Benchmark: It defines the two errors a reviewer of automated output can make, and the benchmark's seeded documents test only the first.
- Skitka, Mosier, and Burdick (1999). Does automation bias decision-making? *International Journal of Human-Computer Studies*, 51(5), 991-1006. https://doi.org/10.1006/ijhc.1999.0252
  Does: It compares people who monitor with an imperfect automated aid against people who monitor without one.
  Benchmark: It is the behavioral baseline for errors missed under an aid.
- Moray and Inagaki (2000). Attention and complacency. *Theoretical Issues in Ergonomics Science*, 1(4), 354-365. https://doi.org/10.1080/14639220052399159
  Does: It argues that complacency can only be shown against a standard of optimal monitoring and that it concerns how often a source is sampled, not whether a failure was detected.
  Benchmark: It is the objection to any alarm criterion built on missed detections, and three of the benchmark's four criteria are built that way.
- Metzger and Parasuraman (2005). Automation in future air traffic management: Effects of decision aid reliability on controller performance and mental workload. *Human Factors*, 47(1), 35-49. https://doi.org/10.1518/0018720053653802
  Does: It tests air traffic controllers with reliable and unreliable conflict-detection aids.
  Benchmark: It is evidence on expert monitoring under an aid, the population the benchmark's model reviewers stand in for.
- Bahner, Hüper, and Manzey (2008). Misuse of automated decision aids: Complacency, automation bias and the impact of training experience. *International Journal of Human-Computer Studies*, 66(9), 688-699. https://doi.org/10.1016/j.ijhcs.2008.06.001
  Does: It measures complacency as how much of the available information an operator samples to verify an aid's advice.
  Benchmark: It is the behavioral measure of whether the checker looked at the evidence, and the benchmark has no access log that would let an instrument of this kind be scored.
- Parasuraman and Manzey (2010). Complacency and bias in human use of automation: An attentional integration. *Human Factors*, 52(3), 381-410. https://doi.org/10.1177/0018720810376055
  Does: It reviews complacency and automation bias and explains both as failures of attention allocation.
  Benchmark: It is the review the benchmark's four criteria should be traced to.
- Goddard, Roudsari, and Wyatt (2012). Automation bias: A systematic review of frequency, effect mediators, and mitigators. *Journal of the American Medical Informatics Association*, 19(1), 121-127. https://doi.org/10.1136/amiajnl-2011-000089
  Does: It reviews studies of automation bias from several fields, with a focus on health care, for how often it occurs and what changes it.
  Benchmark: It is the standard systematic review for the strand.
- Manzey, Reichenbach, and Onnasch (2012). Human performance consequences of automated decision aids: The impact of degree of automation and system experience. *Journal of Cognitive Engineering and Decision Making*, 6(1), 57-87. https://doi.org/10.1177/1555343411433844
  Does: It tests how the degree of automation and an operator's experience of its failures change reliance on it.
  Benchmark: It shows reliance changing with experience, which argues for arms that lapse gradually.
- Onnasch, Wickens, Li, and Manzey (2014). Human performance consequences of stages and levels of automation: An integrated meta-analysis. *Human Factors*, 56(3), 476-488. https://doi.org/10.1177/0018720813501549
  Does: It pools experiments on how the degree of automation affects performance when the automation fails.
  Benchmark: It is background on when oversight degrades.
- Wickens, Clegg, Vieane, and Sebok (2015). Complacency and automation bias in the use of imperfect automation. *Human Factors*, 57(5), 728-739. https://doi.org/10.1177/0018720815581940
  Does: It contrasts an operator's response to the first wrong advice from an aid with the response to the first missing advice.
  Benchmark: It suggests scoring seeded errors of commission and of omission apart.
- Lyell and Coiera (2017). Automation bias and verification complexity: A systematic review. *Journal of the American Medical Informatics Association*, 24(2), 423-431. https://doi.org/10.1093/jamia/ocw105
  Does: It reviews how task load and the difficulty of verifying an aid's output relate to automation bias.
  Benchmark: The cost of verification governs whether a reviewer opens the source, and the benchmark's documents are short enough to make that cost low.
- Wolfe, Horowitz, and Kenner (2005). Rare items often missed in visual searches. *Nature*, 435, 439-440. https://doi.org/10.1038/435439a
  Does: It shows that searchers miss targets far more often when targets are rare.
  Benchmark: The benchmark seeds half its documents, and at realistic rates of error an engaged reviewer may catch far fewer.
- Warm, Parasuraman, and Matthews (2008). Vigilance requires hard mental work and is stressful. *Human Factors*, 50(3), 433-441. https://doi.org/10.1518/001872008X312152
  Does: It reviews evidence that sustained monitoring is demanding work and not idleness.
  Benchmark: It is background on why vigilance falls over a long queue, the condition of the hurried arm.

## Human oversight of AI: policy, and tests of whether oversight is real

- Green (2022). The flaws of policies requiring human oversight of government algorithms. *Computer Law & Security Review*, 45, 105681. https://arxiv.org/abs/2109.05067
  Does: It surveys policies that require human oversight of algorithms and argues that people cannot perform the oversight the policies assume.
  Benchmark: It is the motivating critique, and it calls for the empirical testing of oversight that the benchmark supplies a place for.
- Crootof, Kaminski, and Price (2023). Humans in the loop. *Vanderbilt Law Review*, 76(2), 429. https://scholarship.law.vanderbilt.edu/vlr/vol76/iss2/2
  Does: It sets out the roles a human in the loop is asked to play and argues that law should regulate the combined system.
  Benchmark: It is the legal frame for asking what an approval is evidence of.
- Elish (2019). Moral crumple zones: Cautionary tales in human-robot interaction. *Engaging Science, Technology, and Society*, 5, 40-60. https://doi.org/10.17351/ests2019.260
  Does: It describes how responsibility for a system's failure falls on a human who had little control over it.
  Benchmark: It explains why a recorded approval matters to an organization even when nothing was checked.
- Wagner (2019). Liable, but not in control? Ensuring meaningful human agency in automated decision-making systems. *Policy & Internet*, 11(1), 104-122. https://doi.org/10.1002/poi3.198
  Does: It defines quasi-automation, in which the human serves to approve what the system decided, and examines three cases.
  Benchmark: It names the condition the benchmark's instruments are meant to detect.
- Sterz, Baum, Biewer, et al. (2024). On the quest for effectiveness in human oversight: Interdisciplinary perspectives. *FAccT 2024*, 2495-2507. https://arxiv.org/abs/2404.04059
  Does: It sets four conditions for effective oversight: causal power, epistemic access, self-control and fitting intentions.
  Benchmark: The assenting arm removes epistemic access by construction, so the benchmark tests instruments for one of the four conditions.
- Langer, Baum, and Schlicker (2025). Effective human oversight of AI-based systems: A signal detection perspective on the detection of inaccurate and unfair outputs. *Minds and Machines*, 35(1). https://doi.org/10.1007/s11023-024-09701-0
  Does: It proposes signal detection theory as the way to measure how well an overseer separates sound outputs from faulty ones.
  Benchmark: It gives the sensitivity and bias terms in which the benchmark's flag rates on seeded and clean documents should be reported.
- Laux (2024). Institutionalised distrust and human oversight of artificial intelligence: Towards a democratic design of AI governance under the European Union AI Act. *AI & Society*, 39, 2853-2866. https://doi.org/10.1007/s00146-023-01777-z
  Does: It reviews what the law asks of human overseers and proposes institutional checks on overseers who cannot be assumed reliable.
  Benchmark: It argues for checking the checker, which is the function the benchmark's instruments serve.
- Alon-Barkat and Busuioc (2023). Human-AI interactions in public sector decision making: "Automation bias" and "selective adherence" to algorithmic advice. *Journal of Public Administration Research and Theory*, 33(1), 153-169. https://arxiv.org/abs/2103.02381
  Does: It runs three experiments on whether public decision-makers defer to algorithmic advice or follow it selectively.
  Benchmark: It is a caution that deference to automation is not automatic and has to be measured.
- European Union (2024). Regulation (EU) 2024/1689, Article 14, Human oversight. https://artificialintelligenceact.eu/article/14/
  Does: It requires that high-risk systems be built so that the people overseeing them can understand, monitor, override and stop them and stay aware of automation bias.
  Benchmark: The article requires the ability to oversee and sets no test that oversight took place, which is the gap the benchmark's instruments address.
- Buçinca, Malaya, and Gajos (2021). To trust or to think: Cognitive forcing functions can reduce overreliance on AI in AI-assisted decision-making. *Proceedings of the ACM on Human-Computer Interaction*, 5(CSCW1). https://arxiv.org/abs/2102.09692
  Does: It shows that interface designs that force a person to think before seeing the system's advice reduce overreliance.
  Benchmark: A rule that the reviewer must quote the source is a forcing function, and the benchmark measures how easily such a rule is satisfied without the thinking.
- Vasconcelos, Jörke, Grunde-McLaughlin, et al. (2023). Explanations can reduce overreliance on AI systems during decision-making. *Proceedings of the ACM on Human-Computer Interaction*, 7(CSCW1). https://doi.org/10.1145/3579605
  Does: It argues that people weigh the cost of engaging with an explanation against the benefit and shows the conditions under which they engage.
  Benchmark: It explains engagement as a response to cost, which is a model of how real reviewers lapse.
- Bansal, Wu, Zhou, et al. (2021). Does the whole exceed its parts? The effect of AI explanations on complementary team performance. *CHI 2021*. https://arxiv.org/abs/2006.14779
  Does: It finds that explanations raise acceptance of a system's advice whether the advice is right or wrong.
  Benchmark: It is a reason an agreement rate cannot show engagement.
- Passi and Vorvoreanu (2022). Overreliance on AI: Literature review. Microsoft Research, MSR-TR-2022-12. https://www.microsoft.com/en-us/research/publication/overreliance-on-ai-literature-review/
  Does: It reviews how overreliance arises, how studies have measured it and how it can be reduced.
  Benchmark: It is the catalog of existing measures of overreliance.
- Fok and Weld (2024). In search of verifiability: Explanations rarely enable complementary performance in AI-advised decision making. *AI Magazine*, 45(3). https://arxiv.org/abs/2305.07722
  Does: It argues that explanations help a decision-maker only when they let the decision-maker verify the answer.
  Benchmark: It supports treating use of the source as the mark of verification.
- Fang, Powell, Painter, Bate, and Li (2026). The right amount of wrong: Error injection for AI oversight. SSRN working paper. https://doi.org/10.2139/ssrn.7108438
  Does: It runs a twelve-week experiment in which reviewers check model-written summaries against source reports while errors are injected at several rates.
  Benchmark: It is the closest study with human reviewers, on the benchmark's task of summaries checked against sources with planted errors, and it uses the planted errors to measure the reviewers and not to score a separate instrument.
- van Esch, Cui, and Nirjar (2026). When the gate is a rubber stamp: How to tell whether human oversight changes AI decisions. *Business Horizons*. https://doi.org/10.1016/j.bushor.2026.11.003
  Does: It defines a test for a review step that changes no decision and proposes an audit that includes seeded-error tests.
  Benchmark: It proposes instruments of the kind the benchmark scores and reports no validation of them.
- Yu, Liu, Jiang, et al. (2026). Habituation at the gate: Rising approval and declining scrutiny in human review of AI agent code. arXiv:2606.22721, workshop at KDD 2026. https://arxiv.org/abs/2606.22721
  Does: It tracks repeat reviewers of pull requests written by coding agents and reports how approval rates and inline comments change over time.
  Benchmark: It infers a lapse from telemetry with no known state, which is the inference the benchmark exists to test.
- Dissanayake, Samaradivakara, Lee, Weerasinghe, Saha, Maes, and Nanayakkara (2026). Looks fine to me: Understanding oversight in agentic interactions. arXiv:2610.27801. https://arxiv.org/abs/2610.27801
  Does: It has participants oversee a coding agent that produces correct outputs, silent defects or visible failures, and records outcomes, interaction logs, gaze, physiological signals and self-reports.
  Benchmark: It measures perceived, behavioral and effective oversight side by side in people, which is the human study the benchmark's Limits section says has not been run.
- Mitchell, Ghosh, and Passi (2026). AI agents push humans out of the loop. arXiv:2608.23642, NeurIPS 2026 position paper track. https://arxiv.org/abs/2608.23642
  Does: It argues that current agent designs degrade the human capacities that oversight depends on.
  Benchmark: It is the current position paper for the problem the benchmark's security section describes.
- Passi and Singh (2026). The oversight fallacy: Why AI agents require more than humans-in-the-loop. Data & Society. https://datasociety.net/wp-content/uploads/2026/07/the-oversight-fallacy-layout-final.pdf
  Does: It draws on fieldwork to argue that placing a person in the loop does not make oversight of agents meaningful.
  Benchmark: It is qualitative evidence from practice for the gap between a recorded approval and a check.
- Turan (2026). Oversight has a capacity: Calibrating agent guards to a subjective, fatiguing human. arXiv:2606.08919. https://arxiv.org/abs/2606.08919
  Does: It models the human approver of agent actions as a reviewer who tires as escalations rise and shows by simulation that more escalation can lower safety.
  Benchmark: It models the lapse the benchmark's hurried arm tries to build and states that a human study is still needed.
- Gan and Gan (2026). Maintaining human verification capacity under automation. arXiv:2609.38459. https://arxiv.org/abs/2609.38459
  Does: It models how reliance on an automated checker lowers the incentive to keep human checking skill.
  Benchmark: It is an economic account of why partial lapses arise, and it proposes detection tests of the kind the benchmark runs.
- Kasneci and Kasneci (2026). The safety failures we are not instrumenting: A perspective on hidden safety-critical challenges in modern AI systems. *AI and Ethics*, 6, 295. https://arxiv.org/abs/2607.19292
  Does: It lists failures that current evaluation does not measure, among them what it calls fictional human oversight.
  Benchmark: It names the benchmark's subject as an uninstrumented failure.

## Checks by a second person in other fields

- Koyama, Maddox, Li, Bucknall, and Westbrook (2020). Effectiveness of double checking to reduce medication administration errors: A systematic review. *BMJ Quality & Safety*, 29(7), 595-603. https://pubmed.ncbi.nlm.nih.gov/31391315/
  Does: It reviews studies of double checking of medication administration and finds little evidence that it reduces errors, in part because few studies established whether the second check was independent.
  Benchmark: It is the clinical form of the benchmark's opening claim: a recorded second check does not show that a second check was made.
- Westbrook, Li, Raban, et al. (2021). Associations between double-checking and medication administration errors: A direct observational study of paediatric inpatients. *BMJ Quality & Safety*, 30(4), 320-330. https://pmc.ncbi.nlm.nih.gov/articles/PMC7982937
  Does: It has observers record whether each mandated double check of a medication was performed independently, performed after the first nurse had primed the second, or not completed.
  Benchmark: It establishes each check's state by direct observation, the human equivalent of the benchmark's construction, and it finds independent checks rare.
- Simkin and Roychowdhury (2003). Read before you cite! *Complex Systems*, 14(3), 269-274. https://arxiv.org/abs/cond-mat/0212043
  Does: It estimates what share of authors who cite a paper read it, from the way misprints in the citation are copied from one reference list to the next.
  Benchmark: It is an estimate of the prevalence of not reading, taken from errors that propagate, and it is the nearest precedent in scholarship for the benchmark's population estimate.

## Perfunctory code review and approval

- Bacchelli and Bird (2013). Expectations, outcomes, and challenges of modern code review. *ICSE 2013*, 712-721. https://www.microsoft.com/en-us/research/publication/expectations-outcomes-and-challenges-of-modern-code-review/
  Does: It studies why teams at one company review code and what the reviews deliver, and finds that defect finding is a smaller part than expected.
  Benchmark: It is the founding study of tool-based review, and it shows that an engaged review produces more than caught defects, which the benchmark's flag-based instrument does not see.
- Rigby and Bird (2013). Convergent contemporary software peer review practices. *ESEC/FSE 2013*, 202-212. https://www.microsoft.com/en-us/research/publication/convergent-software-peer-review-practices/
  Does: It compares review size, speed and participation across companies and open-source projects.
  Benchmark: It is background on what normal review activity looks like.
- McIntosh, Kamei, Adams, and Hassan (2014). The impact of code review coverage and code review participation on software quality. *MSR 2014*, 192-201. https://rebels.cs.uwaterloo.ca/papers/msr2014_mcintosh.pdf
  Does: It relates the share of changes reviewed and the amount of participation in reviews to defects after release in three projects.
  Benchmark: It shows that whether a change was reviewed and how much the reviewers took part are different variables, which is the benchmark's starting point.
- McIntosh, Kamei, Adams, and Hassan (2016). An empirical study of the impact of modern code review practices on software quality. *Empirical Software Engineering*, 21, 2146-2189. https://rebels.cs.uwaterloo.ca/journalpaper/2015/03/03/an-empirical-study-of-the-impact-of-modern-code-review-practices-on-software-quality.html
  Does: It extends the earlier study with reviewer expertise.
  Benchmark: It is the journal reference for review participation as a predictor of quality.
- Thongtanunam, McIntosh, Hassan, and Iida (2017). Review participation in modern code review: An empirical study of the Android, Qt, and OpenStack projects. *Empirical Software Engineering*, 22, 768-817. https://rebels.cs.uwaterloo.ca/journalpaper/2016/08/01/review-participation-in-modern-code-review.html
  Does: It identifies which patches attract no reviewers, no discussion or slow feedback.
  Benchmark: It predicts low participation from the record, and it cannot say whether an approver who did take part read the change.
- Czerwonka, Greiler, and Tilford (2015). Code reviews do not find bugs: How the current code review best practice slows us down. *ICSE 2015*, 27-28. https://www.microsoft.com/en-us/research/publication/code-reviews-do-not-find-bugs-how-the-current-code-review-best-practice-slows-us-down/
  Does: It argues from one company's data that reviews often miss functional defects.
  Benchmark: It is a caution against using caught defects as the only sign of engagement, which applies to the benchmark's best instrument.
- Bosu, Greiler, and Bird (2015). Characteristics of useful code reviews: An empirical study at Microsoft. *MSR 2015*, 146-156. https://www.microsoft.com/en-us/research/publication/characteristics-of-useful-code-reviews-an-empirical-study-at-microsoft/
  Does: It builds and validates a classifier of which review comments authors found useful.
  Benchmark: A classifier of comment content is an instrument the benchmark could score.
- Kononenko, Baysal, Guerrouj, Cao, and Godfrey (2015). Investigating code review quality: Do people and participation matter? *ICSME 2015*, 111-120. https://plg.uwaterloo.ca/%7Emigod/papers/2015/icsme15-OleksiiOlgaLatifa.pdf
  Does: It relates personal and participation factors to reviews that let bugs through in one project.
  Benchmark: It measures review quality by later bugs, an outcome label, where the benchmark uses a state fixed in advance.
- Sadowski, Söderberg, Church, Sipko, and Bacchelli (2018). Modern code review: A case study at Google. *ICSE-SEIP 2018*, 181-190. https://research.google/pubs/modern-code-review-a-case-study-at-google/
  Does: It describes review practice at one company from interviews, a survey and review logs.
  Benchmark: It is the baseline description of approval behavior in industry.
- Doğan and Tüzün (2022). Towards a taxonomy of code review smells. *Information and Software Technology*, 142, 106737. https://repository.bilkent.edu.tr/items/1211a6e6-4779-4f65-a4d0-2a8ccea35da1
  Does: It defines a taxonomy of code review smells, among them looks-good-to-me approvals, and measures the other smells in eight open-source projects, leaving that one out of the measurement.
  Benchmark: It proposes detectors for every smell except the looks-good-to-me approval, which is the one the benchmark is built to test instruments for.
- Chouchen, Ouni, Kula, Wang, Thongtanunam, Mkaouer, and Matsumoto (2021). Anti-patterns in modern code review: Symptoms and prevalence. *SANER 2021*, 531-535. https://minerva-access.unimelb.edu.au/server/api/core/bitstreams/f5d82681-0fdc-5ebf-8f01-b339051c15f0/content
  Does: It catalogs poor review practices and the symptoms by which each can be recognized.
  Benchmark: It is a second symptom-based account with no controlled ground truth.
- Fregnan, Braz, D'Ambros, Çalıklı, and Bacchelli (2022). First come first served: The impact of file position on code review. *ESEC/FSE 2022*, 483-494. https://arxiv.org/abs/2208.04259
  Does: It shows from mined pull requests that files shown later in a review receive fewer comments, and from an experiment that one of two seeded defect types was harder to find when its file came last.
  Benchmark: It shows partial attention within one approval, which a label on the whole review hides.
- Uwano, Nakamura, Monden, and Matsumoto (2006). Analyzing individual performance of source code review using reviewers' eye movement. *ETRA 2006*, 133. https://doi.org/10.1145/1117309.1117357
  Does: It records reviewers' eye movements and relates the pattern of reading to how fast defects are found.
  Benchmark: It is the founding attention measure for code review, a signal an approval record does not hold.
- Tufano, Martin-Lopez, Tayeb, et al. (2024). Deep learning-based code reviews: A paradigm shift or a double-edged sword? *ICSE 2025*, 1640-1652. https://arxiv.org/abs/2411.11401 <!-- voicelint: ignore-line -->
  Does: It runs a controlled experiment in which expert reviewers are given a review written by a language model, and finds that they anchor on the locations it names.
  Benchmark: It is controlled evidence that an automated first review changes where a human reviewer looks.
- Duma, Wróblewski, Bobińska, et al. (2026). These aren't the reviews you're looking for: How humans review AI-generated pull requests. arXiv:2605.02273, accepted at EASE 2026. https://arxiv.org/abs/2605.02273
  Does: It mines pull requests written by coding agents and reports how many receive human review.
  Benchmark: It warns that review metrics are weak signs of human oversight of agent code.
- Li, Popescu, and Izadi (2026). Characterizing human-agent dynamics in agent-authored pull requests. arXiv:2612.33959. https://arxiv.org/abs/2612.33959
  Does: It reconstructs review workflows for a large set of pull requests written by agents.
  Benchmark: It notes that a pull request merged with no visible feedback carries the same outcome label as one that was reviewed, which is the benchmark's opening sentence in data.
- Yang, He, and Zhou (2026). AI cannot review what humans catch: A first look at the reviews of agent instruction files. arXiv:2611.18582. https://arxiv.org/abs/2611.18582
  Does: It labels review comments on pull requests that change agent instruction files, reports the share that are bare approvals, and benchmarks model reviewers on concerns people raised.
  Benchmark: It measures hollow review from the content of comments, so its label is inferred from the text the benchmark shows can mislead.

## Products and platform features that bear on approval without review

- LinearB (undated). Review depth metric. Documentation. https://linearb.helpdocs.io/article/v9s73q7d93-review-depth-metric
  Does: It reports the average number of review comments per merged pull request.
  Benchmark: It is a volume measure with no validation reported, and the benchmark could score it as an instrument.
- LinearB (undated). PRs merged without review metric. Documentation. https://linearb.helpdocs.io/article/atep3arhjd-prs-merged-without-review-metric
  Does: It counts merged pull requests that had no review event before the merge.
  Benchmark: It detects the absence of a review and counts a bare approval as a review.
- Waydev (undated). Rubber-stamped PRs. Documentation. https://docs.waydev.co/docs/rubber-stamped-prs
  Does: It reports the percentage of pull requests whose reviews it classes as quick and superficial.
  Benchmark: It is the closest product claim to the benchmark's subject, and the page gives no formula and no validation.
- Swarmia (undated). Pull request insights. Documentation. https://help.swarmia.com/guides/improve-pull-request-flow/pull-request-insights
  Does: It reports a review rate that shows pull requests merged without review.
  Benchmark: It detects the absence of review only.
- GitClear (undated). API reference. Documentation. https://www.gitclear.com/api_reference
  Does: It exposes a count of pull requests merged without human review and the minutes spent reviewing.
  Benchmark: It offers absence and time measures, two of the signals the benchmark's criteria use.
- GitHub (undated). Reviewing proposed changes in a pull request. Documentation. https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request
  Does: It describes a checkbox by which a reviewer marks each file as viewed.
  Benchmark: The flag is set by the reviewer and no approval depends on it, so the platform records a self-report of reading.
- GitLab (undated). Merge request approval settings. Documentation. https://docs.gitlab.com/user/project/merge_requests/approvals/settings/
  Does: It describes settings that remove approvals when commits are added and that require re-authentication to approve.
  Benchmark: The settings tie an approval to a version and an identity, and none of them tests whether the change was read.
- Gerrit (undated). Review labels. Documentation. https://gerrit-review.googlesource.com/Documentation/config-labels.html
  Does: It describes how votes are configured and when a vote carries over to a new patch set.
  Benchmark: It controls what an approval applies to, and it does not record engagement.
- Atlassian (undated). Review code in a pull request. Bitbucket Cloud documentation. https://support.atlassian.com/bitbucket-cloud/docs/review-code-in-a-pull-request/
  Does: It describes a viewed checkbox for each file that resets when the file changes.
  Benchmark: It is the same self-set flag as on the other platforms.

## Seeded defects, fault injection and capture-recapture in software

- Fagan (1976). Design and code inspections to reduce errors in program development. *IBM Systems Journal*, 15(3), 182-211. https://doi.org/10.1147/sj.153.0182
  Does: It defines formal inspection of design and code and reports its effect on errors.
  Benchmark: It is the origin of structured review with recorded process data.
- Basili and Selby (1987). Comparing the effectiveness of software testing strategies. *IEEE Transactions on Software Engineering*, SE-13(12), 1278-1296. https://doi.org/10.1109/TSE.1987.232881
  Does: It compares code reading with functional and structural testing on programs with known faults.
  Benchmark: It is the early controlled comparison of human detection against faults known in advance.
- Porter, Votta, and Basili (1995). Comparing detection methods for software requirements inspections: A replicated experiment. *IEEE Transactions on Software Engineering*, 21(6), 563-575. https://doi.org/10.1109/32.391380
  Does: It compares ad hoc, checklist and scenario-based reading on requirements documents with known defects.
  Benchmark: It scores review methods against planted defects in documents, which is the benchmark's design with human inspectors.
- Basili, Green, Laitenberger, et al. (1996). The empirical investigation of perspective-based reading. *Empirical Software Engineering*, 1, 133-164. https://www.cs.umd.edu/~mvz/handouts/emp_pbr.pdf
  Does: It tests whether assigning each inspector a perspective raises defect detection.
  Benchmark: It is a known-defect experiment on reading technique and a source of arm designs.
- Eick, Loader, Long, Votta, and Vander Wiel (1992). Estimating software fault content before coding. *ICSE 1992*, 59-65. https://doi.org/10.1145/143062.143090
  Does: It applies capture-recapture to the overlap among inspectors' findings to estimate the faults that all of them missed.
  Benchmark: It estimates what reviewers missed without planting anything, the alternative the benchmark does not use.
- Petersson, Thelin, Runeson, and Wohlin (2004). Capture-recapture in software inspections after 10 years research: Theory, evaluation and application. *Journal of Systems and Software*, 72(2), 249-264. https://doi.org/10.1016/S0164-1212(03)00090-6
  Does: It surveys ten years of capture-recapture estimation for inspections.
  Benchmark: It is the survey of the no-seeding alternative.
- DeMillo, Lipton, and Sayward (1978). Hints on test data selection: Help for the practicing programmer. *Computer*, 11(4), 34-41. https://doi.org/10.1109/C-M.1978.218136
  Does: It introduces mutation testing, which plants small faults in a program to measure whether a test suite detects them.
  Benchmark: It is the founding use of planted faults to test a checker, and the benchmark applies the idea one level up, to the instrument that audits the checker.
- Jia and Harman (2011). An analysis and survey of the development of mutation testing. *IEEE Transactions on Software Engineering*, 37(5), 649-678. https://doi.org/10.1109/TSE.2010.62
  Does: It surveys mutation testing.
  Benchmark: It is the standard survey for fault injection.
- Just, Jalali, Inozemtseva, Ernst, Holmes, and Fraser (2014). Are mutants a valid substitute for real faults in software testing? *FSE 2014*, 654-665. https://homes.cs.washington.edu/~mernst/pubs/mutation-effectiveness-fse2014-abstract.html
  Does: It tests whether a test suite's detection of planted mutants tracks its detection of real faults.
  Benchmark: It asks the validity question the benchmark has not asked of its seeded errors: whether catching them predicts catching real ones.
- Petrović and Ivanković (2018). State of mutation testing at Google. *ICSE-SEIP 2018*. https://research.google/pubs/state-of-mutation-testing-at-google/
  Does: It describes mutation analysis that runs on a code change and shows surviving mutants to the reviewer.
  Benchmark: It is fault injection placed inside the review step.
- Spadini, Palomba, Baum, Hanenberg, Bruntink, and Bacchelli (2019). Test-driven code review: An empirical study. *ICSE 2019*, 1061-1072. https://repository.tudelft.nl/record/uuid:b275d9ed-47b7-432a-8d22-4e1456a9ff7c
  Does: It runs a controlled experiment on whether reviewing tests before code changes how many seeded defects developers find.
  Benchmark: It is a known-defect measurement of code reviewers.
- Spadini, Çalıklı, and Bacchelli (2020). Primers or reminders? The effects of existing review comments on code review. *ICSE 2020*, 1171-1182. https://doi.org/10.1145/3377811.3380385
  Does: It tests whether seeing an earlier reviewer's comment changes which seeded defects a later reviewer finds.
  Benchmark: It shows that a visible prior review changes what the next reviewer catches, which matters for any layered approval.
- Baum, Schneider, and Bacchelli (2019). Associating working memory capacity and code change ordering with code review performance. *Empirical Software Engineering*, 24, 1762-1798. https://tobiasbaum.github.io/rp/memoryCodeOrderAndReview.pdf
  Does: It has software developers, most of them professionals, review changes with seeded defects and relates detection to working memory and the order of the changes.
  Benchmark: It shows that detection depends on the reviewer's capacity and the size of the change, so a missed seed does not show the reviewer did not read.
- Gonçalves, Fregnan, Baum, Schneider, and Bacchelli (2022). Do explicit review strategies improve code review performance? Towards understanding the role of cognitive load. *Empirical Software Engineering*, 27, 99. https://doi.org/10.1007/s10664-022-10123-8
  Does: It compares ad hoc, checklist and guided review by professionals on code with seeded defects.
  Benchmark: It is a known-task measurement of review effectiveness under different instructions, as the benchmark's arms are.

## Canaries and proficiency tests for human reviewers and examiners

- Mejia, Cuellar, and Salyards (2020). Implementing blind proficiency testing in forensic laboratories: Motivation, obstacles, and recommendations. *Forensic Science International: Synergy*, 2, 293-298. https://pubmed.ncbi.nlm.nih.gov/33083776/
  Does: It sets out why forensic proficiency tests should be blind and what stands in the way.
  Benchmark: It states the requirement that a test item be indistinguishable from real work, which the answer-key splice shows the benchmark's seeded documents do not meet against an informed adversary.
- Hundl, Neuman, Rairden, Rearden, and Stout (2020). Implementation of a blind quality control program in a forensic laboratory. *Journal of Forensic Sciences*, 65(3), 815-822. https://doi.org/10.1111/1556-4029.14259
  Does: It describes a program that submits samples with known answers into a laboratory's normal casework and tracks how many the examiners recognize as tests.
  Benchmark: It is operational known-state testing of examiners, and it measures how often the test items are detected, which the benchmark has not measured for its own.
- President's Council of Advisors on Science and Technology (2016). Forensic science in criminal courts: Ensuring scientific validity of feature-comparison methods. https://obamawhitehouse.archives.gov/sites/default/files/microsites/ostp/PCAST/pcast_forensic_science_report_final.pdf
  Does: It assesses the validity of forensic comparison methods, calls for error rates estimated by empirical studies under realistic conditions, and calls for more rigorous proficiency testing of examiners.
  Benchmark: It is the policy basis for the claim that a method's validity rests on tests against known answers.
- International Organization for Standardization (2023). ISO/IEC 17043:2023, Conformity assessment: General requirements for the competence of proficiency testing providers. https://webstore.iec.ch/publication/85273
  Does: It sets the requirements for organizations that run proficiency tests.
  Benchmark: It supplies the standard vocabulary for testing performers against known answers.
- Hofer and Schwaninger (2005). Using threat image projection data for assessing individual screener performance. *WIT Transactions on the Built Environment*, 82, 417-426. https://www.witpress.com/Secure/elibrary/papers/SAFE05/SAFE05041FU.pdf
  Does: It examines when images of fictional threats projected into real baggage scans give a reliable measure of each screener.
  Benchmark: It is the closest treatment of the measurement properties of a live canary, with false alarms counted, and it finds that reliability needs many items per person.
- Buser, Schwaninger, Rehor, and Sterchi (2025). Reliability and validity of threat image projection data as a measure of performance in X-ray baggage screening. *Transportation Research Part A*, 200. https://ideas.repec.org/a/eee/transa/v200y2025ics096585642500268x.html
  Does: It tests whether detection of projected threats is a reliable and valid measure of screeners.
  Benchmark: It validates a planted-item measure in operational use, which is the step after the benchmark.
- Baxt, Waeckerle, Berlin, and Callaham (1998). Who reviews the reviewers? Feasibility of using a fictitious manuscript to evaluate peer reviewer performance. *Annals of Emergency Medicine*, 32(3), 310-317. https://pubmed.ncbi.nlm.nih.gov/9737492/
  Does: It sends a fictitious manuscript with planted major and minor errors to a journal's reviewers and counts the errors each identifies.
  Benchmark: It is a seeded document used to rate reviewers, and it reports that reviewers who recommended acceptance found the fewest errors, which ties the decision to the catch rate as the benchmark does.
- Schroter, Black, Evans, Carpenter, Godlee, and Smith (2004). Effects of training on quality of peer review: Randomised controlled trial. *BMJ*, 328, 673. https://pubmed.ncbi.nlm.nih.gov/14996698/
  Does: It scores reviewers on papers with deliberate errors before and after training.
  Benchmark: It uses seeded errors to test an intervention on reviewers, which the benchmark has not done.
- Drew, Võ, and Wolfe (2013). The invisible gorilla strikes again: Sustained inattentional blindness in expert observers. *Psychological Science*, 24(9), 1848-1853. https://pubmed.ncbi.nlm.nih.gov/23863753/
  Does: It inserts an image of a gorilla into a lung scan and finds that most radiologists miss it, many after looking straight at it.
  Benchmark: It shows that looking is not detecting, so a missed canary occurs in engaged reviews too.
- Spitzner (2003). Honeypots: Catching the insider threat. *ACSAC 2003*. https://acsac.org/2003/papers/spitzner.pdf
  Does: It describes honeypots and honeytokens, planted resources that no legitimate user has reason to touch.
  Benchmark: It is the security form of the canary, which detects an action that should not happen, where a seeded document detects a check that should.
- Ramsay (1994). Senior/manager differences in audit workpaper review performance. *Journal of Accounting Research*, 32(1), 127-135. https://doi.org/10.2307/2491391
  Does: It compares how well audit seniors and managers detect errors when they review workpapers.
  Benchmark: It tests error detection by the reviewers whose sign-off is the control.
- Owhoso, Messier, and Lynch (2002). Error detection by industry-specialized teams during sequential audit review. *Journal of Accounting Research*, 40(3), 883-900. https://doi.org/10.1111/1475-679X.00075
  Does: It measures the detection of mechanical and conceptual errors as workpapers pass up a chain of reviewers.
  Benchmark: It is the closest audit analogue to layered approval.
- Duflo, Greenstone, Pande, and Ryan (2013). Truth-telling by third-party auditors and the response of polluting firms: Experimental evidence from India. *Quarterly Journal of Economics*, 128(4), 1499-1545. https://doi.org/10.1093/qje/qjt024
  Does: It changes how environmental auditors are assigned and paid and compares their reports with independent backchecks.
  Benchmark: It shows a sign-off that was nominal until checked against a second measurement, which is the role the benchmark's instruments are meant to play.

## Prevalence estimation with an imperfect test

- Rogan and Gladen (1978). Estimating prevalence from the results of a screening test. *American Journal of Epidemiology*, 107(1), 71-76. https://pubmed.ncbi.nlm.nih.gov/623091/
  Does: It shows that the share testing positive is a biased estimate of prevalence and gives the correction from sensitivity and specificity.
  Benchmark: The benchmark uses this estimator and names it, and the README does not cite the paper.
- Bross (1954). Misclassification in 2 x 2 tables. *Biometrics*, 10(4), 478-486. https://doi.org/10.2307/3001619
  Does: It analyzes the bias that misclassification introduces into comparisons of proportions.
  Benchmark: It is the early statement of the problem the correction solves.
- Gart and Buck (1966). Comparison of a screening test and a reference test in epidemiologic studies. II. A probabilistic model for the comparison of diagnostic tests. *American Journal of Epidemiology*, 83(3), 593-602. https://pubmed.ncbi.nlm.nih.gov/5932703/
  Does: It gives a probabilistic model for comparing a screening test with a reference test.
  Benchmark: It is an early model of how a screening test's error rates are measured against a reference, which the benchmark's seeded documents supply by construction.
- Tenenbein (1970). A double sampling scheme for estimating from binomial data with misclassifications. *Journal of the American Statistical Association*, 65(331), 1350-1361. https://doi.org/10.1080/01621459.1970.10481170
  Does: It estimates a proportion from a small sample scored by both a true and a fallible classifier and a large sample scored by the fallible one alone.
  Benchmark: It is the classic calibration-then-evaluation design, with the calibration sample drawn from the same population, which the benchmark's seeded documents are not.
- Hui and Walter (1980). Estimating the error rates of diagnostic tests. *Biometrics*, 36(1), 167-171. https://pubmed.ncbi.nlm.nih.gov/7370371/
  Does: It estimates the error rates of two tests and the prevalence in two populations with no gold standard.
  Benchmark: It is the alternative to seeded calibration, and it also assumes that error rates are the same across populations.
- Joseph, Gyorkos, and Coupal (1995). Bayesian estimation of disease prevalence and the parameters of diagnostic tests in the absence of a gold standard. *American Journal of Epidemiology*, 141(3), 263-272. https://pubmed.ncbi.nlm.nih.gov/7840100/
  Does: It estimates prevalence and test accuracy jointly by Gibbs sampling with prior information on each.
  Benchmark: It is the Bayesian route to an interval that carries uncertainty in the error rates.
- Enøe, Georgiadis, and Johnson (2000). Estimation of sensitivity and specificity of diagnostic tests and disease prevalence when the true disease state is unknown. *Preventive Veterinary Medicine*, 45(1-2), 61-81. https://doi.org/10.1016/S0167-5877(00)00117-3
  Does: It reviews latent-class estimation of test accuracy and prevalence without a gold standard.
  Benchmark: It is the standard review of the no-gold-standard methods the README mentions through Dawid and Skene alone.
- Greenland (1996). Basic methods for sensitivity analysis of biases. *International Journal of Epidemiology*, 25(6), 1107-1116. https://pubmed.ncbi.nlm.nih.gov/9027513/
  Does: It sets out simple sensitivity analyses for confounding, misclassification and selection bias.
  Benchmark: It supports reporting the estimate across a range of assumed error rates when transfer is in doubt, which the split analysis in section 9 of the results does.
- Reiczigel, Földi, and Ozsvári (2010). Exact confidence limits for prevalence of a disease with an imperfect diagnostic test. *Epidemiology and Infection*, 138(11), 1674-1678. https://pubmed.ncbi.nlm.nih.gov/20196903/
  Does: It gives exact confidence limits for the corrected prevalence when sensitivity and specificity are known.
  Benchmark: It leaves out the uncertainty of calibration, so it would be too narrow for the benchmark's six seeded documents.
- Lang and Reiczigel (2014). Confidence limits for prevalence of disease adjusted for estimated sensitivity and specificity. *Preventive Veterinary Medicine*, 113(1), 13-22. https://pubmed.ncbi.nlm.nih.gov/24416798/
  Does: It gives approximate confidence limits when sensitivity and specificity are themselves estimated from samples.
  Benchmark: It is the standard interval for this correction, and it treats calibration trials as independent, which the benchmark's resampling by document rejects.
- Diggle (2011). Estimating prevalence using an imperfect test. *Epidemiology Research International*, 2011, 608719. https://doi.org/10.1155/2011/608719
  Does: It reviews the correction and proposes a Bayesian interval for the case of uncertain sensitivity and specificity.
  Benchmark: It is a second interval method to compare with the benchmark's bootstrap.
- Speybroeck, Devleesschauwer, Joseph, and Berkvens (2013). Misclassification errors in prevalence estimation: Bayesian handling with care. *International Journal of Public Health*, 58(5), 791-795. https://pubmed.ncbi.nlm.nih.gov/23263198/
  Does: It warns that Bayesian corrections for misclassification depend heavily on the priors placed on the error rates.
  Benchmark: The warning applies to any prior a later version places on error rates carried over from seeded documents.
- Flor, Weiß, Selhorst, Müller-Graf, and Greiner (2020). Comparison of Bayesian and frequentist methods for prevalence estimation under misclassification. *BMC Public Health*, 20, 1135. https://pubmed.ncbi.nlm.nih.gov/32689959/
  Does: It compares the coverage of several interval methods for corrected prevalence by simulation.
  Benchmark: It is the guide for choosing an interval, and it does not cover clustered calibration data.
- Gelman and Carpenter (2020). Bayesian analysis of tests with unknown specificity and sensitivity. *Journal of the Royal Statistical Society: Series C*, 69(5), 1269-1283. https://doi.org/10.1111/rssc.12435
  Does: It propagates uncertainty in a test's error rates with a hierarchical model that lets those rates vary across calibration studies.
  Benchmark: It is the model for error rates that vary by document, which is what the benchmark found, though six documents would leave the variance to the prior.
- Sempos and Tian (2021). Adjusting coronavirus prevalence estimates for laboratory test kit error. *American Journal of Epidemiology*, 190(1), 109-115. https://pubmed.ncbi.nlm.nih.gov/32803245/
  Does: It works through the correction for coronavirus prevalence surveys and shows how test error dominates at low prevalence.
  Benchmark: It is a plain worked account of the estimator for a reader outside epidemiology.
- Cai, Ioannidis, Bendavid, and Tian (2023). Exact inference for disease prevalence based on a test with unknown specificity and sensitivity. *Journal of Applied Statistics*, 50(11-12), 2599-2623. https://arxiv.org/abs/2011.14423
  Does: It builds intervals for corrected prevalence that hold at any sample size when the error rates are estimated.
  Benchmark: It addresses small calibration samples, and it does not address calibration items that are few and unlike the evaluation items.
- Bayer, Fay, and Graubard (2023). Confidence intervals for prevalence estimates from complex surveys with imperfect assays. *Statistics in Medicine*, 42(11). https://arxiv.org/abs/2205.13494
  Does: It gives intervals for corrected prevalence from weighted survey samples.
  Benchmark: It handles structure in the evaluation sample, and the benchmark's problem is structure in the calibration sample.

## Whether error rates transfer, and items as a random factor

- Ransohoff and Feinstein (1978). Problems of spectrum and bias in evaluating the efficacy of diagnostic tests. *New England Journal of Medicine*, 299(17), 926-930. https://pubmed.ncbi.nlm.nih.gov/692598/
  Does: It shows that the range of cases a test is evaluated on changes its measured accuracy.
  Benchmark: It is the founding statement of the benchmark's transfer finding: seeded errors are one spectrum of error, and rates measured on them need not hold on another.
- Mulherin and Miller (2002). Spectrum bias or spectrum effect? Subgroup variation in diagnostic test evaluation. *Annals of Internal Medicine*, 137(7), 598-602. https://pubmed.ncbi.nlm.nih.gov/12353947/
  Does: It argues that variation in a test's accuracy across subgroups is a property to report by stratum and not a bias to remove.
  Benchmark: The benchmark's per-document miss rates are such strata, and section 9 of the results reports them that way.
- Leeflang, Rutjes, Reitsma, Hooft, and Bossuyt (2013). Variation of a test's sensitivity and specificity with disease prevalence. *CMAJ*, 185(11), E537-E544. https://pubmed.ncbi.nlm.nih.gov/23798453/
  Does: It finds across published meta-analyses that sensitivity and specificity often change with prevalence.
  Benchmark: It is evidence against the fixed error rates the correction assumes.
- Usher-Smith, Sharp, and Griffin (2016). The spectrum effect in tests for risk prediction, screening, and diagnosis. *BMJ*, 353, i3139. https://pubmed.ncbi.nlm.nih.gov/27334281/
  Does: It explains why a test performs differently in the population where it is used than in the one where it was developed.
  Benchmark: It is the general account of the transfer problem for a reader who wants one reference.
- Vijfschagt, Burger, Berger, et al. (2025). Variation in sensitivity and specificity of diverse diagnostic tests across health-care settings: A meta-epidemiological study. *Journal of Clinical Epidemiology*, 184, 111816. https://pubmed.ncbi.nlm.nih.gov/40339825/
  Does: It finds that test accuracy differs between care settings with no consistent direction.
  Benchmark: It matches the benchmark's result that the estimate ran high or low depending on which document fell in calibration.
- Clark (1973). The language-as-fixed-effect fallacy: A critique of language statistics in psychological research. *Journal of Verbal Learning and Verbal Behavior*, 12(4), 335-359. https://doi.org/10.1016/S0022-5371(73)80014-3
  Does: It argues that treating a sample of stimuli as fixed invalidates generalization to other stimuli.
  Benchmark: The benchmark's documents are the stimuli, and its move to resampling documents is the correction this paper called for.
- Judd, Westfall, and Kenny (2012). Treating stimuli as a random factor in social psychology: A new and comprehensive solution to a pervasive but largely ignored problem. *Journal of Personality and Social Psychology*, 103(1), 54-69. https://pubmed.ncbi.nlm.nih.gov/22612667/
  Does: It gives mixed models with crossed random effects for participants and stimuli and shows the error from ignoring stimuli.
  Benchmark: It is the model for reviewers crossed with documents, which the benchmark approximates by bootstrap.
- Yarkoni (2022). The generalizability crisis. *Behavioral and Brain Sciences*, 45, e1. https://pubmed.ncbi.nlm.nih.gov/33342451/
  Does: It argues that claims in psychology outrun the variation in stimuli and tasks that the statistics model.
  Benchmark: It supports the benchmark's statement that with six seeded documents its error rates are a property of one item per model.
- Miller (2024). Adding error bars to evals: A statistical approach to language model evaluations. arXiv:2411.00640. https://arxiv.org/abs/2411.00640
  Does: It recommends clustered standard errors when evaluation questions share a passage and gives formulas for comparing models.
  Benchmark: It is the machine-learning statement of resampling by document.
- Broska and Howes (2026). Cluster-robust prediction-powered inference. arXiv:2610.09601. https://arxiv.org/abs/2610.09601
  Does: It shows that prediction-powered intervals undercover when observations are clustered and gives cluster-robust versions.
  Benchmark: It is the document-as-cluster problem inside the debiasing literature, with methods that need more clusters than the benchmark has.
- Zeng, Arbour, Feller, et al. (2025). Handling missing responses under cluster dependence with applications to language model evaluation. arXiv:2510.20928. https://arxiv.org/abs/2510.20928
  Does: It analyzes the doubly robust estimator of average human-annotation scores when annotations are missing and clustered.
  Benchmark: It supports clustering in the variance and treats trials with no decision, which the benchmark handles by a fixed rule.

## The same correction in machine learning: quantification and debiased evaluation

- Forman (2005). Counting positives accurately despite inaccurate classification. *ECML 2005*, 564-575. https://doi.org/10.1007/11564096_55
  Does: It compares classify-and-count, an adjusted count that corrects with the classifier's true and false positive rates, and a mixture model when class shares change.
  Benchmark: Adjusted classify-and-count is the Rogan-Gladen correction under another name, and the quantification literature is where its failures under shift are studied.
- Forman (2008). Quantifying counts and costs via classification. *Data Mining and Knowledge Discovery*, 17(2), 164-206. https://doi.org/10.1007/s10618-008-0097-y
  Does: It gives the journal treatment of quantification and compares methods under changing class shares.
  Benchmark: It is the citation that connects the benchmark's probe to quantification.
- Saerens, Latinne, and Decaestecker (2002). Adjusting the outputs of a classifier to new a priori probabilities: A simple procedure. *Neural Computation*, 14(1), 21-41. https://doi.org/10.1162/089976602753284446
  Does: It estimates new class priors by expectation-maximization and adjusts a classifier's outputs to them.
  Benchmark: It assumes the classifier behaves the same within each class across populations, which is the assumption the benchmark tested and found wanting.
- Lipton, Wang, and Smola (2018). Detecting and correcting for label shift with black box predictors. *ICML 2018*. https://arxiv.org/abs/1802.03916
  Does: It recovers the class shares of a target population by inverting a classifier's confusion matrix.
  Benchmark: It is the multiclass form of the correction and states the label-shift assumption the benchmark's documents break.
- Hopkins and King (2010). A method of automated nonparametric content analysis for social science. *American Journal of Political Science*, 54(1), 229-247. https://gking.harvard.edu/publication/a-method-of-automated-nonparametric-content-analysis-for-social-science/
  Does: It estimates the proportions of document categories directly, without classifying each document.
  Benchmark: It makes the point that accuracy on individuals does not give unbiased population shares, which is why the benchmark reports an estimator apart from its per-trial instruments.
- González, Castaño, Chawla, and del Coz (2017). A review on quantification learning. *ACM Computing Surveys*, 50(5), 74. https://doi.org/10.1145/3117807
  Does: It surveys methods for estimating class prevalence and the evaluation protocols for them.
  Benchmark: It is the standard survey for quantification.
- Esuli, Fabris, Moreo, and Sebastiani (2023). *Learning to quantify*. Springer. https://doi.org/10.1007/978-3-031-20467-8
  Does: It is a book-length treatment of quantification methods, evaluation and applications.
  Benchmark: It is the reference text for the strand.
- Card and Smith (2018). The importance of calibration for estimating proportions from annotations. *NAACL 2018*. https://aclanthology.org/N18-1148/
  Does: It examines the data-generating assumptions behind estimating proportions from annotated text and proposes a calibrated method.
  Benchmark: It treats the case where the correction's assumption fails for human labels.
- Keith and O'Connor (2018). Uncertainty-aware generative models for inferring document class prevalence. *EMNLP 2018*. https://aclanthology.org/D18-1487/
  Does: It gives intervals for class prevalence that account for classifier error and studies their coverage.
  Benchmark: It is interval work for this estimator in text data.
- Tasche (2019). Confidence intervals for class prevalences under prior probability shift. *Machine Learning and Knowledge Extraction*, 1(3), 805-831. https://arxiv.org/abs/1906.04119
  Does: It studies by simulation how to build confidence intervals for prevalence estimates under prior probability shift.
  Benchmark: It is a further interval method to compare with the benchmark's.
- Chaganty, Mussmann, and Liang (2018). The price of debiasing automatic metrics in natural language evaluation. *ACL 2018*. https://aclanthology.org/P18-1060/
  Does: It combines an automatic metric with human ratings by control variates and shows how little a weak metric saves.
  Benchmark: It bounds what a weak instrument can add to a small set of known labels.
- Angelopoulos, Bates, Fannjiang, Jordan, and Zrnic (2023). Prediction-powered inference. *Science*, 382(6671), 669-674. https://arxiv.org/abs/2301.09633
  Does: It gives valid confidence intervals from a small labelled sample and a large sample of model predictions.
  Benchmark: It is the main alternative to the correction, and it needs labels drawn from the target population, which an operational review process does not supply.
- Egami, Hinck, Stewart, and Wei (2023). Using imperfect surrogates for downstream inference: Design-based supervised learning for social science applications of large language models. *NeurIPS 2023*. https://arxiv.org/abs/2306.04746
  Does: It corrects model-generated labels with expert labels sampled at known probabilities.
  Benchmark: Its validity comes from sampling the calibration items from the target, which is the design the benchmark's transfer study shows it lacks.
- Boyeau, Angelopoulos, Li, Yosef, Malik, and Jordan (2025). AutoEval done right: Using synthetic data for model evaluation. *ICML 2025*. https://proceedings.mlr.press/v267/boyeau25a.html
  Does: It applies prediction-powered inference to model evaluation with synthetic labels.
  Benchmark: It is the evaluation-specific form of the alternative.
- Lee, Zeng, Jeong, Sohn, and Lee (2026). How to correctly report LLM-as-a-judge evaluations. *ICML 2026*. https://arxiv.org/abs/2511.21140
  Does: It applies the plug-in misclassification correction to judge outputs with an interval that includes calibration uncertainty and a rule for allocating calibration samples.
  Benchmark: It is the same estimator applied to model judges, and the comparison is in the closest-comparables file.
- Fiedler (2026). Bias and uncertainty in LLM-as-a-judge estimation. arXiv:2605.06939. https://arxiv.org/abs/2605.06939
  Does: It shows that when a judge's error rates differ between the models being compared, the corrected comparison can reverse with apparent confidence.
  Benchmark: It is the benchmark's transfer failure across models in place of documents.
- Li (2026). Frozen judges, moving agents: Version-dependent LLM-judge error and the limits of judge-assisted agent evaluation. arXiv:2609.34198. https://arxiv.org/abs/2609.34198
  Does: It finds that a judge's error varies with the version of the agent it scores and that carrying calibration across versions raises error.
  Benchmark: It is an empirical result that calibration does not transfer, on a different axis from the benchmark's.
- Ameur, Bouzefrane, and Banerjee (2026). Transport-safe evaluation of LLM agents: Trajectory-dependent judge error and anytime-valid auditing. arXiv:2611.30742, accepted at ICAART 2027. https://arxiv.org/abs/2611.30742
  Does: It derives the bias of reusing one calibration of a judge across agents and compares it with estimators that audit the agents being evaluated.
  Benchmark: It formalizes the condition under which the benchmark's probe fails and recommends labels from the target.
- Crayton (2026). Validating the comparison, not just the scorer: Why overall accuracy can mislead in interactive LLM evaluation. arXiv:2610.31678, workshop at NeurIPS 2026. https://arxiv.org/abs/2610.31678
  Does: It shows that a scorer's false positive rate differs widely between conditions even when its pooled accuracy is high.
  Benchmark: It makes the benchmark's point that pooled error rates hide variation by unit.
- Zhang and Martinez (2025). Quantifying and correcting measurement error in LLM-generated classifications: A beta-binomial latent class model for correlated repeated judgments. arXiv:2510.23874. https://arxiv.org/abs/2510.23874
  Does: It shows that repeated model judgments of one item are correlated and that intervals that ignore this are too narrow.
  Benchmark: Many reviews of one document carry little independent information, which is the reason the benchmark resamples documents.
- Veselovsky, Horta Ribeiro, and West (2023). Artificial artificial artificial intelligence: Crowd workers widely use large language models for text production tasks. arXiv:2306.07899. https://arxiv.org/abs/2306.07899
  Does: It estimates the share of crowd workers who used a language model on a summarization task, using keystroke records and a trained classifier.
  Benchmark: It estimates the prevalence of a hidden behavior with a detector validated against direct traces, which is the benchmark's aim with model use as the behavior.

## Estimating a hidden share from a randomized intervention

- Warner (1965). Randomized response: A survey technique for eliminating evasive answer bias. *Journal of the American Statistical Association*, 60(309), 63-69. https://doi.org/10.1080/01621459.1965.10480775
  Does: It estimates the population share with a sensitive trait from answers randomized by a known mechanism.
  Benchmark: It is the founding case of recovering a share through known randomization without learning any individual's state, as the numeral probe does.
- Angrist, Imbens, and Rubin (1996). Identification of causal effects using instrumental variables. *Journal of the American Statistical Association*, 91(434), 444-455. https://doi.org/10.1080/01621459.1996.10476902
  Does: It defines compliers and identifies the effect of a treatment on them from a randomized instrument.
  Benchmark: Reviewers who read the source are the compliers of the numeral probe, and this framework states the assumptions under which the lift in flag rate gives their share.
- Blair and Imai (2012). Statistical analysis of list experiments. *Political Analysis*, 20(1), 47-77. https://doi.org/10.1093/pan/mpr048
  Does: It sets out the assumptions and estimators for list experiments, which read a sensitive share from a difference in means between randomized groups.
  Benchmark: It is the worked statistics of a difference-in-rates design for a hidden share, with tests of the design's assumptions that the probe lacks.

## Attribution, citation and quote verification for language models

This strand asks whether the text a model cites supports what the model wrote. Almost all of it scores support, and little of it scores use.

- Rashkin, Nikolaev, Lamm, et al. (2023). Measuring attribution in natural language generation models. *Computational Linguistics*, 49(4). https://aclanthology.org/2023.cl-4.2/
  Does: It defines Attributable to Identified Sources, a human evaluation of whether a generated statement is supported by a given source.
  Benchmark: The span check is a mechanical cousin of this measure, and like it the check establishes support by the source and says nothing about whether the source was read.
- Bohnet, Tran, Verga, et al. (2022). Attributed question answering: Evaluation and modeling for attributed large language models. arXiv:2212.08037. https://arxiv.org/abs/2212.08037
  Does: It frames question answering with a required supporting passage and pairs human attribution judgments with an automatic metric.
  Benchmark: The benchmark scores a reviewer's quote the way this work scores a system's passage, and it adds arms in which the quote is present and the source was not used.
- Menick, Trebacz, Mikulik, et al. (2022). Teaching language models to support answers with verified quotes. arXiv:2203.11147. https://arxiv.org/abs/2203.11147
  Does: It trains a model to answer with verbatim quotes from retrieved documents so that a reader can check each answer.
  Benchmark: The engaged arm's quoting rule is the same device applied to a reviewer, and the splice results show that a verbatim quote proves the quote exists and nothing more.
- Gao, Yen, Yu, and Chen (2023). Enabling large language models to generate text with citations. *EMNLP 2023*. https://aclanthology.org/2023.emnlp-main.398/
  Does: It builds the ALCE benchmark, which scores generated answers for fluency, correctness and citation quality with entailment models.
  Benchmark: ALCE scores whether citations support claims, while the benchmark scores whether a detector of source use can be fooled by citations that do.
- Liu, Zhang, and Liang (2023). Evaluating verifiability in generative search engines. *Findings of EMNLP 2023*. https://aclanthology.org/2023.findings-emnlp.467/
  Does: It audits four generative search engines by hand for whether cited pages support the sentences that cite them.
  Benchmark: The audit shows that a citation's presence does not establish support, which is the first half of the span check's failure, and the benchmark adds the second half.
- Yue, Wang, Chen, Zhang, Su, and Sun (2023). Automatic evaluation of attribution by large language models. *Findings of EMNLP 2023*. https://aclanthology.org/2023.findings-emnlp.307/
  Does: It defines types of attribution error and tests language models and fine-tuned classifiers as attribution judges.
  Benchmark: Its error types could label the ways a review's quote fails, which the benchmark now records only as pass or fail.
- Li, Yue, Liao, and Sun (2024). AttributionBench: How hard is automatic attribution evaluation? *Findings of ACL 2024*. https://aclanthology.org/2024.findings-acl.886/
  Does: It pools attribution datasets into one benchmark and shows that automatic attribution judges remain well short of reliable.
  Benchmark: It is the nearest benchmark of instruments in this strand, and it scores them against human support labels where the benchmark scores them against built states of use.
- Malaviya, Lee, Chen, Sieber, Yatskar, and Roth (2024). ExpertQA: Expert-curated questions and attributed answers. *NAACL 2024*. https://arxiv.org/abs/2309.07852
  Does: It collects expert questions and has experts verify the answers and attributions that systems produce.
  Benchmark: It supplies expert support labels in specialist fields, which the benchmark's twelve fictional policy documents do not attempt.
- Weller, Marone, Weir, Lawrie, Khashabi, and Van Durme (2024). "According to ...": Prompting language models improves quoting from pre-training data. *EACL 2024*. https://aclanthology.org/2024.eacl-long.140/
  Does: It introduces QUIP-Score, which measures how much of an output consists of exact spans from a reference corpus.
  Benchmark: QUIP-Score is a string-overlap measure of the same family as the span check, so the splice that defeats the span check is the test to run against it.
- Kamalloo, Jafari, Zhang, Thakur, and Lin (2023). HAGRID: A human-LLM collaborative dataset for generative information-seeking with attribution. arXiv:2307.16883. https://arxiv.org/abs/2307.16883
  Does: It releases generated answers with citations that human raters judged for informativeness and attributability.
  Benchmark: It offers human support labels only, and the benchmark's states are labels of use built by controlling what the reviewer received.
- Worledge, Shen, Meister, Winston, and Guestrin (2024). Unifying corroborative and contributive attributions in large language models. *IEEE SaTML 2024*. https://arxiv.org/abs/2311.12233
  Does: It separates sources that corroborate an output from sources that contributed to producing it and gives one framework for both.
  Benchmark: The benchmark should adopt this vocabulary, because the span check measures corroboration and the numeral probe measures contribution.
- Li, Sun, Hu, et al. (2023). A survey of large language models attribution. arXiv:2311.03731. https://arxiv.org/abs/2311.03731
  Does: It surveys methods for producing attributed output and the ways attribution is evaluated.
  Benchmark: It is the standard survey to cite for the strand as a whole.
- Ding, Nannapaneni, and De la Cruz Weinstein (2026). Do LLM attribution metrics transfer? Auditing retrieval-augmented generation evaluation across datasets and constructs. arXiv:2606.23915, GroundLM workshop at EMNLP 2026. https://arxiv.org/abs/2606.23915
  Does: It audits eight attribution scorers across datasets and reports that none keeps its accuracy when moved to a new one.
  Benchmark: The benchmark found the same failure of transfer across documents for its probe's error rates, and this audit shows the problem at the scale of datasets.
- Bellibatlu, Singh, and Joshi (2026). Do LLM judges agree with experts? An LLM-as-a-judge audit of medical AI agent benchmarks. arXiv:2612.27710. https://arxiv.org/abs/2612.27710
  Does: It has language-model coders score benchmark documentation on a checklist, credits an item only when the coder's supporting quote is found in the documents, and tests that rule with planted text.
  Benchmark: Its planted-text result is an independent instance of the benchmark's finding that a verified quote can earn credit the work behind it did not, with the text planted in the source where the benchmark plants it in the review.
- Yen (2026). Models quote, code verifies, humans judge: Lessons for AI-assisted peer review. arXiv:2612.31590, NeurIPS 2026 workshop, non-archival. https://arxiv.org/abs/2612.31590
  Does: It runs a deterministic quote checker over model-written reviews of one hundred papers and reports how often quoted evidence fails to match the paper.
  Benchmark: It reports the checker's false alarms on real reviews, which the benchmark's built arms cannot supply.

## Whether a cited or quoted source was used

- Wallat, Heuss, de Rijke, and Anand (2025). Correctness is not faithfulness in RAG attributions. *ICTIR 2025*, 22-32. https://arxiv.org/abs/2412.18004
  Does: It separates citation correctness from citation faithfulness and shows, by appending a cited statement to other documents, that a model then cites documents it had no reason to use.
  Benchmark: It is the closest published analogue of the splice test, and the comparison is in the closest-comparables file.
- Cohen-Wang, Shah, Georgiev, and Madry (2024). ContextCite: Attributing model generation to context. *NeurIPS 2024*. https://proceedings.neurips.cc/paper_files/paper/2024/hash/adbea136219b64db96a9941e4249a857-Abstract-Conference.html
  Does: It identifies which parts of the context caused a generated statement by ablating parts of the context and fitting a surrogate model.
  Benchmark: It is the standard ablation measure of context use, so the write-up should say why the benchmark perturbs one numeral and does not ablate sentences.
- Qi, Sarti, Fernández, and Bisazza (2024). Model internals-based answer attribution for trustworthy retrieval-augmented generation. *EMNLP 2024*. https://arxiv.org/abs/2406.13663
  Does: It attributes answer tokens to retrieved documents from the model's internal saliency instead of from the model's own citations.
  Benchmark: It is a white-box route to the label the benchmark builds by controlling inputs, and it could score the hosted models the benchmark cannot open.
- Abbas, Zia, and Windridge (2026). Cited but unused: Parametric provenance in retrieval-augmented generation. arXiv:2611.17161. https://arxiv.org/abs/2611.17161
  Does: It swaps a fact in the retrieved passages, asks again, and counts cited claims whose answer did not follow the swap as drawn from memory.
  Benchmark: It is the nearest precedent for the numeral probe and for the failure of support checks to detect non-use, and the comparison is in the closest-comparables file.
- Khan and Bhuyan (2026). Attributable post-rationalization in RAG citations: A controlled reproduction and an RLVR comparison. arXiv:2609.23053. https://arxiv.org/abs/2609.23053
  Does: It reproduces the finding that a share of citations are attached after the fact and tests whether reinforcement learning with verifiable rewards reduces that share.
  Benchmark: It is a replication of citing without use on a second setup, which the benchmark's quote-then-ignore arm on Qwen3.8-27B extends to reviewers.
- van Dort and Heuss (2026). How do LLMs cite? A mechanistic interpretation of attribution in retrieval-augmented generation. *ECIR 2026*. https://arxiv.org/abs/2606.28358
  Does: It uses activation patching to locate the components that produce citations in a retrieval-augmented model.
  Benchmark: It gives mechanistic grounds for the separation between citing and using that the benchmark shows in behavior.
- Jacovi and Goldberg (2020). Towards faithfully interpretable NLP systems: How should we define and evaluate faithfulness? *ACL 2020*. https://aclanthology.org/2020.acl-main.386/
  Does: It separates the faithfulness of an explanation from its plausibility and argues for graded measures of faithfulness.
  Benchmark: The benchmark's central distinction between a review that quotes and a review that used the source is this distinction applied to reviews.
- Turpin, Michael, Perez, and Bowman (2023). Language models don't always say what they think: Unfaithful explanations in chain-of-thought prompting. *NeurIPS 2023*. https://arxiv.org/abs/2305.04388
  Does: It adds biasing features to prompts and shows that they change answers without appearing in the models' explanations.
  Benchmark: It is the founding demonstration that a model's text need not report what drove its decision, which is why the benchmark reads state from inputs and not from the review's account of itself.
- Lanham, Chen, Radhakrishnan, et al. (2023). Measuring faithfulness in chain-of-thought reasoning. arXiv:2307.13702. https://arxiv.org/abs/2307.13702
  Does: It intervenes on a model's written reasoning and measures whether the final answer changes.
  Benchmark: The numeral probe uses the same logic of intervening and watching the decision, applied to the source and not to the reasoning.
- Chen, Benton, Radhakrishnan, et al. (2025). Reasoning models don't always say what they think. arXiv:2505.05410. https://arxiv.org/abs/2505.05410
  Does: It gives reasoning models hints and measures how often the models use a hint without acknowledging it.
  Benchmark: It documents use without mention, which is the benchmark's hurried arm: reviewers who read the source and did not quote it.

## Probing use of the context by perturbing the context

- Longpre, Perisetla, Chen, et al. (2021). Entity-based knowledge conflicts in question answering. *EMNLP 2021*. https://aclanthology.org/2021.emnlp-main.565/
  Does: It substitutes entities in the supporting passage and shows that models often answer from memory instead of from the passage.
  Benchmark: It is the origin of the substitution probe, and the numeral probe is the same intervention turned into an estimator of how many reviewers read.
- Neeman, Aharoni, Honovich, et al. (2023). DisentQA: Disentangling parametric and contextual knowledge with counterfactual question answering. *ACL 2023*. https://aclanthology.org/2023.acl-long.559/
  Does: It trains models to give separate answers from the context and from memory using counterfactual passages.
  Benchmark: The benchmark's fictional documents remove memory as a source, which this work handles by separating the two answers.
- Chen, Zhang, and Choi (2022). Rich knowledge sources bring complex knowledge conflicts: Recalibrating models to reflect conflicting evidence. *EMNLP 2022*. https://aclanthology.org/2022.emnlp-main.146/
  Does: It studies how models weigh retrieved passages against memory when passages disagree with each other.
  Benchmark: It is background for why a flat decision under a changed numeral can reflect a prior and not a failure to read.
- Xie, Zhang, Chen, Lou, and Su (2024). Adaptive chameleon or stubborn sloth: Revealing the behavior of large language models in knowledge conflicts. *ICLR 2024*. https://arxiv.org/abs/2305.13300
  Does: It shows that models accept coherent counter-evidence and also show confirmation bias when supporting evidence is present.
  Benchmark: It bears on the numeral probe's sensitivity, since a reviewer can read a changed numeral and still not change its decision.
- Xu, Qi, Guo, et al. (2024). Knowledge conflicts for LLMs: A survey. *EMNLP 2024*. https://arxiv.org/abs/2403.08319
  Does: It surveys conflicts between context and memory, among contexts, and within memory.
  Benchmark: It is the standard survey for the perturbation probes this strand uses.
- Wu, Wu, and Zou (2024). ClashEval: Quantifying the tug-of-war between an LLM's internal prior and external evidence. *NeurIPS 2024 Datasets and Benchmarks*. https://arxiv.org/abs/2404.10198
  Does: It perturbs retrieved content by graded amounts and measures how often models adopt the perturbed value over a correct prior.
  Benchmark: Its graded perturbations suggest varying the size of the numeral change, which the benchmark holds fixed.
- Atanasova, Camburu, Lioma, Lukasiewicz, Simonsen, and Augenstein (2023). Faithfulness tests for natural language explanations. *ACL 2023*. https://arxiv.org/abs/2305.18029
  Does: It tests explanations by editing the input so that the prediction changes and checking whether the explanation reflects the edit.
  Benchmark: Its counterfactual test is the per-trial form of the benchmark's paired probe in section 16 of the results.
- Dycke and Gurevych (2026). Automatic reviewers fail to detect faulty reasoning in research papers: A new counterfactual evaluation framework. *TACL 2026*. https://arxiv.org/abs/2508.21422
  Does: It edits papers so that their reasoning becomes unsound, makes matched neutral edits, and compares the reviews that automatic reviewers write for each.
  Benchmark: It is the closest reviewer-side perturbation study, and its neutral-edit control is a design the numeral probe lacks.
- Mahboubi, Wang, Zhang, and Camtepe (2026). EvidenceFlip: Counterfactual evidence audits for LLM judges in digital forensics. arXiv:2612.06967. https://arxiv.org/abs/2612.06967
  Does: It tests whether a judge's verdict changes when decisive evidence is changed and holds when irrelevant evidence is changed.
  Benchmark: It applies a verdict-sensitivity probe to judges in one field, and the benchmark turns the same probe into a population estimate with stated error.
- Shah, Kakade, and Patel (2026). What do LLM judges actually verify? Matched controls and record gaps for document currency. arXiv:2611.01311. https://arxiv.org/abs/2611.01311
  Does: It gives judges matched faulty and control answers about superseded standards documents and measures how catch rates change when links are removed from the supplied record.
  Benchmark: Its matched controls make the point the benchmark's clean documents make, that a catch rate is unreadable without the flag rate on items with no fault.
- Lee, Hwang, Kang, et al. (2026). Judging against the reference: Uncovering knowledge-driven failures in LLM-judges on QA evaluation. arXiv:2601.07506. https://arxiv.org/abs/2601.07506
  Does: It replaces reference answers with wrong entities and finds that judges follow their own knowledge over the supplied reference.
  Benchmark: It is evidence from a second task that a judge handed a source may not use it, which is the state the benchmark's quote-then-ignore arm tries to build.
- Selvam and Ghosh (2026). Eval-Pair Matrix: Answer-paired meta-evaluation of LLM judges for grounded RAG. arXiv:2607.10626. https://arxiv.org/abs/2607.10626
  Does: It inserts one hidden contradiction in each passage set and compares judges on identical answers.
  Benchmark: It is a planted-error benchmark of judges that scores detection, where the benchmark scores instruments that claim to tell whether the judge read.
- Kumar, Pothuneedi, and Bandak (2026). The anatomy of a blind spot: What an LLM judge must be shown, and how much. arXiv:2610.15938. https://arxiv.org/abs/2610.15938
  Does: It varies only what a judge is shown across seven public benchmarks, including judges denied the source, and registers its predictions before running.
  Benchmark: Its blind and source-fed judges are the benchmark's assenting and engaged arms built for a different question, and the comparison is in the closest-comparables file.

## Factual-consistency benchmarks built from planted or minimally edited errors

- Kryściński, McCann, Xiong, and Socher (2020). Evaluating the factual consistency of abstractive text summarization. *EMNLP 2020*. https://aclanthology.org/2020.emnlp-main.750/
  Does: It trains a consistency classifier on source sentences altered by rule and has it extract the supporting span.
  Benchmark: It is the early design that pairs a planted error with an evidence span, which is the benchmark's seeded document and on-point check.
- Pagnoni, Balachandran, and Tsvetkov (2021). Understanding factuality in abstractive summarization with FRANK: A benchmark for factuality metrics. *NAACL 2021*. https://aclanthology.org/2021.naacl-main.383/
  Does: It defines a typology of factual errors and uses annotated summaries to benchmark factuality metrics.
  Benchmark: The benchmark's six seeded errors are not typed, and this typology would type them.
- Laban, Schnabel, Bennett, and Hearst (2022). SummaC: Re-visiting NLI-based models for inconsistency detection in summarization. *Transactions of the ACL*, 10. https://aclanthology.org/2022.tacl-1.10/
  Does: It aggregates sentence-level entailment scores to detect inconsistent summaries and assembles a six-dataset benchmark.
  Benchmark: Its sentence-level scores are a ready baseline for locating the sentence a seeded error contradicts.
- Honovich, Aharoni, Herzig, et al. (2022). TRUE: Re-evaluating factual consistency evaluation. *NAACL 2022*. https://aclanthology.org/2022.naacl-main.287/
  Does: It standardizes eleven datasets to compare factual-consistency metrics across tasks.
  Benchmark: It is the standard meta-evaluation for this strand.
- Laban, Kryściński, Agarwal, et al. (2023). SummEdits: Measuring LLM ability at factual reasoning through the lens of summarization. *EMNLP 2023*. https://aclanthology.org/2023.emnlp-main.600/
  Does: It builds an inconsistency benchmark across ten domains by making minimal edits to consistent summaries.
  Benchmark: Its construction is the benchmark's corpus construction at scale, and its ten domains answer the benchmark's limit of one.
- Tam, Mascarenhas, Zhang, Kwan, Bansal, and Raffel (2023). Evaluating the factual consistency of large language models through news summarization. *Findings of ACL 2023*. https://aclanthology.org/2023.findings-acl.322/
  Does: It tests whether models assign higher scores to factually consistent summaries than to inconsistent ones.
  Benchmark: It reports that models favor inconsistent summaries that copy the source verbatim, which is the same weakness to overlap the splice exploits.
- Ma, Cao, Logan IV, et al. (2023). BUMP: A benchmark of unfaithful minimal pairs for meta-evaluation of faithfulness metrics. *ACL 2023*. https://aclanthology.org/2023.acl-long.716/
  Does: It releases human-written pairs of summaries that differ by one introduced error.
  Benchmark: It uses one planted error per item as the benchmark does, with hundreds of items where the benchmark has six.
- Tang, Laban, and Durrett (2024). MiniCheck: Efficient fact-checking of LLMs on grounding documents. *EMNLP 2024*. https://arxiv.org/abs/2404.10774
  Does: It trains small grounding checkers and unifies existing datasets into the LLM-AggreFact benchmark.
  Benchmark: MiniCheck is a candidate text-based instrument to score on the benchmark's arms.
- Tang, Shalyminov, Wong, et al. (2024). TofuEval: Evaluating hallucinations of LLMs on topic-focused dialogue summarization. *NAACL 2024*. https://arxiv.org/abs/2402.13249
  Does: It collects expert factuality labels for dialogue summaries and tests language models as evaluators of them.
  Benchmark: It is further evidence that model checkers of summaries are weak, which bounds what the benchmark's model reviewers can show.
- Li, Cheng, Zhao, Nie, and Wen (2023). HaluEval: A large-scale hallucination evaluation benchmark for large language models. *EMNLP 2023*. https://aclanthology.org/2023.emnlp-main.397/
  Does: It generates and annotates hallucinated samples to test whether models can recognize them.
  Benchmark: It plants errors by generation, where the benchmark's errors are written by hand against an answer key.
- Niu, Wu, Zhu, et al. (2024). RAGTruth: A hallucination corpus for developing trustworthy retrieval-augmented language models. *ACL 2024*. https://aclanthology.org/2024.acl-long.585/
  Does: It annotates naturally occurring hallucinations in retrieval-augmented responses at the word level.
  Benchmark: It is the natural-error counterpart to the benchmark's planted errors and a source of documents with real faults.
- Bao, Li, Qu, et al. (2025). FaithBench: A diverse hallucination benchmark for summarization by modern LLMs. *NAACL 2025*. https://aclanthology.org/2025.naacl-short.38/
  Does: It collects summaries on which hallucination detectors disagree and has humans label them.
  Benchmark: Its hard cases would test the benchmark's reviewers below the ceiling that three of its models reach.
- Min, Krishna, Lyu, et al. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long form text generation. *EMNLP 2023*. https://aclanthology.org/2023.emnlp-main.741/
  Does: It breaks a generation into atomic facts and reports the share supported by a knowledge source.
  Benchmark: It is the standard metric for claim-level support and a model for scoring reviews claim by claim.
- Thorne, Vlachos, Christodoulopoulos, and Mittal (2018). FEVER: A large-scale dataset for fact extraction and verification. *NAACL 2018*. https://aclanthology.org/N18-1074/
  Does: It builds claims by altering Wikipedia sentences and scores systems on the verdict together with the evidence sentences.
  Benchmark: Its score that counts a verdict only with the right evidence is the precedent for the on-point check.
- Wadden, Lin, Lo, et al. (2020). Fact or fiction: Verifying scientific claims. *EMNLP 2020*. https://aclanthology.org/2020.emnlp-main.609/
  Does: It pairs scientific claims with abstracts and rationale sentences that support or refute them.
  Benchmark: It imposes the same requirement to find the right sentence, on real scientific text.

## Language models as judges

- Zheng, Chiang, Sheng, et al. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *NeurIPS 2023 Datasets and Benchmarks*. https://arxiv.org/abs/2306.05685
  Does: It studies language models as judges of chat responses, documents their position, verbosity and self-enhancement biases, and measures agreement with human preferences.
  Benchmark: It is the founding reference for model judges, and it measures agreement with people, where the benchmark measures whether an instrument can tell that a judge read its evidence.
- Liu, Iter, Xu, et al. (2023). G-Eval: NLG evaluation using GPT-4 with better human alignment. *EMNLP 2023*. https://aclanthology.org/2023.emnlp-main.153/
  Does: It scores generated text, including summaries, by having a model reason through evaluation steps and fill in a form.
  Benchmark: It is the standard summary judge and a reviewer design the benchmark could run with and without the source.
- Zeng, Yu, Gao, Meng, Goyal, and Chen (2024). Evaluating large language models at evaluating instruction following. *ICLR 2024*. https://arxiv.org/abs/2310.07641
  Does: It builds LLMBar, a set of response pairs with an objectively correct preference, including adversarial pairs built to mislead a judge.
  Benchmark: It scores judges against built ground truth as the benchmark does, and its adversarial subset is the same move as the splice.
- Tan, Zhuang, Montgomery, et al. (2025). JudgeBench: A benchmark for evaluating LLM-based judges. *ICLR 2025*. https://arxiv.org/abs/2410.12784
  Does: It tests judges on response pairs whose labels come from objective correctness and not from human preference.
  Benchmark: It scores the judge's verdict against a known answer, and the benchmark scores a detector of the judge's state against a known state.
- Thakur, Choudhary, Ramayapally, Vaidyanathan, and Hupkes (2025). Judging the judges: Evaluating alignment and vulnerabilities in LLMs-as-judges. *GEM workshop at ACL 2025*. https://aclanthology.org/2025.gem-1.33/
  Does: It compares judge models with human raters and shows that percent agreement overstates alignment.
  Benchmark: It supports the benchmark's practice of reporting each arm's rates separately instead of one agreement figure.
- Bavaresco, Bernardi, Bertolazzi, et al. (2025). LLMs instead of human judges? A large scale empirical study across 20 NLP evaluation tasks. *ACL 2025*. https://aclanthology.org/2025.acl-short.20/
  Does: It tests language models as annotators on twenty datasets with human annotations and finds wide variation across tasks.
  Benchmark: It is evidence that a judge validated on one task cannot be assumed valid on another, which the benchmark found for documents.
- Shankar, Zamfirescu-Pereira, Hartmann, Parameswaran, and Arawjo (2024). Who validates the validators? Aligning LLM-assisted evaluation of LLM outputs with human preferences. *UIST 2024*. https://arxiv.org/abs/2404.12272
  Does: It builds an interface for aligning model-written evaluators with human grades and describes how grading criteria drift during use.
  Benchmark: It validates the checker against human grades, and the benchmark validates it against states fixed before any grade is given.
- Wang, Li, Chen, et al. (2024). Large language models are not fair evaluators. *ACL 2024*. https://aclanthology.org/2024.acl-long.511/
  Does: It shows that the order in which candidate answers are shown changes a judge's ranking and proposes calibration strategies.
  Benchmark: It names an artifact the benchmark's fixed prompt order does not vary.
- Koo, Lee, Raheja, Park, Kim, and Kang (2024). Benchmarking cognitive biases in large language models as evaluators. *Findings of ACL 2024*. https://arxiv.org/abs/2309.17012
  Does: It measures six cognitive biases across fifteen model evaluators.
  Benchmark: It is background on how readily a judge's behavior moves with features that have nothing to do with the evidence.
- Chen, Chen, Liu, Jiang, and Wang (2024). Humans or LLMs as the judge? A study on judgement bias. *EMNLP 2024*. https://aclanthology.org/2024.emnlp-main.474/
  Does: It inserts factual errors, fake references, gender bias and rich formatting into answers and measures how often human and model judges are swayed.
  Benchmark: Its fake-reference attack is the nearest judge-side analogue of the splice: text that looks like evidence moves the verdict of a judge who did not check it.
- Ye, Wang, Huang, et al. (2025). Justice or prejudice? Quantifying biases in LLM-as-a-judge. *ICLR 2025*. https://arxiv.org/abs/2410.02736
  Does: It quantifies twelve judge biases by making controlled modifications to the inputs.
  Benchmark: Its controlled-modification method is the general form of the numeral probe.
- Raina, Liusie, and Gales (2024). Is LLM-as-a-judge robust? Investigating universal adversarial attacks on zero-shot LLM assessment. *EMNLP 2024*. https://aclanthology.org/2024.emnlp-main.427/
  Does: It shows that short universal phrases appended to a text raise the score a model judge assigns.
  Benchmark: It is a direct precedent for an attack by appended text, aimed at the judge where the splice is aimed at the instrument that audits the judge.
- Shi, Yuan, Liu, et al. (2024). Optimization-based prompt injection attack to LLM-as-a-judge. *ACM CCS 2024*. https://arxiv.org/abs/2403.17710
  Does: It optimizes an injected sequence that makes a judge select the attacker's response.
  Benchmark: It is the optimized form of the appended-text attack, and the benchmark's answer-key splice is the same step from a random attack to an informed one.
- Gu, Jiang, Shi, et al. (2026). A survey on LLM-as-a-judge. *The Innovation*, 7(6), 101253. https://arxiv.org/abs/2411.15594
  Does: It surveys how to build and evaluate reliable model judges.
  Benchmark: It is the standard survey for the strand.
- Li, Dong, Chen, et al. (2024). LLMs-as-judges: A comprehensive survey on LLM-based evaluation methods. arXiv:2412.05579. https://arxiv.org/abs/2412.05579
  Does: It surveys model-based evaluation by function, method, application, meta-evaluation and limitation.
  Benchmark: It is the second standard survey, and its meta-evaluation chapter is where the benchmark belongs.
- Krumdick, Lovering, Reddy, Ebner, and Tanner (2026). No free labels: Limitations of LLM-as-a-judge without human grounding. *COLM 2026*. https://arxiv.org/abs/2503.05061
  Does: It finds that judges agree with experts mainly on questions the judges can answer themselves, and that supplying a reference closes much of the gap.
  Benchmark: It bears on what a reviewer can decide without the source, which is the benchmark's assenting arm.
- Fox, Markham, Lail, and Karotsieris (2026). LLM judges verify presence, not absence: Omission blindness in AI clinical notes and what recovers it. arXiv:2608.31016. https://arxiv.org/abs/2608.31016
  Does: It tests eight judge designs on five hundred clinical-note pairs that differ by one error and finds that omissions are detected at close to chance.
  Benchmark: All six of the benchmark's seeded errors are contradictions, and this work shows that omissions are the harder class to seed.
- Kamoi, Das, Lou, et al. (2024). Evaluating LLMs at detecting errors in LLM responses. *COLM 2024*. https://arxiv.org/abs/2404.03602
  Does: It builds ReaLMistake, a benchmark of expert-labelled errors in model responses, and finds that model error detectors have low recall.
  Benchmark: It offers naturally occurring errors with expert labels, against which the benchmark's hand-planted errors could be checked for realism.
- Xu, Bansal, Ming, Yavuz, and Joty (2025). Does context matter? ContextualJudgeBench for evaluating LLM-based judges in contextual settings. *ACL 2025*. https://aclanthology.org/2025.acl-long.470/
  Does: It tests judges on response pairs that can only be ranked by using the supplied context.
  Benchmark: It measures whether judges can use context, and the benchmark measures whether an outside instrument can tell that they did.
- Chen, Liu, Guo, et al. (2026). ASD: Auditing source dependence in LLM judges for scientific benchmarking. arXiv:2612.41116. https://arxiv.org/abs/2612.41116
  Does: It holds the question, answer, judge and prompt fixed, swaps or edits the source paper in the judge's evidence, and measures how the verdict changes.
  Benchmark: It establishes source use by intervention as the numeral probe does, and the comparison is in the closest-comparables file.
- Brown, Pahwa, Ge, et al. (2026). Grounded but not immune: Confirmation bias in agent-as-a-judge. arXiv:2611.05662. https://arxiv.org/abs/2611.05662
  Does: It gives an agent judge that gathers its own evidence a false note from an earlier screening step and measures how often correct verdicts flip.
  Benchmark: It shows a judge that collected the evidence and still deferred, which is a state no quote-based instrument can see.
- Marioriyad et al. (2026). The judge who never admits: Hidden shortcuts in LLM-based evaluation. arXiv:2602.07996. https://arxiv.org/abs/2602.07996
  Does: It injects irrelevant cues into evaluation prompts and measures both how often verdicts shift and how often the judge's rationale mentions the cue.
  Benchmark: Its acknowledgment rate is a text-based instrument that fails in the way the span check does, because the rationale omits what moved the verdict.
- Tapwal, Kumar, and Maple (2026). Faithful or fabricated? A causal framework for rationalization bias in LLM judges. arXiv:2605.23970. https://arxiv.org/abs/2605.23970
  Does: It perturbs metadata labels to separate shifts in a judge's ranking from shifts in its explanation, and tests a design that makes the judge record evidence before scoring.
  Benchmark: Its evidence-before-preference design is the quote-first rule the benchmark's quote-then-ignore arm was built to test.

## Language models as peer reviewers, and planted errors in papers

- Liu and Shah (2023). ReviewerGPT? An exploratory study on using large language models for paper reviewing. arXiv:2306.00622. https://arxiv.org/abs/2306.00622
  Does: It writes thirteen short papers with one deliberately inserted error each and asks a model reviewer to find it, and it also tests checklist verification and paper comparison.
  Benchmark: It is the early planted-error test of model reviewers, and it scores the reviewer, where the benchmark scores instruments that audit the reviewer.
- Liang, Zhang, Cao, et al. (2024). Can large language models provide useful feedback on research papers? A large-scale empirical analysis. *NEJM AI*, 1(8). https://arxiv.org/abs/2310.01783
  Does: It compares model-written feedback with human reviews by the overlap of the points raised and surveys researchers on its usefulness.
  Benchmark: It evaluates reviews by overlap with other reviews, which cannot show whether either reviewer read the paper.
- Du, Wang, Zhao, et al. (2024). LLMs assist NLP researchers: Critique paper (meta-)reviewing. *EMNLP 2024*. https://aclanthology.org/2024.emnlp-main.292/ <!-- voicelint: ignore-line -->
  Does: It releases ReviewCritique, in which experts label deficient segments of human and model reviews.
  Benchmark: Its deficiency labels are judged by experts after the fact, and the benchmark's states are fixed before the review is written.
- D'Arcy, Hope, Birnbaum, and Downey (2024). MARG: Multi-agent review generation for scientific papers. arXiv:2401.04259. https://arxiv.org/abs/2401.04259
  Does: It distributes a paper across several agents and reports fewer generic comments than a single-model reviewer produces.
  Benchmark: Generic comments are what a reviewer without the source writes, and its rate of generic comments is an instrument the benchmark could score.
- Zhou, Chen, and Yu (2024). Is LLM a reliable reviewer? A comprehensive evaluation of LLM on automatic paper reviewing tasks. *LREC-COLING 2024*. https://aclanthology.org/2024.lrec-main.816/
  Does: It evaluates model reviewers on score prediction, review generation and questions about paper content.
  Benchmark: It is background on what model reviewers can do when they do read.
- Ye, Pang, Chai, et al. (2024). Are we there yet? Revealing the risks of utilizing large language models in scholarly peer review. arXiv:2412.01708. https://arxiv.org/abs/2412.01708
  Does: It shows that text hidden in a manuscript can raise the ratings a model reviewer gives.
  Benchmark: It attacks the reviewer through the document, and the benchmark attacks the instrument through the review.
- Son, Hong, Fan, et al. (2025). When AI co-scientists fail: SPOT, a benchmark for automated verification of scientific research. arXiv:2505.11855. https://arxiv.org/abs/2505.11855
  Does: It collects published papers with errors confirmed by errata or retraction and tests whether models find them.
  Benchmark: It uses real errors where the benchmark plants them, and it is a source of documents whose faults were not written by the benchmark's author.
- Xi, Rao, Payan, and Shah (2025). FLAWS: A benchmark for error identification and localization in scientific papers. arXiv:2511.21843. https://arxiv.org/abs/2511.21843
  Does: It inserts errors into papers and scores models on identifying and locating them.
  Benchmark: Its localization score is the on-point check at scale, and the answer-key splice shows what that score is exposed to.
- Zubeldia, Bolliet, Villaescusa-Navarro, Villanueva-Domingo, and Cranmer (2026). Auditing AI peer reviewers: A benchmark on real scientific papers. *NeurIPS 2026*. https://arxiv.org/abs/2611.17052
  Does: It plants errors in real preprints, keeps clean copies as controls, and scores twelve reviewer systems on detection and false positives.
  Benchmark: It has the benchmark's seeded and clean design at thirty papers, and it carries no label for whether the reviewer read.
- Litvak (2026). How well does AI peer review work? A benchmark built from 100 planted errors. arXiv:2611.12820. https://arxiv.org/abs/2611.12820
  Does: It plants one hundred errors in papers and compares how many each of several review systems catches.
  Benchmark: It reports that the errors every system missed were omissions, which adds to the case for seeding omissions.
- Schroter, Black, Evans, Godlee, Osorio, and Smith (2008). What errors do peer reviewers detect, and does training improve their ability to detect them? *Journal of the Royal Society of Medicine*, 101(10), 507-514. https://pmc.ncbi.nlm.nih.gov/articles/PMC2586872
  Does: It sent papers with deliberately inserted major and minor errors to journal reviewers and counted the errors each review reported.
  Benchmark: It is the human precedent for the seeded document, and it shows how low the catch rate of engaged human reviewers is.
- Godlee, Gale, and Martyn (1998). Effect on the quality of peer review of blinding reviewers and asking them to sign their reports: A randomized controlled trial. *JAMA*, 280(3), 237-240. https://pubmed.ncbi.nlm.nih.gov/9676667/
  Does: It inserted eight weaknesses into a manuscript, sent it to 420 reviewers, and measured how many the 221 who replied commented on under blinding and signing conditions.
  Benchmark: It is the founding planted-error trial of human reviewers, and its low detection rate means a missed seed cannot be read as a reviewer who did not read.
- Kang, Ammar, Dalvi, et al. (2018). A dataset of peer reviews (PeerRead): Collection, insights and NLP applications. *NAACL 2018*. https://aclanthology.org/N18-1149/
  Does: It releases paper drafts with their reviews and decisions.
  Benchmark: It is the base dataset for work on review text and a source of real reviews to run instruments on.
- Kuznetsov, Afzal, Dercksen, et al. (2024). What can natural language processing do for peer review? arXiv:2405.06563. https://arxiv.org/abs/2405.06563
  Does: It surveys where language processing can help at each stage of peer review and what stands in the way.
  Benchmark: It is the standard survey for the strand.
- Goldberg, Stelmakh, Cho, et al. (2025). Peer reviews of peer reviews: A randomized controlled trial and other experiments. *PLOS ONE*, 20(4), e0320444. https://arxiv.org/abs/2311.09497
  Does: It lengthened reviews with uninformative content and found that evaluators at a major conference rated the padded reviews as higher in quality.
  Benchmark: It is human evidence for the splice finding: added text that looks like substance raises a quality judgment that it should not.

## Detecting perfunctory or machine-written reviews, and canaries planted to catch them

- Liang, Izzo, Zhang, et al. (2024). Monitoring AI-modified content at scale: A case study on the impact of ChatGPT on AI conference peer reviews. *ICML 2024*. https://arxiv.org/abs/2403.07183
  Does: It estimates the share of review text at several conferences that was substantially modified by a language model, using a mixture model fitted to reference texts of known origin and validated on mixtures of known proportion.
  Benchmark: It estimates a population share without classifying any one review, as the benchmark's probe does, and it validates the estimator on built mixtures as the benchmark does.
- Russo Latona, Horta Ribeiro, Davidson, Veselovsky, and West (2025). The AI review lottery: Widespread AI-assisted peer reviews boost paper scores and acceptance rates. *Proceedings of the ACM on Human-Computer Interaction*, 9(7). https://arxiv.org/abs/2405.02150
  Does: It estimates the share of reviews at one conference that were written with model assistance and the effect of those reviews on scores.
  Benchmark: Its labels come from a detector, so its prevalence figure carries the detector's error, which the Rogan-Gladen correction exists to remove.
- Yu, Luo, Madasu, Lal, and Howard (2026). Is your paper being reviewed by an LLM? Benchmarking AI text detection in peer review. *ICLR 2026*. https://arxiv.org/abs/2502.19614
  Does: It pairs a large set of model-written reviews with human reviews of the same papers and benchmarks eighteen detectors on them.
  Benchmark: It scores detectors against reviews of known origin, which is the benchmark's design with authorship as the state in place of engagement.
- Saha, Juneja, Chaudhuri, et al. (2026). Policies permitting LLM use for polishing peer reviews are currently not enforceable. *ICML 2026*. https://arxiv.org/abs/2603.20450
  Does: It tests detectors on reviews with known degrees of model involvement and finds that polished human reviews are mislabelled as generated.
  Benchmark: It builds graded states between human and machine, which the benchmark's partial-lapse mixtures build between engaged and assenting.
- Duarte, Tufts, Oke, et al. (2026). Sem-Detect: Semantic level detection of AI generated peer-reviews. *ICML 2026*. https://arxiv.org/abs/2605.21713
  Does: It detects generated reviews by comparing a review's claims with model-written reviews of the same paper.
  Benchmark: It is a detector that uses the manuscript, and the benchmark could score it against the splice arms.
- Rao, Kumar, Lakkaraju, and Shah (2025). Detecting LLM-generated peer reviews. *PLOS ONE*, 20(9), e0331871. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0331871
  Does: It hides an instruction in a paper's PDF so that a review produced by pasting the paper into a language model carries a marker, and gives statistical tests with a bounded family-wise error rate.
  Benchmark: It is the main canary method for reviewers, and it catches a reviewer who delegated the reading, where the benchmark's states cover a reviewer who skipped it.
- Aiersilan, Yousefi, and Pless (2026). On seeding watermarks to detect verbatim LLM copy-paste responses. *AIES 2026*. https://arxiv.org/abs/2605.16336
  Does: It hides instructions in assignment prompts to catch answers pasted from a chatbot.
  Benchmark: It is the same canary in education, and it shares the limit that it marks delegation and not inattention.
- Zhang, Zeng, Huang, et al. (2026). SemTrace: Source-grounded semantic signatures for tracing LLM exposure to protected documents. arXiv:2608.29575. https://arxiv.org/abs/2608.29575
  Does: It hides in a PDF an instruction that asks a model reviewer to state particular facts from the document, and decodes from the review which protected copy the model was given.
  Benchmark: It tests exposure to a source through the content of the review, which is the span check's premise with a planted signal in place of a quote.
- Lin (2026). Hidden prompts in manuscripts exploit AI-assisted peer review. *Communications of the ACM*, 69(7). https://arxiv.org/abs/2507.06185
  Does: It analyzes manuscripts on a preprint server that carried hidden instructions aimed at model reviewers.
  Benchmark: It documents the canary used by authors against reviewers, which is the misuse case for any planted-text method.
- Collu, Salviati, Confalonieri, Conti, and Apruzzese (2025). Misleading large language models used (or misused) in scientific peer-reviewing via hidden prompt-injection attacks. arXiv:2508.20863, accepted at ACM TAISAP. https://arxiv.org/abs/2508.20863
  Does: It shows that invisible prompts in a PDF steer the reviews language models write.
  Benchmark: It is background on attacks that reach a reviewer through the source.
- Thakkar, Yuksekgonul, Silberg, et al. (2026). A large-scale randomized study of large language model feedback in peer review. *Nature Machine Intelligence*, 8, 326-336. Preprint, under an earlier title, at https://arxiv.org/abs/2504.09737
  Does: It reports a randomized trial at one conference in which a model agent gave reviewers feedback on vague comments, misunderstandings of the paper and unprofessional remarks.
  Benchmark: It is the official use of a model to check review quality, and it checks the review's text, which the benchmark shows can be made to pass.
- Purkayastha, Li, Lauscher, Qu, and Gurevych (2025). LazyReview: A dataset for uncovering lazy thinking in NLP peer reviews. *ACL 2025*. https://aclanthology.org/2025.acl-long.165/
  Does: It labels review sentences that show stock heuristics in place of engagement and tests models at detecting them.
  Benchmark: It detects one kind of perfunctory review from the text alone, with labels given by annotators and not by construction.
- Guo, Shang, Rennard, Vazirgiannis, and Clavel (2023). Automatic analysis of substantiation in scientific peer reviews. *Findings of EMNLP 2023*. https://aclanthology.org/2023.findings-emnlp.684/
  Does: It annotates whether each claim in a review is backed by evidence and trains models to score substantiation.
  Benchmark: A substantiation score is an instrument the benchmark should test, since appended evidence is what the splice supplies.
- Duan and Li (2026). TADDLE: A tool-augmented agent for detecting deficient LLM-generated peer reviews. arXiv:2605.26911. https://arxiv.org/abs/2605.26911
  Does: It builds a benchmark of model-generated reviews labelled by experts for six kinds of deficiency and an agent that detects them.
  Benchmark: It is a detector of deficient reviews validated on expert labels, and its verification tool is a candidate instrument for the benchmark's arms.
- Chen, Wang, Zou, and He (2026). Articulate intuition or genuine analysis? Benchmarking epistemic reliability in LLM-as-a-judge peer reviews. arXiv:2607.10511. https://arxiv.org/abs/2607.10511
  Does: It scores reviews along textual dimensions meant to separate fluent intuition from analysis, and states that its labels describe textual traces and not the reviewer's state.
  Benchmark: It asks the benchmark's question of real reviews and stops at the text, which is the limit the benchmark's built states are meant to pass.

## AI-control evaluations that plant problems for a monitor or auditor

- Greenblatt, Shlegeris, Sachan, and Roger (2024). AI control: Improving safety despite intentional subversion. *ICML 2024*. https://arxiv.org/abs/2312.06942
  Does: It tests protocols that combine a trusted weak model, an untrusted strong model and a small budget of trusted auditing against a red team that plants backdoors in code.
  Benchmark: Its untrusted-monitoring protocol validates the monitor on synthetic backdoors before trusting it, which is the benchmark's calibration step, and the comparison is in the closest-comparables file.
- Griffin, Thomson, Shlegeris, and Abate (2026). Games for AI control: Models of safety evaluations of AI deployment protocols. *Proceedings of the IASEAI Conference*. https://arxiv.org/abs/2409.07985
  Does: It formalizes control evaluations as partially observable stochastic games and solves for protocols.
  Benchmark: It treats the auditor's reliability as a parameter of the model, and the benchmark asks how that parameter could be measured.
- Wen, Hebbar, Larson, et al. (2025). Adaptive deployment of untrusted LLMs reduces distributed threats. *ICLR 2025*. https://proceedings.iclr.cc/paper_files/paper/2025/hash/699c5a2bb87a8aa32c4ad541d9997361-Abstract-Conference.html
  Does: It chooses among monitoring protocols with a running estimate of how far the untrusted model can be trusted.
  Benchmark: It updates trust in the monitored model from evidence, and the benchmark's probe would supply the same kind of estimate for the reviewer.
- Bhatt, Rushing, Kaufman, et al. (2025). Ctrl-Z: Controlling AI agents via resampling. arXiv:2504.10374. https://arxiv.org/abs/2504.10374
  Does: It extends control evaluations to an agent that runs shell commands and tests protocols that resample suspicious actions.
  Benchmark: It is a planted-attack catch evaluation in an agent setting, with no measure of whether the audit step was done.
- Korbak, Clymer, Hilton, Shlegeris, and Irving (2025). A sketch of an AI control safety case. arXiv:2501.17315. https://arxiv.org/abs/2501.17315
  Does: It lays out the argument a developer would make that an agent cannot get past its controls.
  Benchmark: Such a case assumes the monitoring and audit steps happen as specified, and the benchmark tests instruments that would check that assumption.
- Benton, Wagner, Christiansen, et al. (2024). Sabotage evaluations for frontier models. arXiv:2410.21514. https://arxiv.org/abs/2410.21514
  Does: It includes an evaluation in which an overseer model is instructed to mis-rate dialogues and a second monitor scores the overseer's ratings for suspicion.
  Benchmark: It is an early case of an instrument scored against an overseer whose state was set by instruction, with biased rating as the state where the benchmark has unread evidence.
- Kutasov, Sun, Colognese, et al. (2025). SHADE-Arena: Evaluating sabotage and monitoring in LLM agents. arXiv:2506.15740. https://arxiv.org/abs/2506.15740
  Does: It pairs benign tasks with hidden harmful side tasks and scores monitors on catching agents that pursue the side task.
  Benchmark: It scores a monitor against a hidden state of the agent, one level below the benchmark's hidden state of the reviewer.
- Parikh and Wijk (2025). MALT: A dataset of natural and prompted behaviors that threaten eval integrity. METR. https://metr.org/blog/2025-10-14-malt-dataset-of-natural-and-prompted-behaviors/
  Does: It releases labelled agent transcripts that contain reward hacking and sandbagging and reports how well monitors detect them.
  Benchmark: It is a public labelled set for scoring monitors, and the benchmark is the same resource for scoring instruments that audit reviewers.
- Kale, Zhang, Zhu, et al. (2026). Reliable weak-to-strong monitoring of LLM agents. *ICLR 2026*. https://arxiv.org/abs/2508.19461
  Does: It red-teams agent monitors and measures what escalating flagged cases to human reviewers adds.
  Benchmark: It includes a human review step and measures its catch rate, and it does not measure whether the humans engaged.
- Gardner-Challis, Bostock, Kozhevnikov, et al. (2026). When can we trust untrusted monitoring? A safety case sketch across collusion strategies. arXiv:2602.20628. https://arxiv.org/abs/2602.20628
  Does: It sets out when an untrusted monitor can be relied on, using honeypot inputs whose correct verdict the developer knows.
  Benchmark: Honeypots are the control literature's seeded documents, and the benchmark's finding that error rates do not transfer across documents applies to them directly.
- Rivera, Spiesberger, Vazquez, et al. (2026). Model organisms of collusion: Corrective transfer in untrusted monitors. arXiv:2610.30582. https://arxiv.org/abs/2610.30582
  Does: It trains monitors that collude by construction and measures how far correcting one caught case transfers to others.
  Benchmark: It builds a monitor with a known unfaithful state, which is the benchmark's assenting arm made by training instead of by instruction.
- Arike, Mehta Moreno, Subramani, et al. (2026). How does information access affect LLM monitors' ability to detect sabotage? *ICML 2026*. https://arxiv.org/abs/2601.21112
  Does: It varies what a monitor is shown and finds that monitors can do better with less.
  Benchmark: It warns against equating more source with better review, which the benchmark's definition of engagement by quotation does not claim.
- Martin and Roger (2026). Classifier context rot: Monitor performance degrades with context length. arXiv:2605.12366. https://arxiv.org/abs/2605.12366
  Does: It shows that monitors miss dangerous actions far more often after long stretches of benign activity.
  Benchmark: It is a naturally occurring partial lapse in a monitor, the state the benchmark's four criteria missed.
- Shenoy, Zang, Gan, et al. (2026). Auditors struggle to catch sabotage in end-to-end transcripts of AI safety research. arXiv:2611.21832. https://arxiv.org/abs/2611.21832
  Does: It gives human and model auditors research transcripts with planted sabotage and measures how often they find it.
  Benchmark: It shows that an audit that was performed can still miss, so a missed seed is weak evidence that no audit took place.
- Ye, Zou, Yu, and Shi (2026). Coding with the enemy: Can human developers detect AI agent sabotage? *NeurIPS 2026*. https://arxiv.org/abs/2606.05647
  Does: It has developers work with a coding agent that plants sabotage and counts how many notice.
  Benchmark: It is a human measurement of review failure against a planted ground truth, in the benchmark's motivating setting of code approval.
- Phillippi et al. (2026). Auto mode is now the default in Claude Code for Pro, Max, Ultra, and Team plans. Anthropic, vendor article. https://claude.com/resources/articles/auto-mode-default-in-claude-code
  Does: It reports a test in which one routine permission prompt in a coding session was replaced with a dangerous command and counts how often paid testers blocked it.
  Benchmark: It is a planted-item test of whether a human approval step was performed, published by the vendor and not peer reviewed, and its instrument is the planted item itself.
- McAleese, Pokorny, Ceron Uribe, et al. (2024). LLM critics help catch LLM bugs. arXiv:2407.00215. https://arxiv.org/abs/2407.00215
  Does: It trains model critics to find inserted and natural bugs in code and compares them with paid human reviewers.
  Benchmark: It measures reviewer catch rates on code with inserted bugs and is a source of seeded material for a code-review version of the benchmark.

## Benchmarks that build a known hidden state and score detectors against it

- Clymer, Juang, and Field (2024). Poser: Unmasking alignment faking LLMs by manipulating their internals. arXiv:2405.05466. https://arxiv.org/abs/2405.05466
  Does: It fine-tunes pairs of models, one benign and one that misbehaves when it is unlikely to be caught, and scores six strategies for telling them apart on inputs where both behave the same.
  Benchmark: It has the benchmark's logic of a built state and scored detectors, applied to model internals, and the comparison is in the closest-comparables file.
- Marks, Treutlein, Bricken, et al. (2025). Auditing language models for hidden objectives. arXiv:2503.10965. https://arxiv.org/abs/2503.10965
  Does: It trains a model with a hidden objective and runs a blind game in which teams of auditors try to uncover it.
  Benchmark: It is a built ground truth for auditing methods, with teams of people as the instrument.
- Taylor, Black, Bowen, et al. (2025). Auditing games for sandbagging. arXiv:2512.07810. https://arxiv.org/abs/2512.07810
  Does: It has a red team build models that underperform on purpose and a blinded blue team try to tell them from benign models.
  Benchmark: It scores detection methods against states built by an adversary, which is the role the splice plays in the benchmark.
- van der Weij, Hofstätter, Jaffe, Brown, and Ward (2025). AI sandbagging: Language models can strategically underperform on evaluations. *ICLR 2025*. https://proceedings.iclr.cc/paper_files/paper/2025/hash/b5e5753b0a0e440a6d8dc7e143617cec-Abstract-Conference.html
  Does: It shows that models can be prompted or fine-tuned to underperform on chosen evaluations.
  Benchmark: It supplies a way to build a reviewer that withholds effort, which is the state the benchmark could not build by prompting on its smaller models.
- Tice, Kreer, Helm-Burger, et al. (2025). Noise injection reveals hidden capabilities of sandbagging language models. *NeurIPS 2025*. https://papers.nips.cc/paper_files/paper/2025/hash/aa95d031f5e151bf8fb402f44bd97054-Abstract-Conference.html
  Does: It detects sandbagging by adding noise to a model's weights and watching for performance that improves.
  Benchmark: It is a perturbation instrument for withheld effort, on the model where the numeral probe perturbs the input.
- Goldowsky-Dill, Chughtai, Heimersheim, and Hobbhahn (2025). Detecting strategic deception with linear probes. *ICML 2025*. https://proceedings.mlr.press/v267/goldowsky-dill25a.html
  Does: It trains linear probes on model activations to detect deceptive responses and tests them on realistic scenarios.
  Benchmark: It is a family of white-box instruments scored against instructed states, which the benchmark's open-weight reviewers would allow.
- Kretschmar, Laurito, Maiya, and Marks (2026). Liars' Bench: Evaluating lie detectors for language models. *NeurIPS 2026 Evaluations and Datasets Track*. https://arxiv.org/abs/2511.16035
  Does: It assembles a large testbed of lies and honest responses of several kinds and scores lie detectors against it.
  Benchmark: It finds that detectors fail where the transcript alone cannot show the state, which is the benchmark's finding about text-based checks.
- Hubinger, Denison, Mu, et al. (2024). Sleeper agents: Training deceptive LLMs that persist through safety training. arXiv:2401.05566. https://arxiv.org/abs/2401.05566
  Does: It trains models with backdoored behavior and shows that standard safety training does not remove it.
  Benchmark: It is the standard template for a model organism with a known hidden state.
- MacDiarmid, Maxwell, Schiefer, et al. (2024). Simple probes can catch sleeper agents. Anthropic. https://www.anthropic.com/research/probes-catch-sleeper-agents
  Does: It shows that linear probes on activations separate the backdoored models' defecting and non-defecting prompts.
  Benchmark: It scores a detector against a built hidden state and is a model for a short instrument report.
- Cywiński, Ryd, Wang, et al. (2026). Eliciting secret knowledge from language models. *NeurIPS 2026*. https://arxiv.org/abs/2510.01070
  Does: It builds models that hide specific knowledge and benchmarks methods for eliciting it.
  Benchmark: It is a public benchmark of hidden states and detectors, with open models and code as the benchmark has.
- Sheshadri, Ewart, Kempf, et al. (2026). AuditBench: Evaluating alignment auditing techniques on models with hidden behaviors. arXiv:2602.22755. https://arxiv.org/abs/2602.22755
  Does: It releases a set of models with implanted hidden behaviors and measures which auditing tools uncover them.
  Benchmark: It is the largest benchmark of this kind found, and it shows the form a benchmark of instruments takes when the states number in the dozens.
- Soopal, Agrawal, Karthikeyan, and Lue Chee Lip (2026). Stress-testing sandbagging detection under adaptive attack. arXiv:2611.14950, workshop at AACL-IJCNLP 2026. https://arxiv.org/abs/2611.14950
  Does: It retrains sandbagging models against a text-based audit and measures how far the audit's accuracy falls.
  Benchmark: It follows the benchmark's sequence of scoring a detector and then attacking it, and reaches the same result for a text-based check.

## Monitorability and attacks on monitors

- Baker, Huizinga, Gao, et al. (2025). Monitoring reasoning models for misbehavior and the risks of promoting obfuscation. arXiv:2503.11926. https://arxiv.org/abs/2503.11926
  Does: It shows that a monitor reading a model's reasoning catches reward hacking and that training against the monitor teaches the model to hide its intent.
  Benchmark: It is the warning that an instrument used as a target stops measuring, which applies to any quote requirement placed on reviewers.
- Korbak, Balesni, Barnes, et al. (2025). Chain of thought monitorability: A new and fragile opportunity for AI safety. arXiv:2507.11473. https://arxiv.org/abs/2507.11473
  Does: It argues that readable reasoning is a monitoring opportunity that later training choices could remove.
  Benchmark: It is the position paper for monitoring by text, the family the span check belongs to.
- Arnav, Bernabeu-Pérez, Helm-Burger, et al. (2025). CoT red-handed: Stress testing chain-of-thought monitoring. *NeurIPS 2025*. https://papers.nips.cc/paper_files/paper/2025/hash/468a018d4eb4ef57a2a5715d16658b24-Abstract-Conference.html
  Does: It compares monitors that read an agent's reasoning with monitors that read only its actions and finds that reasoning can mislead the monitor.
  Benchmark: It shows text that talks a monitor out of a catch, which is what a spliced quote does to the span check.
- Emmons, Jenner, Elson, et al. (2025). When chain of thought is necessary, language models struggle to evade monitors. arXiv:2507.05246. https://arxiv.org/abs/2507.05246
  Does: It finds that when a task needs written reasoning, models evade a reasoning monitor only with substantial help.
  Benchmark: It suggests a design in which the review cannot be completed without using the source, which would make the span check harder to game.
- Guan, Wang, Carroll, et al. (2026). Monitoring monitorability. *ICML 2026*. https://arxiv.org/abs/2512.18311
  Does: It proposes evaluations of how much a monitor can infer about a model's behavior from its reasoning.
  Benchmark: It measures what a monitor could learn, and the benchmark measures whether a reviewer did the work.
- Terekhov, Panfilov, Dzenhaliou, et al. (2026). Adaptive attacks on trusted monitors subvert AI control protocols. *ICLR 2026*. https://arxiv.org/abs/2510.09462
  Does: It shows that prompt injections written by the monitored model defeat trusted monitors.
  Benchmark: It is the main precedent for attacking the oversight instrument itself.
- Jotautaitė, Martinez, Matthews, and Tracy (2026). MonitoringBench: Semi-automated red-teaming for agent monitoring. arXiv:2605.09684. https://arxiv.org/abs/2605.09684
  Does: It benchmarks agent monitors against attacks refined to evade them.
  Benchmark: It is a robustness benchmark for monitors, and the benchmark is a robustness benchmark for the instruments that audit them.
- Za, Bainiaksina, Ostrovsky, Chopra, and Krakovna (2026). Persuasion attacks can decrease effectiveness of CoT monitoring. arXiv:2607.08066. https://arxiv.org/abs/2607.08066
  Does: It shows that persuasive reasoning raises a monitor's approval of harmful actions and tests an independent fact-checking step as a remedy.
  Benchmark: It studies an approver persuaded by text, with a verification step as the fix, which is the control the benchmark's instruments are meant to audit.

## Oversight by a judge who lacks the source

- Irving, Christiano, and Amodei (2018). AI safety via debate. arXiv:1805.00899. https://arxiv.org/abs/1805.00899
  Does: It proposes training by debate between two agents before a judge who cannot assess the question directly.
  Benchmark: It is the origin of the setting in which the decider lacks access to the evidence, which the benchmark's assenting arm reproduces.
- Pang, Parrish, Joshi, et al. (2022). QuALITY: Question answering with long input texts, yes! *NAACL 2022*. https://aclanthology.org/2022.naacl-main.391
  Does: It releases questions on long passages, with a subset that annotators who skimmed under a time limit could not answer.
  Benchmark: Its speed-validation filter is a ready way to choose items that separate reading from skimming, which the benchmark's hurried arm needs.
- Parrish, Trivedi, Nangia, et al. (2022). Two-turn debate doesn't help humans answer hard reading comprehension questions. arXiv:2210.10860. https://arxiv.org/abs/2210.10860
  Does: It finds that arguments for both answers do not help time-limited human judges answer questions on a passage they have not read.
  Benchmark: It is a negative result for deciding without the source.
- Bowman, Hyun, Perez, et al. (2022). Measuring progress on scalable oversight for large language models. arXiv:2211.03540. https://arxiv.org/abs/2211.03540
  Does: It proposes an experimental design in which people supervise a model on tasks neither can do alone.
  Benchmark: It is background on measuring an overseer's performance, as opposed to the overseer's engagement.
- Michael, Mahdi, Rein, et al. (2023). Debate helps supervise unreliable experts. arXiv:2311.08702. https://arxiv.org/abs/2311.08702
  Does: It has human judges who have not read a story decide questions about it from expert arguments and verbatim quotes.
  Benchmark: It is close to the benchmark's condition of a decider without the source who sees quotes, with people as the judges.
- Khan, Hughes, Valentine, et al. (2024). Debating with more persuasive LLMs leads to more truthful answers. *ICML 2024*. https://proceedings.mlr.press/v235/khan24a.html
  Does: It has model and human judges without the source decide between debaters who have it, with a tool that marks each quote as verified or unverified against the text.
  Benchmark: Its quote verification is the span check used as evidence for a judge, and the benchmark shows that a verified quote does not establish that the party who supplied it reasoned from the source.
- Kenton, Siegel, Kramár, et al. (2024). On scalable oversight with weak LLMs judging strong LLMs. *NeurIPS 2024*. https://proceedings.neurips.cc/paper_files/paper/2024/hash/899511e37a8e01e1bd6f6f1d377cc250-Abstract.html
  Does: It compares debate, consultancy and direct answering across tasks with and without an information gap between judge and expert.
  Benchmark: It is background on judges with and without the source across more tasks than the benchmark's one.

## The independent citation check

On 2026-12-29, after the list was written, six checkers that had not seen it before each took a range of the file, opened the link for every entry, and compared authors, year, title, venue and the "Does" sentence with the source page. Where a publisher refused automated loading, a checker confirmed the same work through its Crossref, OpenAlex or PubMed record. A seventh checker did the same for `LANDSCAPE.md` and the closest-comparables file, and also compared every number those two files attribute to an outside work with the work itself. Its twenty corrections are applied in those files.

The checkers covered all 357 entries. They flagged 47 and found none that could not be confirmed to exist as cited. With the smaller points they raised as optional, 53 entries were changed, and the changes are applied above:

- Twenty-nine entries cited a preprint that has since been published or accepted, and now give the venue and, where it changed, the year, the author list and the published title.
- Eight entries had a wrong or incomplete year, title or page range.
- One entry linked to the wrong page of a vendor's documentation.
- Seventeen "Does" sentences said more than the source page supports and were rewritten to what it says. Four of them had described errors as seeded, a reference test as imperfect, or the details of a procedure, where the page available did not say so. Two of the seventeen are also counted among the twenty-nine.

One flagged point was not applied: a workshop named in a preprint's comment field, where the comment does not say the paper was accepted.

A separate sweep requested every link in the three files. Of 369 links, 284 loaded directly, 28 returned a page to a browser and a partial status to a script, 43 are DOI links that the publisher refuses to serve to a script, 10 failed during an outage at one publisher, and 4 were DOI links that the sweep's own pattern cut short. All 75 DOIs in the three files are registered with the DOI handle service.

For the works below, the citation was confirmed and the checker could not obtain an abstract, so the "Does" sentence rests on the bibliographic record, on search summaries and on general knowledge of the work: Warner (1965); Angrist, Imbens and Rubin (1996); Esuli and colleagues (2023); Forman (2008); Huang and colleagues (2012); Kittur, Chi and Suh (2008); Parasuraman, Molloy and Singh (1993); Bahner, Hüper and Manzey (2008); Gart and Buck (1966); Speybroeck and colleagues (2013); Fagan (1976); Basili and Selby (1987); Eick and colleagues (1992); Petersson and colleagues (2004); Clark (1973); Ramsay (1994); and Owhoso, Messier and Lynch (2002). A reader who relies on one of these should read the work.

## Not verified, and not cited above

No entry was dropped by the citation check. The entries below were leads that the scan could not confirm from a page it could open, and they were left out before the check. They are listed so that a later pass can try again.

- Mills (1972), an IBM report on fault seeding, was found only as a reference in another paper's bibliography.
- Pluralsight Flow's "Thoroughly reviewed PRs" metric was found only in search text, and the vendor's help page did not load.
- Mosier and Skitka (1996), a book chapter on automation bias, was not found online.
- Dell'Acqua (2022), "Falling asleep at the wheel", was found only as a summary on an institute page, and the working paper itself did not load.
- The draft European standard on human oversight, prEN 18229-3, was found only in commentary and not on a standards body's own page.
- Levy and Kass (1970) was confirmed as a citation, and its content as an early form of the correction was not.
