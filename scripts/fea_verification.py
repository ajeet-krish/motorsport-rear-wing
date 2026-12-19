#!/usr/bin/env python3
"""Collect FEA reaction equilibrium residuals and 3-mesh Tet10 convergence metrics."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CR_ROOT = Path("/Users/ajeet/Projects/Crucible-FEA")
METRICS = ROOT / "analysis/metrics"


def main():
    out = {"equilibrium": [], "mesh_convergence": {}}
    fsi = json.loads((METRICS / "fsi_metrics.json").read_text()) if (METRICS / "fsi_metrics.json").exists() else {"cases": []}
    for r in fsi.get("cases", []):
        out["equilibrium"].append({
            "variant": r["variant"], "speed_mps": r["speed_mps"], "load_factor": r["load_factor"],
            "force_residual": r.get("equilibrium_force_relative_residual"),
            "moment_residual": r.get("equilibrium_moment_relative_residual"),
        })
    levels = ["coarse", "medium", "fine"]
    rows = []
    for lvl in levels:
        p = CR_ROOT / f"output/gt_wing_study/mesh_{lvl}/result_summary.json"
        if not p.exists():
            continue
        s = json.loads(p.read_text())
        rows.append({
            "level": lvl, "nodes": s["nodes"], "tet10": s["tet10_elements"],
            "dofs": s["dofs"],
            "tip_mm": s["tip_deflection_mm"], "mid_mm": s["midspan_deflection_mm"],
            "tip_twist_deg": s["tip_twist_deg"],
            "root_fillet_mpa": s["root_fillet_peak_von_mises_mpa"],
            "pocket_corner_mpa": s["pocket_corner_peak_von_mises_mpa"],
            "global_al_mpa": s["al_max_von_mises_mpa"],
            "equilibrium_force_residual": s.get("equilibrium_force_relative_residual"),
            "equilibrium_moment_residual": s.get("equilibrium_moment_relative_residual"),
        })
    out["mesh_convergence"]["levels"] = rows
    if len(rows) >= 2:
        fine = rows[-1]
        med = rows[-2]
        out["mesh_convergence"]["medium_to_fine_shift_pct"] = {
            "tip": 100.0 * (fine["tip_mm"] - med["tip_mm"]) / med["tip_mm"],
            "root_fillet": 100.0 * (fine["root_fillet_mpa"] - med["root_fillet_mpa"]) / med["root_fillet_mpa"],
            "global_al": 100.0 * (fine["global_al_mpa"] - med["global_al_mpa"]) / med["global_al_mpa"],
            "convention": "relative to medium, (fine - medium) / medium * 100",
        }
        if len(rows) >= 3:
            coarse = rows[0]
            out["mesh_convergence"]["coarse_to_medium_shift_pct"] = {
                "tip": 100.0 * (med["tip_mm"] - coarse["tip_mm"]) / coarse["tip_mm"],
                "root_fillet": 100.0 * (med["root_fillet_mpa"] - coarse["root_fillet_mpa"]) / coarse["root_fillet_mpa"],
                "global_al": 100.0 * (med["global_al_mpa"] - coarse["global_al_mpa"]) / coarse["global_al_mpa"],
                "convention": "relative to coarse, (medium - coarse) / coarse * 100",
            }
    for e in out["equilibrium"]:
        f_res = e.get("force_residual")
        m_res = e.get("moment_residual")
        if f_res is None or m_res is None or abs(f_res) >= 1.0e-3 or abs(m_res) >= 1.0e-3:
            raise AssertionError(
                f"FSI equilibrium residual gate failed for {e['variant']} {e['speed_mps']} m/s x{e['load_factor']}: force={f_res}, moment={m_res}"
            )
    (METRICS / "fea_verification.json").write_text(json.dumps(out, indent=2) + "\n")
    print("Wrote FEA verification metrics")


if __name__ == "__main__":
    main()
