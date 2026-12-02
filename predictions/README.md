# Predictions

From 2026-12-02, every new study's predictions are committed to this folder and pushed before its first trial runs.

Each study gets one file, named for its manifest id, for example `known-states-v4-7b.md`. The file states:

- what the study changes, and the manifest it will run under;
- each prediction, numbered, with the measure, the threshold, and the population it is computed on;
- what result would count against each prediction;
- any analysis decision fixed in advance, such as seeds, exclusions or the order of draws.

Once the first trial runs, the file is not edited. A change made after that point goes in a dated addendum at the end of the file, and the results say which predictions it touched.

Git commit dates are set by whoever commits, so they prove little on their own. The date is fixed in public by the push to GitHub before the run, together with the timestamps in the run's own archives.

The predictions for the studies already in this repository were written before this folder existed and are kept in a design document in a repository that is not public; see Known gaps in the top-level README.
