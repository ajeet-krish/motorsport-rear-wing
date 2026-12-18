#!/usr/bin/env python3
"""Derive focused engineering metrics: swan-neck suction dip, leading-edge suction retention, Gurney recovery."""

import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "analysis/data"
METRICS = ROOT / "analysis/metrics"


def main():
    out = {"spanwise_dip": {}, "suction_retention": {}, "gurney_recovery": {}}
    span_path = DATA / "spanwise_load.npz"
    if span_path.exists():
        d = np.load(span_path)
        y = d["y_m"] * 1000.0
        for v in ("v1_swept_baseline", "v2_straight_track", "v4_high_load_gurney"):
            if v not in d:
                continue
            load = d[v]
            station = np.abs(np.abs(y) - 340.0) <= 27.0
            neighbor = ((np.abs(y) >= 240.0) & (np.abs(y) <= 300.0)) | (
                (np.abs(y) >= 380.0) & (np.abs(y) <= 440.0)
            )
            st = float(np.mean(load[station]))
            nb = float(np.mean(load[neighbor]))
            out["spanwise_dip"][v] = {
                "station_mean_dFz_dy_N_per_m": st,
                "neighbor_mean_dFz_dy_N_per_m": nb,
                "dip_pct": 100.0 * (1.0 - st / max(abs(nb), 1e-9)) if nb != 0 else 0.0,
            }
    cp_path = DATA / "chordwise_cp.json"
    if cp_path.exists():
        cp = json.loads(cp_path.read_text())
        mid = cp.get("midspan_y0", {})
        up = cp.get("upright_station", {})
        for v in ("v1_swept_baseline", "v2_straight_track", "v4_high_load_gurney"):

            def stats(st):
                lo = st.get("lower_suction", {})
                xc = np.array(lo.get("x_over_c", []))
                c = np.array(lo.get("cp", []))
                if len(xc) == 0:
                    return None
                m = (xc >= 0.05) & (xc <= 0.45)
                mte = (xc >= 0.85) & (xc <= 1.02)
                return {
                    "mean_cp_le": float(np.mean(c[m])) if np.any(m) else None,
                    "min_cp_le": float(np.min(c[m])) if np.any(m) else None,
                    "mean_cp_te": float(np.mean(c[mte])) if np.any(mte) else None,
                }

            sm = stats(mid.get(v, {}))
            su = stats(up.get(v, {}))
            if sm and su:
                out["suction_retention"][v] = {
                    "midspan": sm,
                    "upright_station": su,
                    "suction_retention_ratio": su["mean_cp_le"] / sm["mean_cp_le"]
                    if sm["mean_cp_le"] not in (None, 0)
                    else None,
                    "min_cp_retention_ratio": su["min_cp_le"] / sm["min_cp_le"]
                    if sm["min_cp_le"] not in (None, 0)
                    else None,
                }
            if sm and sm.get("mean_cp_te") is not None:
                out["gurney_recovery"][v] = {
                    "midspan_mean_cp_te": sm["mean_cp_te"],
                    "midspan_mean_cp_le": sm["mean_cp_le"],
                }
    (METRICS / "derived_metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    print("Wrote derived metrics")


if __name__ == "__main__":
    main()
