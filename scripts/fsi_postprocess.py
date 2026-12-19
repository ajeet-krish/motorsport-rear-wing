#!/usr/bin/env python3
"""Aggregate one-way FSI results for V1 and V3 into metrics JSON/CSV."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CR_ROOT = Path("/Users/ajeet/Projects/Crucible-FEA")
OUT_ROOT = CR_ROOT / "output/gt_wing_study"
METRICS = ROOT / "analysis/metrics"
DATA = ROOT / "analysis/data"

VARIANTS = {
    "v1_swept_baseline": {
        "short": "v1",
        "label": "V1 Swept Baseline",
        "stance_mm": 680.0,
    },
    "v3_wide_stance": {"short": "v3", "label": "V3 Wide Stance", "stance_mm": 980.0},
}
SPEEDS = (30, 50, 70)


def load_summary(short, speed, gust=False):
    suffix = "_2x" if gust else ""
    p = OUT_ROOT / f"{short}_u{speed}{suffix}/result_summary.json"
    if not p.exists():
        return None
    s = json.loads(p.read_text())
    return s


def main():
    METRICS.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    rows = []
    for vkey, vd in VARIANTS.items():
        for speed in SPEEDS:
            for gust in (False, True):
                if gust and speed != 70:
                    continue
                s = load_summary(vd["short"], speed, gust)
                if s is None:
                    continue
                for rk in ("equilibrium_force_relative_residual", "equilibrium_moment_relative_residual"):
                    rv = s.get(rk)
                    if rv is None or abs(float(rv)) >= 1.0e-3:
                        raise AssertionError(
                            f"FSI equilibrium gate failed for {vkey} {speed} m/s gust={gust}: {rk}={rv}"
                        )
                row = {
                    "variant": vkey,
                    "variant_label": vd["label"],
                    "stance_mm": vd["stance_mm"],
                    "speed_mps": speed,
                    "load_factor": 2.0 if gust else 1.0,
                    "midspan_deflection_mm": s["midspan_deflection_mm"],
                    "tip_deflection_mm": s["tip_deflection_mm"],
                    "midspan_twist_deg": s["midspan_twist_deg"],
                    "tip_twist_deg": s["tip_twist_deg"],
                    "root_fillet_peak_mpa": s["root_fillet_peak_von_mises_mpa"],
                    "pocket_corner_peak_mpa": s["pocket_corner_peak_von_mises_mpa"],
                    "al_max_von_mises_mpa": s["al_max_von_mises_mpa"],
                    "al_nominal_von_mises_mpa": s["al_nominal_von_mises_mpa"],
                    "cfrp_max_von_mises_mpa": s["cfrp_max_von_mises_mpa"],
                    "safety_factor_al_global": s["safety_factor_al_global"],
                    "clevis_bolt_shear_force_N": s["clevis_bolt_shear_force_N"],
                    "clevis_bearing_tongue_mpa": s["clevis_bolt_bearing_tongue_mpa"],
                    "clevis_bearing_cheek_mpa": s["clevis_bolt_bearing_cheek_mpa"],
                    "bondline_mean_peel_mpa": s["bondline_mean_peel_mpa"],
                    "bondline_peak_tensile_peel_mpa": s[
                        "bondline_peak_tensile_peel_mpa"
                    ],
                    "bondline_peak_compressive_peel_mpa": s[
                        "bondline_peak_compressive_peel_mpa"
                    ],
                    "bondline_mean_shear_mpa": s["bondline_mean_shear_mpa"],
                    "bondline_peak_shear_mpa": s["bondline_peak_shear_mpa"],
                    "bondline_allowable_shear_mpa": s["bondline_allowable_shear_mpa"],
                    "bondline_allowable_peel_mpa": s["bondline_allowable_peel_mpa"],
                    "mapped_half_aero_fz_N": s["mapped_half_aero_fz_N"],
                    "mapped_half_aero_fx_N": s["mapped_half_aero_fx_N"],
                    "one_way_fsi_valid": s["one_way_fsi_valid"],
                    "equilibrium_force_relative_residual": s.get("equilibrium_force_relative_residual"),
                    "equilibrium_moment_relative_residual": s.get("equilibrium_moment_relative_residual"),
                    "msh_nodes": s["nodes"],
                    "msh_tet10": s["tet10_elements"],
                    "fsi_downforce_map_err_pct": s.get("fsi_audit", {}).get(
                        "downforce_conservation_error_pct"
                    ),
                    "fsi_drag_map_err_pct": s.get("fsi_audit", {}).get(
                        "drag_conservation_error_pct"
                    ),
                }
                rows.append(row)
    # Stiffness gains at 70 m/s and 2x gust
    gains = {}
    for gust in (False, True):
        v1 = next(
            (
                r
                for r in rows
                if r["variant"] == "v1_swept_baseline"
                and r["speed_mps"] == 70
                and r["load_factor"] == (2.0 if gust else 1.0)
            ),
            None,
        )
        v3 = next(
            (
                r
                for r in rows
                if r["variant"] == "v3_wide_stance"
                and r["speed_mps"] == 70
                and r["load_factor"] == (2.0 if gust else 1.0)
            ),
            None,
        )
        if v1 and v3:
            key = "gust_2x_70" if gust else "nominal_70"
            gains[key] = {
                "tip_deflection_reduction_pct": 100.0
                * (1.0 - v3["tip_deflection_mm"] / v1["tip_deflection_mm"]),
                "midspan_deflection_reduction_pct": 100.0
                * (1.0 - v3["midspan_deflection_mm"] / v1["midspan_deflection_mm"]),
                "tip_twist_reduction_pct": 100.0
                * (1.0 - abs(v3["tip_twist_deg"]) / abs(v1["tip_twist_deg"])),
                "root_fillet_stress_reduction_pct": 100.0
                * (1.0 - v3["root_fillet_peak_mpa"] / v1["root_fillet_peak_mpa"]),
                "pocket_corner_stress_reduction_pct": 100.0
                * (1.0 - v3["pocket_corner_peak_mpa"] / v1["pocket_corner_peak_mpa"]),
                "al_global_stress_reduction_pct": 100.0
                * (1.0 - v3["al_max_von_mises_mpa"] / v1["al_max_von_mises_mpa"]),
            }
    out = {"cases": rows, "wide_stance_gains": gains}
    (METRICS / "fsi_metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    if rows:
        with open(DATA / "fsi_metrics.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    print(f"Wrote FSI metrics: {len(rows)} cases")


if __name__ == "__main__":
    main()
