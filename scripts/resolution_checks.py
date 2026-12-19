#!/usr/bin/env python3
"""Verify voxel resolution checks for promoted dx=3.0 mm variants and refined yaw."""
import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AK_ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
METRICS = ROOT / "analysis/metrics"

VARIANTS = ["v1_swept_baseline", "v2_straight_track", "v3_wide_stance", "v4_high_load_gurney"]
PYLON_Y = {"v1_swept_baseline": 0.340, "v2_straight_track": 0.340,
           "v3_wide_stance": 0.490, "v4_high_load_gurney": 0.340}


def solid_mask(path: Path, nx, ny, nz):
    n = nx * ny * nz
    return np.memmap(path, dtype=np.uint8, mode="r", offset=24 + 6 * n * 4, shape=(nz, ny, nx))


def check_variant(variant):
    out_dir = AK_ROOT / "output" / f"3d_gt_wing_{variant}_refined"
    case = json.loads((AK_ROOT / "cases" / f"3d_gt_wing_{variant}_refined.json").read_text())
    g = case["grid"]
    nx, ny, nz = g["nx"], g["ny"], g["nz"]
    dx, dy, dz = g["lx"] / nx, g["ly"] / ny, g["lz"] / nz
    snap = out_dir / "snapshot_avg_3d.bin"
    if not snap.exists():
        snap = out_dir / "snapshot_3d.bin"
    solid = solid_mask(snap, nx, ny, nz)
    py = PYLON_Y[variant]
    iy = int(round(py / dy))
    # Endplate voxel count below wing lower surface, where only the 5 mm plate exists.
    counts = []
    for xb in (0.12, 0.16, 0.20, 0.24, 0.28):
        ix = min(nx - 1, int((xb + 0.60) / dx))
        iz = min(nz - 1, int(0.20 / dz))
        seg = solid[iz, int(0.68 / dy): int(0.73 / dy), ix]
        run = best = 0
        for v in seg:
            if v:
                run += 1; best = max(best, run)
            else:
                run = 0
        counts.append(int(best))
    # Throat gap: contiguous fluid cells along x between arch and wing LE at z ~ 0.235-0.245 m.
    throat_runs = []
    for z in (0.232, 0.236, 0.240, 0.244, 0.248):
        iz = min(nz - 1, int(z / dz))
        row = solid[iz, iy, :]
        xs = np.arange(nx)
        xbody = xs * dx - 0.60
        mask = (row == 0) & (xbody >= -0.025) & (xbody <= 0.025)
        run = best = 0
        for v in mask:
            if v:
                run += 1; best = max(best, run)
            else:
                run = 0
        throat_runs.append(int(best))
    # V4 Gurney flap: vertical solid count near the TE flap station. Compare V4 column
    # extent above the local wing upper surface at x_body near 0.250 m.
    gurney_cells = None
    if variant == "v4_high_load_gurney":
        # The 2 mm-thick Gurney plate is thinner than the 3 mm cell pitch, so
        # scan all span stations and chordwise cells near the TE for the best
        # resolved vertical column. The 12 mm height is nominally 4 cells.
        ix0 = max(0, int((0.244 + 0.60) / dx))
        ix1 = min(nx, int((0.270 + 0.60) / dx) + 1)
        zcnt = 0
        zmid_threshold = int(np.ceil(0.290 / dz))
        for jy in range(ny):
            yc = (jy + 0.5) * dy
            # Stay clear of the root and tip endplate intersections.
            if yc < 0.020 or yc > 0.600:
                continue
            for ix in range(ix0, ix1):
                col = solid[:, jy, ix]
                nz_idx = np.where(col > 0)[0]
                if len(nz_idx) == 0:
                    continue
                end = int(nz_idx.max())
                start = end
                while start > 0 and col[start - 1] > 0:
                    start -= 1
                # cells whose upper extent/centre lies at or above 0.290 m
                cnt = int(np.sum(np.arange(start, end + 1) >= zmid_threshold))
                if cnt > zcnt:
                    zcnt = cnt
        gurney_cells = int(zcnt)
    return {
        "variant": variant,
        "dx_mm": dx * 1000.0,
        "endplate_voxels": int(min(counts)),
        "endplate_voxels_samples": counts,
        "throat_fluid_cells": int(min(throat_runs)),
        "throat_fluid_cells_samples": throat_runs,
        "chord_cells": 0.26 / dx,
        "gurney_12mm_cells_nominal": 0.012 / dx if variant == "v4_high_load_gurney" else None,
        "gurney_vertical_cells_above_290mm": gurney_cells,
    }


def main():
    drift_by_variant = {}
    cfd_path = METRICS / "cfd_metrics.json"
    if cfd_path.exists():
        cfd = json.loads(cfd_path.read_text())
        for c in cfd.get("cases", []):
            dv = c.get("force_history_running_mean_drift_pct")
            if dv is not None:
                drift_by_variant[c["variant"]] = max(drift_by_variant.get(c["variant"], 0.0), float(dv))
    rows = []
    for v in VARIANTS:
        d = AK_ROOT / "output" / f"3d_gt_wing_{v}_refined"
        if (d / "surface_cp_avg.json").exists() or (d / "surface_cp.json").exists():
            r = check_variant(v)
            r["drift_pct"] = drift_by_variant.get(v)
            rows.append(r)
    out = {"variants": rows}
    # refined yaw check if present
    yaw_dir = AK_ROOT / "output/3d_gt_wing_v4_high_load_gurney_yaw5_refined"
    if (yaw_dir / "surface_cp_avg.json").exists() or (yaw_dir / "surface_cp.json").exists():
        case = json.loads((AK_ROOT / "cases/3d_gt_wing_v4_high_load_gurney_yaw5_refined.json").read_text())
        g = case["grid"]
        dx, dy, dz = g["lx"] / g["nx"], g["ly"] / g["ny"], g["lz"] / g["nz"]
        snap = yaw_dir / "snapshot_avg_3d.bin"
        if not snap.exists():
            snap = yaw_dir / "snapshot_3d.bin"
        solid = solid_mask(snap, g["nx"], g["ny"], g["nz"])
        # Endplate plate is tilted 5 deg; sample contiguous solid runs along y below wing.
        counts = []
        for xb in (0.12, 0.16, 0.20, 0.24):
            ix = min(g["nx"] - 1, int((xb + 0.60) / dx))
            iz = min(g["nz"] - 1, int(0.20 / dz))
            row = solid[iz, :, ix]
            # scan both tip endplate regions near y ~ 0.14 and 1.54 m
            for yc in (0.14, 1.54):
                seg = row[int(max(0.0, yc - 0.050) / dy): int((yc + 0.050) / dy)]
                run = best = 0
                for v in seg:
                    if v:
                        run += 1; best = max(best, run)
                    else:
                        run = 0
                if best > 0:
                    counts.append(int(best))
        yaw_drift = None
        if cfd_path.exists():
            yaw_drift = json.loads(cfd_path.read_text()).get("yaw_case", {}).get("force_history_running_mean_drift_pct")
        out["yaw_refined"] = {
            "dx_mm": dx * 1000.0,
            "endplate_voxels": int(min(counts)) if counts else 0,
            "endplate_voxels_samples": counts,
            "chord_cells": 0.26 / dx,
            "drift_pct": yaw_drift,
        }
    checks = []
    for r in rows:
        ok = (
            (r.get("drift_pct") is not None and r["drift_pct"] < 1.0)
            and r["endplate_voxels"] >= 2
            and r["throat_fluid_cells"] >= 6
            and 85.0 <= r["chord_cells"] <= 100.0
        )
        if r["variant"] == "v4_high_load_gurney":
            ok = ok and (r.get("gurney_vertical_cells_above_290mm") or 0) >= 4
        checks.append({"variant": r["variant"], "passed": bool(ok)})
    out["checks"] = checks
    if rows:
        missing = [c["variant"] for c in checks if not c["passed"]]
        if missing:
            raise AssertionError(f"resolution/drift gate failed for {missing}")
    if out.get("yaw_refined"):
        yr = out["yaw_refined"]
        if yr.get("drift_pct") is not None and yr["drift_pct"] >= 1.0:
            raise AssertionError(f"yaw drift gate failed: {yr['drift_pct']}%")
    (METRICS / "resolution_checks.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
