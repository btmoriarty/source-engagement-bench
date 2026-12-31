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
# criteria_power.py scores with lib/verdicts.py, which needs pandas as well.
# known_states/analyze_32b_v2.sh reads the same variable, and the verify_arms.py and
# sweep.py it runs need scipy.
UV2="${UV2:-uv run --no-project --python 3.12 --with numpy==2.5.4 --with pandas==3.1.1 --with scipy==1.18.1 python}"
# check_prompts.py rebuilds prompts with the runner's own code, which needs pydantic and pyyaml.
UV3="${UV3:-uv run --no-project --python 3.12 --with numpy==2.5.4 --with pydantic==2.14.3 --with pyyaml==6.0.3 python}"
FAIL=0
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

check() {
  # check <label> <archived file> <command...>
  local name="$1" want="$2"
  shift 2
  if "$@" 2>"$TMP/stderr" | diff -q - "$want" >/dev/null; then
    echo "ok    $name"
  else
    echo "DIFF  $name (against $want)"
    # A crash and a changed number both show as DIFF. The command's stderr tells them apart.
    tail -n 20 "$TMP/stderr" | sed 's/^/      /'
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

# The Qwen3.8-27B runs of RESULTS sections 10, 14 and 15: three whose construction did not
# hold, then the two seeds at 8,192 tokens.
for m in qwen3-27b qwen3-27b-t2048 qwen3-27b-t4096 qwen3-27b-t8192 qwen3-27b-t8192-s2; do
  check "analyze_v3 $m" "known_states/runs/known-states-v3-$m-analysis.txt" $UV known_states/analyze_v3.py --model "$m"
done

# RESULTS sections 12, 13 and 16.
check "key_splice" "known_states/runs/key-splice.txt" $UV known_states/key_splice.py
check "probe_lift_estimator" "known_states/runs/probe-lift-estimator.txt" $UV known_states/probe_lift_estimator.py
check "paired_probe" "known_states/runs/paired-probe-temp0.txt" $UV known_states/paired_probe.py

# The sensitivity check of RESULTS section 14: P1 to P4 under three rules for a trial with no decision.
check "no_decision_sensitivity" "known_states/runs/no-decision-sensitivity.txt" $UV known_states/no_decision_sensitivity.py

# Construction, not analysis: every prompt of seven manifests is rebuilt with the runner's code
# and checked for text that only the source contains. No assenting prompt may hold any, and
# every other prompt must. The archived file holds each manifest's output and exit status, with
# a blank line between manifests.
check_prompts_all() {
  local first=1 pair
  for pair in "7b_known_states v1" "32b_known_states_v2_assenting v2" "7b_known_states_v3 v2" \
              "14b_known_states_v3 v2" "32b_known_states_v3 v2" "gptoss_known_states_v3 v2" \
              "32b_known_states v1"; do
    set -- $pair
    [ "$first" = 1 ] || echo
    first=0
    $UV3 known_states/check_prompts.py --manifest "known_states/manifest_$1.yaml" --assenting-rider "$2"
    echo "exit $?"
  done
}
check "check_prompts" "known_states/runs/check-prompts.txt" check_prompts_all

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

# The first 32B run, whose three outputs were regenerated on 2026-12-29. No figure in RESULTS.md
# comes from them. verify_arms.py reports that the construction does not hold on this run and
# exits 1, so its check compares the output and also requires that exit status.
V1_32B=known_states/runs/known-states-v1-32b
verify_v1_32b() {
  $UV2 known_states/verify_arms.py --run "$V1_32B"
  [ $? -eq 1 ]
}
check "32b v1 verify" "$V1_32B/verify.txt" verify_v1_32b
check "32b v1 sweep" "$V1_32B/sweep.txt" $UV2 known_states/sweep.py --run "$V1_32B"
check "32b v1 criteria_sweep" "$V1_32B/criteria_sweep.txt" $UV2 known_states/criteria_sweep.py --run "$V1_32B"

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

# validate 32b, transfer_splits and criteria_power read known_states/runs/known-states-v2-32b/,
# which the block above rebuilds (it is not in git), so they run last. transfer_splits stops
# with an error if a run is missing.
if [ -d known_states/runs/known-states-v2-32b ]; then
  check "validate 32b" "validation/runs/validate-32b-corrected.txt" $UV validation/validate.py --model 32b
  check "transfer_splits" "known_states/runs/transfer-splits.txt" $UV known_states/transfer_splits.py

  # criteria_power scores 2,700 populations at 5,000 bootstrap resamples each, which is several
  # CPU-hours. Each population's seeds depend only on its run, lapse level and index, so by
  # default the suite reruns one population in every cell, 54 rows, and compares them with the
  # same rows of the archived CSV. Set CRITERIA_POWER_POPULATIONS to rerun more per cell. At 50
  # it reruns all 2,700 and compares the table as well. At 0 the check is left out.
  CP="${CRITERIA_POWER_POPULATIONS:-1}"
  if [ "$CP" = "0" ]; then
    echo "skip  criteria_power (CRITERIA_POWER_POPULATIONS=0)"
  else
    if [ "$CP" = "50" ]; then
      check "criteria_power table" "known_states/runs/criteria-power.txt" $UV2 known_states/criteria_power.py --csv "$TMP/criteria-power.csv"
    else
      $UV2 known_states/criteria_power.py --populations "$CP" --csv "$TMP/criteria-power.csv" >/dev/null 2>"$TMP/stderr"
    fi
    awk -F, -v n="$CP" 'NR == 1 || $3 < n' known_states/runs/criteria-power.csv > "$TMP/criteria-power-want.csv"
    if diff -q "$TMP/criteria-power.csv" "$TMP/criteria-power-want.csv" >/dev/null 2>&1; then
      echo "ok    criteria_power rows ($CP of 50 populations per cell)"
    else
      echo "DIFF  criteria_power rows (against known_states/runs/criteria-power.csv)"
      tail -n 20 "$TMP/stderr" | sed 's/^/      /'
      FAIL=1
    fi
  fi
else
  echo "skip  validate 32b (known_states/runs/known-states-v2-32b/ is not built; unset SKIP_32B_V2)"
  echo "skip  transfer_splits and criteria_power (the same directory)"
fi

exit $FAIL
