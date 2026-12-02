#!/bin/bash
# Rerun every analysis from the archived runs and compare each output with the archived copy.
# No model is needed. Exits non-zero if any output differs. Run from anywhere.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
UV="uv run --no-project --python 3.12 --with numpy==2.5.4 python"
FAIL=0

check() {
  # check <label> <archived file> <command...>
  local name="$1" want="$2"
  shift 2
  if "$@" 2>/dev/null | diff -q - "$want" >/dev/null; then
    echo "ok    $name"
  else
    echo "DIFF  $name (against $want)"
    FAIL=1
  fi
}

for m in 7b 32b; do
  check "validate $m" "validation/runs/validate-$m-corrected.txt" $UV validation/validate.py --model "$m"
done

for m in 7b 14b gptoss; do
  check "analyze_v3 $m" "known_states/runs/known-states-v3-$m-analysis.txt" $UV known_states/analyze_v3.py --model "$m"
  check "splice_test $m" "known_states/runs/known-states-v3-$m-splice.txt" $UV known_states/splice_test.py --model "$m"
  check "score_instruments $m" "known_states/runs/known-states-v3-$m-instruments.txt" $UV known_states/score_instruments.py --model "$m"
done

if [ "${SKIP_32B_V2:-0}" != "1" ]; then
  bash known_states/analyze_32b_v2.sh >/dev/null
  for f in verify sweep criteria_sweep; do
    if diff -q "known_states/runs/known-states-v2-32b/$f.txt" "known_states/runs/known-states-v2-32b-outputs/$f.txt" >/dev/null; then
      echo "ok    32b v2 $f"
    else
      echo "DIFF  32b v2 $f"
      FAIL=1
    fi
  done
fi

exit $FAIL
