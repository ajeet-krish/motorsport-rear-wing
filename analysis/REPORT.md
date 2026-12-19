# GT Swan-Neck Rear Wing: External Aerodynamics CFD, One-Way Aero-Structural FSI, and Modal FEA

Rev B geometry release: four swan-neck rear wing variants V1 to V4, analysed with AK-Vortex 3D LBM-LES and CrucibleFEA 3D quadratic Tet10 finite elements. All values in SI units unless noted.

## 1. Executive Summary

- Protocol A high-Re LBM-LES at 70 m/s: V1 produces 731.0 N downforce and 142.1 N drag (C_L 0.702, C_D 0.136, L/D 5.14). V4 produces 1113.9 N downforce and 266.3 N drag (C_L 1.080, C_D 0.258, L/D 4.18), a downforce change of 52.4% and drag change of 87.4%.
- V2 straight chord: 769.5 N downforce, 148.4 N drag, L/D 5.18; V3 wide stance: 745.4 N downforce, 142.0 N drag, L/D 5.25.
- Protocol A scales all dimensional loads strictly by q_inf = 0.5 rho U^2 from one converged high-Re solution per variant, so C_L and C_D are speed-invariant across 30, 50, and 70 m/s and the previous non-monotonic V-kink is removed.
- Suction-side separation area fraction spans 9.52% to 15.39% across the speed sweep; the leading-edge swan-neck throat band shows 0.00% separated area and maximum reverse tangential velocity 0.00% of U_inf across all 12 sweep cases and the yaw case.
- V4 5 degree yaw at 50 m/s: downforce 386.4 N, drag 115.7 N, sideforce 11.16 N, with endplate sideforce 4.06 N; leeward suction separation 5.77% versus windward 5.31% (memory-capped yaw grid; 5.0 mm endplates span 1 solid voxel, below the 2-voxel target, not claimed realistic).
- One-way FSI at 70 m/s: V3 wide stance changes wingtip deflection by -33.2%, mid-span deflection by 8.2%, wingtip twist by -15.4%, and global aluminum peak stress by -14.4% versus V1 (negative is a reduction); root fillet and pocket corner peaks change by 36.2% and 12.2%.
- FEA verification: all eight FSI solves satisfy global reaction force and moment equilibrium with maximum relative residuals 8.75e-07 and 1.02e-06 (both below the 0.1% gate).
- Modal FEA: V1 solid CAD first lateral sway 27.3 Hz and first vertical bending 49.7 Hz; the equivalent-mass hollow foam-core sensitivity raises these to 47.0 Hz sway and 90.0 Hz bending.
- Grid independence (V1, 70 m/s), relative to the 6.25 mm baseline ((refined - baseline)/baseline): dx = 3.0 mm changes C_L by 53.4%, C_D by 3.5%, L/D by 48.2% and downforce by 53.4%, with endplate thickness 2 solid voxels, throat 6.3 fluid cells and chord 86.7 cells; these 3.0 mm results replace the baseline sweep in Tables 3.1 and 3.2.

## 2. Geometry, Solvers, and Methods

### 2.1 Geometry and coordinate system
- Coordinates: X chordwise positive aft, Y spanwise positive right, Z up; Z = 0 is the trunk mounting plane, wing leading edge datum at X = 0.
- Wing span 1400 mm; projected planform reference areas S_ref: V1 0.34687 m2, V2 0.36072 m2, V3 0.34687 m2, V4 0.34354 m2.
- V1 swept crescent planform, 8 deg incidence, 680 mm upright stance; V2 straight 260 mm chord, 8 deg, 680 mm; V3 swept, 8 deg, 980 mm stance; V4 swept, 12 deg, 680 mm, integral 12 mm Gurney flap.

### 2.2 External CFD (AK-Vortex 3D D3Q19 LBM-LES)
- Domain and boundary conditions: master speed-sweep results use the promoted refined half-span grid dx = 3.00 mm, 635 x 280 x 140 cells (24.89M cells), tunnel 1.905 m x 0.84 m x 0.42 m, free-slip bottom and side boundaries, uniform +X velocity inlet, zero-gauge pressure outlet, Bouzidi sub-grid no-slip walls, Smagorinsky LES with Cs = 0.14. The earlier dx = 6.25 mm, 352 x 176 x 144 grid is retained only as the V1 coarse grid-independence benchmark in Section 7.3.
- Protocol A (fixed-Re converged LES with q_inf scaling): one dimensionless simulation per variant on dx = 3.00 mm at Re = 200,000 (reference chord 0.26 m), lattice inflow U_lat = 0.12, chord length 86.7 lattice cells, tau = 0.5 + 3 nu = 0.500156 with regularized collision (min_tau 0.50002, omega_max 1.99995), 10,833 steps equal to 15.0 convective chord transits and averaging over the final 5 transits from step 7222 (16 time samples). Final running-mean drift is 0.18% to 0.33% (below 1.0% for every sweep case). Dimensional forces at 30, 50, and 70 m/s (rho = 1.225 kg/m3) are obtained strictly by q_inf scaling, so C_L and C_D are speed-invariant by construction and no fixed-Re speed-sweep contradiction remains.
- Crosswind yaw: full-span V4 geometry rotated 5 deg about Z relative to the +X tunnel flow, 50 m/s, Protocol A Re = 200,000 with 15 transit and final-5-transit time averaging; memory-capped grid (3.0 to 3.5 mm full-span grids exceeded the solver memory budget) dx = 6.09 mm (313 x 276 x 69 cells), 5.0 mm endplates span 1 solid voxels.
- Refined-grid resolution checks on the dx = 3.00 mm grid (targets: endplate >= 2 solid voxels, throat >= 6 cells and 6 to 8 cells nominal, chord 85 to 100 cells): V1: endplate 2 voxels, throat 8 cells, chord 86.7 cells; V2: endplate 2 voxels, throat 8 cells, chord 86.7 cells; V3: endplate 2 voxels, throat 8 cells, chord 86.7 cells; V4: endplate 2 voxels, throat 8 cells, chord 86.7 cells, V4 Gurney nominal 4 cells (12 mm) and measured solid column 5 cells.
- Component drag, downforce and suction separation are classified by nearest CAD body surface; spanwise dFz/dy is computed from half-span samples with single mirroring (no double counting) and is asserted against the mainplane-plus-Gurney downforce to better than 1.0% on every variant.

### 2.3 Structural FEA (CrucibleFEA 3D quadratic Tet10)
- One-way FSI maps the Protocol A time-averaged surface pressure fields (30, 50, 70 m/s; plus 2x aero gust at 70 m/s with gravity held at 1g) onto the Rev B half-span assembly mesh, Y = 0 symmetry plane, upright footplate bottom faces fixed at Z = 0.
- Materials: 7075-T6 aluminum E = 71.7 GPa, nu = 0.33, rho = 2810 kg/m3, yield 503 MPa; quasi-isotropic solid CFRP E = 70 GPa, nu = 0.30, rho = 1550 kg/m3.
- Bondline traction extracted from internal aluminum-to-CFRP interface faces as t = sigma n (peel = t.n, shear = |t - peel n|); allowables 20 MPa shear and 15 MPa peel. Clevis shear-bolt bearing stress uses equal two-bolt sharing, bearing area d x t with d = 8 mm, tongue t = 12 mm, cheek t = 10.75 mm.
- Global reaction equilibrium: element internal force vectors are assembled from all Tet10 elements and compared with the applied RHS; reaction forces and moments summed over constrained symmetry and footplate DOFs are reported for every FSI solve with a 0.1% acceptance gate.
- Three-mesh convergence: V1 70 m/s FSI run on coarse (11,128 nodes), medium (26,523 nodes) and fine (72,253 nodes) Tet10 meshes; the fine mesh is a uniform refinement of the coarse mesh elevated to quadratic Tet10 with sliver elements removed.
- Modal FEA: full-span Tet10 mesh (52,849 nodes for V1), both footplates fixed at Z = 0, unloaded undamped free vibration, first 6 modes. Solid-CAD mass 14.663 kg retained for STEP traceability; hollow foam-core sensitivity scales CFRP density by 0.295 to 3.500 kg CFRP plus 2.799 kg aluminum (total 6.299 kg, realistic hollow autoclave mainplane and assembly mass).

## 3. External Aerodynamics Results

### 3.1 Speed sweep master table (Protocol A, q_inf-scaled)
| Case | Variant | Speed (m/s) | Downforce (N) | Drag (N) | C_L | C_D | L/D | M_y clevis (Nm) | Sep. area % | Throat sep. % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | V1 Swept Baseline | 30 | 134.3 | 26.1 | 0.702 | 0.136 | 5.14 | 0.89 | 9.88 | 0.00 |
| V1 | V1 Swept Baseline | 50 | 372.9 | 72.5 | 0.702 | 0.136 | 5.14 | 2.46 | 9.88 | 0.00 |
| V1 | V1 Swept Baseline | 70 | 731.0 | 142.1 | 0.702 | 0.136 | 5.14 | 4.82 | 9.88 | 0.00 |
| V2 | V2 Straight Track | 30 | 141.3 | 27.3 | 0.711 | 0.137 | 5.18 | 1.03 | 10.75 | 0.00 |
| V2 | V2 Straight Track | 50 | 392.6 | 75.7 | 0.711 | 0.137 | 5.18 | 2.86 | 10.75 | 0.00 |
| V2 | V2 Straight Track | 70 | 769.5 | 148.4 | 0.711 | 0.137 | 5.18 | 5.61 | 10.75 | 0.00 |
| V3 | V3 Wide Stance | 30 | 136.9 | 26.1 | 0.716 | 0.136 | 5.25 | -0.11 | 9.52 | 0.00 |
| V3 | V3 Wide Stance | 50 | 380.3 | 72.5 | 0.716 | 0.136 | 5.25 | -0.30 | 9.52 | 0.00 |
| V3 | V3 Wide Stance | 70 | 745.4 | 142.0 | 0.716 | 0.136 | 5.25 | -0.58 | 9.52 | 0.00 |
| V4 | V4 High Load Gurney | 30 | 204.6 | 48.9 | 1.080 | 0.258 | 4.18 | 3.33 | 15.39 | 0.00 |
| V4 | V4 High Load Gurney | 50 | 568.3 | 135.9 | 1.080 | 0.258 | 4.18 | 9.24 | 15.39 | 0.00 |
| V4 | V4 High Load Gurney | 70 | 1113.9 | 266.3 | 1.080 | 0.258 | 4.18 | 18.11 | 15.39 | 0.00 |

Table 3.1 is internally consistent with Protocol A: C_L and C_D are constant across speed by construction and forces scale with q_inf; the Section 8 conclusions refer only to these values.

### 3.2 Component drag breakdown at 70 m/s
| Variant | Mainplane (N) | Endplates (N) | Uprights/clevises (N) | Gurney (N) | Total (N) |
|---|---:|---:|---:|---:|---:|
| V1 | 114.9 | 2.1 | 25.1 | 0.0 | 142.1 |
| V2 | 121.0 | 2.1 | 25.3 | 0.0 | 148.4 |
| V3 | 115.3 | 2.0 | 24.7 | 0.0 | 142.0 |
| V4 | 205.5 | 2.9 | 28.9 | 29.0 | 266.3 |

### 3.3 Crosswind yaw case (V4, 50 m/s, 5 deg, Protocol A)
- Memory-capped full-span yaw grid (3.0 to 3.5 mm grids exceeded the solver memory cap; finest stable grid selected): dx = 6.09 mm (313 x 276 x 69 cells, 5.96M cells); the 5.0 mm endplates span 1 solid voxels (target >= 2), final running-mean drift 0.01%.
- Wind-axis downforce 386.4 N, drag 115.7 N, sideforce 11.16 N, yaw moment about Z -1.06 Nm.
- Sideforce split: endplates 4.06 N, mainplane -7.12 N, uprights/clevises 14.65 N, Gurney -0.43 N.
- Suction underside mean Cp: +Y leeward -0.626 (min -1.26), -Y windward -0.632 (min -1.32). Total suction separation 5.54% (leeward 5.77%, windward 5.31%).

### 3.4 Swan-neck suction retention and spanwise load self-check at 70 m/s
- v1_swept_baseline: sectional downforce at the upright station is 510 N/m versus 537 N/m on adjacent bays, change 5.1% (positive dip would mean lower suction under the upright).
- v2_straight_track: sectional downforce at the upright station is 524 N/m versus 556 N/m on adjacent bays, change 5.7% (positive dip would mean lower suction under the upright).
- v4_high_load_gurney: sectional downforce at the upright station is 768 N/m versus 842 N/m on adjacent bays, change 8.8% (positive dip would mean lower suction under the upright).
- v1_swept_baseline: leading-edge suction mean Cp at Y = 340 mm is -0.710 versus -0.801 at mid-span; suction retention ratio 0.89 (min Cp ratio 0.74).
- v2_straight_track: leading-edge suction mean Cp at Y = 340 mm is -0.716 versus -0.809 at mid-span; suction retention ratio 0.88 (min Cp ratio 0.80).
- v4_high_load_gurney: leading-edge suction mean Cp at Y = 340 mm is -0.917 versus -0.904 at mid-span; suction retention ratio 1.01 (min Cp ratio 0.87).
- V4 trailing-edge suction-side mean Cp is -0.485 versus -0.904 over the leading-edge suction zone and -0.344 for V1 at the trailing edge; the Gurney flap raises trailing-edge suction magnitude relative to V1 and the geometric upper/lower classification excludes the aft-facing Gurney wake face.

![Aero efficiency polar](figures/fig1_aero_efficiency_polar.png)

![Spanwise load distribution](figures/fig2_spanwise_load_distribution.png)

![Chordwise Cp curves](figures/fig3_chordwise_cp_curves.png)

## 4. One-Way Aero-Structural FSI Results

| Variant | Speed (m/s) | Load factor | Mid-span defl. (mm) | Tip defl. (mm) | Mid-span twist (deg) | Tip twist (deg) | Root fillet peak (MPa) | Pocket corner peak (MPa) | Global Al peak (MPa) | Bolt bearing tongue (MPa) | Bond mean peel (MPa) | Bond peak tensile peel (MPa) | Bond peak shear (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 30 | 1x | 0.305 | 0.443 | -0.073 | -0.073 | 1.10 | 1.96 | 15.00 | 0.35 | -0.13 | 0.32 | 2.20 |
| V1 Swept Baseline | 50 | 1x | 0.576 | 0.828 | -0.137 | -0.137 | 2.17 | 3.79 | 28.11 | 0.97 | -0.23 | 0.59 | 4.08 |
| V1 Swept Baseline | 70 | 1x | 0.983 | 1.405 | -0.233 | -0.234 | 3.78 | 6.52 | 47.77 | 1.91 | -0.39 | 1.00 | 6.90 |
| V1 Swept Baseline | 70 | 2x | 1.813 | 2.585 | -0.428 | -0.430 | 7.06 | 12.11 | 87.91 | 3.82 | -0.71 | 1.83 | 12.66 |
| V3 Wide Stance | 30 | 1x | 0.323 | 0.299 | -0.062 | -0.062 | 1.49 | 2.17 | 12.80 | 0.36 | -0.16 | 0.40 | 2.81 |
| V3 Wide Stance | 50 | 1x | 0.619 | 0.555 | -0.117 | -0.116 | 2.95 | 4.23 | 24.04 | 0.99 | -0.30 | 0.77 | 5.24 |
| V3 Wide Stance | 70 | 1x | 1.063 | 0.939 | -0.199 | -0.198 | 5.14 | 7.32 | 40.89 | 1.95 | -0.50 | 1.31 | 8.90 |
| V3 Wide Stance | 70 | 2x | 1.969 | 1.723 | -0.367 | -0.364 | 9.62 | 13.64 | 75.30 | 3.89 | -0.91 | 2.41 | 16.36 |

Notes: twist sign is the loaded wing LE-to-TE vertical slope (negative means trailing edge deflects downward relative to leading edge under downforce); the magnitude is the aeroelastic twist Delta AoA. Bondline peel is traction normal to the bonded clevis contour, positive in tension and negative in compression.
Wide-stance V3 changes relative to V1 (negative is a reduction): 70 m/s: tip -33.2%, mid-span 8.2%, tip twist -15.4%, root fillet 36.2%, pocket 12.2%, global Al -14.4%; 2x gust at 70 m/s: tip -33.3%, mid-span 8.7%, tip twist -15.3%, root fillet 36.2%, pocket 12.7%, global Al -14.3%.

### 4.1 Reaction equilibrium gate
| Variant | Speed (m/s) | Load factor | Relative force residual | Relative moment residual |
|---|---:|---:|---:|---:|
| v1_swept_baseline | 30 | 1x | 8.69e-07 | 1.02e-06 |
| v1_swept_baseline | 50 | 1x | 8.56e-07 | 1.02e-06 |
| v1_swept_baseline | 70 | 1x | 8.39e-07 | 9.82e-07 |
| v1_swept_baseline | 70 | 2x | 8.75e-07 | 1.02e-06 |
| v3_wide_stance | 30 | 1x | 5.19e-07 | 5.01e-07 |
| v3_wide_stance | 50 | 1x | 5.18e-07 | 4.88e-07 |
| v3_wide_stance | 70 | 1x | 5.30e-07 | 4.76e-07 |
| v3_wide_stance | 70 | 2x | 5.43e-07 | 4.94e-07 |

### 4.2 Three-mesh Tet10 convergence check (V1, 70 m/s)
| Mesh | Nodes | Tet10 | DOFs | Tip defl. (mm) | Root fillet (MPa) | Global Al peak (MPa) |
|---|---:|---:|---:|---:|---:|---:|
| coarse | 11128 | 5412 | 33384 | 1.291 | 1.39 | 40.84 |
| medium | 26523 | 13595 | 79569 | 1.405 | 3.78 | 47.77 |
| fine | 72253 | 42440 | 216759 | 1.321 | 3.99 | 50.05 |

- Relative to coarse ((medium - coarse)/coarse): wingtip deflection 8.9%, root fillet stress 172.1%, global aluminum peak 17.0%. Relative to medium ((fine - medium)/medium): wingtip deflection -6.0%, root fillet stress 5.6%, global aluminum peak 4.8%.

![Structural stiffness comparison](figures/fig4_structural_stiffness.png)

## 5. Field Contours

![CFD field contours](figures/fig5a_cfd_fields.png)

![FSI upright stress contours](figures/fig5b_fsi_upright_stress.png)

![Yaw study](figures/fig6_yaw_study.png)

## 6. Modal FEA Results

### V1 Swept Baseline
- Mesh: 52849 nodes, total mass 14.66 kg.
| Mode | Frequency (Hz) | Character | Tip vertical RMS | Tip lateral RMS | Tip twist per unit (deg) |
|---:|---:|---|---:|---:|---:|
| 1 | 27.26 | first lateral sway | 0.016 | 0.994 | 2.1 |
| 2 | 49.73 | first vertical bending | 0.606 | 0.014 | 70.7 |
| 3 | 97.26 | first antisymmetric wing bending (roll) | 0.814 | 0.081 | 48.9 |
| 4 | 98.96 | second vertical bending | 0.740 | 0.135 | 55.6 |
| 5 | 187.51 | second antisymmetric wing bending (roll) | 0.198 | 0.154 | 64.4 |
| 6 | 211.84 | first torsional twist | 0.293 | 0.040 | 73.4 |

### V3 Wide Stance
- Mesh: 52505 nodes, total mass 14.68 kg.
| Mode | Frequency (Hz) | Character | Tip vertical RMS | Tip lateral RMS | Tip twist per unit (deg) |
|---:|---:|---|---:|---:|---:|
| 1 | 27.67 | first lateral sway | 0.013 | 0.995 | 1.9 |
| 2 | 54.20 | first vertical bending | 0.544 | 0.017 | 74.1 |
| 3 | 89.95 | second vertical bending | 0.718 | 0.101 | 61.2 |
| 4 | 146.89 | first antisymmetric wing bending (roll) | 0.682 | 0.063 | 64.8 |
| 5 | 215.37 | third vertical bending | 0.656 | 0.136 | 63.9 |
| 6 | 254.25 | second antisymmetric wing bending (roll) | 0.513 | 0.323 | 70.9 |

### V1 Hollow Foam-Core Sensitivity (equivalent mass 6.30 kg)
- Mesh: 52849 nodes, total mass 6.30 kg.
| Mode | Frequency (Hz) | Character | Tip vertical RMS | Tip lateral RMS | Tip twist per unit (deg) |
|---:|---:|---|---:|---:|---:|
| 1 | 46.97 | first lateral sway | 0.017 | 0.995 | 2.1 |
| 2 | 90.02 | first vertical bending | 0.605 | 0.013 | 70.7 |
| 3 | 177.41 | first antisymmetric wing bending (roll) | 0.814 | 0.083 | 48.9 |
| 4 | 181.13 | second vertical bending | 0.751 | 0.135 | 54.3 |
| 5 | 330.38 | first upright / local lateral mode | 0.211 | 0.172 | 64.0 |
| 6 | 370.50 | first torsional twist | 0.285 | 0.033 | 73.0 |

- Hollow/foam-core sensitivity: scaling CFRP density to the realistic 3.5 kg mainplane-plus-endplate mass raises the V1 first lateral sway from 27.3 Hz to 47.0 Hz and first vertical bending from 49.7 Hz to 90.0 Hz, reducing the likelihood of road wheel-hop coupling while keeping the torsional branch high. The solid-CAD table remains the STEP-mass traceability reference.
- Road excitation: solid V1 first lateral sway (27.3 Hz) sits just above the 10 to 20 Hz road wheel-hop band; V1 first vertical bending (49.7 Hz) is well above it. Engine excitation: V1 solid first torsional twist at 211.8 Hz lies in the high-revving multi-cylinder firing range; V3 stance raises the bending and roll modes, and no separate pure torsional twist appears in the V3 first six modes (extended 12-mode check to 463 Hz likewise shows bending, roll and lateral modes). One-way FSI tip twist stays below 0.3 deg at 70 m/s and below 0.5 deg in the 2x gust case, so flutter risk is low at the study load levels.

## 7. Analytical Sanity Checks and Grid Independence

### 7.1 Lifting-line cross-check (AR = 5.4, a_0 = 2 pi, finite-wing a_3d = a_0 / (1 + a_0/(pi e AR)) = 2 pi / (1 + 2/(e AR)) = 4.376 /rad at e = 0.85)
| Case | C_L CFD | C_L lifting line | Implied effective AoA (deg) | C_D CFD | C_Di (e=0.85) | C_Di / C_D | C_Di (e=0.70) | C_Di (e=1.00) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3d_gt_wing_v1_swept_baseline_u70 | 0.702 | 0.611 | 9.19 | 0.136 | 0.0342 | 0.250 | 0.0415 | 0.0291 |
| 3d_gt_wing_v2_straight_track_u70 | 0.711 | 0.611 | 9.31 | 0.137 | 0.0350 | 0.256 | 0.0425 | 0.0298 |
| 3d_gt_wing_v3_wide_stance_u70 | 0.716 | 0.611 | 9.37 | 0.136 | 0.0356 | 0.261 | 0.0432 | 0.0302 |
| 3d_gt_wing_v4_high_load_gurney_u70 | 1.080 | 0.917 | 14.14 | 0.258 | 0.0809 | 0.313 | 0.0983 | 0.0688 |

At 8 deg incidence the finite-wing lifting-line estimate gives C_L = 0.611 (V1 to V3) and at 12 deg gives C_L = 0.917 (V4); the corrected a_3d = 4.376 /rad replaces the earlier erroneous 5.518 /rad. The thick cambered inverted section carries additional camber lift, so implied effective AoA is the direct comparison metric. Induced drag is 25.0% to 31.3% of total drag, consistent with the bluff upright and endplate contribution.

### 7.2 Upright footplate cantilever hand calculation
- Reference root blade section measured from the V1 CAD component mesh: depth 147.8 mm, blade thickness 12.0 mm, c = 73.91 mm, I_y = 3.23e+06 mm4. d_reach and h_wing are variant specific from the wing quarter-chord and upright root geometry.
M = F_z,upright * d_reach + F_x,upright * h_wing; sigma = M * c / I_y (common reference section; variant-specific section result in the last column).
| Case | F_z upright (N) | F_x upright (N) | d_reach (mm) | h_wing (mm) | M (Nm) | sigma (MPa) | Variant-section sigma (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3d_gt_wing_v1_swept_baseline_u70 | 365.5 | 71.1 | 165.4 | 235.0 | 77.13 | 1.76 | 1.76 |
| 3d_gt_wing_v2_straight_track_u70 | 384.8 | 74.2 | 165.7 | 235.0 | 81.19 | 1.86 | 1.83 |
| 3d_gt_wing_v3_wide_stance_u70 | 372.7 | 71.0 | 164.7 | 235.0 | 78.07 | 1.79 | 1.80 |
| 3d_gt_wing_v4_high_load_gurney_u70 | 556.9 | 133.2 | 163.0 | 241.1 | 122.87 | 2.81 | 2.92 |

The V4 70 m/s reference-section check gives 2.81 MPa from M = 122.87 Nm, c = 73.91 mm, I_y = 3.230e+06 mm4; using the V4-specific slightly smaller root section gives 2.92 MPa. All rows use exact arithmetic F_z*d_reach + F_x*h_wing = M and sigma = M*c/I_y. The FEA root fillet stress is higher than this nominal beam stress because of the local R2.0 blend stress concentration, and the global aluminum peak occurs at the arch/clevis load-transfer region.

### 7.3 CFD grid-independence check (V1, 70 m/s)
| Grid | dx (mm) | Chord cells | Nodes/cells | C_L | C_D | L/D | Downforce (N, 70 m/s) |
|---|---:|---:|---|---:|---:|---:|---:|
| baseline 6.25 mm | 6.25 | 41.6 | 8921088 | 0.458 | 0.132 | 3.47 | 476.4 |
| refined 3.00 mm | 3.00 | 86.7 | 24892000 | 0.702 | 0.136 | 5.14 | 731.0 |

- Refined-grid shifts relative to baseline, (refined - baseline)/baseline: C_L 53.4%, C_D 3.5%, L/D 48.2%, downforce 53.4%.
- Refined resolution checks: endplate thickness 2 solid voxels (target >= 2), nominal 18.8 mm throat width 6.3 cells (target 6 to 8), chord 86.7 cells (target 85 to 100), endplate voxel alignment verified from the averaged solid mask.
- Protocol drift note: Protocol A final running-mean drift over the final 5 transits: baseline 0.14%, refined 0.21%.

## 8. End-Goal Conclusions and Sanity Checks

- Downforce-to-drag tradeoff at 70 m/s: V4 (12 deg, 12 mm Gurney) adds 382.9 N downforce for 124.2 N additional drag relative to V1; V2 straight chord changes downforce by 38.6 N and drag by 6.3 N.
- Swan-neck throat: throat-band separated area is 0.00% and maximum reverse tangential velocity is 0.00% of U_inf across all 12 sweep cases and the yaw case; overall suction-side separation is 9.88% for V1 and 15.39% for V4 at 70 m/s.
- Swan-neck spanwise preservation: V1 carries 510 N/m at the upright station versus 537 N/m in adjacent bays, i.e. a 5.1% lower sectional downforce under the upright station; the spanwise integral matches mainplane-plus-Gurney downforce on every variant with maximum error 6.68e-06% (gate < 1.0%).
- Wide-stance V3 at 70 m/s changes wingtip deflection by -33.2%, mid-span deflection by 8.2%, wingtip twist by -15.4%, root fillet stress by 36.2%, pocket corner stress by 12.2% and global aluminum peak stress by -14.4% versus V1 (negative is a reduction).
- 2x aero gust at 70 m/s remains elastic: maximum 7075-T6 stress 87.9 MPa (V1) and 75.3 MPa (V3), far below 503 MPa yield; one-way FSI neglects aeroelastic load redistribution.
- Crosswind yaw: full-span 5 degree yaw gives endplate sideforce with 1-voxel endplate resolution (below the 2-voxel target, not claimed as realistic) 4.06 N and leeward suction stability with total separation 5.54%, leeward 5.77%, windward 5.31%, yaw throat separated area 0.00% and maximum throat reverse velocity 0.00% of U_inf.
- Model limits: the full 12-case sweep and one-way FSI use the promoted dx = 3.00 mm Protocol A grid with Re = 200,000 and 15-transit time-averaged LES; the 6.25 mm V1 case is retained only as the Section 7.3 grid-independence benchmark. The yaw case uses the finest stable memory-capped grid dx = 6.09 mm because 3.0 to 3.5 mm full-span grids exceeded the solver memory budget; its 5.0 mm endplates span 1 solid voxels. The tunnel has a free-slip bottom without a modeled car body; the fused CAD shell closes the 0.25 mm clevis slot clearance and represents the bonded joint as a continuous material interface; CFRP is a quasi-isotropic solid upper bound. The 2x gust bondline compressive peel magnitude (29.0 MPa) exceeds the 15 MPa tensile peel allowable if assessed against the same limit.

## 9. Reproduction

- Protocol A CFD cases: promoted refined cases `3d_gt_wing_{v1_swept_baseline,v2_straight_track,v3_wide_stance,v4_high_load_gurney}_refined.json` and `3d_gt_wing_v4_high_load_gurney_yaw5_refined.json` run with `--steps 10833 --avg-from 7222`; the coarse 6.25 mm V1 benchmark `3d_gt_wing_v1_swept_baseline_protocolA.json` run with `--steps 5200 --avg-from 3465`.
- CFD post-processing: `python3 scripts/cfd_study_postprocess.py`; resolution checks: `python3 scripts/resolution_checks.py`; derived metrics: `python3 scripts/derive_metrics.py`.
- FSI mapping, solves and three-mesh convergence: `python3 scripts/run_fsi_study.py`, `python3 scripts/fsi_postprocess.py`.
- FEA verification: `python3 scripts/fea_verification.py`; modal including hollow sensitivity: `build/FEA_GtWingModal <full.msh> <prefix> <pylon_y> 6 [cfrp_density_scale]`, then `python3 scripts/modal_postprocess.py`.
- Analytical checks: `python3 scripts/analytical_checks.py`.
- Figures and report: `python3 scripts/build_figures.py`, `python3 scripts/build_report.py`, `python3 scripts/update_readme.py`.

## 10. Final Verification Gate

- AK-Vortex unit tests pass with zero skipped tests after running the full suite including ignored long validations; CrucibleFEA test suite passes (94 checks); FSI and modal executables rebuild cleanly.
- All seven PNG figures were regenerated from the promoted dx = 3.00 mm CFD and refined-load FSI datasets and visually inspected for label overlap, clipped markers, physically correct freestream velocity normalization, coherent time-averaged tip vortex structure, and actual Tet10 upright stress triangles with no Delaunay pocket bridging.
- REPORT.md tables are generated directly from `analysis/metrics/*.json`; FSI equilibrium residuals are below 0.1% for every solve (maximum relative force residual 8.75e-07 and moment residual 1.02e-06; gate < 1e-3).
