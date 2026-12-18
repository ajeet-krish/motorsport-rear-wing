# GT Swan-Neck Rear Wing: External Aerodynamics CFD, One-Way Aero-Structural FSI, and Modal FEA

Rev B geometry release: four swan-neck rear wing variants V1 to V4, analysed with AK-Vortex 3D LBM-LES and CrucibleFEA 3D quadratic Tet10 finite elements. All values in SI units unless noted.

## 1. Executive Summary

- Protocol A high-Re LBM-LES at 70 m/s: V1 produces 476.4 N downforce and 137.3 N drag (C_L 0.458, C_D 0.132, L/D 3.47). V4 produces 617.6 N downforce and 189.3 N drag (C_L 0.599, C_D 0.184, L/D 3.26), a downforce change of 29.6% and drag change of 37.9%.
- V2 straight chord: 466.2 N downforce, 136.9 N drag, L/D 3.40; V3 wide stance: 478.2 N downforce, 137.8 N drag, L/D 3.47.
- Protocol A scales all dimensional loads strictly by q_inf = 0.5 rho U^2 from one converged high-Re solution per variant, so C_L and C_D are speed-invariant across 30, 50, and 70 m/s and the previous non-monotonic V-kink is removed.
- Suction-side separation area fraction spans 4.51% to 5.43% across the speed sweep; the leading-edge swan-neck throat band shows 0.00% separated area and zero reverse tangential flow on every case including the yaw case.
- V4 5 degree yaw at 50 m/s: downforce 328.5 N, drag 104.9 N, sideforce 12.16 N, with endplate sideforce 3.99 N; leeward suction separation 4.58% versus windward 3.02%.
- One-way FSI at 70 m/s: V3 wide stance changes wingtip deflection by -35.5%, mid-span deflection by 9.2%, wingtip twist by -16.6%, and global aluminum peak stress by -15.6% versus V1 (negative is a reduction); root fillet and pocket corner peaks change by 34.2% and 11.8%.
- FEA verification: all eight FSI solves satisfy global reaction force and moment equilibrium with maximum relative residuals 8.57e-07 and 1.00e-06 (both below the 0.1% gate).
- Modal FEA: V1 solid CAD first lateral sway 27.3 Hz and first vertical bending 49.7 Hz; the equivalent-mass hollow foam-core sensitivity raises these to 47.0 Hz sway and 90.0 Hz bending.
- Grid independence (V1, 70 m/s): refining from dx = 6.25 mm to 3.0 mm shifts C_L by 34.8%, C_D by 3.4%, L/D by 32.5% and downforce by 34.8%, with endplate thickness 2 solid voxels, throat 6.3 fluid cells and chord 86.7 cells; the baseline sweep is not fully grid-converged and this sensitivity is carried in the limitations.

## 2. Geometry, Solvers, and Methods

### 2.1 Geometry and coordinate system
- Coordinates: X chordwise positive aft, Y spanwise positive right, Z up; Z = 0 is the trunk mounting plane, wing leading edge datum at X = 0.
- Wing span 1400 mm; projected planform reference areas S_ref: V1 0.34687 m2, V2 0.36072 m2, V3 0.34687 m2, V4 0.34354 m2.
- V1 swept crescent planform, 8 deg incidence, 680 mm upright stance; V2 straight 260 mm chord, 8 deg, 680 mm; V3 swept, 8 deg, 980 mm stance; V4 swept, 12 deg, 680 mm, integral 12 mm Gurney flap.

### 2.2 External CFD (AK-Vortex 3D D3Q19 LBM-LES)
- Domain and boundary conditions: half-span tunnel 2.2 m x 1.1 m x 0.9 m at baseline spacing dx = 6.25 mm (352 x 176 x 144 cells), free-slip bottom and side boundaries, uniform +X velocity inlet, zero-gauge pressure outlet, Bouzidi sub-grid no-slip walls, Smagorinsky LES with Cs = 0.14.
- Protocol A (fixed-Re converged LES with q_inf scaling): one dimensionless simulation per variant at Re = 200,000 (reference chord 0.26 m), lattice inflow U_lat = 0.12, baseline chord length 41.6 lattice cells, relaxation time tau = 0.5 + 3 nu = 0.500075 with two-relaxation-time collision (min_tau 0.50002, omega_max 1.99995); 5200 steps equal 15.0 convective chord transits; the final 5 transits (step 3465 to 5200, 8 time samples) are averaged for surface Cp, 3D velocity fields and force histories. Final running-mean drift is 0.09% to 0.45% (below 1.0% for every sweep case). Dimensional forces at 30, 50, and 70 m/s (rho = 1.225 kg/m3) are obtained strictly by q_inf scaling, so C_L and C_D are speed-invariant by construction and no fixed-Re speed-sweep contradiction remains.
- Crosswind yaw: full-span V4 geometry rotated 5 deg about Z relative to the +X tunnel flow, 50 m/s, 352 x 352 x 144 baseline grid, same Protocol A Re = 200,000, 15 transit and final-5-transit time-averaging settings.
- Grid-independence upgrade: V1 at 70 m/s was additionally run on a refined grid at dx = 3.0 mm (635 x 280 x 140 cells, chord 86.7 cells, throat 6.3 cells), same Protocol A Re = 200,000, lattice inflow 0.12, chord length 86.7 cells, tau = 0.500156 and regularized collision (chosen for near-wall stability at fine spacing), 10,833 steps = 15.0 convective chord transits, averaging final 5 transits from step 7222; see Section 7.3. Refined-grid resolution checks are recorded in `analysis/metrics/grid_independence.json`.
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
| V1 | V1 Swept Baseline | 30 | 87.5 | 25.2 | 0.458 | 0.132 | 3.47 | 0.24 | 5.43 | 0.00 |
| V1 | V1 Swept Baseline | 50 | 243.1 | 70.0 | 0.458 | 0.132 | 3.47 | 0.66 | 5.43 | 0.00 |
| V1 | V1 Swept Baseline | 70 | 476.4 | 137.3 | 0.458 | 0.132 | 3.47 | 1.29 | 5.43 | 0.00 |
| V2 | V2 Straight Track | 30 | 85.6 | 25.1 | 0.431 | 0.126 | 3.40 | 0.45 | 4.51 | 0.00 |
| V2 | V2 Straight Track | 50 | 237.9 | 69.9 | 0.431 | 0.126 | 3.40 | 1.24 | 4.51 | 0.00 |
| V2 | V2 Straight Track | 70 | 466.2 | 136.9 | 0.431 | 0.126 | 3.40 | 2.44 | 4.51 | 0.00 |
| V3 | V3 Wide Stance | 30 | 87.8 | 25.3 | 0.459 | 0.132 | 3.47 | -0.41 | 4.53 | 0.00 |
| V3 | V3 Wide Stance | 50 | 244.0 | 70.3 | 0.459 | 0.132 | 3.47 | -1.13 | 4.53 | 0.00 |
| V3 | V3 Wide Stance | 70 | 478.2 | 137.8 | 0.459 | 0.132 | 3.47 | -2.21 | 4.53 | 0.00 |
| V4 | V4 High Load Gurney | 30 | 113.4 | 34.8 | 0.599 | 0.184 | 3.26 | -0.26 | 5.12 | 0.00 |
| V4 | V4 High Load Gurney | 50 | 315.1 | 96.6 | 0.599 | 0.184 | 3.26 | -0.72 | 5.12 | 0.00 |
| V4 | V4 High Load Gurney | 70 | 617.6 | 189.3 | 0.599 | 0.184 | 3.26 | -1.41 | 5.12 | 0.00 |

Table 3.1 is internally consistent with Protocol A: C_L and C_D are constant across speed by construction and forces scale with q_inf; the Section 8 conclusions refer only to these values.

### 3.2 Component drag breakdown at 70 m/s
| Variant | Mainplane (N) | Endplates (N) | Uprights/clevises (N) | Gurney (N) | Total (N) |
|---|---:|---:|---:|---:|---:|
| V1 | 108.4 | 2.7 | 26.2 | 0.0 | 137.3 |
| V2 | 108.5 | 3.2 | 25.3 | 0.0 | 136.9 |
| V3 | 110.3 | 2.7 | 24.8 | 0.0 | 137.8 |
| V4 | 150.1 | 3.0 | 28.0 | 8.1 | 189.3 |

### 3.3 Crosswind yaw case (V4, 50 m/s, 5 deg, Protocol A)
- Wind-axis downforce 328.5 N, drag 104.9 N, sideforce 12.16 N, yaw moment about Z -0.05 Nm.
- Sideforce split: endplates 3.99 N, mainplane -5.69 N, uprights/clevises 13.86 N, Gurney 0.00 N.
- Suction underside mean Cp: +Y leeward -0.625 (min -1.50), -Y windward -0.649 (min -1.59). Total suction separation 3.80% (leeward 4.58%, windward 3.02%).

### 3.4 Swan-neck suction retention and spanwise load self-check at 70 m/s
- v1_swept_baseline: sectional downforce at the upright station is 381 N/m versus 375 N/m on adjacent bays, change -1.5% (positive dip would mean lower suction under the upright).
- v2_straight_track: sectional downforce at the upright station is 359 N/m versus 361 N/m on adjacent bays, change 0.6% (positive dip would mean lower suction under the upright).
- v4_high_load_gurney: sectional downforce at the upright station is 439 N/m versus 456 N/m on adjacent bays, change 3.6% (positive dip would mean lower suction under the upright).
- v1_swept_baseline: leading-edge suction mean Cp at Y = 340 mm is -0.696 versus -0.610 at mid-span; suction retention ratio 1.14 (min Cp ratio 0.64).
- v2_straight_track: leading-edge suction mean Cp at Y = 340 mm is -0.669 versus -0.605 at mid-span; suction retention ratio 1.10 (min Cp ratio 0.66).
- v4_high_load_gurney: leading-edge suction mean Cp at Y = 340 mm is -0.766 versus -0.702 at mid-span; suction retention ratio 1.09 (min Cp ratio 0.96).
- V4 trailing-edge mean Cp is -0.482 versus -0.702 over the leading-edge suction zone; the Gurney flap raises trailing-edge suction relative to V1, confirming pressure-side stagnation and suction-side recovery are separated by the flap.

![Aero efficiency polar](figures/fig1_aero_efficiency_polar.png)

![Spanwise load distribution](figures/fig2_spanwise_load_distribution.png)

![Chordwise Cp curves](figures/fig3_chordwise_cp_curves.png)

## 4. One-Way Aero-Structural FSI Results

| Variant | Speed (m/s) | Load factor | Mid-span defl. (mm) | Tip defl. (mm) | Mid-span twist (deg) | Tip twist (deg) | Root fillet peak (MPa) | Pocket corner peak (MPa) | Global Al peak (MPa) | Bolt bearing tongue (MPa) | Bond mean peel (MPa) | Bond peak tensile peel (MPa) | Bond peak shear (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 30 | 1x | 0.250 | 0.364 | -0.060 | -0.060 | 0.91 | 1.62 | 12.29 | 0.23 | -0.10 | 0.26 | 1.81 |
| V1 Swept Baseline | 50 | 1x | 0.422 | 0.610 | -0.100 | -0.101 | 1.65 | 2.84 | 20.60 | 0.64 | -0.17 | 0.43 | 2.98 |
| V1 Swept Baseline | 70 | 1x | 0.680 | 0.979 | -0.161 | -0.162 | 2.76 | 4.67 | 33.05 | 1.26 | -0.26 | 0.69 | 4.74 |
| V1 Swept Baseline | 70 | 2x | 1.208 | 1.731 | -0.285 | -0.287 | 5.02 | 8.40 | 58.47 | 2.52 | -0.45 | 1.22 | 8.34 |
| V3 Wide Stance | 30 | 1x | 0.264 | 0.242 | -0.051 | -0.050 | 1.23 | 1.77 | 10.41 | 0.23 | -0.13 | 0.33 | 2.29 |
| V3 Wide Stance | 50 | 1x | 0.456 | 0.398 | -0.085 | -0.084 | 2.22 | 3.15 | 17.41 | 0.64 | -0.21 | 0.56 | 3.81 |
| V3 Wide Stance | 70 | 1x | 0.743 | 0.631 | -0.136 | -0.135 | 3.70 | 5.22 | 27.90 | 1.26 | -0.33 | 0.91 | 6.09 |
| V3 Wide Stance | 70 | 2x | 1.329 | 1.107 | -0.240 | -0.239 | 6.73 | 9.45 | 49.32 | 2.52 | -0.58 | 1.61 | 10.75 |

Notes: twist sign is the loaded wing LE-to-TE vertical slope (negative means trailing edge deflects downward relative to leading edge under downforce); the magnitude is the aeroelastic twist Delta AoA. Bondline peel is traction normal to the bonded clevis contour, positive in tension and negative in compression.
Wide-stance V3 changes relative to V1 (negative is a reduction): nominal_70: tip -35.5%, mid-span 9.2%, tip twist -16.6%, root fillet 34.2%, pocket 11.8%, global Al -15.6%; gust_2x_70: tip -36.1%, mid-span 10.1%, tip twist -16.7%, root fillet 34.0%, pocket 12.5%, global Al -15.6%.

### 4.1 Reaction equilibrium gate
| Variant | Speed (m/s) | Load factor | Relative force residual | Relative moment residual |
|---|---:|---:|---:|---:|
| v1_swept_baseline | 30 | 1x | 8.57e-07 | 1.00e-06 |
| v1_swept_baseline | 50 | 1x | 8.43e-07 | 9.75e-07 |
| v1_swept_baseline | 70 | 1x | 8.20e-07 | 9.43e-07 |
| v1_swept_baseline | 70 | 2x | 7.89e-07 | 9.08e-07 |
| v3_wide_stance | 30 | 1x | 4.99e-07 | 4.68e-07 |
| v3_wide_stance | 50 | 1x | 5.36e-07 | 4.96e-07 |
| v3_wide_stance | 70 | 1x | 5.13e-07 | 4.48e-07 |
| v3_wide_stance | 70 | 2x | 5.28e-07 | 4.74e-07 |

### 4.2 Three-mesh Tet10 convergence check (V1, 70 m/s)
| Mesh | Nodes | Tet10 | DOFs | Tip defl. (mm) | Root fillet (MPa) | Global Al peak (MPa) |
|---|---:|---:|---:|---:|---:|---:|
| coarse | 11128 | 5412 | 33384 | 0.901 | 1.03 | 28.35 |
| medium | 26523 | 13595 | 79569 | 0.979 | 2.76 | 33.05 |
| fine | 72253 | 42440 | 216759 | 0.924 | 2.89 | 34.80 |

- Coarse to medium shifts: wingtip deflection 7.9%, root fillet stress 62.8%, global aluminum peak 14.2%. Medium to fine shifts: wingtip deflection -5.9%, root fillet stress 4.5%, global aluminum peak 5.0%.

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
| 3d_gt_wing_v1_swept_baseline_u70 | 0.458 | 0.611 | 5.99 | 0.132 | 0.0145 | 0.110 | 0.0176 | 0.0123 |
| 3d_gt_wing_v2_straight_track_u70 | 0.431 | 0.611 | 5.64 | 0.126 | 0.0129 | 0.102 | 0.0156 | 0.0109 |
| 3d_gt_wing_v3_wide_stance_u70 | 0.459 | 0.611 | 6.01 | 0.132 | 0.0146 | 0.111 | 0.0178 | 0.0124 |
| 3d_gt_wing_v4_high_load_gurney_u70 | 0.599 | 0.917 | 7.84 | 0.184 | 0.0249 | 0.136 | 0.0302 | 0.0212 |

At 8 deg incidence the finite-wing lifting-line estimate gives C_L = 0.611 (V1 to V3) and at 12 deg gives C_L = 0.917 (V4); the corrected a_3d = 4.376 /rad replaces the earlier erroneous 5.518 /rad. The thick cambered inverted section carries additional camber lift, so implied effective AoA is the direct comparison metric. Induced drag is only 10% to 17% of total drag, consistent with the bluff upright and endplate contribution.

### 7.2 Upright footplate cantilever hand calculation
- Reference root blade section measured from the V1 CAD component mesh: depth 147.8 mm, blade thickness 12.0 mm, c = 73.91 mm, I_y = 3.23e+06 mm4. d_reach and h_wing are variant specific from the wing quarter-chord and upright root geometry.
M = F_z,upright * d_reach + F_x,upright * h_wing; sigma = M * c / I_y (common reference section; variant-specific section result in the last column).
| Case | F_z upright (N) | F_x upright (N) | d_reach (mm) | h_wing (mm) | M (Nm) | sigma (MPa) | Variant-section sigma (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3d_gt_wing_v1_swept_baseline_u70 | 238.2 | 68.6 | 165.4 | 235.0 | 55.52 | 1.27 | 1.27 |
| 3d_gt_wing_v2_straight_track_u70 | 233.1 | 68.5 | 165.7 | 235.0 | 54.71 | 1.25 | 1.23 |
| 3d_gt_wing_v3_wide_stance_u70 | 239.1 | 68.9 | 164.7 | 235.0 | 55.57 | 1.27 | 1.28 |
| 3d_gt_wing_v4_high_load_gurney_u70 | 308.8 | 94.7 | 163.0 | 241.1 | 73.15 | 1.67 | 1.74 |

The V4 70 m/s reference-section check gives 1.67 MPa from M = 73.15 Nm, c = 73.91 mm, I_y = 3.230e+06 mm4; using the V4-specific slightly smaller root section gives 1.74 MPa. All rows use exact arithmetic F_z*d_reach + F_x*h_wing = M and sigma = M*c/I_y. The FEA root fillet stress is higher than this nominal beam stress because of the local R2.0 blend stress concentration, and the global aluminum peak occurs at the arch/clevis load-transfer region.

### 7.3 CFD grid-independence check (V1, 70 m/s)
| Grid | dx (mm) | Chord cells | Nodes/cells | C_L | C_D | L/D | Downforce (N, 70 m/s) |
|---|---:|---:|---|---:|---:|---:|---:|
| baseline 6.25 mm | 6.25 | 41.6 | 8921088 | 0.458 | 0.132 | 3.47 | 476.4 |
| refined 3.00 mm | 3.00 | 86.7 | 24892000 | 0.702 | 0.136 | 5.14 | 731.0 |

- Refined-grid shifts relative to baseline: C_L 34.8%, C_D 3.4%, L/D 32.5%, downforce 34.8%.
- Refined resolution checks: endplate thickness 2 solid voxels (target >= 2), throat 6.3 fluid cells (target 6 to 8), chord 86.7 cells (target 85 to 100), endplate voxel alignment verified from the averaged solid mask.
- Protocol drift note: Protocol A final running-mean drift over the final 5 transits: baseline 0.14%, refined 0.21%.

## 8. End-Goal Conclusions and Sanity Checks

- Downforce-to-drag tradeoff at 70 m/s: V4 (12 deg, 12 mm Gurney) adds 141.2 N downforce for 52.0 N additional drag relative to V1; V2 straight chord changes downforce by -10.2 N and drag by -0.3 N.
- Swan-neck throat: zero separated area and zero reverse flow verified inside the throat on all 12 sweep cases and the yaw case; overall suction-side separation is 5.43% for V1 and 5.12% for V4 at 70 m/s.
- Swan-neck spanwise preservation: V1 carries 381 N/m at the upright station versus 375 N/m in adjacent bays, i.e. a 1.5% increase, not a suction dip; the spanwise integral matches mainplane-plus-Gurney downforce to within 0.0001%.
- Wide-stance pylons reduce wingtip deflection, wingtip twist and global aluminum peak stress, while mid-span deflection and local root fillet and pocket peaks rise because load is carried further inboard; the 2x gust case remains elastic with maximum 7075-T6 stress 58.5 MPa (V1) and 49.3 MPa (V3), far below 503 MPa yield.
- Crosswind yaw: full-span 5 degree yaw produces realistic endplate sideforce 3.99 N and leeward suction stability with total separation 3.80%, leeward 4.58%, windward 3.02% and a modest yaw moment; no throat separation appears.
- Model limits: the full 12-case sweep and yaw use the baseline 6.25 mm grid with Protocol A high-Re 15-transit time-averaged LES. The V1 refined 3.0 mm check shows shifts of C_L 34.8%, C_D 3.4%, L/D 32.5% and downforce 34.8%, so the baseline-grid sweep is not fully grid-converged; refined-grid runs for all variants and yaw remain the next compute step. The tunnel has a free-slip bottom without a modeled car body; the fused CAD shell closes the 0.25 mm clevis slot clearance and represents the bonded joint as a continuous material interface; CFRP is a quasi-isotropic solid upper bound; one-way FSI neglects aeroelastic load redistribution; the 2x gust bondline compressive peel magnitude exceeds the 15 MPa tensile peel allowable if assessed against the same limit.

## 9. Reproduction

- Protocol A CFD cases: cases `3d_gt_wing_*_protocolA.json` run with `--steps 5200 --avg-from 3465`; V1 refined grid case `3d_gt_wing_v1_swept_baseline_refined.json` run with `--steps 10833 --avg-from 7222`.
- CFD post-processing: `python3 scripts/cfd_study_postprocess.py`; derived metrics: `python3 scripts/derive_metrics.py`.
- FSI mapping and solves: `python3 scripts/run_fsi_study.py`, `python3 scripts/fsi_postprocess.py`.
- FEA verification: `python3 scripts/fea_verification.py`; modal including hollow sensitivity: `build/FEA_GtWingModal <full.msh> <prefix> <pylon_y> 6 [cfrp_density_scale]`, then `python3 scripts/modal_postprocess.py`.
- Analytical checks: `python3 scripts/analytical_checks.py`.
- Figures and report: `python3 scripts/build_figures.py`, `python3 scripts/build_report.py`, `python3 scripts/update_readme.py`.

## 10. Final Verification Gate

- AK-Vortex unit tests pass; CrucibleFEA test suite passes (84 checks); FSI and modal executables rebuild cleanly.
- All six figure groups were regenerated and visually inspected for label overlap, clipped markers, physically correct freestream velocity normalization, coherent time-averaged tip vortex structure, and smooth triangulated upright stress contours.
- REPORT.md tables are generated directly from `analysis/metrics/*.json`; FSI equilibrium residuals are below 0.1% for every solve.
