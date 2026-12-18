#!/usr/bin/env python3
"""Build the five requested figure groups plus the yaw figure (300 dpi PNG)."""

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
    fig, ax = plt.subplots(figsize=(7.6, 5.8), dpi=300)
    all_cd = [c["CD"] for c in cases]
    all_cl = [c["CL"] for c in cases]
    cd_max = max(all_cd) * 1.10
    cl_max = max(all_cl) * 1.15
    for ld in (2, 3, 4, 5):
        x = np.linspace(0, min(cd_max, cl_max / ld), 50)
        ax.plot(x, ld * x, ls=":", lw=0.8, color="#9ca3af")
        ax.text(
            x[-1] + 0.0008,
            ld * x[-1],
            f"L/D = {ld}",
            fontsize=7,
            color="#6b7280",
            va="bottom",
        )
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
        r70 = rows[0]
        ax.annotate(
            f"{VSHORT[v]} ({r70['L_over_D']:.2f} at {r70['speed_mps']:.0f} m/s)",
            (cd[0], cl[0]),
            xytext=(6, 4),
            textcoords="offset points",
            color=VCOL[v],
            fontsize=8,
            fontweight="bold",
        )
    # custom marker legend for speeds
    from matplotlib.lines import Line2D

    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor="#374151",
            markeredgecolor="white",
            markersize=7,
            label="70 m/s",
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
    ax.legend(handles=handles, loc="upper left", frameon=False)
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
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=300)
    for v in ("v1_swept_baseline", "v2_straight_track", "v4_high_load_gurney"):
        if v not in d:
            continue
        ax.plot(y, d[v], color=VCOL[v], lw=1.7, label=VLAB[v])
    for yc in (-340, 340):
        ax.axvspan(yc - 27, yc + 27, color="#d1d5db", alpha=0.35, lw=0)
        ax.axvline(yc, color="#6b7280", lw=0.7, ls="--")
    ax.text(
        340,
        ax.get_ylim()[1] * 0.92,
        " swan-neck upright\n station Y = +/-340 mm",
        fontsize=7.5,
        color="#4b5563",
        ha="center",
    )
    ax.set_xlim(-700, 700)
    ax.set_xlabel("Spanwise station Y (mm)")
    ax.set_ylabel("Sectional downforce  $dF_z/dy$ (N/m)")
    ax.set_title(
        "Spanwise Downforce Distribution at 70 m/s (V1, V2, V4)", fontweight="bold"
    )
    ax.legend(loc="lower center", ncol=3, frameon=False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_spanwise_load_distribution.png", dpi=300)
    plt.close(fig)


def fig3_cp():
    path = DATA / "chordwise_cp.json"
    if not path.exists():
        return
    d = json.loads(path.read_text())
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300, sharey=True)
    for ax, (station_key, title) in zip(
        axes,
        [
            ("midspan_y0", "Mid-span Y = 0"),
            ("upright_station", "Under upright Y = 340 mm"),
        ],
    ):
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
                    "--",
                    color=VCOL[v],
                    lw=1.1,
                    alpha=0.8,
                    label=f"{VSHORT[v]} upper (pressure)",
                )
        ax.invert_yaxis()
        ax.set_xlabel("Chord fraction  x/c")
        ax.set_title(title, fontweight="bold")
        ax.set_xlim(-0.02, 1.04)
    # Gurney pressure recovery inset on the midspan panel (V1 vs V4)
    ax0 = axes[0]
    ins = ax0.inset_axes([0.52, 0.12, 0.44, 0.36])
    for v in ("v1_swept_baseline", "v4_high_load_gurney"):
        st = d.get("midspan_y0", {}).get(v, {})
        lo = st.get("lower_suction", {}) if st else {}
        if lo.get("x_over_c"):
            xc = np.array(lo["x_over_c"])
            cpv = np.array(lo["cp"])
            m = xc >= 0.80
            ins.plot(xc[m], cpv[m], "-", color=VCOL[v], lw=1.2)
    ins.invert_yaxis()
    ins.set_xlim(0.80, 1.03)
    ins.tick_params(labelsize=5.5)
    ins.set_title("TE / Gurney recovery", fontsize=6.2, pad=2)
    ins.grid(alpha=0.2)
    axes[0].set_ylabel("Pressure coefficient  $C_p$")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=3,
        fontsize=7.2,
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
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.3), dpi=300)
    for vkey, vshort, marker in [
        ("v1_swept_baseline", "v1", "o"),
        ("v3_wide_stance", "v3", "s"),
    ]:
        mids, tips, twists, gust_mid, gust_twist = [], [], [], None, None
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
        if sg:
            gust_mid = sg["midspan_deflection_mm"]
            gust_twist = abs(sg["tip_twist_deg"])
        label = VLAB[vkey]
        axes[0].plot(
            speeds,
            mids,
            marker=marker,
            color=VCOL[vkey],
            lw=1.6,
            label=f"{label} mid-span",
        )
        axes[0].plot(
            speeds,
            tips,
            marker=marker,
            color=VCOL[vkey],
            lw=1.0,
            ls="--",
            alpha=0.7,
            label=f"{label} tip",
        )
        axes[1].plot(
            speeds, twists, marker=marker, color=VCOL[vkey], lw=1.6, label=label
        )
        if gust_mid is not None:
            axes[0].scatter(
                [70],
                [gust_mid],
                facecolors="none",
                edgecolors=VCOL[vkey],
                s=70,
                marker=marker,
                lw=1.5,
            )
        if gust_twist is not None:
            axes[1].scatter(
                [70],
                [gust_twist],
                facecolors="none",
                edgecolors=VCOL[vkey],
                s=70,
                marker=marker,
                lw=1.5,
            )
    axes[0].set_xlabel("Vehicle speed (m/s)")
    axes[0].set_ylabel("Vertical deflection (mm)")
    axes[0].set_title(
        "Bending Stiffness: Mid-span and Wingtip Deflection", fontweight="bold"
    )
    axes[0].set_xticks(speeds)
    axes[1].set_xlabel("Vehicle speed (m/s)")
    axes[1].set_ylabel("|Aeroelastic twist at wingtip| (deg)")
    axes[1].set_title("Aeroelastic Twist vs Speed (open = 2x gust)", fontweight="bold")
    axes[1].set_xticks(speeds)
    axes[0].legend(fontsize=6.8, frameon=False, ncol=2)
    axes[1].legend(fontsize=7, frameon=False)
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


def fig5_contours():
    # Panel a/b: suction underside Cp for V1 and V4 at 70 m/s
    proc_v1 = DATA / "processed/3d_gt_wing_v1_swept_baseline_u70.npz"
    proc_v4 = DATA / "processed/3d_gt_wing_v4_high_load_gurney_u70.npz"
    if not proc_v1.exists() or not proc_v4.exists():
        return
    fig = plt.figure(figsize=(13.0, 10.2), dpi=300)
    gs = fig.add_gridspec(2, 3, hspace=0.34, wspace=0.28)
    for col, (npz_path, title) in enumerate(
        [(proc_v1, "V1 suction underside Cp"), (proc_v4, "V4 suction underside Cp")]
    ):
        ax = fig.add_subplot(gs[0, col])
        d = np.load(npz_path, allow_pickle=True)
        pts = d["pts_body"]
        nrm = d["nrm_tunnel"]
        cp = d["cp"]
        comp = d["comp"]
        mask = ((comp == "wing_main") | (comp == "gurney")) & (nrm[:, 2] < -0.2)
        x = np.concatenate([pts[mask, 0], pts[mask, 0]]) * 1000
        y = np.concatenate([pts[mask, 1], -pts[mask, 1]]) * 1000
        c = np.concatenate([cp[mask], cp[mask]])
        sc = ax.scatter(
            x, y, c=c, cmap="RdBu_r", vmin=-2.2, vmax=0.6, s=4, rasterized=True
        )
        ax.set_title(title + " @ 70 m/s", fontsize=9.5, fontweight="bold")
        ax.set_xlabel("x (mm)")
        ax.set_ylabel("y (mm)")
        ax.set_aspect("equal")
        fig.colorbar(sc, ax=ax, shrink=0.78, label="$C_p$")
    # Panel c: throat velocity slice V2 (18.8 mm throat) at pylon Y=340
    snap2 = open_snapshot(
        AK_ROOT / "output/3d_gt_wing_v2_straight_track_u70/snapshot_3d.bin"
    )
    nx, ny, nz = snap2["nx"], snap2["ny"], snap2["nz"]
    dx, dy, dz = 2.2 / nx, 1.1 / ny, 0.9 / nz
    iy = int(round(0.340 / dy))
    ix0, ix1 = int(0.35 / dx), int(0.80 / dx)
    iz0, iz1 = int(0.14 / dz), int(0.36 / dz)
    x_cad = (np.arange(ix0, ix1) * dx) - 0.60
    z_cad = np.arange(iz0, iz1) * dz
    u = snap2["u"][iz0:iz1, iy, ix0:ix1]
    w = snap2["w"][iz0:iz1, iy, ix0:ix1]
    spd = np.sqrt(u * u + w * w)
    ax = fig.add_subplot(gs[0, 2])
    extent = [x_cad[0] * 1000, x_cad[-1] * 1000, z_cad[0] * 1000, z_cad[-1] * 1000]
    im = ax.imshow(spd, origin="lower", extent=extent, cmap="turbo", vmin=0, vmax=1.6)
    ax.set_title(
        "V2 throat velocity |V|/U_inf\n(Y = 340 mm, clearance 18.8 mm)",
        fontsize=9.5,
        fontweight="bold",
    )
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("z (mm)")
    fig.colorbar(im, ax=ax, shrink=0.78, label="|V| / U_inf")
    # Panel d: throat vorticity V2
    ax = fig.add_subplot(gs[1, 0])
    du_dz = np.gradient(u, dz, axis=0)
    dw_dx = np.gradient(w, dx, axis=1)
    vort = du_dz - dw_dx
    im = ax.imshow(
        vort, origin="lower", extent=extent, cmap="RdBu_r", vmin=-2.0, vmax=2.0
    )
    ax.set_title(
        "V2 throat vorticity omega_y (1/lattice step)", fontsize=9.5, fontweight="bold"
    )
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("z (mm)")
    fig.colorbar(im, ax=ax, shrink=0.78)
    # Panel e: trailing-edge tip vortex slice (YZ plane) V1 at x downstream of TE
    snap1 = open_snapshot(
        AK_ROOT / "output/3d_gt_wing_v1_swept_baseline_u70/snapshot_3d.bin"
    )
    nx, ny, nz = snap1["nx"], snap1["ny"], snap1["nz"]
    dx, dy, dz = 2.2 / nx, 1.1 / ny, 0.9 / nz
    ix = int(round((0.255 + 0.60 + 0.045) / dx))
    iy0, iy1 = int(0.50 / dy), int(0.86 / dy)
    iz0, iz1 = int(0.10 / dz), int(0.40 / dz)
    y_cad = (np.arange(iy0, iy1) + 0.5) * dy
    z_cad2 = np.arange(iz0, iz1) * dz
    v = snap1["v"][iz0:iz1, iy0:iy1, ix]
    w2 = snap1["w"][iz0:iz1, iy0:iy1, ix]
    vort_x = np.gradient(w2, dy, axis=1) - np.gradient(v, dz, axis=0)
    ax = fig.add_subplot(gs[1, 1])
    extent2 = [y_cad[0] * 1000, y_cad[-1] * 1000, z_cad2[0] * 1000, z_cad2[-1] * 1000]
    im = ax.imshow(
        vort_x,
        origin="lower",
        extent=extent2,
        cmap="RdBu_r",
        vmin=-2.0,
        vmax=2.0,
        aspect="auto",
    )
    ax.set_title(
        "V1 trailing-edge tip vortex omega_x\n(YZ slice 45 mm aft of TE)",
        fontsize=9.5,
        fontweight="bold",
    )
    ax.set_xlabel("y (mm)")
    ax.set_ylabel("z (mm)")
    fig.colorbar(im, ax=ax, shrink=0.78)
    # Panel f: upright von Mises contour V1 70 m/s from element CSV
    ax = fig.add_subplot(gs[1, 2])
    csv_path = CR_ROOT / "output/gt_wing_study/v1_u70/result_elements.csv"
    xs, ys, zs, vms = [], [], [], []
    with open(csv_path) as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            if row["material"] != "al":
                continue
            yy = float(row["y"])
            if abs(yy - 0.340) > 0.008:
                continue
            xs.append(float(row["x"]) * 1000)
            zs.append(float(row["z"]) * 1000)
            vms.append(float(row["von_mises"]) / 1e6)
    xs = np.array(xs)
    zs = np.array(zs)
    vms = np.array(vms)
    sc = ax.scatter(
        xs,
        zs,
        c=vms,
        cmap="turbo",
        s=7,
        vmin=0,
        vmax=max(10.0, np.percentile(vms, 99.5)),
    )
    ax.set_title(
        "V1 upright von Mises stress @ 70 m/s\n(XZ slice at pylon Y = 340 mm)",
        fontsize=9.5,
        fontweight="bold",
    )
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("z (mm)")
    ax.set_aspect("equal")
    fig.colorbar(sc, ax=ax, shrink=0.78, label="von Mises (MPa)")
    fig.suptitle(
        "Field Contours: Suction Cp, Swan-Neck Throat Flow, Tip Vortex, Upright Stress",
        fontweight="bold",
        y=0.985,
    )
    fig.savefig(FIG_DIR / "fig5_field_contours.png", dpi=300)
    plt.close(fig)


def fig6_yaw(metrics):
    yaw = metrics.get("yaw_case")
    if not yaw:
        return
    base = next(
        (
            c
            for c in metrics["cases"]
            if c["variant"] == "v4_high_load_gurney" and c["speed_mps"] == 50
        ),
        None,
    )
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.2), dpi=300)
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
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.94])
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
    fig5_contours()
    fig6_yaw(metrics)
    print("Figures written to", FIG_DIR)


if __name__ == "__main__":
    main()
