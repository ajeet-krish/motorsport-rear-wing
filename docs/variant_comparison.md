# GT Swan-Neck Rear Wing Rev B Variant Comparison

All values are measured from the Rev B SolidCraft models after the DFM geometry update and are mirrored in `audit/verification.json`.

| Metric | V1 Swept Baseline | V2 Straight Track | V3 Wide Stance | V4 High-Load Gurney |
|---|---:|---:|---:|---:|
| Wingspan (mm) | 1400.0 | 1400.0 | 1400.0 | 1400.0 |
| Root chord / Tip chord (mm) | 260 / 230 | 260 / 260 | 260 / 230 | 260 / 230 |
| Leading-edge sweep offset (mm / deg) | 35 / 2.862 | 0 / 0.000 | 35 / 2.862 | 35 / 2.862 |
| Nominal angle of attack (deg) | 8.0 | 8.0 | 8.0 | 12.0 |
| Upright stance, center to center (mm) | 680.0 | 680.0 | 980.0 | 680.0 |
| Gurney flap height (mm) | 0.0 | 0.0 | 0.0 | 12.0 |
| Projected planform area (m2) | 0.34687 | 0.36072 | 0.34687 | 0.34354 |
| Wetted aero surface area (m2) | 1.0601 | 1.0876 | 1.0580 | 1.0922 |
| Mainplane volume (cm3) | 7301.35 | 7881.41 | 7301.35 | 7342.23 |
| Endplate volume, 2X total (cm3) | 363.80 | 362.41 | 363.80 | 363.80 |
| Upright volume, 2X total (cm3) | 910.64 | 916.93 | 903.52 | 861.70 |
| Clevis mount volume, 2X total (cm3) | 92.93 | 92.78 | 93.09 | 93.51 |
| Dry assembly mass (kg) | 14.701 | 15.615 | 14.681 | 14.628 |
| Leading-edge throat clearance (mm) | 18.002 | 18.828 | 17.486 | 17.991 |
| Closed watertight bodies (7 of 7) | PASS | PASS | PASS | PASS |
| Pairwise solid interference count | 0 | 0 | 0 | 0 |
| Tongue to clevis slot clearance per side (mm) | 0.25 | 0.25 | 0.25 | 0.25 |

## Notes

- Mass basis: CFRP 1550 kg/m3 for `wing_main` and endplates; 7075-T6 aluminum 2810 kg/m3 for the monolithic `swan_neck_upright_left/right` and `clevis_bracket_left/right`. Unmodeled reference fasteners are listed as REF and excluded from the computed dry mass.
- Wetted area is measured from the clearance-closed single-shell CFD fuse for each Rev B variant.
- Projected planform area is the XY projection of `wing_main` including the integral V4 Gurney flap.
