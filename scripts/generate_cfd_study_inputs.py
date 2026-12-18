#!/usr/bin/env python3
"""Generate the 13 GT rear wing CFD case JSONs and the full-span V4 yaw STL."""

import copy
import json
import math
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AK_ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
U_REF = 55.6
U_LAT_REF = 0.06
MIN_TAU = 0.50002
OMEGA_MAX = 1.99995

VARIANTS = {
    "v1_swept_baseline": {
        "name": "V1 Swept Baseline",
        "stl": "cad/gt_wing_v1_swept_baseline_half.stl",
    },
    "v2_straight_track": {
        "name": "V2 Straight Track",
        "stl": "cad/gt_wing_v2_straight_track_half.stl",
    },
    "v3_wide_stance": {
        "name": "V3 Wide Stance",
        "stl": "cad/gt_wing_v3_wide_stance_half.stl",
    },
    "v4_high_load_gurney": {
        "name": "V4 High Load Gurney",
        "stl": "cad/gt_wing_v4_high_load_gurney_half.stl",
    },
}


def write_sweep_cases():
    base = json.loads((AK_ROOT / "cases/3d_gt_wing_v1_swept_baseline.json").read_text())
    for vk, vd in VARIANTS.items():
        for speed in (30, 50, 70):
            c = copy.deepcopy(base)
            cid = f"3d_gt_wing_{vk}_u{speed}"
            u = U_LAT_REF * speed / U_REF
            c["id"] = cid
            c["name"] = f"3D GT Swan-Neck Wing {vd['name']} {speed} m/s (Re 50k)"
            c["geometry"] = [
                {
                    "id": f"geo-gt-wing-{vk}-u{speed}",
                    "name": f"GT Wing {vd['name']} Half-Span {speed} m/s",
                    "visible": True,
                    "kind": {"MeshFile": {"path": vd["stl"], "format": "Stl"}},
                }
            ]
            c["fluid"]["u_inflow"] = u
            c["fluid"]["reynolds"] = 50000.0
            c["boundaries"][0]["kind"]["VelocityInlet"]["velocity"] = [u, 0.0, 0.0]
            c["min_tau"] = MIN_TAU
            c["omega_max"] = OMEGA_MAX
            (AK_ROOT / f"cases/{cid}.json").write_text(json.dumps(c, indent=2) + "\n")


def build_yaw_stl():
    half = AK_ROOT / "cad/gt_wing_v4_high_load_gurney_half.stl"
    data = half.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    arr = np.frombuffer(
        data,
        dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]),
        count=n,
        offset=84,
    )
    tri = arr["v"].reshape(-1, 3, 3).astype(np.float64)
    body = tri.copy()
    body[:, :, 0] -= 0.60
    mir = body.copy()
    mir[:, :, 1] *= -1.0
    mir = mir[:, [0, 2, 1], :]
    allt = np.concatenate([body, mir], axis=0)
    th = math.radians(-5.0)
    c, s = math.cos(th), math.sin(th)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    rot = allt @ R.T + np.array([0.60, 1.10, 0.0])
    nrm = np.cross(rot[:, 1] - rot[:, 0], rot[:, 2] - rot[:, 0])
    ln = np.linalg.norm(nrm, axis=1)
    nrm = nrm / np.maximum(ln, 1e-12)[:, None]
    out = AK_ROOT / "cad/gt_wing_v4_high_load_gurney_full_yaw5.stl"
    with out.open("wb") as f:
        f.write(b"GT V4 full-span 5 deg yaw geometry for AK-Vortex".ljust(80, b" "))
        f.write(struct.pack("<I", len(rot)))
        rec = np.zeros(
            len(rot), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])
        )
        rec["n"] = nrm.astype(np.float32)
        rec["v"] = rot.reshape(-1, 9).astype(np.float32)
        f.write(rec.tobytes())


def write_yaw_case():
    base = json.loads((AK_ROOT / "cases/3d_gt_wing_v1_swept_baseline.json").read_text())
    c = copy.deepcopy(base)
    u = U_LAT_REF * 50 / U_REF
    c["id"] = "3d_gt_wing_v4_high_load_gurney_yaw5_u50"
    c["name"] = (
        "3D GT Swan-Neck Wing V4 High Load Gurney Full-Span 5 deg Yaw 50 m/s (Re 50k)"
    )
    c["grid"] = {"nx": 352, "ny": 352, "nz": 144, "lx": 2.2, "ly": 2.2, "lz": 0.9}
    c["geometry"] = [
        {
            "id": "geo-gt-wing-v4-yaw5",
            "name": "GT Wing V4 High Load Gurney Full-Span Yaw 5 deg",
            "visible": True,
            "kind": {
                "MeshFile": {
                    "path": "cad/gt_wing_v4_high_load_gurney_full_yaw5.stl",
                    "format": "Stl",
                }
            },
        }
    ]
    c["fluid"]["u_inflow"] = u
    c["fluid"]["reynolds"] = 50000.0
    c["boundaries"][0]["kind"]["VelocityInlet"]["velocity"] = [u, 0.0, 0.0]
    c["min_tau"] = MIN_TAU
    c["omega_max"] = OMEGA_MAX
    (AK_ROOT / "cases/3d_gt_wing_v4_high_load_gurney_yaw5_u50.json").write_text(
        json.dumps(c, indent=2) + "\n"
    )


def main():
    write_sweep_cases()
    build_yaw_stl()
    write_yaw_case()
    print("Generated 12 speed-sweep cases, yaw case, and full-span yaw STL")


if __name__ == "__main__":
    main()
