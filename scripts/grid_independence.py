#!/usr/bin/env python3
"""Compare baseline 6.25 mm and refined 3.0 mm V1 results and verify resolution checks."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
AK_ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
METRICS = ROOT / "analysis/metrics"
DATA = ROOT / "analysis/data"


def check_geometry(out_dir: Path, case_json: Path):
    case = json.loads(case_json.read_text())
    g = case["grid"]
    dx = g["lx"] / g["nx"]
    dy = g["ly"] / g["ny"]
    dz = g["lz"] / g["nz"]
    snap_path = out_dir / "snapshot_avg_3d.bin"
    if not snap_path.exists():
        snap_path = out_dir / "snapshot_3d.bin"
    with open(snap_path, "rb") as f:
        header = f.read(24)
    nx, ny, nz, step = __import__("struct").unpack_from("<IIIQ", header, 4)
    n = nx * ny * nz
    solid = np.memmap(snap_path, dtype=np.uint8, mode="r", offset=24 + 6 * n * 4,
                      shape=(nz, ny, nx))
    # Endplate thickness in solid voxels: sample below the wing lower surface where
    # only the vertical endplate is present (z ~ 0.20 m, chord stations 0.12..0.28 m).
    counts = []
    for xb in (0.12, 0.16, 0.20, 0.24, 0.28):
        ix = min(nx - 1, int((xb + 0.60) / dx))
        iz = min(nz - 1, int(0.20 / dz))
        ys = solid[iz, :, ix]
        # contiguous solid run near the outer endplate (y around 0.700 m)
        seg = ys[int(0.68 / dy): int(0.73 / dy)]
        run = 0; best = 0
        for v in seg:
            if v:
                run += 1; best = max(best, run)
            else:
                run = 0
        counts.append(best)
    return {
        "dx_mm": dx * 1000.0,
        "chord_cells": 0.26 / dx,
        "throat_cells": 0.0188 / dx,
        "endplate_voxels": int(min(counts)),
        "endplate_voxels_samples": counts,
        "cells": nx * ny * nz,
    }


def main():
    import cfd_study_postprocess as csp

    baseline_dir = AK_ROOT / "output/3d_gt_wing_v1_swept_baseline_protocolA"
    refined_dir = AK_ROOT / "output/3d_gt_wing_v1_swept_baseline_refined"
    refined_case = AK_ROOT / "cases/3d_gt_wing_v1_swept_baseline_refined.json"
    if not (refined_dir / "surface_cp_avg.json").exists() and not (refined_dir / "surface_cp.json").exists():
        print("Refined V1 output missing; cannot build grid independence table")
        return
    clf = csp.ComponentClassifier("v1_swept_baseline")
    base = csp.process_case("v1_swept_baseline", 70, csp.VARIANTS["v1_swept_baseline"],
                            {"v1_swept_baseline": clf}, out_dir=baseline_dir,
                            cid_override="grid_baseline_v1_u70")
    ref = csp.process_case("v1_swept_baseline", 70, csp.VARIANTS["v1_swept_baseline"],
                           {"v1_swept_baseline": clf}, out_dir=refined_dir,
                           cid_override="grid_refined_v1_u70")
    rows = [
        {"label": "baseline 6.25 mm", "dx_mm": 6.25, "chord_cells": 0.26 / 0.00625,
         "cells": base["grid"]["nx"] * base["grid"]["ny"] * base["grid"]["nz"],
         "CL": base["CL"], "CD": base["CD"], "L_over_D": base["L_over_D"],
         "downforce_N": base["downforce_N"], "drag_N": base["drag_N"]},
        {"label": "refined 3.00 mm", "dx_mm": ref["grid"]["lx"] / ref["grid"]["nx"] * 1000.0,
         "chord_cells": 0.26 / (ref["grid"]["lx"] / ref["grid"]["nx"]),
         "cells": ref["grid"]["nx"] * ref["grid"]["ny"] * ref["grid"]["nz"],
         "CL": ref["CL"], "CD": ref["CD"], "L_over_D": ref["L_over_D"],
         "downforce_N": ref["downforce_N"], "drag_N": ref["drag_N"]},
    ]
    # Convention: shift relative to the baseline/coarse solution.
    shifts = {
        "CL": 100.0 * (rows[1]["CL"] - rows[0]["CL"]) / rows[0]["CL"],
        "CD": 100.0 * (rows[1]["CD"] - rows[0]["CD"]) / rows[0]["CD"],
        "LD": 100.0 * (rows[1]["L_over_D"] - rows[0]["L_over_D"]) / rows[0]["L_over_D"],
        "downforce": 100.0 * (rows[1]["downforce_N"] - rows[0]["downforce_N"]) / rows[0]["downforce_N"],
        "convention": "relative to baseline/coarse, (refined - baseline) / baseline * 100",
    }
    geom = check_geometry(refined_dir, refined_case)
    out = {
        "rows": rows,
        "shifts_pct": shifts,
        "geometry_checks": geom,
        "drift_note": (
            f"Protocol A final running-mean drift over the final 5 transits: baseline {base.get('force_history_running_mean_drift_pct', 0):.2f}%, refined {ref.get('force_history_running_mean_drift_pct', 0):.2f}%."
        ),
        "refined_metrics": ref,
    }
    (METRICS / "grid_independence.json").write_text(json.dumps(out, indent=2) + "\n")
    print("Wrote grid independence table")
    print(json.dumps({k: out[k] for k in ("shifts_pct", "geometry_checks", "drift_note")}, indent=1))


if __name__ == "__main__":
    main()
