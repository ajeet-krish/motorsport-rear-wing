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
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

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
    x_lab = 0.18 * cd_max
    for ld in (2, 3, 4, 5):
        x = np.linspace(0, min(cd_max, cl_max / ld), 80)
        ax.plot(x, ld * x, ls=(0, (1, 2)), lw=0.8, color="#9ca3af")
        ax.text(
            x_lab,
            ld * x_lab + 0.018 * cl_max,
            f"L/D = {ld}",
            fontsize=7,
            color="#6b7280",
            ha="left",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.05", fc="white", ec="none", alpha=0.75),
        )
    cluster_labels = []
    v4_label = None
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
        r70 = next((r for r in rows if abs(r["speed_mps"] - 70.0) < 0.1), rows[-1])
        text = f"{VSHORT[v]} (70 m/s, L/D={r70['L_over_D']:.2f})"
        if v == "v4_high_load_gurney":
            v4_label = (r70["CD"], r70["CL"], text, VCOL[v])
        else:
            cluster_labels.append((r70["CL"], r70["CD"], text, VCOL[v]))

    # V1-V3 cluster in the same high-efficiency pocket: place their labels in
    # one left-hand column sorted by actual C_L so leaders never cross.
    cluster_labels.sort(key=lambda t: t[0], reverse=True)
    if cluster_labels:
        mid_cl = float(np.mean([t[0] for t in cluster_labels]))
        spacing = max(0.075 * cl_max, 0.055)
        n = len(cluster_labels)
        for i, (cl_v, cd_v, text, col) in enumerate(cluster_labels):
            y_lab = mid_cl + 0.5 * (n - 1) * spacing - i * spacing
            ax.annotate(
                text,
                xy=(cd_v, cl_v),
                xytext=(0.47 * cd_max, y_lab),
                textcoords="data",
                color=col,
                fontsize=8,
                fontweight="bold",
                ha="right",
                va="center",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.82),
                arrowprops=dict(
                    arrowstyle="-", color=col, lw=0.8, shrinkA=0, shrinkB=2
                ),
                zorder=6,
            )
    if v4_label is not None:
        cd_v, cl_v, text, col = v4_label
        ax.annotate(
            text,
            xy=(cd_v, cl_v),
            xytext=(-12, 18),
            textcoords="offset points",
            color=col,
            fontsize=8,
            fontweight="bold",
            ha="right",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.82),
            arrowprops=dict(arrowstyle="-", color=col, lw=0.8, shrinkA=0, shrinkB=2),
            zorder=6,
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
    axes[0].set_ylabel("Pressure coefficient  $C_p$ (suction / negative $C_p$ upward)")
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
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8), dpi=300)
    max_y = 0.0
    gust_labels = []
    gust_twist_labels = []
    for vkey, vshort, marker in [("v1_swept_baseline", "v1", "o"), ("v3_wide_stance", "v3", "s")]:
        mids, tips, twists = [], [], []
        for sp in speeds:
            s = load_fsi_summary(vshort, sp)
            if s is None:
                mids.append(np.nan); tips.append(np.nan); twists.append(np.nan)
            else:
                mids.append(s["midspan_deflection_mm"])
                tips.append(s["tip_deflection_mm"])
                twists.append(abs(s["tip_twist_deg"]))
        sg = load_fsi_summary(vshort, 70, gust=True)
        label = VLAB[vkey]
        axes[0].plot(speeds, mids, marker=marker, color=VCOL[vkey], lw=1.6,
                     label=f"{label} mid-span", markersize=5)
        axes[0].plot(speeds, tips, marker=marker, color=VCOL[vkey], lw=1.0,
                     ls=(0, (4, 2)), alpha=0.8, label=f"{label} wingtip", markersize=5)
        axes[1].plot(speeds, twists, marker=marker, color=VCOL[vkey], lw=1.6, label=label, markersize=5)
        max_y = max(max_y, max([x for x in mids if np.isfinite(x)] + [x for x in tips if np.isfinite(x)] + [0.0]))
        if sg:
            gm = sg["midspan_deflection_mm"]; gt = sg["tip_deflection_mm"]
            gtw = abs(sg["tip_twist_deg"])
            max_y = max(max_y, gm, gt)
            axes[0].scatter([70], [gm], facecolors="none", edgecolors=VCOL[vkey], s=64,
                            marker=marker, lw=1.4, zorder=5)
            axes[0].scatter([70], [gt], facecolors="none", edgecolors=VCOL[vkey], s=64,
                            marker=marker, lw=1.4, zorder=5)
            gust_labels.append((gm, f"{VSHORT[vkey]} gust mid {gm:.2f}", VCOL[vkey]))
            gust_labels.append((gt, f"{VSHORT[vkey]} gust tip {gt:.2f}", VCOL[vkey]))
            axes[1].scatter([70], [gtw], facecolors="none", edgecolors=VCOL[vkey], s=64,
                            marker=marker, lw=1.4, zorder=5)
            gust_twist_labels.append((gtw, f"{VSHORT[vkey]} gust {gtw:.3f}", VCOL[vkey]))
    max_y = max(max_y, 1.0)
    y_top = 1.18 * max_y
    axes[0].set_ylim(0, y_top)
    axes[0].set_xlim(25, 80)
    # Anchor each gust label directly to its exact (70, y_val) marker.
    # Labels are sorted by actual y_val and given a minimum vertical gap so
    # they can never swap or overlap.
    gust_labels.sort(key=lambda t: t[0])
    n = len(gust_labels)
    if n:
        min_gap = 0.055 * y_top
        label_ys = [t[0] for t in gust_labels]
        for i in range(1, n):
            if label_ys[i] - label_ys[i - 1] < min_gap:
                label_ys[i] = label_ys[i - 1] + min_gap
        if label_ys[-1] > 0.97 * y_top:
            shift = label_ys[-1] - 0.97 * y_top
            label_ys = [ly - shift for ly in label_ys]
        for i in range(n - 2, -1, -1):
            if label_ys[i + 1] - label_ys[i] < min_gap:
                label_ys[i] = label_ys[i + 1] - min_gap
        for (yv, text, col), ly in zip(gust_labels, label_ys):
            axes[0].annotate(text, xy=(70, yv), xytext=(57.5, ly),
                             textcoords="data", fontsize=6.4, color=col,
                             va="center", ha="right",
                             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
                             arrowprops=dict(arrowstyle="-", color=col, lw=0.6, alpha=0.8))
    axes[0].set_xlabel("Vehicle speed (m/s)")
    axes[0].set_ylabel("Vertical deflection (mm)")
    axes[0].set_title("Bending Stiffness: Mid-span and Wingtip Deflection", fontweight="bold")
    axes[0].set_xticks(speeds)
    gust_twist_labels.sort(key=lambda t: t[0])
    max_tw = max([t[0] for t in gust_twist_labels] + [max(abs(load_fsi_summary(s, sp)["tip_twist_deg"]) for s in ("v1", "v3") if load_fsi_summary(s, sp)) for sp in (30, 50, 70)] + [0.12])
    axes[1].set_ylim(0.035, 1.25 * max(0.20, max_tw))
    tw_labels = sorted(gust_twist_labels, key=lambda t: t[0])
    if tw_labels:
        min_gap_tw = 0.035 * max(0.20, max_tw)
        tw_ys = [t[0] for t in tw_labels]
        for i in range(1, len(tw_ys)):
            if tw_ys[i] - tw_ys[i - 1] < min_gap_tw:
                tw_ys[i] = tw_ys[i - 1] + min_gap_tw
        for (yv, text, col), ly in zip(tw_labels, tw_ys):
            axes[1].annotate(text, xy=(70, yv), xytext=(56.5, ly),
                             textcoords="data", fontsize=6.4, color=col, va="center", ha="right",
                             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
                             arrowprops=dict(arrowstyle="-", color=col, lw=0.6, alpha=0.8))
    axes[1].set_xlabel("Vehicle speed (m/s)")
    axes[1].set_ylabel("|Aeroelastic twist at wingtip| (deg)")
    axes[1].set_title("Aeroelastic Twist vs Speed (open symbols = 2x gust)", fontweight="bold")
    axes[1].set_xticks(speeds)
    axes[1].set_xlim(25, 80)
    axes[0].legend(fontsize=6.5, frameon=False, loc="upper left")
    axes[1].legend(fontsize=7, frameon=False, loc="upper left")
    fig.suptitle("Structural Stiffness Comparison: V1 (680 mm stance) vs V3 (980 mm stance)",
                 fontweight="bold", y=0.99)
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
    solid = np.memmap(path, dtype=np.uint8, mode="r", offset=24 + 6 * n * 4,
                      shape=(nz, ny, nx))
    return {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "u": fields[0],
        "v": fields[1],
        "w": fields[2],
        "speed": fields[3],
        "pressure": fields[5],
        "solid": solid,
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
    # Prefer the directory the case was actually post-processed from (refined
    # promoted grid), then fall back to the canonical case output folder.
    candidates = []
    if case.get("source_output_dir"):
        candidates.append(Path(case["source_output_dir"]))
    candidates.append(AK_ROOT / "output" / case["case_id"])
    candidates.append(AK_ROOT / "output" / f"3d_gt_wing_{case['variant']}_refined")
    candidates.append(AK_ROOT / "output" / f"3d_gt_wing_{case['variant']}_protocolA")
    for src in candidates:
        for name in ("snapshot_avg_3d.bin", "snapshot_3d.bin"):
            snap = src / name
            if snap.exists():
                return src, snap
    src = candidates[0]
    return src, src / "snapshot_avg_3d.bin"


def _assert_inlet_freestream(snap, grid, u_lat, label):
    nx, ny, nz = snap["nx"], snap["ny"], snap["nz"]
    dx, dy, dz = grid["lx"] / nx, grid["ly"] / ny, grid["lz"] / nz
    # Undisturbed inlet band around x_body = -250 mm, z = 300 mm (wing LE datum X=0).
    ix0, ix1 = int(0.25 / dx), min(nx, int(0.35 / dx))
    iz0, iz1 = int(0.295 / dz), min(nz, int(0.305 / dz))
    iy1 = min(ny, int(0.70 / dy))
    u = snap["u"][iz0:iz1, 0:iy1, ix0:ix1] / u_lat
    v = snap["v"][iz0:iz1, 0:iy1, ix0:ix1] / u_lat
    w = snap["w"][iz0:iz1, 0:iy1, ix0:ix1] / u_lat
    spd = np.sqrt(u * u + v * v + w * w)
    mean_val = float(np.mean(spd))
    print(f"[inlet assertion] {label}: mean |V|/U_inf = {mean_val:.4f} (gate 0.97 to 1.03)")
    assert 0.97 <= mean_val <= 1.03, f"{label}: inlet freestream mean {mean_val:.4f} outside 0.97-1.03"
    return mean_val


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
    for ax, (npz_path, title) in zip([ax_cp1, ax_cp4],
                                     [(proc_v1, "V1 suction underside Cp @ 70 m/s, dx = 3.0 mm"),
                                      (proc_v4, "V4 suction underside Cp @ 70 m/s, dx = 3.0 mm")]):
        d = np.load(npz_path, allow_pickle=True)
        pts = d["pts_body"]; nrm = d["nrm_tunnel"]; cp = d["cp"]; comp = d["comp"]
        mask = ((comp == "wing_main") | (comp == "gurney")) & (nrm[:, 2] < -0.2)
        xp = np.concatenate([pts[mask, 1], -pts[mask, 1]]) * 1000
        yp = np.concatenate([pts[mask, 0], pts[mask, 0]]) * 1000
        c = np.concatenate([cp[mask], cp[mask]])
        # Interpolate the sampled suction underside onto a fine regular grid for
        # smooth filled contours without triangulation scan lines.
        yg = np.linspace(-720.0, 720.0, 721)
        xg = np.linspace(-20.0, 275.0, 148)
        YG, XG = np.meshgrid(yg, xg)
        CG = griddata((xp, yp), c, (YG, XG), method="linear")
        pts_xy = np.column_stack([xp, yp])
        dist, _ = cKDTree(pts_xy).query(np.column_stack([YG.ravel(), XG.ravel()]))
        valid = (dist <= 9.0).reshape(CG.shape) & np.isfinite(CG)
        # Edge-preserving normalized smoothing removes voxel row striping while
        # keeping the suction footprint boundary intact.
        wgt = valid.astype(float)
        cs = gaussian_filter(np.nan_to_num(CG, nan=0.0), sigma=2.2)
        ws = gaussian_filter(wgt, sigma=2.2)
        CG = np.ma.masked_where(~valid, cs / np.maximum(ws, 1e-9))
        ax.contourf(YG, XG, CG, levels=np.linspace(-1.8, 1.8, 49), cmap="RdBu_r", extend="both")
        ax.set_title(title, fontsize=9.5, fontweight="bold", pad=10)
        ax.set_xlabel("y (mm)"); ax.set_ylabel("x (mm)")
        ax.set_aspect("auto")
        ax.set_xlim(-720, 720); ax.set_ylim(-20, 285)
        cb = fig.colorbar(ScalarMappable(norm=Normalize(-1.8, 1.8), cmap="RdBu_r"), ax=ax,
                          shrink=0.82, pad=0.025, fraction=0.045)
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
    dx, dy, dz = c_v2["grid"]["lx"] / nx, c_v2["grid"]["ly"] / ny, c_v2["grid"]["lz"] / nz
    u_lat = c_v2["u_inflow_lat"]
    chord_cells = 0.26 / dx
    inlet_mean2 = _assert_inlet_freestream(snap2, c_v2["grid"], u_lat, "V2 throat panel")
    iy = int(round(0.340 / dy))
    ix0, ix1 = int(0.30 / dx), int(0.90 / dx)
    iz0, iz1 = int(0.14 / dz), int(0.36 / dz)
    x_cad = (np.arange(ix0, ix1) * dx) - 0.60
    z_cad = np.arange(iz0, iz1) * dz
    u = snap2["u"][iz0:iz1, iy, ix0:ix1] / u_lat
    w = snap2["w"][iz0:iz1, iy, ix0:ix1] / u_lat
    spd = np.sqrt(u * u + w * w)
    solid_slice = snap2["solid"][iz0:iz1, iy, ix0:ix1] > 0
    spd_m = np.ma.masked_where(solid_slice, spd)
    extent = [x_cad[0] * 1000, x_cad[-1] * 1000, z_cad[0] * 1000, z_cad[-1] * 1000]
    cmap_vel = plt.get_cmap("turbo").copy(); cmap_vel.set_bad("white")
    im = ax_vel.imshow(spd_m, origin="lower", extent=extent, cmap=cmap_vel, vmin=0.0, vmax=1.8,
                       aspect="auto")
    ax_vel.text(0.02, 0.96, f"upstream mean |V|/U_inf = {inlet_mean2:.2f}",
                transform=ax_vel.transAxes, fontsize=7, va="top", ha="left",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    ax_vel.set_title("V2 throat velocity |V|/U_inf (time-averaged, dx = 3.0 mm, Y = 340 mm)",
                     fontsize=9.5, fontweight="bold", pad=10)
    ax_vel.set_xlabel("x (mm)"); ax_vel.set_ylabel("z (mm)")
    cb = fig.colorbar(im, ax=ax_vel, shrink=0.85, pad=0.025, fraction=0.045)
    cb.set_label("|V| / U_inf", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    # Per-cell velocity gradients, normalized by U_lat, multiplied by chord in cells.
    du_dz = np.gradient(u, axis=0)
    dw_dx = np.gradient(w, axis=1)
    vort_dimless = (du_dz - dw_dx) * chord_cells
    vort_dimless = gaussian_filter(vort_dimless, sigma=0.8)
    vort_m = np.ma.masked_where(solid_slice, vort_dimless)
    maxv = max(1.0, float(np.nanpercentile(np.abs(vort_dimless[~solid_slice]), 98.0)))
    cmap_vort = plt.get_cmap("RdBu_r").copy(); cmap_vort.set_bad("white")
    im = ax_vort.imshow(vort_m, origin="lower", extent=extent, cmap=cmap_vort,
                        vmin=-maxv, vmax=maxv, aspect="auto")
    ax_vort.set_title("V2 throat dimensionless vorticity omega_y*c/U_inf (time-averaged, dx = 3.0 mm)",
                      fontsize=9.5, fontweight="bold", pad=10)
    ax_vort.set_xlabel("x (mm)"); ax_vort.set_ylabel("z (mm)")
    cb = fig.colorbar(im, ax=ax_vort, shrink=0.85, pad=0.025, fraction=0.045)
    cb.set_label("omega_y * c / U_inf", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    src1, snap1_path = field_source_paths(c_v1)
    snap1 = open_snapshot(snap1_path)
    nx1, ny1, nz1 = snap1["nx"], snap1["ny"], snap1["nz"]
    dx1, dy1, dz1 = c_v1["grid"]["lx"] / nx1, c_v1["grid"]["ly"] / ny1, c_v1["grid"]["lz"] / nz1
    u_lat1 = c_v1["u_inflow_lat"]
    chord_cells1 = 0.26 / dx1
    _assert_inlet_freestream(snap1, c_v1["grid"], u_lat1, "V1 tip-vortex panel")
    # YZ slice 44 mm aft of the endplate trailing edge (x_body = 380 mm).
    ix = min(nx1 - 2, int(round((0.380 + 0.60) / dx1)))
    iy0, iy1 = int(0.60 / dy1), min(ny1, int(0.80 / dy1))
    iz0, iz1 = int(0.13 / dz1), min(nz1, int(0.35 / dz1))
    y_cad = (np.arange(iy0, iy1) + 0.5) * dy1
    z_cad2 = np.arange(iz0, iz1) * dz1
    v = snap1["v"][iz0:iz1, iy0:iy1, ix] / u_lat1
    w2 = snap1["w"][iz0:iz1, iy0:iy1, ix] / u_lat1
    vort_x = (np.gradient(w2, axis=1) - np.gradient(v, axis=0)) * chord_cells1
    vort_x = gaussian_filter(vort_x, sigma=3.5)
    extent2 = [y_cad[0] * 1000, y_cad[-1] * 1000, z_cad2[0] * 1000, z_cad2[-1] * 1000]
    maxvx = max(1.0, float(np.nanpercentile(np.abs(vort_x), 99.0)))
    im = ax_tip.imshow(vort_x, origin="lower", extent=extent2, cmap="RdBu_r",
                       vmin=-maxvx, vmax=maxvx, aspect="auto")
    ax_tip.set_xlim(600, 800); ax_tip.set_ylim(130, 350)
    ax_tip.set_title("V1 trailing-edge tip vortex omega_x*c/U_inf (time-averaged, YZ slice 44 mm aft of endplate TE, dx = 3.0 mm)",
                     fontsize=9.5, fontweight="bold", pad=10)
    ax_tip.set_xlabel("y (mm)"); ax_tip.set_ylabel("z (mm)")
    cb = fig.colorbar(im, ax=ax_tip, shrink=0.85, pad=0.02, fraction=0.04)
    cb.set_label("omega_x * c / U_inf", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    fig.suptitle("CFD Field Contours: Suction Cp, Swan-Neck Throat Flow, Tip Vortex (time-averaged, dx = 3.0 mm)",
                 fontweight="bold", fontsize=11.5)
    fig.savefig(FIG_DIR / "fig5a_cfd_fields.png", dpi=300)
    plt.close(fig)


def _read_msh_nodes_and_tets(msh_path):
    lines = Path(msh_path).read_text().splitlines()
    i = 0
    nodes = {}
    tets = []
    faces = []
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        if line == "$Nodes":
            i += 1
            nb = int(lines[i].split()[0]); i += 1
            for _ in range(nb):
                b = lines[i].split(); param = int(b[2]); cnt = int(b[3]); i += 1
                tags = []
                while len(tags) < cnt:
                    tags.extend(int(x) for x in lines[i].split()); i += 1
                for k in range(cnt):
                    parts = lines[i + k].split()
                    vals = [float(x) for x in parts[:3]]
                    nodes[tags[k]] = np.array(vals)
                i += cnt
            while lines[i].strip() != "$EndNodes":
                i += 1
            i += 1
        elif line == "$Elements":
            i += 1
            nb = int(lines[i].split()[0]); i += 1
            for _ in range(nb):
                b = lines[i].split(); etype = int(b[2]); cnt = int(b[3]); i += 1
                for k in range(cnt):
                    p = [int(x) for x in lines[i + k].split()]
                    conn = p[1:]
                    if etype == 11:
                        tets.append(conn[:10])
                    elif etype == 9:
                        faces.append(conn[:6])
                i += cnt
            while lines[i].strip() != "$EndElements":
                i += 1
            i += 1
        else:
            i += 1
    return nodes, tets, faces


def _stress_tri_panel(ax, msh_path, csv_path, pylon_y, vmax, title):
    nodes, tets, faces = _read_msh_nodes_and_tets(msh_path)
    # element VM in mesh order (CSV written in the same Tet10 loop order)
    vm = []
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            vm.append(float(row["von_mises"]) / 1e6)
    vm = np.array(vm)
    # tet face -> owner map
    face_owner = {}
    combos = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
    for e, tet in enumerate(tets):
        for c in combos:
            key = tuple(sorted((tet[c[0]], tet[c[1]], tet[c[2]])))
            face_owner[key] = e
    # find cheek plane y near pylon_y +/- 6 mm with maximum face area
    groups = {}
    for f in faces:
        p0, p1, p2 = nodes[f[0]], nodes[f[1]], nodes[f[2]]
        nrm = np.cross(p1 - p0, p2 - p0)
        area = 0.5 * np.linalg.norm(nrm)
        if area < 1e-12:
            continue
        nrm = nrm / (2.0 * area)
        if abs(nrm[1]) < 0.9:
            continue
        ymean = (p0[1] + p1[1] + p2[1]) / 3.0
        if abs(ymean - pylon_y) > 0.02 or abs(ymean - pylon_y) < 0.002:
            continue
        key = round(ymean, 4)
        if key not in groups:
            groups[key] = [0.0, []]
        groups[key][0] += area
        groups[key][1].append(f)
    if not groups:
        raise RuntimeError(f"no cheek plane faces found near pylon_y={pylon_y} in {msh_path}")
    max_area = max(a for a, _ in groups.values())
    # The 12 mm upright blade has two equal-area cheek planes; select the
    # outboard (+Y) exterior face for the outer cheek stress contour.
    big_groups = [(k, v) for k, v in groups.items() if v[0] >= 0.9 * max_area]
    yplane, fset = max(big_groups, key=lambda kv: kv[0])[1]
    # For V1/V3 one side has the visible exterior cheek; use the plane group with max area.
    vidx = {}
    verts = []
    tris = []
    tri_vm = []
    for f in fset:
        corners = [f[0], f[1], f[2]]
        p0, p1, p2 = nodes[corners[0]], nodes[corners[1]], nodes[corners[2]]
        key = tuple(sorted(corners))
        e = face_owner.get(key)
        if e is None:
            continue
        idxs = []
        for c in corners:
            if c not in vidx:
                vidx[c] = len(verts)
                p = nodes[c]
                verts.append((p[0] * 1000.0, p[2] * 1000.0))
            idxs.append(vidx[c])
        tris.append(idxs)
        tri_vm.append(vm[e])
    verts = np.array(verts)
    tris = np.array(tris)
    tri_vm = np.array(tri_vm)
    # node-averaged stress for smooth gouraud shading; preserve peak through colorbar max.
    vsum = np.zeros(len(verts)); vcnt = np.zeros(len(verts))
    for t, val in zip(tris, tri_vm):
        vsum[t] += val; vcnt[t] += 1
    nodal_vm = vsum / np.maximum(vcnt, 1)
    triang = Triangulation(verts[:, 0], verts[:, 1], tris)
    tpc = ax.tripcolor(triang, nodal_vm, shading="gouraud", cmap="turbo", vmin=0.0, vmax=vmax)
    ax.set_title(title, fontsize=9, fontweight="bold", pad=8)
    ax.set_xlabel("x (mm)"); ax.set_ylabel("z (mm)")
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-200, 160)
    ax.set_ylim(-5, 305)
    return tpc


def fig5b_fsi_upright_stress():
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.9), dpi=300, constrained_layout=True)
    entries = [
        (axes[0], "v1_u70", 0.340, "V1 upright von Mises @ 70 m/s\n(outer cheek mesh, pylon Y = 340 mm)",
         CR_ROOT / "cad/gt_wing_v1_swept_baseline_half.msh"),
        (axes[1], "v3_u70", 0.490, "V3 upright von Mises @ 70 m/s\n(outer cheek mesh, pylon Y = 490 mm)",
         CR_ROOT / "cad/gt_wing_v3_wide_stance_half.msh"),
    ]
    global_max = 0.0
    for ax, folder, py, title, msh in entries:
        sp = CR_ROOT / f"output/gt_wing_study/{folder}/result_summary.json"
        if not sp.exists():
            plt.close(fig)
            return
        s = json.loads(sp.read_text())
        global_max = max(global_max, s["al_max_von_mises_mpa"])
    tpc = None
    for ax, folder, py, title, msh in entries:
        csv_path = CR_ROOT / f"output/gt_wing_study/{folder}/result_elements.csv"
        tpc = _stress_tri_panel(ax, msh, csv_path, py, global_max, title)
    cb = fig.colorbar(tpc, ax=axes, shrink=0.86, pad=0.02, fraction=0.04)
    cb.set_label(f"von Mises stress (MPa), colorbar max = true global Al peak {global_max:.1f} MPa", fontsize=8)
    fig.suptitle("FSI Upright Stress Contours (actual Tet10 cheek-surface triangles, no contrast cap)",
                 fontweight="bold", fontsize=11.5)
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
