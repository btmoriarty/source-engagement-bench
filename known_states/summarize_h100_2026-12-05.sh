#!/bin/bash
# Waits for the two 2026-12-05 H100 jobs to clear their locks, then writes one
# summary Brian can read when he is back. Watches lock files rather than its own
# command line, so it cannot match itself and never exits.
set -u

A=/tmp/algol_h100_2026-12-05.pid
B=/tmp/bench_h100_arm_2026-12-05.pid
OUT=/Users/moriarty/code/source-engagement-bench/known_states/H100_RESULTS_2026-12-05.md
ALOG=/Users/moriarty/code/algol/docs/qualification/h100_2026-12-05.log
BLOG=/Users/moriarty/code/source-engagement-bench/known_states/h100_arm_2026-12-05.log

alive() { [ -e "$1" ] && kill -0 "$(cat "$1" 2>/dev/null)" 2>/dev/null; }

# 10 hours of 60-second checks, then write what there is regardless.
for _ in $(seq 1 600); do
  if ! alive "$A" && ! alive "$B"; then break; fi
  sleep 60
done

{
  echo "# H100 runs, 2026-12-05"
  echo
  echo "Written $(date -u +%FT%TZ) by the waiter, after both jobs cleared or ten hours passed."
  echo "Pre-registration for the bench arm is commit 94bce85, made before its first trial."
  echo
  echo "## algol: steering rerun and control ablation"
  echo
  echo '```'
  tail -70 "$ALOG" 2>/dev/null
  echo '```'
  echo
  echo "## bench: known-states v3 arm on attila-qwen, scored against P1 to P4"
  echo
  echo '```'
  tail -70 "$BLOG" 2>/dev/null
  echo '```'
  echo
  echo "## Still owed"
  echo
  echo "- Push both repos. algol was 7 commits behind before today."
  echo "- splice_test.py and score_instruments.py were not extended to this model, so no"
  echo "  splice or instrument score is claimed for it."
  echo "- No model-specific prediction was registered for the new arm, by choice."
} > "$OUT"
