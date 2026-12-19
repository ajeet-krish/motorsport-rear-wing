#!/usr/bin/env python3
"""Map CFD surface pressures and run CrucibleFEA one-way FSI cases.

Promoted workflow: V1 and V3 at 30, 50, 70 m/s (load factor 1) plus 2x aero gust
at 70 m/s from the refined dx = 3.0 mm Protocol A time-averaged fields, plus the
three-mesh Tet10 convergence check on V1 at 70 m/s.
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
MESH_LEVELS = [
    ("coarse", "cad/gt_wing_v1_swept_baseline_half_coarse.msh"),
    ("medium", "cad/gt_wing_v1_swept_baseline_half.msh"),
    ("fine", "cad/gt_wing_v1_swept_baseline_half_fine2.msh"),
]


def run(cmd, **kw):
    print("[RUN]", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def refined_surface_json(variant: str) -> Path:
    refined_dir = AK_ROOT / "output" / f"3d_gt_wing_{variant}_refined"
    proto_dir = AK_ROOT / "output" / f"3d_gt_wing_{variant}_protocolA"
    for d in (refined_dir, proto_dir):
        for name in ("surface_cp_avg.json", "surface_cp.json"):
            p = d / name
            if p.exists():
                return p.resolve()
    fallback = AK_ROOT / "output" / f"3d_gt_wing_{variant}_u70"
    for name in ("surface_cp_avg.json", "surface_cp.json"):
        p = fallback / name
        if p.exists():
            return p.resolve()
    raise FileNotFoundError(f"no CFD surface pressure file for {variant}")


def audit_matches(audit_path: Path, surf_json: Path, speed_mps: float = 70.0) -> bool:
    if not audit_path.exists():
        return False
    try:
        audit = json.loads(audit_path.read_text())
    except Exception:
        return False
    same_source = Path(audit.get("surface_cp_json", "")).resolve() == surf_json.resolve()
    same_speed = abs(float(audit.get("speed_mps", -1.0)) - float(speed_mps)) < 1e-6
    return same_source and same_speed


def map_and_solve(surf_json: Path, msh: Path, out_dir: Path, pylon_y: float, load_factor: float, speed_mps: float):
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "fsi_loads.csv"
    audit_path = out_dir / "fsi_audit.json"
    prefix = out_dir / "result"
    run(
        [
            sys.executable,
            str(AK_ROOT / "scripts/map_fsi_to_crucible.py"),
            "--surface-json",
            str(surf_json),
            "--msh",
            str(msh),
            "--out-csv",
            str(csv_path),
            "--out-audit",
            str(audit_path),
            "--speed-mps",
            str(speed_mps),
            "--allow-over-2pct",
        ],
        cwd=AK_ROOT,
    )
    run(
        [
            str(CR_ROOT / "build/FEA_GtWingFSI"),
            str(msh),
            str(csv_path),
            str(prefix),
            str(pylon_y),
            str(load_factor),
        ],
        cwd=CR_ROOT,
    )


def run_case(variant: str, speed: int, load_factor: float = 1.0):
    v = VARIANTS[variant]
    surf_json = refined_surface_json(variant)
    suffix = "" if load_factor == 1.0 else f"_{int(load_factor)}x"
    out_dir = OUT_ROOT / f"{v['short']}_u{speed}{suffix}"
    audit_path = out_dir / "fsi_audit.json"
    summary_path = out_dir / "result_summary.json"
    if audit_matches(audit_path, surf_json, speed) and summary_path.exists():
        print(f"[SKIP] {variant} {speed} m/s x{load_factor}: already on {surf_json.name} ({audit_path.parent.name})")
    else:
        map_and_solve(surf_json, v["msh"], out_dir, v["pylon_y"], load_factor, speed)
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


def run_mesh_convergence():
    surf_json = refined_surface_json("v1_swept_baseline")
    for level, rel_msh in MESH_LEVELS:
        msh = (CR_ROOT / rel_msh).resolve()
        out_dir = OUT_ROOT / f"mesh_{level}"
        audit_path = out_dir / "fsi_audit.json"
        summary_path = out_dir / "result_summary.json"
        if audit_matches(audit_path, surf_json, 70.0) and summary_path.exists():
            print(f"[SKIP] mesh_{level}: already on {surf_json.name}")
            continue
        map_and_solve(surf_json, msh, out_dir, 0.340, 1.0, 70.0)
        s = json.loads(summary_path.read_text())
        print(
            f"[MESH {level}] nodes={s['nodes']} tet10={s['tet10_elements']} "
            f"tip={s['tip_deflection_mm']:.3f} mm root={s['root_fillet_peak_von_mises_mpa']:.2f} MPa "
            f"al_peak={s['al_max_von_mises_mpa']:.2f} MPa",
            flush=True,
        )


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    for variant in ("v1_swept_baseline", "v3_wide_stance"):
        for speed in SPEEDS:
            run_case(variant, speed, 1.0)
    for variant in ("v1_swept_baseline", "v3_wide_stance"):
        run_case(variant, 70, 2.0)
    run_mesh_convergence()


if __name__ == "__main__":
    main()
