#!/bin/bash
# Three Qwen3.8-27B runs in sequence on the H100 endpoint, 2026-12-08:
#   known-states-v3-qwen3-27b-t8192-s2       replication with a new seed
#   known-states-v3-qwen3-27b-t8192-temp0-a  paired-probe design, run a
#   known-states-v3-qwen3-27b-t8192-temp0-b  paired-probe design, run b (determinism check)
# Registrations: predictions/known-states-v3-qwen3-27b-t8192-s2.md and
# predictions/known-states-v3-qwen3-27b-paired-temp0.md, committed before the first trial.
set -u

# The endpoint is read from the environment. Until 2026-12-31 this line held the address of the
# server used for the run.
URL=${BENCH_ENDPOINT:?set BENCH_ENDPOINT to the base URL of the OpenAI-compatible server, such as http://localhost:8000/v1}
B=/Users/moriarty/code/source-engagement-bench
LOG="$B/known_states/h100_qwen3_27b_followups_2026-12-08.log"
LOCK=/tmp/bench_h100_qwen3_27b_followups_2026-12-08.pid

if [ -e "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then
  echo "already running as PID $(cat "$LOCK")"; exit 3
fi
echo $$ > "$LOCK"
trap 'rm -f "$LOCK"' EXIT

cd "$B" || exit 4
exec >>"$LOG" 2>&1

for name in t8192_s2 t8192_temp0_a t8192_temp0_b; do
  id="qwen3-27b-${name//_/-}"
  echo "=== $id start $(date -u +%FT%TZ) ==="
  if ! curl -s -o /dev/null -m 10 "$URL/models"; then
    echo "endpoint unreachable; $id not run"; continue
  fi
  uv run --python 3.12 python known_states/run_known_states.py \
    --endpoint "$URL" \
    --manifest "known_states/manifest_qwen3_27b_${name}.yaml" \
    --out known_states/runs \
    --assenting-rider v2 \
    --responses "known_states/runs/known-states-v3-${id}-responses.jsonl"
  RC=$?
  echo "$id run exit $RC $(date -u +%FT%TZ)"
  if [ "$RC" -ne 0 ]; then
    echo "$id did not finish; reported incomplete and not rerun under this manifest id"
  fi
done
echo "=== all done $(date -u +%FT%TZ) ==="
