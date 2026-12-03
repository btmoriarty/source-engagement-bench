#!/bin/bash
# Starts the known-states-v3-32b run only when its predictions are on GitHub and ollama is
# free. The predictions rule (predictions/README.md) requires the push before the first trial.
# Usage: run_v3_32b_when_ready.sh [PID of a job using ollama to wait for]
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO" || exit 2
PRED_COMMIT=c84ec39
WAIT_PID="${1:-}"
until git fetch -q origin && git merge-base --is-ancestor "$PRED_COMMIT" origin/main; do
  [ "$SECONDS" -lt 43200 ] || { echo "gave up: predictions not pushed within 12 hours"; exit 1; }
  sleep 60
done
echo "predictions pushed: $(git log -1 --format=%cI origin/main)"
if [ -n "$WAIT_PID" ]; then
  while kill -0 "$WAIT_PID" 2>/dev/null; do
    [ "$SECONDS" -lt 43200 ] || { echo "gave up: job $WAIT_PID still running after 12 hours"; exit 1; }
    sleep 60
  done
fi
echo "starting: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
uv run --python 3.12 python known_states/run_known_states.py \
  --manifest known_states/manifest_32b_known_states_v3.yaml --out known_states/runs \
  --assenting-rider v2 --responses known_states/runs/known-states-v3-32b-responses.jsonl \
  > known_states/runs/known-states-v3-32b.log 2>&1
echo "run exit $?: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
