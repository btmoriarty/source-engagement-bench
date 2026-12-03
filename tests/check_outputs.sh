#!/bin/bash
# Rerun every analysis from the archived runs and compare each output with the archived copy.
# No model is needed. Exits non-zero if any output differs. Run from anywhere.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
# The interpreter every analysis runs under. uv pins Python 3.12 and numpy 2.5.4 here;
# set UV to another interpreter that has them to reproduce on a machine without uv,
# for example UV=/path/to/venv/bin/python.
UV="${UV:-uv run --no-project --python 3.12 --with numpy==2.5.4 python}"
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

check "validate 7b" "validation/runs/validate-7b-corrected.txt" $UV validation/validate.py --model 7b

for m in 7b 14b gptoss 32b; do
  check "analyze_v3 $m" "known_states/runs/known-states-v3-$m-analysis.txt" $UV known_states/analyze_v3.py --model "$m"
  check "splice_test $m" "known_states/runs/known-states-v3-$m-splice.txt" $UV known_states/splice_test.py --model "$m"
  check "score_instruments $m" "known_states/runs/known-states-v3-$m-instruments.txt" $UV known_states/score_instruments.py --model "$m"
  check "intervals_v3 $m" "known_states/runs/known-states-v3-$m-intervals.txt" $UV known_states/intervals_v3.py --model "$m"
done

# Provenance, not reproduction: the manifests record the hashes of the settings,
# the trials, the analysis code and the archived outputs. A failure here means
# something moved, and after a deliberate code change the fix is to rerun
# `run_manifest.py write`, not to debug an analysis. Set SKIP_MANIFESTS=1 to
# leave them out.
if [ "${SKIP_MANIFESTS:-0}" != "1" ]; then
  for m in 7b 14b gptoss 32b; do
    if $UV known_states/run_manifest.py check --model "$m" >/dev/null 2>&1; then
      echo "ok    manifest $m"
    else
      echo "MOVED manifest $m (rerun: $UV known_states/run_manifest.py check --model $m)"
      FAIL=1
    fi
  done
fi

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

# validate 32b reads known_states/runs/known-states-v2-32b/, which the block above rebuilds
# (it is not in git), so it runs last.
if [ -d known_states/runs/known-states-v2-32b ]; then
  check "validate 32b" "validation/runs/validate-32b-corrected.txt" $UV validation/validate.py --model 32b
else
  echo "skip  validate 32b (known_states/runs/known-states-v2-32b/ is not built; unset SKIP_32B_V2)"
fi

exit $FAIL
