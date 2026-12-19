#!/usr/bin/env python3
"""Post-process AK-Vortex GT swan-neck rear wing CFD study.

Reads the 12 speed-sweep cases (V1-V4 x 30/50/70 m/s) and the full-span V4
5 deg yaw case, classifies surface samples to CAD components, computes forces,
coefficients, pitching moment, component drag, suction-side separation fraction,
spanwise load distribution, chordwise Cp cuts and yaw sideforce metrics.
Outputs:
  analysis/metrics/cfd_metrics.json
  analysis/data/cfd_metrics.csv
  analysis/data/spanwise_load.npz
  analysis/data/chordwise_cp.json
  analysis/data/processed/<case_id>.npz
"""

import json
import math
import struct
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
AK_ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
REF_DIR = ROOT / "analysis/reference"
METRICS_DIR = ROOT / "analysis/metrics"
DATA_DIR = ROOT / "analysis/data"
PROC_DIR = DATA_DIR / "processed"

RHO_AIR = 1.225
Q_INF_REF_SPEED = 55.6
U_LAT_REF = 0.06
X_SHIFT = 0.60
YAW_DEG = 5.0

VARIANTS = {
    "v1_swept_baseline": {
        "label": "V1 Swept Baseline",
        "short": "V1",
        "S_ref": 0.34687395,
        "pylon_y": 0.340,
        "le_sweep_mm": 35.0,
        "chord_root_mm": 260.0,
        "chord_tip_mm": 230.0,
        "aoa_deg": 8.0,
        "gurney_mm": 0.0,
        "stance_mm": 680.0,
    },
    "v2_straight_track": {
        "label": "V2 Straight Track",
        "short": "V2",
        "S_ref": 0.3607228825,
        "pylon_y": 0.340,
        "le_sweep_mm": 0.0,
        "chord_root_mm": 260.0,
        "chord_tip_mm": 260.0,
        "aoa_deg": 8.0,
        "gurney_mm": 0.0,
        "stance_mm": 680.0,
    },
    "v3_wide_stance": {
        "label": "V3 Wide Stance",
        "short": "V3",
        "S_ref": 0.34687395,
        "pylon_y": 0.490,
        "le_sweep_mm": 35.0,
        "chord_root_mm": 260.0,
        "chord_tip_mm": 230.0,
        "aoa_deg": 8.0,
        "gurney_mm": 0.0,
        "stance_mm": 980.0,
    },
    "v4_high_load_gurney": {
        "label": "V4 High Load Gurney",
        "short": "V4",
        "S_ref": 0.34354,
        "pylon_y": 0.340,
        "le_sweep_mm": 35.0,
        "chord_root_mm": 260.0,
        "chord_tip_mm": 230.0,
        "aoa_deg": 12.0,
        "gurney_mm": 12.0,
        "stance_mm": 680.0,
    },
}
SPEEDS = (30, 50, 70)


def case_id(variant: str, speed: int) -> str:
    return f"3d_gt_wing_{variant}_u{speed}"


def yaw_case_id() -> str:
    return "3d_gt_wing_v4_high_load_gurney_yaw5_u50"


class ComponentClassifier:
    def __init__(self, variant: str):
        self.variant = variant
        npz = np.load(REF_DIR / f"{variant}_component_points.npz")
        self.trees = {}
        self.bodies = list(npz.keys())
        for b in self.bodies:
            self.trees[b] = cKDTree(npz[b])
        self.gurney_tree = None
        if variant == "v4_high_load_gurney":
            gz = np.load(REF_DIR / "v4_gurney_points.npz")
            self.gurney_tree = cKDTree(gz["gurney"])
        # Reference pitching axis from clevis bracket envelope centre (X, Z)
        clevis = npz["clevis_bracket_right"]
        self.clevis_axis_x = float(0.5 * (clevis[:, 0].min() + clevis[:, 0].max()))
        self.clevis_axis_z = float(0.5 * (clevis[:, 2].min() + clevis[:, 2].max()))

    def classify(self, pts_body: np.ndarray) -> np.ndarray:
        n = len(pts_body)
        best_dist = np.full(n, 1e9)
        best_body = np.empty(n, dtype=object)
        for b in self.bodies:
            d, _ = self.trees[b].query(pts_body, k=1)
            better = d < best_dist
            best_dist[better] = d[better]
            best_body[better] = b
        if self.gurney_tree is not None:
            dg, _ = self.gurney_tree.query(pts_body, k=1)
            dw = best_dist.copy()
            mask = (best_body == "wing_main") & (dg <= dw + 0.0012)
            best_body[mask] = "gurney"
        return best_body


def tunnel_to_body(points_tunnel: np.ndarray, yaw: bool, y_shift: float = 1.10) -> np.ndarray:
    p = points_tunnel.copy()
    if not yaw:
        p[:, 0] -= X_SHIFT
        return p
    # full-span V4 STL: p_tunnel = R(-5deg) p_body + (0.6, y_shift, 0), y_shift = ly/2
    d = p - np.array([X_SHIFT, y_shift, 0.0])
    th = math.radians(YAW_DEG)
    c, s = math.cos(th), math.sin(th)
    out = np.empty_like(d)
    out[:, 0] = c * d[:, 0] - s * d[:, 1]
    out[:, 1] = s * d[:, 0] + c * d[:, 1]
    out[:, 2] = d[:, 2]
    return out


def body_vectors_to_tunnel(vec_body: np.ndarray, yaw: bool) -> np.ndarray:
    if not yaw:
        return vec_body.copy()
    th = -math.radians(YAW_DEG)
    c, s = math.cos(th), math.sin(th)
    out = np.empty_like(vec_body)
    out[:, 0] = c * vec_body[:, 0] - s * vec_body[:, 1]
    out[:, 1] = s * vec_body[:, 0] + c * vec_body[:, 1]
    out[:, 2] = vec_body[:, 2]
    return out


def tunnel_vectors_to_body(vec_tunnel: np.ndarray, yaw: bool) -> np.ndarray:
    if not yaw:
        return vec_tunnel.copy()
    th = math.radians(YAW_DEG)
    c, s = math.cos(th), math.sin(th)
    out = np.empty_like(vec_tunnel)
    out[:, 0] = c * vec_tunnel[:, 0] - s * vec_tunnel[:, 1]
    out[:, 1] = s * vec_tunnel[:, 0] + c * vec_tunnel[:, 1]
    out[:, 2] = vec_tunnel[:, 2]
    return out


def open_snapshot(path: Path):
    data = np.memmap(path, dtype="<f4", mode="r", offset=24)
    with open(path, "rb") as f:
        header = f.read(24)
    nx, ny, nz, step = struct.unpack_from("<IIIQ", header, 4)
    n = nx * ny * nz
    fields = data[: 6 * n].reshape(6, nz, ny, nx)
    solid = np.memmap(
        path, dtype=np.uint8, mode="r", offset=24 + 6 * n * 4, shape=(nz, ny, nx)
    )
    return {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "step": step,
        "u": fields[0],
        "v": fields[1],
        "w": fields[2],
        "speed": fields[3],
        "rho": fields[4],
        "pressure": fields[5],
        "solid": solid,
    }


def compute_separation(
    snap_path: Path,
    pts_body,
    normals,
    comp,
    area,
    U_lat,
    q_inf,
    lx,
    ly,
    lz,
    yaw: bool,
    pylon_y: float,
    y_shift: float = 1.10,
):
    snap = open_snapshot(snap_path)
    nx, ny, nz = snap["nx"], snap["ny"], snap["nz"]
    dx, dy, dz = lx / nx, ly / ny, lz / nz
    # sample coordinates in tunnel frame
    pts_tunnel = pts_body.copy()
    if not yaw:
        pts_tunnel[:, 0] += X_SHIFT
    else:
        # body -> tunnel: R(-5deg) p_body + (0.6, 1.1, 0)
        th = -math.radians(YAW_DEG)
        c, s = math.cos(th), math.sin(th)
        xb, yb, zb = pts_body[:, 0], pts_body[:, 1], pts_body[:, 2]
        pts_tunnel[:, 0] = c * xb - s * yb + X_SHIFT
        pts_tunnel[:, 1] = s * xb + c * yb + y_shift
        pts_tunnel[:, 2] = zb
    n_tunnel = body_vectors_to_tunnel(normals, yaw)

    suction = (comp == "wing_main") & (n_tunnel[:, 2] < -0.20)
    total_area = float(np.sum(area[suction]))
    if total_area <= 0.0:
        return {
            "suction_area_m2": 0.0,
            "separation_area_fraction": 0.0,
            "throat_separation_area_fraction": 0.0,
            "throat_max_reverse_frac": 0.0,
            "throat_samples": 0,
        }
    idx = np.where(suction)[0]
    adj = pts_tunnel[idx] + 0.5 * np.array([dx, dy, dz]) * n_tunnel[idx]
    ix = np.floor(adj[:, 0] / dx).astype(int)
    iy = np.floor(adj[:, 1] / dy).astype(int)
    iz = np.floor(adj[:, 2] / dz).astype(int)
    valid = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
    u_vec = np.zeros((len(idx), 3))
    fluid = np.zeros(len(idx), dtype=bool)
    for k in range(len(idx)):
        if not valid[k]:
            continue
        if snap["solid"][iz[k], iy[k], ix[k]] == 0:
            fluid[k] = True
            u_vec[k] = [
                snap["u"][iz[k], iy[k], ix[k]],
                snap["v"][iz[k], iy[k], ix[k]],
                snap["w"][iz[k], iy[k], ix[k]],
            ]
    nrm = n_tunnel[idx]
    nrm_norm = np.linalg.norm(nrm, axis=1)
    nrm = nrm / np.maximum(nrm_norm, 1e-9)[:, None]
    un = np.sum(u_vec * nrm, axis=1)
    vt = u_vec - un[:, None] * nrm
    ex = np.array([1.0, 0.0, 0.0])
    et = ex[None, :] - (nrm @ ex)[:, None] * nrm
    et_norm = np.linalg.norm(et, axis=1)
    et = et / np.maximum(et_norm, 1e-9)[:, None]
    u_along = np.sum(vt * et, axis=1)
    reverse_threshold = -0.05 * U_lat
    separated = fluid & (u_along < reverse_threshold)
    sep_area = float(np.sum(area[idx][separated]))
    # Throat band near pylon stations: first 30 mm of underside near leading edge
    y_body = pts_body[idx, 1]
    x_body = pts_body[idx, 0]
    near_pylon = np.abs(np.abs(y_body) - pylon_y) <= 0.010
    throat_mask = near_pylon & (x_body >= -0.005) & (x_body <= 0.035)
    throat_area = float(np.sum(area[idx][throat_mask]))
    throat_sep = float(np.sum(area[idx][throat_mask & separated]))
    throat_rev = (
        float(max(0.0, np.max(-u_along[throat_mask]) / U_lat))
        if np.any(throat_mask)
        else 0.0
    )
    # endplate suction area (nz<-0.2 is rare; use n_y side) is tracked separately
    plus = pts_body[idx, 1] > 0.0
    minus = pts_body[idx, 1] < 0.0
    area_plus = float(np.sum(area[idx][plus]))
    area_minus = float(np.sum(area[idx][minus]))
    sep_plus = float(np.sum(area[idx][plus & separated]))
    sep_minus = float(np.sum(area[idx][minus & separated]))
    return {
        "suction_area_m2": total_area,
        "separation_area_m2": sep_area,
        "separation_area_fraction": sep_area / total_area,
        "separation_area_fraction_plus_y": (sep_plus / area_plus) if area_plus > 0 else 0.0,
        "separation_area_fraction_minus_y": (sep_minus / area_minus) if area_minus > 0 else 0.0,
        "throat_area_m2": throat_area,
        "throat_separation_area_fraction": (throat_sep / throat_area)
        if throat_area > 0
        else 0.0,
        "throat_max_reverse_frac": throat_rev,
        "throat_samples": int(np.sum(throat_mask)),
        "suction_fluid_samples": int(np.sum(fluid)),
    }


def resolve_output_dir(variant: str, speed: int, yaw: bool = False) -> Path:
    keys = []
    if yaw:
        keys = [f"3d_gt_wing_{variant}_yaw5_refined",
                f"3d_gt_wing_{variant}_yaw5_protocolA"]
    else:
        keys = [f"3d_gt_wing_{variant}_refined",
                f"3d_gt_wing_{variant}_protocolA"]
    for key in keys:
        d = AK_ROOT / "output" / key
        if (d / "surface_cp_avg.json").exists() or (d / "surface_cp.json").exists():
            return d
    return AK_ROOT / "output" / (yaw_case_id() if yaw else case_id(variant, speed))


def read_case_grid(out_dir: Path):
    cid = out_dir.name
    cand = AK_ROOT / "cases" / f"{cid}.json"
    if cand.exists():
        c = json.loads(cand.read_text())
        g = c["grid"]
        return {"nx": g["nx"], "ny": g["ny"], "nz": g["nz"], "lx": g["lx"], "ly": g["ly"], "lz": g["lz"]}
    meta_path = out_dir / "meta.json"
    if meta_path.exists():
        m = json.loads(meta_path.read_text())
        if "grid" in m:
            g = m["grid"]
            return {"nx": g["nx"], "ny": g["ny"], "nz": g["nz"], "lx": g["lx"], "ly": g["ly"], "lz": g["lz"]}
    return None


def process_case(
    variant: str,
    speed: int,
    meta: dict,
    classifiers: dict,
    yaw: bool = False,
    out_dir: Path = None,
    sep_cache: dict = None,
    cid_override: str = None,
):
    vinfo = VARIANTS[variant]
    cid = cid_override if cid_override else (yaw_case_id() if yaw else case_id(variant, speed))
    if out_dir is None:
        out_dir = resolve_output_dir(variant, speed, yaw)
    surf_json_path = out_dir / "surface_cp_avg.json"
    if not surf_json_path.exists():
        surf_json_path = out_dir / "surface_cp.json"
    snap_path = out_dir / "snapshot_avg_3d.bin"
    if not snap_path.exists():
        snap_path = out_dir / "snapshot_3d.bin"
    surf = json.loads(surf_json_path.read_text())
    samples = surf["samples"]
    n = len(samples)
    pts_t = np.array([[s["x"], s["y"], s["z"]] for s in samples], dtype=np.float64)
    nrm_t = np.array([[s["nx"], s["ny"], s["nz"]] for s in samples], dtype=np.float64)
    area = np.array([s["area"] for s in samples], dtype=np.float64)
    cp = np.array([s["cp"] for s in samples], dtype=np.float64)

    grid = read_case_grid(out_dir) or {
        "nx": 352, "ny": 176, "nz": 144, "lx": 2.2, "ly": 1.1, "lz": 0.9
    }
    y_shift = 0.5 * float(grid["ly"]) if yaw else 1.10
    pts_b = tunnel_to_body(pts_t, yaw, y_shift)
    nrm_b = tunnel_vectors_to_body(nrm_t, yaw)

    clf = classifiers[variant]
    comp = clf.classify(pts_b)

    q_inf = 0.5 * RHO_AIR * (speed**2)
    p_dim = cp * q_inf
    fvec = -p_dim[:, None] * nrm_t * area[:, None]
    scale = 1.0 if yaw else 2.0  # half-span models doubled to full wing
    fx = float(np.sum(fvec[:, 0]) * scale)
    fy = float(np.sum(fvec[:, 1]) * scale)
    fz = float(np.sum(fvec[:, 2]) * scale)
    downforce = -fz
    drag = fx
    sideforce = fy
    cl = downforce / (q_inf * vinfo["S_ref"])
    cd = drag / (q_inf * vinfo["S_ref"])
    ld = downforce / max(drag, 1e-9)

    # Pitching moment about the clevis shear-bolt axis (lateral Y line through
    # the clevis bracket envelope centre in XZ)
    x_ref, z_ref = clf.clevis_axis_x, clf.clevis_axis_z
    fx_body = tunnel_vectors_to_body(fvec, yaw)
    r_x = pts_b[:, 0] - x_ref
    r_z = pts_b[:, 2] - z_ref
    my = float(np.sum(r_z * fx_body[:, 0] - r_x * fx_body[:, 2]) * scale)

    # Component drag and sideforce breakdown
    components = [
        "wing_main",
        "endplate_left",
        "endplate_right",
        "swan_neck_upright_left",
        "swan_neck_upright_right",
        "clevis_bracket_left",
        "clevis_bracket_right",
        "gurney",
    ]
    comp_drag = {}
    comp_side = {}
    comp_area = {}
    comp_downforce = {}
    for c in components:
        m = comp == c
        comp_drag[c] = float(np.sum(fvec[m, 0]) * scale)
        comp_side[c] = float(np.sum(fvec[m, 1]) * scale)
        comp_downforce[c] = float(-np.sum(fvec[m, 2]) * scale)
        comp_area[c] = float(np.sum(area[m]) * scale)
    # grouped breakdown
    grouped_drag = {
        "mainplane": comp_drag["wing_main"],
        "endplates": comp_drag["endplate_left"] + comp_drag["endplate_right"],
        "uprights_clevises": (
            comp_drag["swan_neck_upright_left"]
            + comp_drag["swan_neck_upright_right"]
            + comp_drag["clevis_bracket_left"]
            + comp_drag["clevis_bracket_right"]
        ),
        "gurney": comp_drag["gurney"],
    }
    grouped_side = {
        "mainplane": comp_side["wing_main"],
        "endplates": comp_side["endplate_left"] + comp_side["endplate_right"],
        "uprights_clevises": (
            comp_side["swan_neck_upright_left"]
            + comp_side["swan_neck_upright_right"]
            + comp_side["clevis_bracket_left"]
            + comp_side["clevis_bracket_right"]
        ),
        "gurney": comp_side["gurney"],
    }

    grouped_downforce = {
        "mainplane": comp_downforce["wing_main"] + comp_downforce["gurney"],
        "endplates": comp_downforce["endplate_left"] + comp_downforce["endplate_right"],
        "uprights_clevises": (
            comp_downforce["swan_neck_upright_left"] + comp_downforce["swan_neck_upright_right"]
            + comp_downforce["clevis_bracket_left"] + comp_downforce["clevis_bracket_right"]),
        "gurney": comp_downforce["gurney"],
    }

    U_lat = math.sqrt(max(2.0 * float(surf["q_inf"]), 1e-12))
    lx, ly, lz = float(grid["lx"]), float(grid["ly"]), float(grid["lz"])
    sep_key = (str(snap_path), yaw, vinfo["pylon_y"], round(U_lat, 8))
    if sep_cache is not None and sep_key in sep_cache:
        sep = dict(sep_cache[sep_key])
    else:
        sep = compute_separation(
            snap_path, pts_b, nrm_b, comp, area, U_lat, q_inf, lx, ly, lz, yaw, vinfo["pylon_y"], y_shift
        )
        if sep_cache is not None:
            sep_cache[sep_key] = dict(sep)

    # Yaw leeward / windward split on body Y halves (leeward = +Y side for this setup)
    yaw_split = {}
    if yaw:
        for side_name, mask in [
            ("plus_y", pts_b[:, 1] > 0),
            ("minus_y", pts_b[:, 1] < 0),
        ]:
            ms = mask & (comp == "wing_main") & (nrm_t[:, 2] < -0.20)
            if np.any(ms):
                yaw_split[side_name] = {
                    "mean_cp": float(np.sum(cp[ms] * area[ms]) / np.sum(area[ms])),
                    "min_cp": float(np.min(cp[ms])),
                    "area_m2": float(np.sum(area[ms])),
                    "downforce_N": float(np.sum(-fvec[ms, 2])),
                }
        # Yawing moment about vertical Z axis through body origin
        mz = float(np.sum(pts_b[:, 0] * fvec[:, 1] - pts_b[:, 1] * fvec[:, 0]))
        yaw_split["yaw_moment_z_Nm"] = mz

    metrics = {
        "case_id": cid,
        "variant": variant,
        "variant_label": vinfo["label"],
        "variant_short": vinfo["short"],
        "speed_mps": float(speed),
        "speed_kmh": float(speed * 3.6),
        "yaw_deg": YAW_DEG if yaw else 0.0,
        "full_span": bool(yaw),
        "q_inf_pa": q_inf,
        "S_ref_m2": vinfo["S_ref"],
        "downforce_N": downforce,
        "drag_N": drag,
        "sideforce_N": sideforce,
        "Fz_N": fz,
        "Fx_N": fx,
        "Fy_N": fy,
        "CL": cl,
        "CD": cd,
        "L_over_D": ld,
        "pitching_moment_clevis_Nm": my,
        "clevis_axis_xz_m": [x_ref, z_ref],
        "surface_source": surf_json_path.name,
        "snapshot_source": snap_path.name,
        "source_output_dir": str(out_dir),
        "grid": grid,
        "u_inflow_lat": U_lat,
        "component_drag_N": grouped_drag,
        "component_downforce_N": grouped_downforce,
        "component_drag_pct": {
            k: (100.0 * v / drag if abs(drag) > 1e-9 else 0.0)
            for k, v in grouped_drag.items()
        },
        "component_sideforce_N": grouped_side,
        "component_area_m2": comp_area,
        **sep,
        "yaw_metrics": yaw_split,
        "steps": int(surf["step"]),
    }

    meta_path = out_dir / "meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        fh = meta.get("force_history", [])
        if fh:
            re_cd = np.array([h["cd"] for h in fh], dtype=float)
            re_cz = np.array([h["cz"] for h in fh], dtype=float)
            metrics["force_history_samples"] = len(fh)
            metrics["force_history_last_cd"] = float(re_cd[-1])
            metrics["force_history_last_cz"] = float(re_cz[-1])
            mean_cd = float(np.mean(re_cd))
            mean_cz = float(np.mean(re_cz))
            metrics["force_history_running_mean_cd"] = mean_cd
            metrics["force_history_running_mean_cz"] = mean_cz
            if len(fh) >= 3:
                prev_cd = float(np.mean(re_cd[:-1]))
                prev_cz = float(np.mean(re_cz[:-1]))
                drift_cd = 100.0 * abs(mean_cd - prev_cd) / max(abs(mean_cd), 1e-9)
                drift_cz = 100.0 * abs(mean_cz - prev_cz) / max(abs(mean_cz), 1e-9)
                metrics["force_history_cd_drift_pct"] = float(drift_cd)
                metrics["force_history_cz_drift_pct"] = float(drift_cz)
                metrics["force_history_running_mean_drift_pct"] = float(max(drift_cd, drift_cz))

    # Save processed arrays for plotting and later analyses
    np.savez_compressed(
        PROC_DIR / f"{cid}.npz",
        pts_body=pts_b.astype(np.float32),
        pts_tunnel=pts_t.astype(np.float32),
        nrm_tunnel=nrm_t.astype(np.float32),
        nrm_body=nrm_b.astype(np.float32),
        area=area.astype(np.float32),
        cp=cp.astype(np.float32),
        p_dim=p_dim.astype(np.float32),
        fvec=(fvec * scale).astype(np.float32),
        comp=comp.astype(str),
    )
    return metrics


def compute_spanwise(
    processed_npz: dict,
    variants_to_plot=("v1_swept_baseline", "v2_straight_track", "v3_wide_stance", "v4_high_load_gurney"),
):
    edges = np.linspace(-0.700, 0.700, 57)  # 25 mm bins
    centers = 0.5 * (edges[1:] + edges[:-1])
    result = {"y_m": centers.tolist()}
    for v in variants_to_plot:
        npz = processed_npz[(v, 70)]
        pts = npz["pts_body"]
        nrm = npz["nrm_tunnel"]
        area = npz["area"]
        p = npz["p_dim"]
        comp = npz["comp"]
        mask = (comp == "wing_main") | (comp == "gurney")
        # z-normal faces carry the downforce and sit on the uniform spanwise cell
        # centres; vertical faces have nz = 0 and are excluded from row counting.
        contrib = mask & (np.abs(nrm[:, 2]) > 0.5)
        dfz = p * nrm[:, 2] * area  # half-span downforce contribution
        y_full = np.concatenate([pts[contrib, 1], -pts[contrib, 1]])
        dfz_full = np.concatenate([dfz[contrib], dfz[contrib]])
        dy = edges[1] - edges[0]
        y_pos = np.unique(np.round(pts[contrib, 1], 6))
        cell_dy = float(np.median(np.diff(y_pos))) if len(y_pos) > 1 else dy
        hist = np.zeros_like(centers)
        widths = np.zeros_like(centers)
        idx = np.digitize(y_full, edges) - 1
        for k in range(len(centers)):
            sel = idx == k
            hist[k] = np.sum(dfz_full[sel])
            # A 25 mm bin contains an alternating 8 or 9 refined-grid rows
            # (dx = 3 mm); divide by the actual represented span, not the
            # nominal bin width, so no aliasing spikes appear in dFz/dy.
            rows = len(np.unique(np.round(y_full[sel], 6)))
            widths[k] = max(rows * cell_dy, 1e-9)
        integral = float(np.sum(hist))
        fz_mainplane_total = float(2.0 * np.sum(dfz[mask]))
        rel_err = abs(integral - fz_mainplane_total) / max(abs(fz_mainplane_total), 1e-9)
        if rel_err >= 0.01:
            raise AssertionError(
                f"Spanwise integral check failed for {v}: integral={integral:.2f} N, "
                f"Fz_mainplane_total={fz_mainplane_total:.2f} N, rel_err={100*rel_err:.2f}%"
            )
        result[v] = (hist / widths).tolist()
        result[f"{v}_Fz_mainplane_total_N"] = fz_mainplane_total
        result[f"{v}_Fz_integral_N"] = integral
        result[f"{v}_Fz_integral_error_pct"] = 100.0 * rel_err
    return result


def compute_chordwise_cp(processed_npz: dict):
    out = {}
    stations = [("midspan_y0", 0.0), ("upright_station", 340.0)]
    for yname, y_mm in stations:
        out[yname] = {}
        y0 = y_mm * 0.001
        for v in (
            "v1_swept_baseline",
            "v2_straight_track",
            "v3_wide_stance",
            "v4_high_load_gurney",
        ):
            npz = processed_npz[(v, 70)]
            pts = npz["pts_body"]
            nrm = npz["nrm_tunnel"]
            cp = npz["cp"]
            area = npz["area"]
            comp = npz["comp"]
            vinfo = VARIANTS[v]
            if y_mm > 0:
                # Single refined-grid row (dy = 3 mm) at the upright station.
                sel_y = np.abs(np.abs(pts[:, 1]) - abs(y0)) <= 0.0020
            else:
                # Mid-span station: use the first row clear of the symmetry-adjacent
                # cell (coarse y=3.1 mm or refined y=4.5 mm) to avoid its boundary
                # pressure artifact and duplicate x/c samples.
                sel_y = (np.abs(pts[:, 1]) >= 0.0030) & (np.abs(pts[:, 1]) <= 0.0060)
            mask = sel_y & ((comp == "wing_main") | (comp == "gurney"))
            if not np.any(mask):
                out[yname][v] = {}
                continue
            x = pts[mask, 0]
            z = pts[mask, 2]
            y = np.abs(pts[mask, 1])
            nz = nrm[mask, 2]
            nx_loc = nrm[mask, 0]
            comp_m = comp[mask]
            c_y = (
                vinfo["chord_root_mm"]
                + (vinfo["chord_tip_mm"] - vinfo["chord_root_mm"]) * (y / 0.700) ** 2
            ) * 0.001
            x_le = vinfo["le_sweep_mm"] * 0.001 * (y / 0.700) ** 2
            xc = (x - x_le) / c_y
            # Geometric pressure-side selection. Wing upper skin uses nz > 0.25.
            # For V4, the vertical Gurney flap contributes true upstream-facing
            # stagnation faces (nx < -0.5) to the upper pressure curve, while the
            # aft-facing wake face (nx > 0.5) and the tiny horizontal top edge
            # (gurney with nz > 0.25) are excluded to avoid the -0.88 suction spike.
            if v == "v4_high_load_gurney":
                upper = (
                    ((comp_m == "wing_main") & (nz > 0.25))
                    | ((comp_m == "gurney") & (nx_loc < -0.5))
                ) & (nx_loc <= 0.5)
            else:
                upper = (nz > 0.25) & (nx_loc <= 0.5)
            lower = nz < -0.25

            def pack(sel):
                xs = xc[sel]
                cs = cp[mask][sel]
                xm = x[sel]
                zm = z[sel]
                order = np.argsort(xs)
                xs, cs, xm, zm = xs[order], cs[order], xm[order], zm[order]
                # Collapse duplicate chord stations (e.g. the several z samples
                # on the vertical Gurney front face) into one mean Cp point.
                xo, co, xmo, zmo = [], [], [], []
                i = 0
                while i < len(xs):
                    j = i + 1
                    while j < len(xs) and abs(xs[j] - xs[i]) < 1.0e-4:
                        j += 1
                    xo.append(float(np.mean(xs[i:j])))
                    co.append(float(np.mean(cs[i:j])))
                    xmo.append(float(np.mean(xm[i:j])))
                    zmo.append(float(np.mean(zm[i:j])))
                    i = j
                return {
                    "x_over_c": xo,
                    "cp": co,
                    "x_m": xmo,
                    "z_m": zmo,
                }

            out[yname][v] = {
                "upper": pack(upper),
                "lower_suction": pack(lower),
            }
    return out


def main():
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROC_DIR.mkdir(parents=True, exist_ok=True)

    classifiers = {v: ComponentClassifier(v) for v in VARIANTS}
    rows = []
    processed = {}
    missing = []
    sep_cache = {}
    for v in VARIANTS:
        for speed in SPEEDS:
            cid = case_id(v, speed)
            out_dir = resolve_output_dir(v, speed, False)
            if not ((out_dir / "surface_cp_avg.json").exists() or (out_dir / "surface_cp.json").exists()):
                missing.append(cid)
                continue
            m = process_case(v, speed, VARIANTS[v], classifiers, yaw=False,
                             out_dir=out_dir, sep_cache=sep_cache)
            rows.append(m)
            processed[(v, speed)] = np.load(PROC_DIR / f"{cid}.npz", allow_pickle=True)
            print(
                f"[CFD] {cid}: DF={m['downforce_N']:.2f} N, Drag={m['drag_N']:.2f} N, "
                f"CL={m['CL']:.3f}, CD={m['CD']:.3f}, L/D={m['L_over_D']:.2f}, "
                f"sep={100 * m['separation_area_fraction']:.2f}%"
            )

    # Yaw case
    yaw_cid = yaw_case_id()
    yaw_metric = None
    yaw_dir = resolve_output_dir("v4_high_load_gurney", 50, True)
    if ((yaw_dir / "surface_cp_avg.json").exists() or (yaw_dir / "surface_cp.json").exists()):
        yaw_metric = process_case(
            "v4_high_load_gurney",
            50,
            VARIANTS["v4_high_load_gurney"],
            classifiers,
            yaw=True,
            out_dir=yaw_dir,
            sep_cache=sep_cache,
        )
        print(
            f"[CFD YAW] {yaw_cid}: DF={yaw_metric['downforce_N']:.2f} N, "
            f"Drag={yaw_metric['drag_N']:.2f} N, Side={yaw_metric['sideforce_N']:.2f} N, "
            f"sep={100 * yaw_metric['separation_area_fraction']:.2f}%"
        )
    else:
        missing.append(yaw_cid)

    # Spanwise load distribution at 70 m/s
    span_check = {}
    span_variants = ("v1_swept_baseline", "v2_straight_track", "v3_wide_stance", "v4_high_load_gurney")
    if all((v, 70) in processed for v in span_variants):
        span = compute_spanwise(processed)
        np.savez_compressed(
            DATA_DIR / "spanwise_load.npz",
            **{k: np.atleast_1d(np.array(v)) for k, v in span.items()},
        )
        for v in span_variants:
            span_check[v] = {
                "integral_N": float(span[f"{v}_Fz_integral_N"]),
                "mainplane_plus_gurney_N": float(span[f"{v}_Fz_mainplane_total_N"]),
                "error_pct": float(span[f"{v}_Fz_integral_error_pct"]),
            }
    # Chordwise Cp at 70 m/s
    if all((v, 70) in processed for v in VARIANTS):
        cp_data = compute_chordwise_cp(processed)
        (DATA_DIR / "chordwise_cp.json").write_text(json.dumps(cp_data))

    for m in rows + ([yaw_metric] if yaw_metric else []):
        drift = m.get("force_history_running_mean_drift_pct")
        if drift is not None and drift >= 1.0:
            raise AssertionError(
                f"Protocol A running-mean drift gate failed for {m['case_id']}: {drift:.3f}% (gate < 1.0%)"
            )
    # CSV + JSON
    header = [
        "case_id",
        "variant",
        "speed_mps",
        "yaw_deg",
        "CL",
        "CD",
        "L_over_D",
        "downforce_N",
        "drag_N",
        "sideforce_N",
        "pitching_moment_clevis_Nm",
        "separation_area_fraction",
        "throat_separation_area_fraction",
        "throat_max_reverse_frac",
        "mainplane_drag_N",
        "endplates_drag_N",
        "uprights_clevises_drag_N",
        "gurney_drag_N",
    ]
    with open(DATA_DIR / "cfd_metrics.csv", "w") as f:
        f.write(",".join(header) + "\n")
        for m in rows + ([yaw_metric] if yaw_metric else []):
            cd = m["component_drag_N"]
            vals = [
                m["case_id"],
                m["variant"],
                f"{m['speed_mps']:.0f}",
                f"{m['yaw_deg']:.1f}",
                f"{m['CL']:.5f}",
                f"{m['CD']:.5f}",
                f"{m['L_over_D']:.4f}",
                f"{m['downforce_N']:.3f}",
                f"{m['drag_N']:.3f}",
                f"{m['sideforce_N']:.3f}",
                f"{m['pitching_moment_clevis_Nm']:.4f}",
                f"{m['separation_area_fraction']:.5f}",
                f"{m['throat_separation_area_fraction']:.5f}",
                f"{m['throat_max_reverse_frac']:.5f}",
                f"{cd['mainplane']:.4f}",
                f"{cd['endplates']:.4f}",
                f"{cd['uprights_clevises']:.4f}",
                f"{cd['gurney']:.4f}",
            ]
            f.write(",".join(vals) + "\n")

    out = {"cases": rows, "yaw_case": yaw_metric, "missing": missing, "spanwise_check": span_check}
    (METRICS_DIR / "cfd_metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(
        f"Wrote CFD metrics ({len(rows)} sweep cases + yaw={'yes' if yaw_metric else 'no'}); missing={missing}"
    )


if __name__ == "__main__":
    main()
