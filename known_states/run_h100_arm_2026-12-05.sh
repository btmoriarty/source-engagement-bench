#!/bin/bash
# Unattended known-states v3 arm on the H100-served Qwen3.8-27B, 2026-12-05.
# 8 conditions x 96 trials = 768 calls, 16 in parallel as the manifest sets. Pre-registration: commit 94bce85.
set -u

URL=http://10.246.103.60:8000/v1
B=/Users/moriarty/code/source-engagement-bench
LOG="$B/known_states/h100_arm_2026-12-05.log"
LOCK=/tmp/bench_h100_arm_2026-12-05.pid

if [ -e "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then
  echo "already running as PID $(cat "$LOCK")"; exit 3
fi
echo $$ > "$LOCK"
trap 'rm -f "$LOCK"' EXIT

cd "$B" || exit 4
exec >>"$LOG" 2>&1
echo "=== arm start $(date -u +%FT%TZ) ==="

if ! curl -s -o /dev/null -m 10 "$URL/models"; then
  echo "endpoint unreachable; nothing run"; exit 75
fi

uv run --python 3.12 python known_states/run_known_states.py \
  --endpoint "$URL" \
  --manifest known_states/manifest_qwen3_27b_known_states_v3.yaml \
  --out known_states/runs \
  --assenting-rider v2 \
  --responses known_states/runs/known-states-v3-qwen3-27b-responses.jsonl
RC=$?
echo "run exit $RC $(date -u +%FT%TZ)"

if [ "$RC" -eq 0 ]; then
  echo "--- scoring against P1 to P4 ---"
  uv run --no-project --python 3.12 --with numpy==2.5.4 \
    python known_states/analyze_v3.py --model qwen3-27b
  echo "score exit $?"
else
  echo "run did not finish; reported incomplete and not rerun under this manifest id"
fi
echo "=== arm done $(date -u +%FT%TZ) ==="
