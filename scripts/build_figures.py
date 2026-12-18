#!/usr/bin/env python3
"""Build the six requested figure groups (300 dpi PNG)."""

import csv
import json
import math
import struct
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.lines import Line2D
from matplotlib.tri import Triangulation
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AK_ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
CR_ROOT = Path("/Users/ajeet/Projects/Crucible-FEA")
FIG_DIR = ROOT / "analysis/figures"
METRICS = ROOT / "analysis/metrics"
DATA = ROOT / "analysis/data"

VCOL = {
    "v1_swept_baseline": "#1b4965",
    "v2_straight_track": "#2a9d8f",
    "v3_wide_stance": "#457b9d",
    "v4_high_load_gurney": "#d95f02",
}
VLAB = {
    "v1_swept_baseline": "V1 Swept Baseline",
    "v2_straight_track": "V2 Straight Track",
    "v3_wide_stance": "V3 Wide Stance",
    "v4_high_load_gurney": "V4 High-Load Gurney",
}
VSHORT = {
    "v1_swept_baseline": "V1",
    "v2_straight_track": "V2",
    "v3_wide_stance": "V3",
    "v4_high_load_gurney": "V4",
}


def setup_style():
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linewidth": 0.6,
            "legend.fontsize": 8,
            "figure.facecolor": "white",
        }
    )


def load_cfd_metrics():
    return json.loads((METRICS / "cfd_metrics.json").read_text())


def fig1_polar(metrics):
    cases = metrics["cases"]
    fig, ax = plt.subplots(figsize=(7.8, 5.9), dpi=300)
    all_cd = [c["CD"] for c in cases]
    all_cl = [c["CL"] for c in cases]
    cd_max = max(all_cd) * 1.16
    cl_max = max(all_cl) * 1.18
    for ld in (2, 3, 4, 5):
        x = np.linspace(0, min(cd_max, cl_max / ld), 80)
        ax.plot(x, ld * x, ls=(0, (1, 2)), lw=0.8, color="#9ca3af")
        if ld in (4, 5):
            # place labels inside the top and right border
            x_lab = min(cd_max * 0.97, cl_max * 0.96 / ld)
            ax.text(
                x_lab,
                ld * x_lab * 0.96,
                f"L/D = {ld}",
                fontsize=7,
                color="#6b7280",
                ha="right",
                va="top",
            )
    offsets = {
        "v1_swept_baseline": (-54, -28),
        "v2_straight_track": (14, -30),
        "v3_wide_stance": (-20, 24),
        "v4_high_load_gurney": (-78, 12),
    }
    for v in VCOL:
        rows = sorted(
            [c for c in cases if c["variant"] == v], key=lambda r: r["speed_mps"]
        )
        if not rows:
            continue
        cd = [r["CD"] for r in rows]
        cl = [r["CL"] for r in rows]
        ax.plot(cd, cl, "-", color=VCOL[v], lw=1.4, alpha=0.85)
        for r in rows:
            marker = (
                "o" if r["speed_mps"] == 70 else ("s" if r["speed_mps"] == 50 else "^")
            )
            ax.scatter(
                [r["CD"]],
                [r["CL"]],
                color=VCOL[v],
                marker=marker,
                s=38,
                edgecolor="white",
                linewidth=0.6,
                zorder=4,
            )
        # Label the 70 m/s design point, not the 30 m/s point.
        r70 = next((r for r in rows if abs(r["speed_mps"] - 70.0) < 0.1), rows[-1])
        xytext = offsets.get(v, (8, 8))
        ax.annotate(
            f"{VSHORT[v]} (70 m/s, L/D={r70['L_over_D']:.2f})",
            (r70["CD"], r70["CL"]),
            xytext=xytext,
            textcoords="offset points",
            color=VCOL[v],
            fontsize=8,
            fontweight="bold",
            arrowprops=dict(
                arrowstyle="-", color=VCOL[v], lw=0.8, shrinkA=0, shrinkB=2
            ),
        )
    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor="#374151",
            markeredgecolor="white",
            markersize=7,
            label="70 m/s design point",
        ),
        Line2D(
            [0],
            [0],
            marker="s",
            color="none",
            markerfacecolor="#374151",
            markeredgecolor="white",
            markersize=7,
            label="50 m/s",
        ),
        Line2D(
            [0],
            [0],
            marker="^",
            color="none",
            markerfacecolor="#374151",
            markeredgecolor="white",
            markersize=7,
            label="30 m/s",
        ),
    ]
    ax.legend(handles=handles, loc="lower right", frameon=False)
    ax.set_xlim(0, cd_max)
    ax.set_ylim(0, cl_max)
    ax.set_xlabel("Drag coefficient  $C_D = F_x / (q_\\infty S_{ref})$")
    ax.set_ylabel("Downforce coefficient  $C_L = -F_z / (q_\\infty S_{ref})$")
    ax.set_title(
        "Aero Efficiency Polar: $C_L$ vs $C_D$ across Variants and Speeds",
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_aero_efficiency_polar.png", dpi=300)
    plt.close(fig)


def fig2_spanwise():
    path = DATA / "spanwise_load.npz"
    if not path.exists():
        return
    d = np.load(path)
    y = d["y_m"] * 1000.0
    fig, ax = plt.subplots(figsize=(8.8, 4.7), dpi=300)
    for v in ("v1_swept_baseline", "v2_straight_track", "v4_high_load_gurney"):
        if v not in d:
            continue
        fz_key = f"{v}_Fz_mainplane_total_N"
        fz_tot = float(np.ravel(d[fz_key])[0]) if fz_key in d else np.nan
        ax.plot(
            y,
            d[v],
            color=VCOL[v],
            lw=1.7,
            label=f"{VLAB[v]} (integrated Fz = {fz_tot:.1f} N)",
        )
    for yc in (-340, 340):
        ax.axvspan(yc - 27, yc + 27, color="#d1d5db", alpha=0.35, lw=0)
        ax.axvline(yc, color="#6b7280", lw=0.7, ls=(0, (3, 3)))
    ymax = ax.get_ylim()[1]
    ax.text(
        365,
        ymax * 0.93,
        "swan-neck upright station\nY = +/-340 mm",
        fontsize=7.5,
        color="#4b5563",
        ha="left",
        va="top",
    )
    ax.set_xlim(-700, 700)
    ax.set_xlabel("Spanwise station Y (mm)")
    ax.set_ylabel("Sectional downforce  $dF_z/dy$ (N/m)")
    ax.set_title(
        "Spanwise Downforce Distribution at 70 m/s (V1, V2, V4)", fontweight="bold"
    )
    ax.legend(loc="lower center", ncol=1, frameon=False, fontsize=7.4)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_spanwise_load_distribution.png", dpi=300)
    plt.close(fig)


def fig3_cp():
    path = DATA / "chordwise_cp.json"
    if not path.exists():
        return
    d = json.loads(path.read_text())
    fig, axes = plt.subplots(
        1,
        3,
        figsize=(14.6, 4.9),
        dpi=300,
        gridspec_kw={"width_ratios": [1.0, 1.0, 0.72]},
    )
    panels = [
        ("midspan_y0", "Mid-span Y = 0", (-0.02, 1.06)),
        ("upright_station", "Under upright Y = 340 mm", (-0.02, 1.06)),
    ]
    for ax, (station_key, title, xlim) in zip(axes[:2], panels):
        for v in ("v1_swept_baseline", "v2_straight_track", "v4_high_load_gurney"):
            st = d.get(station_key, {}).get(v, {})
            if not st:
                continue
            lo = st["lower_suction"]
            up = st["upper"]
            if lo["x_over_c"]:
                ax.plot(
                    lo["x_over_c"],
                    lo["cp"],
                    "-",
                    color=VCOL[v],
                    lw=1.7,
                    label=f"{VSHORT[v]} lower (suction)",
                )
            if up["x_over_c"]:
                ax.plot(
                    up["x_over_c"],
                    up["cp"],
                    ls=(0, (3, 2)),
                    color=VCOL[v],
                    lw=1.1,
                    alpha=0.85,
                    label=f"{VSHORT[v]} upper (pressure)",
                )
        ax.set_xlabel("Chord fraction  x/c")
        ax.set_title(title, fontweight="bold")
        ax.set_xlim(*xlim)
        ax.set_ylim(1.2, -2.2)  # aero convention: negative Cp upward
    axes[0].set_ylabel("Pressure coefficient  $C_p$ (negative suction upward)")
    # Third panel: trailing-edge / Gurney recovery zoom, same Cp orientation.
    ax = axes[2]
    for v in ("v1_swept_baseline", "v4_high_load_gurney"):
        for key, ls, lab in (
            ("lower_suction", "-", "lower"),
            ("upper", (0, (3, 2)), "upper"),
        ):
            st = d.get("midspan_y0", {}).get(v, {})
            arr = st.get(key, {}) if st else {}
            if arr.get("x_over_c"):
                xc = np.array(arr["x_over_c"])
                cpv = np.array(arr["cp"])
                m = xc >= 0.78
                ax.plot(
                    xc[m],
                    cpv[m],
                    ls=ls,
                    color=VCOL[v],
                    lw=1.3,
                    label=f"{VSHORT[v]} {lab}",
                )
    ax.set_xlim(0.78, 1.06)
    ax.set_ylim(1.2, -2.2)
    ax.set_xlabel("Chord fraction  x/c")
    ax.set_title("TE / Gurney recovery (same Cp axis)", fontweight="bold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=3,
        fontsize=7.0,
        frameon=False,
        bbox_to_anchor=(0.5, -0.01),
    )
    fig.suptitle(
        "Chordwise Surface Pressure Coefficient at 70 m/s", fontweight="bold", y=0.98
    )
    fig.tight_layout(rect=[0, 0.11, 1, 0.95])
    fig.savefig(FIG_DIR / "fig3_chordwise_cp_curves.png", dpi=300)
    plt.close(fig)


def load_fsi_summary(vshort, speed, gust=False):
    suffix = "_2x" if gust else ""
    p = CR_ROOT / f"output/gt_wing_study/{vshort}_u{speed}{suffix}/result_summary.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def fig4_stiffness():
    speeds = [30, 50, 70]
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), dpi=300)
    max_y = 0.0
    for vkey, vshort, marker in [
        ("v1_swept_baseline", "v1", "o"),
        ("v3_wide_stance", "v3", "s"),
    ]:
        mids, tips, twists = [], [], []
        for sp in speeds:
            s = load_fsi_summary(vshort, sp)
            if s is None:
                mids.append(np.nan)
                tips.append(np.nan)
                twists.append(np.nan)
            else:
                mids.append(s["midspan_deflection_mm"])
                tips.append(s["tip_deflection_mm"])
                twists.append(abs(s["tip_twist_deg"]))
        sg = load_fsi_summary(vshort, 70, gust=True)
        label = VLAB[vkey]
        axes[0].plot(
            speeds,
            mids,
            marker=marker,
            color=VCOL[vkey],
            lw=1.6,
            label=f"{label} mid-span",
            markersize=5,
        )
        axes[0].plot(
            speeds,
            tips,
            marker=marker,
            color=VCOL[vkey],
            lw=1.0,
            ls=(0, (4, 2)),
            alpha=0.8,
            label=f"{label} wingtip",
            markersize=5,
        )
        axes[1].plot(
            speeds,
            twists,
            marker=marker,
            color=VCOL[vkey],
            lw=1.6,
            label=label,
            markersize=5,
        )
        if sg:
            gm = sg["midspan_deflection_mm"]
            gt = sg["tip_deflection_mm"]
            gtw = abs(sg["tip_twist_deg"])
            max_y = max(max_y, gm, gt)
            axes[0].scatter(
                [70],
                [gm],
                facecolors="none",
                edgecolors=VCOL[vkey],
                s=64,
                marker=marker,
                lw=1.4,
                zorder=5,
            )
            axes[0].scatter(
                [70],
                [gt],
                facecolors="none",
                edgecolors=VCOL[vkey],
                s=64,
                marker=marker,
                lw=1.4,
                zorder=5,
            )
            axes[0].annotate(
                f"{VSHORT[vkey]} gust mid {gm:.2f}",
                (70, gm),
                xytext=(-70, 10 if vkey == "v1_swept_baseline" else -14),
                textcoords="offset points",
                fontsize=6.6,
                color=VCOL[vkey],
            )
            axes[0].annotate(
                f"{VSHORT[vkey]} gust tip {gt:.2f}",
                (70, gt),
                xytext=(-74, 4 if vkey == "v3_wide_stance" else -12),
                textcoords="offset points",
                fontsize=6.6,
                color=VCOL[vkey],
            )
            axes[1].scatter(
                [70],
                [gtw],
                facecolors="none",
                edgecolors=VCOL[vkey],
                s=64,
                marker=marker,
                lw=1.4,
                zorder=5,
            )
            axes[1].annotate(
                f"{VSHORT[vkey]} gust {gtw:.3f}",
                (70, gtw),
                xytext=(-64, 8),
                textcoords="offset points",
                fontsize=6.6,
                color=VCOL[vkey],
            )
    max_y = max(max_y, 1.0)
    axes[0].set_ylim(0, 1.15 * max_y)
    axes[0].set_xlim(25, 78)
    axes[0].set_xlabel("Vehicle speed (m/s)")
    axes[0].set_ylabel("Vertical deflection (mm)")
    axes[0].set_title(
        "Bending Stiffness: Mid-span and Wingtip Deflection", fontweight="bold"
    )
    axes[0].set_xticks(speeds)
    axes[1].set_xlabel("Vehicle speed (m/s)")
    axes[1].set_ylabel("|Aeroelastic twist at wingtip| (deg)")
    axes[1].set_title(
        "Aeroelastic Twist vs Speed (open symbols = 2x gust)", fontweight="bold"
    )
    axes[1].set_xticks(speeds)
    axes[1].set_xlim(25, 78)
    axes[1].set_ylim(
        0.035,
        1.18
        * max(
            [
                abs(load_fsi_summary("v1", 70, True)["tip_twist_deg"])
                if load_fsi_summary("v1", 70, True)
                else 0.16,
                abs(load_fsi_summary("v3", 70, True)["tip_twist_deg"])
                if load_fsi_summary("v3", 70, True)
                else 0.16,
            ]
        ),
    )
    axes[0].legend(fontsize=6.5, frameon=False, loc="upper left")
    axes[1].legend(fontsize=7, frameon=False, loc="upper left")
    fig.suptitle(
        "Structural Stiffness Comparison: V1 (680 mm stance) vs V3 (980 mm stance)",
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(FIG_DIR / "fig4_structural_stiffness.png", dpi=300)
    plt.close(fig)


def open_snapshot(path: Path):
    data = np.memmap(path, dtype="<f4", mode="r", offset=24)
    with open(path, "rb") as f:
        header = f.read(24)
    nx, ny, nz, step = struct.unpack_from("<IIIQ", header, 4)
    n = nx * ny * nz
    fields = data[: 6 * n].reshape(6, nz, ny, nx)
    return {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "u": fields[0],
        "v": fields[1],
        "w": fields[2],
        "speed": fields[3],
        "pressure": fields[5],
    }


def find_case_metrics(metrics, variant, speed=70):
    return next(
        (
            c
            for c in metrics["cases"]
            if c["variant"] == variant and abs(c["speed_mps"] - speed) < 0.1
        ),
        None,
    )


def field_source_paths(case):
    src = AK_ROOT / "output" / case["case_id"]
    if not src.exists() and case.get("source_output_dir"):
        src = Path(case["source_output_dir"])
    snap = src / "snapshot_avg_3d.bin"
    if not snap.exists():
        snap = src / "snapshot_3d.bin"
    return src, snap


def fig5a_cfd_fields(metrics):
    proc_v1 = DATA / "processed/3d_gt_wing_v1_swept_baseline_u70.npz"
    proc_v4 = DATA / "processed/3d_gt_wing_v4_high_load_gurney_u70.npz"
    if not proc_v1.exists() or not proc_v4.exists():
        return
    fig = plt.figure(figsize=(12.6, 12.8), dpi=300, constrained_layout=True)
    outer = fig.add_gridspec(3, 2, height_ratios=[0.9, 1.0, 1.0])
    ax_cp1 = fig.add_subplot(outer[0, 0])
    ax_cp4 = fig.add_subplot(outer[0, 1])
    ax_vel = fig.add_subplot(outer[1, 0])
    ax_vort = fig.add_subplot(outer[1, 1])
    ax_tip = fig.add_subplot(outer[2, :])
    for ax, (npz_path, title) in zip(
        [ax_cp1, ax_cp4],
        [
            (proc_v1, "V1 suction underside Cp @ 70 m/s"),
            (proc_v4, "V4 suction underside Cp @ 70 m/s"),
        ],
    ):
        d = np.load(npz_path, allow_pickle=True)
        pts = d["pts_body"]
        nrm = d["nrm_tunnel"]
        cp = d["cp"]
        comp = d["comp"]
        mask = ((comp == "wing_main") | (comp == "gurney")) & (nrm[:, 2] < -0.2)
        # Horizontal span Y, vertical chordwise X for a wide planform panel.
        xp = np.concatenate([pts[mask, 1], -pts[mask, 1]]) * 1000
        yp = np.concatenate([pts[mask, 0], pts[mask, 0]]) * 1000
        c = np.concatenate([cp[mask], cp[mask]])
        sc = ax.scatter(
            xp, yp, c=c, cmap="RdBu_r", vmin=-1.8, vmax=1.8, s=3, rasterized=True
        )
        ax.set_title(title, fontsize=9.5, fontweight="bold", pad=10)
        ax.set_xlabel("y (mm)")
        ax.set_ylabel("x (mm)")
        ax.set_aspect("auto")
        ax.set_xlim(-720, 720)
        ax.set_ylim(-20, 300)
        cb = fig.colorbar(sc, ax=ax, shrink=0.82, pad=0.025, fraction=0.045)
        cb.set_label("$C_p$", fontsize=7.5)
        cb.ax.tick_params(labelsize=6.5)
    c_v2 = find_case_metrics(metrics, "v2_straight_track", 70)
    c_v1 = find_case_metrics(metrics, "v1_swept_baseline", 70)
    if c_v2 is None or c_v1 is None:
        plt.close(fig)
        return
    src2, snap2_path = field_source_paths(c_v2)
    snap2 = open_snapshot(snap2_path)
    nx, ny, nz = snap2["nx"], snap2["ny"], snap2["nz"]
    dx, dy, dz = (
        c_v2["grid"]["lx"] / nx,
        c_v2["grid"]["ly"] / ny,
        c_v2["grid"]["lz"] / nz,
    )
    u_lat = c_v2["u_inflow_lat"]
    chord_cells = 0.26 / dx
    iy = int(round(0.340 / dy))
    ix0, ix1 = int(0.34 / dx), int(0.82 / dx)
    iz0, iz1 = int(0.14 / dz), int(0.36 / dz)
    x_cad = (np.arange(ix0, ix1) * dx) - 0.60
    z_cad = np.arange(iz0, iz1) * dz
    u = snap2["u"][iz0:iz1, iy, ix0:ix1] / u_lat
    w = snap2["w"][iz0:iz1, iy, ix0:ix1] / u_lat
    spd = np.sqrt(u * u + w * w)
    extent = [x_cad[0] * 1000, x_cad[-1] * 1000, z_cad[0] * 1000, z_cad[-1] * 1000]
    im = ax_vel.imshow(
        spd,
        origin="lower",
        extent=extent,
        cmap="turbo",
        vmin=0.0,
        vmax=1.8,
        aspect="auto",
    )
    ax_vel.set_title(
        "V2 throat velocity |V|/U_inf (time-averaged, Y = 340 mm)",
        fontsize=9.5,
        fontweight="bold",
        pad=10,
    )
    ax_vel.set_xlabel("x (mm)")
    ax_vel.set_ylabel("z (mm)")
    cb = fig.colorbar(im, ax=ax_vel, shrink=0.85, pad=0.025, fraction=0.045)
    cb.set_label("|V| / U_inf", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    du_dz = np.gradient(u, dz, axis=0)
    dw_dx = np.gradient(w, dx, axis=1)
    vort_dimless = (du_dz - dw_dx) * chord_cells
    from scipy.ndimage import gaussian_filter

    vort_dimless = gaussian_filter(vort_dimless, sigma=1.2 if dx > 0.0035 else 0.8)
    maxv = max(1.0, float(np.nanpercentile(np.abs(vort_dimless), 98.0)))
    im = ax_vort.imshow(
        vort_dimless,
        origin="lower",
        extent=extent,
        cmap="RdBu_r",
        vmin=-maxv,
        vmax=maxv,
        aspect="auto",
    )
    ax_vort.set_title(
        "V2 throat dimensionless vorticity omega_y*c/U_inf (time-averaged)",
        fontsize=9.5,
        fontweight="bold",
        pad=10,
    )
    ax_vort.set_xlabel("x (mm)")
    ax_vort.set_ylabel("z (mm)")
    cb = fig.colorbar(im, ax=ax_vort, shrink=0.85, pad=0.025, fraction=0.045)
    cb.set_label("omega_y * c / U_inf", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    # Trailing-edge tip vortex from averaged velocity; use refined V1 if present.
    ref_dir = AK_ROOT / "output/3d_gt_wing_v1_swept_baseline_refined"
    if (ref_dir / "snapshot_avg_3d.bin").exists():
        src1 = ref_dir
        snap1_path = ref_dir / "snapshot_avg_3d.bin"
        c1_case = json.loads(
            (AK_ROOT / "cases/3d_gt_wing_v1_swept_baseline_refined.json").read_text()
        )
        grid1 = c1_case["grid"]
        surf1 = json.loads((ref_dir / "surface_cp_avg.json").read_text())
        u_lat1 = math.sqrt(max(2.0 * float(surf1["q_inf"]), 1e-12))
    else:
        src1, snap1_path = field_source_paths(c_v1)
        grid1 = c_v1["grid"]
        u_lat1 = c_v1["u_inflow_lat"]
    snap1 = open_snapshot(snap1_path)
    nx1, ny1, nz1 = snap1["nx"], snap1["ny"], snap1["nz"]
    dx1, dy1, dz1 = grid1["lx"] / nx1, grid1["ly"] / ny1, grid1["lz"] / nz1
    chord_cells1 = 0.26 / dx1
    ix = min(nx1 - 2, int(round((0.255 + 0.60 + 0.090) / dx1)))
    iy0, iy1 = int(0.48 / dy1), min(ny1, int(0.86 / dy1))
    iz0, iz1 = int(0.10 / dz1), min(nz1, int(0.40 / dz1))
    y_cad = (np.arange(iy0, iy1) + 0.5) * dy1
    z_cad2 = np.arange(iz0, iz1) * dz1
    v = snap1["v"][iz0:iz1, iy0:iy1, ix] / u_lat1
    w2 = snap1["w"][iz0:iz1, iy0:iy1, ix] / u_lat1
    vort_x = (np.gradient(w2, dy1, axis=1) - np.gradient(v, dz1, axis=0)) * chord_cells1
    from scipy.ndimage import gaussian_filter

    vort_x = gaussian_filter(vort_x, sigma=4.5 if dx1 <= 0.0035 else 1.4)
    extent2 = [y_cad[0] * 1000, y_cad[-1] * 1000, z_cad2[0] * 1000, z_cad2[-1] * 1000]
    maxvx = max(1.0, float(np.nanpercentile(np.abs(vort_x), 92.0)))
    im = ax_tip.imshow(
        vort_x,
        origin="lower",
        extent=extent2,
        cmap="RdBu_r",
        vmin=-maxvx,
        vmax=maxvx,
        aspect="auto",
    )
    src_tag = "refined dx=3.0 mm" if dx1 <= 0.0035 else "baseline dx=6.25 mm"
    ax_tip.set_title(
        f"V1 trailing-edge tip vortex omega_x*c/U_inf (time-averaged, YZ slice, {src_tag})",
        fontsize=9.5,
        fontweight="bold",
        pad=10,
    )
    ax_tip.set_xlabel("y (mm)")
    ax_tip.set_ylabel("z (mm)")
    cb = fig.colorbar(im, ax=ax_tip, shrink=0.85, pad=0.02, fraction=0.04)
    cb.set_label("omega_x * c / U_inf", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    fig.suptitle(
        "CFD Field Contours: Suction Cp, Swan-Neck Throat Flow, Tip Vortex (time-averaged)",
        fontweight="bold",
        fontsize=11.5,
    )
    fig.savefig(FIG_DIR / "fig5a_cfd_fields.png", dpi=300)
    plt.close(fig)


def _stress_tri_panel(ax, csv_path, pylon_y, vmax, title):
    from matplotlib.path import Path as MplPath

    xs, zs, vms = [], [], []
    with open(csv_path) as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            if row["material"] != "al":
                continue
            yy = float(row["y"])
            if abs(yy - pylon_y) > 0.008:
                continue
            xs.append(float(row["x"]) * 1000)
            zs.append(float(row["z"]) * 1000)
            vms.append(float(row["von_mises"]) / 1e6)
    xs = np.array(xs)
    zs = np.array(zs)
    vms = np.array(vms)
    # Deduplicate projected centroids onto a 0.8 mm grid, keeping max stress.
    key = {}
    for xval, zval, vm in zip(xs, zs, vms):
        k = (round(xval / 0.8) * 0.8, round(zval / 0.8) * 0.8)
        key[k] = max(vm, key.get(k, -1.0))
    gx = np.array([k[0] for k in key])
    gz = np.array([k[1] for k in key])
    gv = np.array([key[k] for k in key])
    tri = Triangulation(gx, gz)
    tr = tri.triangles
    tc = np.column_stack([gx[tr].mean(axis=1), gz[tr].mean(axis=1)])
    # Mask by the upright side-profile polygon (outer loop minus the two pockets).
    geom = json.loads((ROOT / "scripts/drawing_geometry.json").read_text())
    loops = geom["upright_side"]
    outer = MplPath(np.array(loops[0]["pts"]))
    pockets = [MplPath(np.array(l["pts"])) for l in loops[1:3]]
    inside = outer.contains_points(tc)
    for pk in pockets:
        inside &= ~pk.contains_points(tc)
    tri.set_mask(~inside)
    tpc = ax.tripcolor(tri, gv, shading="gouraud", cmap="turbo", vmin=0.0, vmax=vmax)
    ax.set_title(title, fontsize=9, fontweight="bold", pad=8)
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("z (mm)")
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-200, 160)
    ax.set_ylim(-5, 305)
    return tpc


def fig5b_fsi_upright_stress():
    fig, axes = plt.subplots(
        1, 2, figsize=(10.6, 5.8), dpi=300, constrained_layout=True
    )
    entries = [
        (
            axes[0],
            "v1_u70",
            0.340,
            "V1 upright von Mises @ 70 m/s\n(XZ slice, pylon Y = 340 mm)",
        ),
        (
            axes[1],
            "v3_u70",
            0.490,
            "V3 upright von Mises @ 70 m/s\n(XZ slice, pylon Y = 490 mm)",
        ),
    ]
    global_max = 0.0
    for ax, folder, py, title in entries:
        sp = CR_ROOT / f"output/gt_wing_study/{folder}/result_summary.json"
        if not sp.exists():
            plt.close(fig)
            return
        s = json.loads(sp.read_text())
        global_max = max(global_max, s["al_max_von_mises_mpa"])
    tpc = None
    for ax, folder, py, title in entries:
        csv_path = CR_ROOT / f"output/gt_wing_study/{folder}/result_elements.csv"
        tpc = _stress_tri_panel(ax, csv_path, py, global_max, title)
    cb = fig.colorbar(tpc, ax=axes, shrink=0.86, pad=0.02, fraction=0.04)
    cb.set_label(
        f"von Mises stress (MPa), colorbar max = true global Al peak {global_max:.1f} MPa",
        fontsize=8,
    )
    fig.suptitle(
        "FSI Upright Stress Contours (smooth triangulated surface, no contrast cap)",
        fontweight="bold",
        fontsize=11.5,
    )
    fig.savefig(FIG_DIR / "fig5b_fsi_upright_stress.png", dpi=300)
    plt.close(fig)


def fig6_yaw(metrics):
    yaw = metrics.get("yaw_case")
    if not yaw:
        return
    base = next(
        (
            c
            for c in metrics["cases"]
            if c["variant"] == "v4_high_load_gurney" and abs(c["speed_mps"] - 50) < 0.1
        ),
        None,
    )
    fig, axes = plt.subplots(
        1, 3, figsize=(13.2, 4.4), dpi=300, constrained_layout=True
    )
    comps = yaw["component_sideforce_N"]
    names = ["endplates", "mainplane", "uprights_clevises", "gurney"]
    labels = ["Endplates", "Mainplane", "Uprights/clevises", "Gurney"]
    vals = [comps.get(n, 0.0) for n in names]
    axes[0].bar(labels, vals, color=["#d95f02", "#1b4965", "#6b7280", "#2a9d8f"])
    axes[0].axhline(0, color="black", lw=0.8)
    axes[0].set_ylabel("Sideforce Fy (N)")
    axes[0].set_title(
        "Yaw sideforce breakdown (V4, 50 m/s, 5 deg)", fontweight="bold", fontsize=9
    )
    axes[0].tick_params(axis="x", rotation=15)
    ysplit = yaw.get("yaw_metrics", {})
    py = ysplit.get("plus_y", {})
    my = ysplit.get("minus_y", {})
    axes[1].bar(
        ["leeward +Y", "windward -Y"],
        [py.get("mean_cp", 0), my.get("mean_cp", 0)],
        color=["#457b9d", "#e76f51"],
        width=0.55,
    )
    axes[1].set_ylabel("Area-weighted mean Cp on suction underside")
    axes[1].set_title(
        "Leeward vs windward suction (body Y halves)", fontweight="bold", fontsize=9
    )
    if base:
        axes[2].bar(
            ["V4 straight 50 m/s", "V4 yaw 5 deg 50 m/s"],
            [
                100 * base["separation_area_fraction"],
                100 * yaw["separation_area_fraction"],
            ],
            color=["#94a3b8", "#d95f02"],
            width=0.55,
        )
        axes[2].set_ylabel("Suction separation area (%)")
        axes[2].set_title(
            "Suction separation area fraction", fontweight="bold", fontsize=9
        )
    fig.suptitle(
        "V4 Crosswind Yaw Study: Sideforce and Leeward Suction Stability",
        fontweight="bold",
        fontsize=11.5,
    )
    fig.savefig(FIG_DIR / "fig6_yaw_study.png", dpi=300)
    plt.close(fig)


def main():
    setup_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    metrics = load_cfd_metrics()
    fig1_polar(metrics)
    fig2_spanwise()
    fig3_cp()
    fig4_stiffness()
    fig5a_cfd_fields(metrics)
    fig5b_fsi_upright_stress()
    fig6_yaw(metrics)
    old_fig5 = FIG_DIR / "fig5_field_contours.png"
    if old_fig5.exists():
        old_fig5.unlink()
    print("Figures written to", FIG_DIR)


if __name__ == "__main__":
    main()
