#!/usr/bin/env python3
"""Insert/refresh the completed analysis results section in README.md."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "analysis/metrics"
START_MARK = "<!-- ANALYSIS_RESULTS_START -->"
END_MARK = "<!-- ANALYSIS_RESULTS_END -->"


def main():
    cfd = json.loads((METRICS / "cfd_metrics.json").read_text())
    fsi = (
        json.loads((METRICS / "fsi_metrics.json").read_text())
        if (METRICS / "fsi_metrics.json").exists()
        else {"cases": [], "wide_stance_gains": {}}
    )
    modal = (
        json.loads((METRICS / "modal_metrics.json").read_text())
        if (METRICS / "modal_metrics.json").exists()
        else {}
    )
    cases = cfd.get("cases", [])
    c70 = {c["variant"]: c for c in cases if abs(c.get("speed_mps", 0) - 70) < 0.1}
    lines = [
        START_MARK,
        "",
        "### 8.1 Completed CFD, One-Way FSI, and Modal Study (Rev B)",
        "",
    ]
    lines.append(
        "Full report: [analysis/REPORT.md](analysis/REPORT.md). Figures: `analysis/figures/`. Metrics: `analysis/metrics/`."
    )
    lines.append("")
    if c70:
        g0 = next(iter(c70.values()))["grid"]
        dx0 = g0["lx"] / g0["nx"] * 1000.0
        cells0 = g0["nx"] * g0["ny"] * g0["nz"]
        lines.append(
            f"- Promoted CFD grid: dx = {dx0:.2f} mm, {g0['nx']} x {g0['ny']} x {g0['nz']} cells ({cells0/1e6:.2f}M cells), Protocol A Re = 200,000, 15 chord transits, final-5-transit time averaging."
        )
        lines.append("")
    if all(
        v in c70
        for v in (
            "v1_swept_baseline",
            "v2_straight_track",
            "v3_wide_stance",
            "v4_high_load_gurney",
        )
    ):
        lines.append(
            "| 70 m/s case | Downforce (N) | Drag (N) | C_L | C_D | L/D | Suction sep. area % | Throat sep. area % |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for v, label in (
            ("v1_swept_baseline", "V1 Swept Baseline"),
            ("v2_straight_track", "V2 Straight Track"),
            ("v3_wide_stance", "V3 Wide Stance"),
            ("v4_high_load_gurney", "V4 High-Load Gurney"),
        ):
            c = c70[v]
            lines.append(
                f"| {label} | {c['downforce_N']:.1f} | {c['drag_N']:.1f} | {c['CL']:.3f} | {c['CD']:.3f} | {c['L_over_D']:.2f} | {100 * c['separation_area_fraction']:.2f} | {100 * c['throat_separation_area_fraction']:.2f} |"
            )
        lines.append("")
    if fsi.get("cases"):
        g = fsi.get("wide_stance_gains", {}).get("nominal_70", {})
        v1 = next(
            (
                r
                for r in fsi["cases"]
                if r["variant"] == "v1_swept_baseline"
                and r["speed_mps"] == 70
                and r["load_factor"] == 1.0
            ),
            None,
        )
        v3 = next(
            (
                r
                for r in fsi["cases"]
                if r["variant"] == "v3_wide_stance"
                and r["speed_mps"] == 70
                and r["load_factor"] == 1.0
            ),
            None,
        )
        if v1 and v3:
            lines.append(
                f"- One-way FSI at 70 m/s (7075-T6 uprights, fixed footplates): V1 mid-span deflection {v1['midspan_deflection_mm']:.3f} mm, tip deflection {v1['tip_deflection_mm']:.3f} mm, mid-span twist {v1['midspan_twist_deg']:.3f} deg, tip twist {v1['tip_twist_deg']:.3f} deg, root fillet peak {v1['root_fillet_peak_mpa']:.2f} MPa, pocket corner peak {v1['pocket_corner_peak_mpa']:.2f} MPa."
            )
            lines.append(
                f"- V3 wide stance at 70 m/s: mid-span deflection {v3['midspan_deflection_mm']:.3f} mm, tip deflection {v3['tip_deflection_mm']:.3f} mm, mid-span twist {v3['midspan_twist_deg']:.3f} deg, tip twist {v3['tip_twist_deg']:.3f} deg, root fillet peak {v3['root_fillet_peak_mpa']:.2f} MPa, pocket corner peak {v3['pocket_corner_peak_mpa']:.2f} MPa."
            )
            if g:
                lines.append(
                    f"- Wide-stance change vs V1: tip deflection {-g['tip_deflection_reduction_pct']:.1f}%, mid-span deflection {-g['midspan_deflection_reduction_pct']:.1f}%, wingtip twist {-g['tip_twist_reduction_pct']:.1f}%, root fillet stress {-g['root_fillet_stress_reduction_pct']:.1f}%, pocket corner stress {-g['pocket_corner_stress_reduction_pct']:.1f}%, global aluminum peak {-g['al_global_stress_reduction_pct']:.1f}% (negative is a reduction)."
                )
        lines.append("")
    if modal:
        parts = []
        for v in ("v1_swept_baseline", "v3_wide_stance"):
            if v in modal:
                parts.append(
                    f"{v.split('_')[0].upper()}: "
                    + ", ".join(
                        f"{m['frequency_hz']:.1f} Hz {m['character']}"
                        for m in modal[v]["modes"]
                    )
                )
        lines.append("- Full-span modal first six modes: " + "; ".join(parts) + ".")
        lines.append("")
    yaw = cfd.get("yaw_case")
    if yaw:
        yaw_suffix = ""
        if yaw.get("grid"):
            ydx = yaw["grid"]["lx"] / yaw["grid"]["nx"] * 1000.0
            res_path = METRICS / "resolution_checks.json"
            vox = None
            if res_path.exists():
                vox = json.loads(res_path.read_text()).get("yaw_refined", {}).get("endplate_voxels")
            if ydx > 3.5:
                yaw_suffix = f" Memory-capped full-span grid dx = {ydx:.2f} mm; 5 mm endplates span {vox} solid voxel(s), below the 2-voxel target and not claimed realistic."
            else:
                yaw_suffix = f" Refined grid dx = {ydx:.2f} mm; 5 mm endplates span {vox} solid voxels."
        lines.append(
            f"- Crosswind yaw case (V4, 50 m/s, 5 deg): downforce {yaw['downforce_N']:.1f} N, drag {yaw['drag_N']:.1f} N, sideforce {yaw['sideforce_N']:.2f} N, suction separation {100 * yaw['separation_area_fraction']:.2f}% (leeward {100 * yaw['separation_area_fraction_plus_y']:.2f}%, windward {100 * yaw['separation_area_fraction_minus_y']:.2f}%)." + yaw_suffix
        )
        lines.append("")
    feaver_path = METRICS / "fea_verification.json"
    if feaver_path.exists():
        eq = json.loads(feaver_path.read_text()).get("equilibrium", [])
        if eq:
            maxf = max((x.get("force_residual") or 0.0) for x in eq)
            maxm = max((x.get("moment_residual") or 0.0) for x in eq)
            lines.append(
                f"- FSI equilibrium gate: {len(eq)} solves, maximum relative force residual {maxf:.2e} and moment residual {maxm:.2e} (gate < 0.1%)."
            )
            lines.append("")
    gi_path = METRICS / "grid_independence.json"
    if gi_path.exists():
        gi = json.loads(gi_path.read_text())
        sh = gi.get("shifts_pct", {})
        gc = gi.get("geometry_checks", {})
        lines.append(
            f"- Grid independence (V1, 70 m/s), relative to baseline ((refined - baseline)/baseline): 6.25 mm vs refined dx = {gc.get('dx_mm', 3.0):.2f} mm; C_L shift {sh.get('CL', 0):.1f}%, C_D shift {sh.get('CD', 0):.1f}%, L/D shift {sh.get('LD', 0):.1f}%; refined mesh resolution: endplate {gc.get('endplate_voxels', 0)} solid voxels, throat {gc.get('throat_cells', 0):.1f} fluid cells, chord {gc.get('chord_cells', 0):.1f} cells."
        )
        lines.append("")
    lines.append(
        "Reproduce: `bash scripts/run_cfd_cases.sh` (promoted dx = 3.00 mm Protocol A cases plus the 6.25 mm V1 benchmark), then `python3 scripts/run_fsi_study.py` and `bash scripts/run_all_analysis.sh` (see analysis/REPORT.md Section 9 for modal and analytical commands)."
    )
    lines.append("")
    lines.append(END_MARK)
    block = "\n".join(lines) + "\n"

    readme = (ROOT / "README.md").read_text()
    if START_MARK in readme and END_MARK in readme:
        readme = re.sub(
            re.escape(START_MARK) + r".*?" + re.escape(END_MARK) + r"\n?",
            block,
            readme,
            flags=re.S,
        )
    else:
        marker = "## References"
        idx = readme.find(marker)
        if idx < 0:
            readme = readme.rstrip() + "\n\n" + block
        else:
            readme = readme[:idx] + block + "\n" + readme[idx:]
    (ROOT / "README.md").write_text(readme)
    print("Updated README.md")


if __name__ == "__main__":
    main()
