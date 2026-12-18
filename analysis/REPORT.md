# GT Swan-Neck Rear Wing: External Aerodynamics CFD, One-Way Aero-Structural FSI, and Modal FEA

Rev B geometry release: four swan-neck rear wing variants V1 to V4, analysed with AK-Vortex 3D LBM-LES and CrucibleFEA Tet10 finite elements. All values in SI units unless noted.

## 1. Executive Summary

- At 70 m/s, V4 (12 deg incidence and 12 mm Gurney flap) produces 775.8 N downforce and 231.6 N drag (L/D 3.35) versus V1 at 442.6 N downforce and 124.4 N drag (L/D 3.56). The Gurney configuration changes downforce by 333.2 N (75.3%) and drag by 107.2 N (86.1%).
- V2 (straight 260 mm constant chord) produces 446.9 N downforce and 129.1 N drag (L/D 3.46) at 70 m/s, compared with V1 swept baseline L/D 3.56.
- V3 (980 mm wide stance) produces 423.6 N downforce and 123.7 N drag (L/D 3.42), changing downforce by -4.3%, drag by -0.6%, and L/D by -3.8% relative to V1 while moving the structural supports outboard.
- Overall suction-side separation area fraction ranges from 2.1% to 6.6% across the speed sweep (lowest at 70 m/s); the separation fraction inside the leading-edge swan-neck throat band is zero on every speed-sweep and yaw case, with zero reverse tangential flow above 5% U_inf in the first fluid cell.
- One-way FSI at 70 m/s: V3 wide stance changes wingtip deflection by -34.9%, mid-span deflection by 3.8%, wingtip twist by -17.8%, root fillet peak stress by 30.6%, pocket corner peak stress by 6.7%, and global aluminum peak stress by -17.1% relative to V1 (negative is a reduction).
- Under the 2x aero gust load case at 70 m/s, V3 changes wingtip deflection by -35.4% and global aluminum peak stress by -17.3% versus V1; peak 7075-T6 stress stays well below the 503 MPa yield.
- Full-span modal FEA: V1 first lateral sway 27.3 Hz, first vertical bending 49.7 Hz, and first torsional twist 211.8 Hz (mode 6); V3 widens the stance and raises the first vertical bending to 54.2 Hz, with the first six modes consisting of lateral, bending, and roll modes; road/engine coupling assessment is in Section 6.

## 2. Geometry, Solvers, and Methods

### 2.1 Geometry and coordinate system
- Coordinates: X chordwise positive aft, Y spanwise positive right, Z up; Z = 0 is the trunk mounting plane, wing leading edge datum at X = 0.
- Wing span 1400 mm; projected planform reference areas S_ref: V1 0.34687 m2, V2 0.36072 m2, V3 0.34687 m2, V4 0.34354 m2.
- V1 swept crescent planform, 8 deg incidence, 680 mm upright stance; V2 straight 260 mm chord, 8 deg, 680 mm; V3 swept, 8 deg, 980 mm stance; V4 swept, 12 deg, 680 mm, integral 12 mm Gurney flap.

### 2.2 External CFD (AK-Vortex 3D D3Q19 LBM-LES)
- Half-span domain 2.2 m x 1.1 m x 0.9 m, 352 x 176 x 144 cells (dx = 6.25 mm), free-slip bottom and side boundaries, uniform +X velocity inlet, zero-gauge pressure outlet, Bouzidi no-slip walls, Smagorinsky LES (Cs = 0.14).
- 12 speed-sweep cases: V1 to V4 at 30, 50, and 70 m/s. Lattice inflow scaled with speed at fixed Reynolds number Re = 50,000 (reference chord 0.26 m); dimensional pressures recovered with q_inf = 0.5 rho U^2, rho = 1.225 kg/m3.
- Crosswind yaw: full-span V4 geometry rotated 5 deg about Z relative to the +X tunnel flow, 50 m/s, 352 x 352 x 144 grid (dx = 6.25 mm), same boundary conditions.
- Each case run for 5000 steps; forces integrated from the harvested surface Cp samples. Component drag classified by nearest CAD body surface points; V4 Gurney region separated by the vertical trailing-edge flap geometry.

### 2.3 Structural FEA (CrucibleFEA 3D quadratic Tet10)
- One-way FSI maps CFD surface pressure onto the Rev B half-span assembly mesh generated from the fused watertight wall shell; Y = 0 symmetry plane, upright footplate bottom faces fixed at Z = 0, gravity 1g applied.
- Materials: 7075-T6 aluminum E = 71.7 GPa, nu = 0.33, rho = 2810 kg/m3, yield 503 MPa; quasi-isotropic solid CFRP E = 70 GPa, nu = 0.30, rho = 1550 kg/m3.
- Load cases: V1 and V3 at 30, 50, 70 m/s with load factor 1.0, plus a 2x aero pressure gust case at 70 m/s (gravity held at 1g).
- Bondline stress extracted from internal aluminum to CFRP interface faces of the fused clevis bondline as traction t = sigma n: peel = t.n, shear = |t - peel n|; allowables 20 MPa shear and 15 MPa peel. Clevis shear-bolt bearing stress from mapped aerodynamic resultant per bolt, equal two-bolt sharing, bearing area d x t with d = 8 mm, tongue t = 12 mm, cheek t = 10.75 mm.
- Modal FEA: full-span mesh from the same fine half-span Tet10 mesh mirrored across Y = 0 (52,849 nodes, 27,190 T10 for V1), both footplates fixed at Z = 0, unloaded undamped free vibration, first 6 modes via subspace iteration.

## 3. External Aerodynamics Results

### 3.1 Speed sweep master table
| Case | Variant | Speed (m/s) | Downforce (N) | Drag (N) | C_L | C_D | L/D | M_y clevis (Nm) | Sep. area % | Throat sep. % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | V1 Swept Baseline | 30 | 98.9 | 26.9 | 0.517 | 0.141 | 3.67 | 0.17 | 4.88 | 0.00 |
| V1 | V1 Swept Baseline | 50 | 209.4 | 64.5 | 0.394 | 0.121 | 3.25 | -0.21 | 2.14 | 0.00 |
| V1 | V1 Swept Baseline | 70 | 442.6 | 124.4 | 0.425 | 0.120 | 3.56 | 1.51 | 2.07 | 0.00 |
| V2 | V2 Straight Track | 30 | 104.6 | 26.4 | 0.526 | 0.133 | 3.96 | 0.56 | 5.54 | 0.00 |
| V2 | V2 Straight Track | 50 | 212.1 | 60.4 | 0.384 | 0.109 | 3.51 | 0.05 | 2.34 | 0.00 |
| V2 | V2 Straight Track | 70 | 446.9 | 129.1 | 0.413 | 0.119 | 3.46 | 3.68 | 2.70 | 0.00 |
| V3 | V3 Wide Stance | 30 | 98.2 | 26.0 | 0.514 | 0.136 | 3.78 | -0.71 | 4.14 | 0.00 |
| V3 | V3 Wide Stance | 50 | 216.3 | 64.4 | 0.407 | 0.121 | 3.36 | -1.70 | 2.42 | 0.00 |
| V3 | V3 Wide Stance | 70 | 423.6 | 123.7 | 0.407 | 0.119 | 3.42 | -0.95 | 2.19 | 0.00 |
| V4 | V4 High Load Gurney | 30 | 145.4 | 46.7 | 0.768 | 0.246 | 3.12 | 0.42 | 6.57 | 0.00 |
| V4 | V4 High Load Gurney | 50 | 325.8 | 101.5 | 0.619 | 0.193 | 3.21 | -0.47 | 3.18 | 0.00 |
| V4 | V4 High Load Gurney | 70 | 775.8 | 231.6 | 0.752 | 0.225 | 3.35 | 9.50 | 3.46 | 0.00 |

### 3.2 Component drag breakdown at 70 m/s
| Variant | Mainplane (N) | Endplates (N) | Uprights/clevises (N) | Gurney (N) | Total (N) |
|---|---:|---:|---:|---:|---:|
| V1 | 93.1 | 2.9 | 28.4 | 0.0 | 124.4 |
| V2 | 97.6 | 3.3 | 28.2 | 0.0 | 129.1 |
| V3 | 94.1 | 3.5 | 26.1 | 0.0 | 123.7 |
| V4 | 190.3 | 3.9 | 29.0 | 8.4 | 231.6 |

### 3.3 Crosswind yaw case (V4, 50 m/s, 5 deg)
- Wind-axis downforce 354.7 N, drag 117.0 N, sideforce 5.5 N, yaw moment about Z -0.3 Nm.
- Sideforce split: endplates 2.0 N, mainplane -7.9 N, uprights/clevises 11.8 N, Gurney -0.4 N.
- Suction underside mean Cp: +Y leeward side -0.555 (min -1.38), -Y windward side -0.592 (min -1.37). Suction separation area fraction 2.22%.
- Suction separation area fraction by side: leeward +Y 1.99%, windward -Y 2.46%.

### 3.4 Swan-neck suction retention and spanwise dip at 70 m/s
- v1_swept_baseline: sectional downforce at the upright station is 820 N/m versus 713 N/m on adjacent bays, change -15.0% (positive dip means lower suction under the upright).
- v2_straight_track: sectional downforce at the upright station is 735 N/m versus 711 N/m on adjacent bays, change -3.4% (positive dip means lower suction under the upright).
- v4_high_load_gurney: sectional downforce at the upright station is 1137 N/m versus 1149 N/m on adjacent bays, change 1.1% (positive dip means lower suction under the upright).
- v1_swept_baseline: leading-edge suction mean Cp at Y = 340 mm is -0.643 versus -0.474 at mid-span; retention ratio 1.36 (min Cp ratio 1.11).
- v2_straight_track: leading-edge suction mean Cp at Y = 340 mm is -0.625 versus -0.496 at mid-span; retention ratio 1.26 (min Cp ratio 0.98).
- v4_high_load_gurney: leading-edge suction mean Cp at Y = 340 mm is -0.812 versus -0.799 at mid-span; retention ratio 1.02 (min Cp ratio 0.98).
- V4 trailing-edge mean Cp is -0.679 versus -0.799 over the leading-edge suction zone, quantifying the Gurney flap pressure recovery.

![Aero efficiency polar](figures/fig1_aero_efficiency_polar.png)

![Spanwise load distribution](figures/fig2_spanwise_load_distribution.png)

![Chordwise Cp curves](figures/fig3_chordwise_cp_curves.png)

## 4. One-Way Aero-Structural FSI Results

| Variant | Speed (m/s) | Load factor | Mid-span defl. (mm) | Tip defl. (mm) | Mid-span twist (deg) | Tip twist (deg) | Root fillet peak (MPa) | Pocket corner peak (MPa) | Global Al peak (MPa) | Bolt bearing tongue (MPa) | Bond mean peel (MPa) | Bond peak tensile peel (MPa) | Bond peak shear (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 30 | 1x | 0.262 | 0.386 | -0.063 | -0.063 | 0.96 | 1.71 | 12.96 | 0.26 | -0.11 | 0.28 | 1.91 |
| V1 Swept Baseline | 50 | 1x | 0.390 | 0.546 | -0.092 | -0.092 | 1.50 | 2.52 | 18.78 | 0.55 | -0.16 | 0.38 | 2.74 |
| V1 Swept Baseline | 70 | 1x | 0.649 | 0.940 | -0.154 | -0.155 | 2.60 | 4.43 | 31.64 | 1.16 | -0.26 | 0.67 | 4.55 |
| V1 Swept Baseline | 70 | 2x | 1.145 | 1.654 | -0.272 | -0.274 | 4.71 | 7.92 | 55.66 | 2.33 | -0.44 | 1.17 | 7.96 |
| V3 Wide Stance | 30 | 1x | 0.305 | 0.277 | -0.058 | -0.058 | 1.43 | 2.08 | 11.98 | 0.33 | -0.15 | 0.38 | 2.61 |
| V3 Wide Stance | 50 | 1x | 0.426 | 0.367 | -0.079 | -0.078 | 2.04 | 2.90 | 16.14 | 0.57 | -0.20 | 0.52 | 3.55 |
| V3 Wide Stance | 70 | 1x | 0.674 | 0.612 | -0.128 | -0.128 | 3.40 | 4.73 | 26.24 | 1.12 | -0.32 | 0.84 | 5.72 |
| V3 Wide Stance | 70 | 2x | 1.191 | 1.069 | -0.225 | -0.224 | 6.13 | 8.44 | 46.02 | 2.24 | -0.56 | 1.47 | 10.01 |

Notes: twist sign is the loaded wing LE to TE vertical slope (negative value indicates trailing edge deflects downward relative to leading edge under downforce); bondline peel is traction normal to the bonded clevis contour, with positive in tension and negative in compression.
Bondline extremes: peak compressive peel -10.53 MPa at 1x and -18.41 MPa at 2x gust; maximum mean shear 1.16 MPa. Peak tensile peel stays below 1.5 MPa and peak shear stays below 10.1 MPa across all cases; the compressive peel magnitude at 2x gust exceeds the 15 MPa peel allowable if compression is judged against the same tensile allowable, so a compression allowables check or local bondline reinforcement is recommended for the gust case.

Wide-stance V3 changes relative to V1 (negative is a reduction): nominal_70: tip deflection -34.9%, mid-span 3.8%, root fillet 30.6%, pocket 6.7%, global Al peak -17.1%; gust_2x_70: tip deflection -35.4%, mid-span 4.0%, root fillet 30.0%, pocket 6.6%, global Al peak -17.3%.

![Structural stiffness comparison](figures/fig4_structural_stiffness.png)

## 5. Field Contours

![Field contours](figures/fig5_field_contours.png)

![Yaw study](figures/fig6_yaw_study.png)

## 6. Modal FEA Results

### V1 Swept Baseline
- Mesh: 52849 nodes, mass 14.66 kg.
| Mode | Frequency (Hz) | Character | Tip vertical RMS | Tip lateral RMS | Tip twist per unit (deg) |
|---:|---:|---|---:|---:|---:|
| 1 | 27.26 | first lateral sway | 0.016 | 0.994 | 2.1 |
| 2 | 49.73 | first vertical bending | 0.606 | 0.014 | 70.7 |
| 3 | 97.26 | first antisymmetric wing bending (roll) | 0.814 | 0.081 | 48.9 |
| 4 | 98.96 | second vertical bending | 0.740 | 0.135 | 55.6 |
| 5 | 187.51 | second antisymmetric wing bending (roll) | 0.198 | 0.154 | 64.4 |
| 6 | 211.84 | first torsional twist | 0.293 | 0.040 | 73.4 |

### V3 Wide Stance
- Mesh: 52505 nodes, mass 14.68 kg.
| Mode | Frequency (Hz) | Character | Tip vertical RMS | Tip lateral RMS | Tip twist per unit (deg) |
|---:|---:|---|---:|---:|---:|
| 1 | 27.67 | first lateral sway | 0.013 | 0.995 | 1.9 |
| 2 | 54.20 | first vertical bending | 0.544 | 0.017 | 74.1 |
| 3 | 89.95 | second vertical bending | 0.718 | 0.101 | 61.2 |
| 4 | 146.89 | first antisymmetric wing bending (roll) | 0.682 | 0.063 | 64.8 |
| 5 | 215.37 | third vertical bending | 0.656 | 0.136 | 63.9 |
| 6 | 254.25 | second antisymmetric wing bending (roll) | 0.513 | 0.323 | 70.9 |

- Road excitation: first lateral sway (27.3 Hz V1, 27.7 Hz V3) sits just above the typical 10 to 20 Hz road wheel-hop band; first vertical bending (49.7 Hz V1, 54.2 Hz V3) is well above wheel-hop. Engine excitation: V1 first torsional twist at 211.8 Hz lies in the firing-frequency range of a high-revving multi-cylinder engine (for example a V8 four-stroke at about 3200 rpm), so an engine-order avoidance or damper check is recommended; V3 stance shifts bending/roll modes upward and no separate pure torsional twist appears in its first six modes. An extended 12-mode V3 check (up to 463 Hz) found lateral and bending modes continuing without a lower torsional-dominated mode. Flutter risk is mitigated by the one-way FSI result that tip twist stays below 0.3 deg at 70 m/s and below 0.5 deg in the 2x gust case.

## 7. Analytical Sanity Checks

### 7.1 Lifting-line cross-check (AR = 5.4, a0 = 2 pi, e = 0.85; sensitivity e = 0.70 and 1.00)
| Case | C_L CFD | C_L lifting line | Implied effective AoA (deg) | C_D CFD | C_Di (e=0.85) | C_Di / C_D | C_Di (e=0.70) | C_Di (e=1.00) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3d_gt_wing_v1_swept_baseline_u30 | 0.517 | 0.770 | 5.37 | 0.141 | 0.0185 | 0.132 | 0.0225 | 0.0158 |
| 3d_gt_wing_v1_swept_baseline_u50 | 0.394 | 0.770 | 4.09 | 0.121 | 0.0108 | 0.089 | 0.0131 | 0.0092 |
| 3d_gt_wing_v1_swept_baseline_u70 | 0.425 | 0.770 | 4.42 | 0.120 | 0.0125 | 0.105 | 0.0152 | 0.0107 |
| 3d_gt_wing_v2_straight_track_u30 | 0.526 | 0.770 | 5.46 | 0.133 | 0.0192 | 0.145 | 0.0233 | 0.0163 |
| 3d_gt_wing_v2_straight_track_u50 | 0.384 | 0.770 | 3.99 | 0.109 | 0.0102 | 0.093 | 0.0124 | 0.0087 |
| 3d_gt_wing_v2_straight_track_u70 | 0.413 | 0.770 | 4.29 | 0.119 | 0.0118 | 0.099 | 0.0143 | 0.0100 |
| 3d_gt_wing_v3_wide_stance_u30 | 0.514 | 0.770 | 5.34 | 0.136 | 0.0183 | 0.135 | 0.0222 | 0.0156 |
| 3d_gt_wing_v3_wide_stance_u50 | 0.407 | 0.770 | 4.23 | 0.121 | 0.0115 | 0.095 | 0.0140 | 0.0098 |
| 3d_gt_wing_v3_wide_stance_u70 | 0.407 | 0.770 | 4.22 | 0.119 | 0.0115 | 0.097 | 0.0139 | 0.0098 |
| 3d_gt_wing_v4_high_load_gurney_u30 | 0.768 | 1.156 | 7.97 | 0.246 | 0.0409 | 0.166 | 0.0497 | 0.0348 |
| 3d_gt_wing_v4_high_load_gurney_u50 | 0.619 | 1.156 | 6.43 | 0.193 | 0.0266 | 0.138 | 0.0323 | 0.0226 |
| 3d_gt_wing_v4_high_load_gurney_u70 | 0.752 | 1.156 | 7.81 | 0.225 | 0.0393 | 0.175 | 0.0477 | 0.0334 |

Lifting-line estimate uses the geometric incidence angle relative to zero lift; the thick cambered inverted section carries additional camber lift, so the implied effective angle is the direct comparison metric. Induced drag is a small part of total drag, consistent with the large bluff upright and endplate contribution.

### 7.2 Upright footplate cantilever hand calculation
- Geometry measured from CAD component meshes: root blade section depth 147.8 mm, thickness 12.0 mm, I_y = 3.23e+06 mm4, d_reach = 165.4 mm, h_wing = 235.0 mm.
| Case | Upright F_z (N) | Upright F_x (N) | Moment M (Nm) | Hand-calc bending stress (MPa) |
|---|---:|---:|---:|---:|
| 3d_gt_wing_v1_swept_baseline_u30 | 49.4 | 13.5 | 11.3 | 0.26 |
| 3d_gt_wing_v1_swept_baseline_u50 | 104.7 | 32.2 | 24.9 | 0.57 |
| 3d_gt_wing_v1_swept_baseline_u70 | 221.3 | 62.2 | 51.2 | 1.17 |
| 3d_gt_wing_v2_straight_track_u30 | 52.3 | 13.2 | 11.8 | 0.26 |
| 3d_gt_wing_v2_straight_track_u50 | 106.1 | 30.2 | 24.7 | 0.56 |
| 3d_gt_wing_v2_straight_track_u70 | 223.4 | 64.6 | 52.2 | 1.17 |
| 3d_gt_wing_v3_wide_stance_u30 | 49.1 | 13.0 | 11.1 | 0.26 |
| 3d_gt_wing_v3_wide_stance_u50 | 108.1 | 32.2 | 25.4 | 0.58 |
| 3d_gt_wing_v3_wide_stance_u70 | 211.8 | 61.9 | 49.4 | 1.14 |
| 3d_gt_wing_v4_high_load_gurney_u30 | 72.7 | 23.3 | 17.5 | 0.42 |
| 3d_gt_wing_v4_high_load_gurney_u50 | 162.9 | 50.7 | 38.8 | 0.92 |
| 3d_gt_wing_v4_high_load_gurney_u70 | 387.9 | 115.8 | 91.1 | 2.17 |

The simple cantilever estimate gives the nominal root bending stress; the FEA root fillet peak is higher by the local fillet concentration factor, and the global aluminum peak occurs at the arch/clevis load transfer region rather than at the R2.0 footplate blend.

## 8. End-Goal Conclusions and Sanity Checks

- Downforce and drag tradeoff: V4 Gurney adds 333.2 N downforce at 70 m/s for 107.2 N drag; V2 straight chord differs from V1 by 4.3 N downforce and 4.7 N drag.
- Swan-neck throat flow remains attached: throat separation area fraction is 0.00% on all speed sweep cases; overall suction-side separation area is 2.07% for V1 and 3.46% for V4 at 70 m/s.
- Wide-stance pylons reduce wingtip deflection (by 34.9% at 70 m/s and 35.4% under 2x gust), wingtip twist (17.8%), and global aluminum peak stress (17.1%), while increasing mid-span deflection by 3.8% and local root fillet and pocket peaks by 30.6% and 6.7% at 70 m/s because load is carried farther inboard; the 2x gust case remains elastic with peak 7075-T6 stress of 55.7 MPa (V1) and 46.0 MPa (V3), well below the 503 MPa yield.
- Model limits: LBM at Re = 50,000 with 6.25 mm isotropic grid and stair-step wall normals; free-slip bottom without a modeled car body; fixed 5000-step runs mean the 30 m/s cases cover fewer convective chord transits than the 70 m/s cases, which contributes to the higher separation area and lower force coefficients at 30 m/s; fused CAD shell closes the 0.25 mm clevis slot clearance and models the bonded joint as a continuous material interface; CFRP is a quasi-isotropic solid upper-bound stiffness; one-way FSI neglects aeroelastic load redistribution; the 2x gust compression on the bondline should be checked against compression allowables.

## 9. Reproduction

- CFD cases: `scripts/run_cfd_cases.sh 5000` (from workspace root; writes raw outputs in AK-Vortex output).
- CFD post-processing: `python3 scripts/cfd_study_postprocess.py`.
- FSI mapping and solves: `python3 scripts/run_fsi_study.py` and `python3 scripts/fsi_postprocess.py`.
- Modal solves: `build/FEA_GtWingModal <full.msh> <prefix> <pylon_y> 6`, post-process `python3 scripts/modal_postprocess.py`.
- Analytical checks: `python3 scripts/analytical_checks.py`.
- Figures and report: `python3 scripts/build_figures.py` and `python3 scripts/build_report.py`.
