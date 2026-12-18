#!/usr/bin/env python3
"""Map CFD surface pressures and run CrucibleFEA one-way FSI cases.

Variants V1 and V3 at 30, 50, 70 m/s (load factor 1) plus 2x aero gust at 70 m/s.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AK_ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
CR_ROOT = Path("/Users/ajeet/Projects/Crucible-FEA")
OUT_ROOT = CR_ROOT / "output/gt_wing_study"

VARIANTS = {
    "v1_swept_baseline": {
        "short": "v1",
        "pylon_y": 0.340,
        "msh": CR_ROOT / "cad/gt_wing_v1_swept_baseline_half.msh",
    },
    "v3_wide_stance": {
        "short": "v3",
        "pylon_y": 0.490,
        "msh": CR_ROOT / "cad/gt_wing_v3_wide_stance_half.msh",
    },
}
SPEEDS = (30, 50, 70)


def run(cmd, **kw):
    print("[RUN]", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def run_case(variant: str, speed: int, load_factor: float = 1.0):
    v = VARIANTS[variant]
    cid = f"3d_gt_wing_{variant}_u{speed}"
    proto_dir = AK_ROOT / "output" / f"3d_gt_wing_{variant}_protocolA"
    if (proto_dir / "surface_cp_avg.json").exists():
        surf_json = proto_dir / "surface_cp_avg.json"
    elif (proto_dir / "surface_cp.json").exists():
        surf_json = proto_dir / "surface_cp.json"
    else:
        surf_json = AK_ROOT / "output" / cid / "surface_cp_avg.json"
        if not surf_json.exists():
            surf_json = AK_ROOT / "output" / cid / "surface_cp.json"
    if not surf_json.exists():
        print(f"[SKIP] missing CFD output {surf_json}")
        return None
    suffix = "" if load_factor == 1.0 else f"_{int(load_factor)}x"
    out_dir = OUT_ROOT / f"{v['short']}_u{speed}{suffix}"
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "fsi_loads.csv"
    audit_path = out_dir / "fsi_audit.json"
    summary_path = out_dir / "result_summary.json"
    if not csv_path.exists():
        run(
            [
                sys.executable,
                str(AK_ROOT / "scripts/map_fsi_to_crucible.py"),
                "--surface-json",
                str(surf_json),
                "--msh",
                str(v["msh"]),
                "--out-csv",
                str(csv_path),
                "--out-audit",
                str(audit_path),
                "--speed-mps",
                str(speed),
                "--allow-over-2pct",
            ],
            cwd=AK_ROOT,
        )
    if not summary_path.exists():
        run(
            [
                str(CR_ROOT / "build/FEA_GtWingFSI"),
                str(v["msh"]),
                str(csv_path),
                str(out_dir / "result"),
                str(v["pylon_y"]),
                str(load_factor),
            ],
            cwd=CR_ROOT,
        )
    summary = json.loads(summary_path.read_text())
    summary["variant"] = variant
    summary["speed_mps"] = speed
    summary["load_factor"] = load_factor
    summary["fsi_audit"] = json.loads(audit_path.read_text())
    (out_dir / "result_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(
        f"[OK] {variant} {speed} m/s x{load_factor}: tip={summary['tip_deflection_mm']:.3f} mm, "
        f"mid={summary['midspan_deflection_mm']:.3f} mm, twist={summary['tip_twist_deg']:.3f} deg, "
        f"root_fillet={summary['root_fillet_peak_von_mises_mpa']:.2f} MPa, "
        f"pocket={summary['pocket_corner_peak_von_mises_mpa']:.2f} MPa",
        flush=True,
    )
    return summary


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    for variant in ("v1_swept_baseline", "v3_wide_stance"):
        for speed in SPEEDS:
            run_case(variant, speed, 1.0)
    for variant in ("v1_swept_baseline", "v3_wide_stance"):
        run_case(variant, 70, 2.0)


if __name__ == "__main__":
    main()
