#!/usr/bin/env python3
"""Analytical sanity checks for the GT swan-neck rear wing study."""

import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REF_DIR = ROOT / "analysis/reference"
METRICS = ROOT / "analysis/metrics"

VARIANTS = {
    "v1_swept_baseline": {"short": "V1", "aoa_deg": 8.0, "pylon_y": 0.340},
    "v2_straight_track": {"short": "V2", "aoa_deg": 8.0, "pylon_y": 0.340},
    "v3_wide_stance": {"short": "V3", "aoa_deg": 8.0, "pylon_y": 0.490},
    "v4_high_load_gurney": {"short": "V4", "aoa_deg": 12.0, "pylon_y": 0.340},
}
AR_FIXED = 5.4
E_MAIN = 0.85
E_SENS = (0.70, 0.85, 1.00)


def lifting_line():
    rows = []
    m = (
        json.loads((METRICS / "cfd_metrics.json").read_text())
        if (METRICS / "cfd_metrics.json").exists()
        else {"cases": []}
    )
    for c in m.get("cases", []):
        v = c["variant"]
        aoa = math.radians(VARIANTS[v]["aoa_deg"])
        row = {
            "case_id": c["case_id"],
            "variant": v,
            "speed_mps": c["speed_mps"],
            "CL_cfd": c["CL"],
            "CD_cfd": c["CD"],
            "AR": AR_FIXED,
        }
        for e in E_SENS:
            a = (2.0 * math.pi) / (1.0 + 2.0 / (e * AR_FIXED))
            cl_ll = a * aoa
            cdi = c["CL"] ** 2 / (math.pi * e * AR_FIXED)
            key = f"e{str(e).replace('.', '')}"
            row[f"CL_ll_{key}"] = cl_ll
            row[f"CDi_{key}"] = cdi
            row[f"CDi_over_CD_{key}"] = cdi / max(c["CD"], 1e-9)
        a_main = (2.0 * math.pi) / (1.0 + 2.0 / (E_MAIN * AR_FIXED))
        row["CL_ll_e085"] = a_main * aoa
        row["a_3d_per_rad_e085"] = a_main
        row["implied_effective_alpha_deg"] = math.degrees(c["CL"] / a_main)
        row["CDi_e085"] = c["CL"] ** 2 / (math.pi * E_MAIN * AR_FIXED)
        rows.append(row)
    return rows


def cantilever_checks():
    m = (
        json.loads((METRICS / "cfd_metrics.json").read_text())
        if (METRICS / "cfd_metrics.json").exists()
        else {"cases": []}
    )
    # Geometry per variant from CAD component point clouds
    geom = {}
    for v in VARIANTS:
        d = np.load(REF_DIR / f"{v}_component_points.npz")
        up = d["swan_neck_upright_right"]
        wing = d["wing_main"]
        root = up[(up[:, 2] >= 0.017) & (up[:, 2] <= 0.025)]
        x_root_min = float(root[:, 0].min())
        x_root_max = float(root[:, 0].max())
        root_depth = x_root_max - x_root_min
        y_vals = root[:, 1]
        thickness = float(y_vals.max() - y_vals.min())
        x_root_mid = 0.5 * (x_root_min + x_root_max)
        w = wing[np.abs(wing[:, 1]) < 0.002]
        x_le = float(w[:, 0].min())
        x_te = float(w[:, 0].max())
        le = w[w[:, 0] < x_le + 0.001]
        te = w[w[:, 0] > x_te - 0.001]
        z_le = float(le[:, 2].mean())
        z_te = float(te[:, 2].mean())
        x_qc = x_le + 0.25 * (x_te - x_le)
        z_qc = z_le + (x_qc - x_le) / (x_te - x_le) * (z_te - z_le)
        d_reach = x_qc - x_root_mid
        h_wing = z_qc - 0.014
        I_y = thickness * root_depth**3 / 12.0
        c = 0.5 * root_depth
        geom[v] = {
            "root_x_min_m": x_root_min,
            "root_x_max_m": x_root_max,
            "root_x_mid_m": x_root_mid,
            "root_depth_m": root_depth,
            "blade_thickness_m": thickness,
            "wing_le_x_m": x_le,
            "wing_te_x_m": x_te,
            "wing_le_z_m": z_le,
            "wing_te_z_m": z_te,
            "x_quarter_chord_m": x_qc,
            "z_quarter_chord_m": z_qc,
            "d_reach_m": d_reach,
            "h_wing_m": h_wing,
            "I_y_m4": I_y,
            "c_m": c,
        }
    rows = []
    ref_g = geom["v1_swept_baseline"]
    for c in m.get("cases", []):
        v = c["variant"]
        g = geom[v]
        fz_u = 0.5 * c["downforce_N"]
        fx_u = 0.5 * c["drag_N"]
        M = fz_u * g["d_reach_m"] + fx_u * g["h_wing_m"]
        # Use the reference V1 root blade section for all variants so the hand
        # calculation is a like-for-like cantilever check; V4-specific section
        # stress is reported separately for traceability.
        sigma = M * ref_g["c_m"] / ref_g["I_y_m4"]
        sigma_variant = M * g["c_m"] / g["I_y_m4"]
        rows.append(
            {
                "case_id": c["case_id"],
                "variant": v,
                "speed_mps": c["speed_mps"],
                "upright_downforce_N": fz_u,
                "upright_drag_N": fx_u,
                "d_reach_mm": 1000 * g["d_reach_m"],
                "h_wing_mm": 1000 * g["h_wing_m"],
                "moment_Nm": M,
                "section_I_mm4": g["I_y_m4"] * 1e12,
                "section_depth_mm": 1000 * g["root_depth_m"],
                "blade_thickness_mm": 1000 * g["blade_thickness_m"],
                "c_mm": 1000 * ref_g["c_m"],
                "I_y_mm4": ref_g["I_y_m4"] * 1e12,
                "bending_stress_MPa": sigma / 1e6,
                "variant_section_c_mm": 1000 * g["c_m"],
                "variant_section_I_y_mm4": g["I_y_m4"] * 1e12,
                "variant_section_stress_MPa": sigma_variant / 1e6,
            }
        )
    return geom, rows


def main():
    METRICS.mkdir(parents=True, exist_ok=True)
    ll = lifting_line()
    geom, cant = cantilever_checks()
    out = {
        "lifting_line": {
            "AR": AR_FIXED,
            "a0_per_rad": 2 * math.pi,
            "e_values": list(E_SENS),
            "cases": ll,
        },
        "cantilever_geometry": geom,
        "cantilever_cases": cant,
    }
    (METRICS / "analytical_checks.json").write_text(json.dumps(out, indent=2) + "\n")
    g = geom.get("v1_swept_baseline", {})
    print(
        f"Wrote analytical checks: {len(ll)} lifting-line rows, {len(cant)} cantilever rows"
    )
    if g:
        print(
            f"V1 geometry: d_reach={1000 * g['d_reach_m']:.1f} mm, h_wing={1000 * g['h_wing_m']:.1f} mm, "
            f"root depth={1000 * g['root_depth_m']:.1f} mm, thickness={1000 * g['blade_thickness_m']:.1f} mm"
        )


if __name__ == "__main__":
    main()
