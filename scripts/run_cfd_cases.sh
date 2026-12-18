#!/bin/bash
# Run the GT rear wing CFD speed sweep (12 cases) and V4 full-span yaw case.
# Usage: bash scripts/run_cfd_cases.sh [steps]
set -u
STEPS="${1:-5000}"
AK_ROOT="/Users/ajeet/Projects/aerodynamics/AK-Vortex"
BIN="$AK_ROOT/target/release/vortex"
mkdir -p "$AK_ROOT/output"
LOG="$AK_ROOT/output/gt_wing_study_run.log"
: > "$LOG"
cd "$AK_ROOT" || exit 1

run_case() {
  local cid="$1"
  local out="output/$cid"
  if [ -f "$out/meta.json" ] && [ -f "$out/surface_cp.json" ] && [ -f "$out/snapshot_3d.bin" ]; then
    if grep -q '"steps_completed": '"$STEPS" "$out/meta.json"; then
      echo "[SKIP] $cid already complete at $STEPS steps" | tee -a "$LOG"
      return 0
    fi
  fi
  echo "[RUN] $cid steps=$STEPS $(date '+%H:%M:%S')" | tee -a "$LOG"
  "$BIN" run "cases/$cid.json" --steps "$STEPS" --out "$out" >> "$LOG" 2>&1
  local rc=$?
  if [ $rc -ne 0 ]; then
    echo "[FAIL] $cid rc=$rc $(date '+%H:%M:%S')" | tee -a "$LOG"
  else
    echo "[DONE] $cid $(date '+%H:%M:%S')" | tee -a "$LOG"
    grep -E '"diverged"|"steps_completed"|"max_speed"|"residual"|"elapsed_ms"' "$out/meta.json" | tr '\n' ' ' | tee -a "$LOG"
    echo "" | tee -a "$LOG"
  fi
}

for speed in 70 50 30; do
  for variant in v1_swept_baseline v2_straight_track v3_wide_stance v4_high_load_gurney; do
    run_case "3d_gt_wing_${variant}_u${speed}"
  done
done

if [ -f "cad/gt_wing_v4_high_load_gurney_full_yaw5.stl" ]; then
  run_case "3d_gt_wing_v4_high_load_gurney_yaw5_u50"
else
  echo "[WAIT] yaw STL missing, skipping yaw case" | tee -a "$LOG"
fi
echo "[ALL COMPLETE] $(date '+%H:%M:%S')" | tee -a "$LOG"
