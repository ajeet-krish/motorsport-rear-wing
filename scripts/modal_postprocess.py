#!/usr/bin/env python3
"""Classify full-span modal results from CrucibleFEA binary mode shapes."""

import json
import math
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CR_ROOT = Path("/Users/ajeet/Projects/Crucible-FEA")
METRICS = ROOT / "analysis/metrics"


def read_nodes(msh_path: Path):
    lines = msh_path.read_text().splitlines()
    i = 0
    nodes = []
    while i < len(lines):
        if lines[i].strip() == "$Nodes":
            i += 1
            header = lines[i].split()
            n = int(header[1])
            i += 1
            count = int(lines[i - 1].split()[3])
            # tags may span lines; gather exactly count ints
            tags = []
            while len(tags) < count:
                tags.extend(int(x) for x in lines[i].split())
                i += 1
            coords = []
            for _ in range(count):
                parts = lines[i].split()
                coords.append([float(parts[0]), float(parts[1]), float(parts[2])])
                i += 1
            nodes = np.array(coords)
            break
        i += 1
    return nodes


def load_modes(bin_path: Path, n_nodes: int):
    data = bin_path.read_bytes()
    nm, nn = struct.unpack_from("<ii", data, 0)
    arr = np.frombuffer(data, dtype="<f4", offset=8)
    arr = arr.reshape(nm, nn, 3)
    return arr


def classify_mode(nodes, disp):
    # disp shape (nnodes,3)
    ux, uy, uz = disp[:, 0], disp[:, 1], disp[:, 2]
    wing = nodes[:, 2] > 0.20
    tip_r = nodes[:, 1] > 0.66
    tip_l = nodes[:, 1] < -0.66
    tip = tip_r | tip_l
    vertical_tip_rms = float(np.sqrt(np.mean(uz[tip] ** 2))) if np.any(tip) else 0.0
    lateral_tip_rms = float(np.sqrt(np.mean(uy[tip] ** 2))) if np.any(tip) else 0.0
    # twist at each tip using extreme chord nodes
    twist_vals = []
    vertical_diff = []
    side_mean_uz = []
    for side in (1, -1):
        sel = (side * nodes[:, 1] > 0.685) & (nodes[:, 2] > 0.20)
        if np.count_nonzero(sel) < 2:
            continue
        xs = nodes[sel, 0]
        zs = uz[sel]
        le = np.argmin(xs)
        te = np.argmax(xs)
        dx = xs[te] - xs[le]
        side_mean_uz.append(float(np.mean(zs)))
        if dx > 0.05:
            twist_vals.append(math.degrees(math.atan2(zs[te] - zs[le], dx)))
            vertical_diff.append(abs(zs[te] - zs[le]))
    twist_deg = float(np.mean(np.abs(twist_vals))) if twist_vals else 0.0
    max_disp = float(np.max(np.abs(disp))) + 1e-12
    twist_ratio = (math.radians(twist_deg) * 0.26) / max_disp if twist_deg else 0.0
    # symmetry checks between paired nodes on +y and -y
    pos = nodes[:, 1] > 0.02
    neg = nodes[:, 1] < -0.02
    # nearest matching y? mirrored mesh nodes pair by same x,z, opposite y
    if np.any(pos) and np.any(neg):
        # average uz at wing +y/-y
        pos_w = pos & wing
        neg_w = neg & wing
        sym_uz = (
            float(np.mean(uz[pos_w]) * np.mean(uz[neg_w]))
            if np.any(pos_w) and np.any(neg_w)
            else 0.0
        )
        sym_uy = (
            float(np.mean(uy[pos_w]) * np.mean(uy[neg_w]))
            if np.any(pos_w) and np.any(neg_w)
            else 0.0
        )
    else:
        sym_uz = sym_uy = 0.0
    return {
        "vertical_tip_rms": vertical_tip_rms,
        "lateral_tip_rms": lateral_tip_rms,
        "tip_twist_deg_per_unit": twist_deg,
        "twist_ratio": twist_ratio,
        "max_abs_disp": max_disp,
        "max_ux": float(np.max(np.abs(ux[wing]))) if np.any(wing) else 0.0,
        "max_uz": float(np.max(np.abs(uz[wing]))) if np.any(wing) else 0.0,
        "max_uy": float(np.max(np.abs(uy[wing]))) if np.any(wing) else 0.0,
        "le_te_vertical_diff": float(np.max(vertical_diff)) if vertical_diff else 0.0,
        "mean_tip_abs_uz": float(np.mean(np.abs(side_mean_uz)))
        if side_mean_uz
        else 0.0,
        "sym_uz_product": sym_uz,
        "sym_uy_product": sym_uy,
    }


def classify_character(m, prev_counts):
    # Lateral sway: tip lateral displacement dominates and is antisymmetric in uy
    if (
        m["lateral_tip_rms"] > 1.4 * m["vertical_tip_rms"]
        and m["max_uy"] >= 0.6 * m["max_uz"]
    ):
        cat = "lateral sway"
    elif m["max_uy"] > 0.9 * m["max_uz"] and m["max_ux"] > 0.9 * m["max_uz"]:
        cat = "upright / local lateral mode"
    elif m["sym_uz_product"] < -1e-4 and m["vertical_tip_rms"] > 0.1:
        cat = "antisymmetric wing bending (roll)"
    elif (
        m["mean_tip_abs_uz"] > 1e-6
        and m["le_te_vertical_diff"] / m["mean_tip_abs_uz"] > 3.0
    ):
        cat = "torsional twist"
    elif m["vertical_tip_rms"] > 0.02:
        cat = "vertical bending"
    else:
        cat = "localised wing/pylon mode"
    n = prev_counts.get(cat, 0) + 1
    prev_counts[cat] = n
    ords = {1: "first", 2: "second", 3: "third", 4: "fourth"}
    return f"{ords.get(n, str(n))} {cat}"


def process_variant(tag, msh_path, summary_path, bin_path):
    nodes = read_nodes(msh_path)
    summary = json.loads(summary_path.read_text())
    modes = load_modes(bin_path, len(nodes))
    prev = {}
    out_modes = []
    for j in range(modes.shape[0]):
        m = classify_mode(nodes, modes[j])
        m["frequency_hz"] = summary["frequencies_hz"][j]
        m["character"] = classify_character(m, prev)
        out_modes.append(m)
    return {
        "tag": tag,
        "msh": str(msh_path),
        "nodes": len(nodes),
        "frequencies_hz": summary["frequencies_hz"],
        "modes": out_modes,
        "mass_total_kg": summary.get("mass_total_kg"),
    }


def main():
    METRICS.mkdir(parents=True, exist_ok=True)
    out = {}
    configs = [
        (
            "v1_swept_baseline",
            CR_ROOT / "cad/gt_wing_v1_swept_baseline_full.msh",
            CR_ROOT / "output/gt_wing_study/modal_v1/modal_summary.json",
            CR_ROOT / "output/gt_wing_study/modal_v1/modal_mode_shapes.bin",
        ),
        (
            "v3_wide_stance",
            Path(
                "/Users/ajeet/Projects/Crucible-FEA/cad/gt_wing_v3_wide_stance_full.msh"
            ),
            CR_ROOT / "output/gt_wing_study/modal_v3/modal_summary.json",
            CR_ROOT / "output/gt_wing_study/modal_v3/modal_mode_shapes.bin",
        ),
        (
            "v1_swept_baseline_hollow",
            CR_ROOT / "cad/gt_wing_v1_swept_baseline_full.msh",
            CR_ROOT / "output/gt_wing_study/modal_v1_hollow/modal_summary.json",
            CR_ROOT / "output/gt_wing_study/modal_v1_hollow/modal_mode_shapes.bin",
        ),
    ]
    for tag, msh, summ, binp in configs:
        if not (summ.exists() and binp.exists()):
            print(f"[SKIP] modal output missing for {tag}")
            continue
        res = process_variant(tag, msh, summ, binp)
        out[tag] = res
        print(
            f"== {tag}: "
            + ", ".join(
                f"{m['frequency_hz']:.1f} Hz ({m['character']})" for m in res["modes"]
            )
        )
    (METRICS / "modal_metrics.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
