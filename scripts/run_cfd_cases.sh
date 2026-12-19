#!/bin/bash
# Run the promoted dx = 3.0 mm Protocol A refined CFD cases (V1-V4 and V4 5 deg
# full-span yaw), plus the 6.25 mm V1 coarse grid-independence benchmark.
# Usage: bash scripts/run_cfd_cases.sh
set -u
AK_ROOT="/Users/ajeet/Projects/aerodynamics/AK-Vortex"
BIN="$AK_ROOT/target/release/vortex"
mkdir -p "$AK_ROOT/output"
LOG="$AK_ROOT/output/gt_wing_protocolA_run.log"
: > "$LOG"
cd "$AK_ROOT" || exit 1

run_case() {
  local cid="$1" steps="$2" avg_from="$3"
  local out="output/$cid"
  if [ -f "$out/meta.json" ] && [ -f "$out/surface_cp_avg.json" ] && [ -f "$out/snapshot_avg_3d.bin" ]; then
    if grep -q '"steps_completed": '"$steps" "$out/meta.json"; then
      echo "[SKIP] $cid already complete at $steps steps" | tee -a "$LOG"
      return 0
    fi
  fi
  echo "[RUN] $cid steps=$steps avg_from=$avg_from $(date '+%H:%M:%S')" | tee -a "$LOG"
  "$BIN" run "cases/$cid.json" --steps "$steps" --avg-from "$avg_from" --out "$out" >> "$LOG" 2>&1
  local rc=$?
  if [ $rc -ne 0 ]; then
    echo "[FAIL] $cid rc=$rc $(date '+%H:%M:%S')" | tee -a "$LOG"
  else
    echo "[DONE] $cid $(date '+%H:%M:%S')" | tee -a "$LOG"
    grep -E '"diverged"|"steps_completed"|"max_speed"|"residual"|"elapsed_ms"' "$out/meta.json" | tr '\n' ' ' | tee -a "$LOG"
    echo "" | tee -a "$LOG"
  fi
}

# Protocol A refined dx = 3.0 mm: 10,833 steps = 15 chord transits, average final 5 transits.
for variant in v1_swept_baseline v2_straight_track v3_wide_stance v4_high_load_gurney; do
  run_case "3d_gt_wing_${variant}_refined" 10833 7222
done
run_case "3d_gt_wing_v4_high_load_gurney_yaw5_refined" 10833 7222

# Coarse 6.25 mm V1 baseline retained only for Section 7.3 grid-independence audit.
run_case "3d_gt_wing_v1_swept_baseline_protocolA" 5200 3465

echo "[ALL COMPLETE] $(date '+%H:%M:%S')" | tee -a "$LOG"
