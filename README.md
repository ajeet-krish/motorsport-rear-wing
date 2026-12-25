# GT Swan-Neck Rear Wing

*Design, Aerodynamics, and Structural Verification of a Four-Variant Motorsport Rear Wing (Rev B)*

<p align="center">
  <img src="renders/gt_rear_wing/01_hero_front_34.webp" alt="Front three-quarter studio render of the Rev B GT swan-neck rear wing" width="100%">
</p>
<p align="center"><em><strong>Figure 1.</strong> The Rev B GT swan-neck rear wing (V1 Swept Baseline): twill CFRP mainplane and endplates, monolithic 7075-T6 aluminum swan-neck uprights, and anodized upper clevis saddles preserving an unobstructed suction underside.</em></p>

---

## 1. Abstract

This project presents a parametric, 1,400 mm span swan-neck rear wing designed for closed-wheel GT racing. Conventional underside pylons interrupt the low-pressure suction surface and trigger local separation. By arching the supports ahead of the leading edge through a clear throat and bonding compact clevis saddles to the upper pressure side, the design leaves the entire suction underside uninterrupted across all four configurations: a swept baseline (V1), a straight constant-chord wing (V2), a wide 980 mm stance (V3), and a 12 deg high-load wing with an integral 12 mm Gurney flap (V4).

To evaluate aerodynamic trade-offs and structural margins before fabrication, all four variants were analyzed with 3D unsteady large-eddy simulation (LBM-LES) at `Re = 200,000` on a refined `dx = 3.00 mm` grid (24.89 million cells). Time-averaged surface pressures were then mapped onto quadratic tetrahedral (Tet10) assembly meshes for one-way fluid–structure interaction (FSI) on V1 and V3 at 30, 50, and 70 m/s plus a 2× aerodynamic gust, alongside full-span modal analysis and a hollow foam-core mass sensitivity study. Among the 8 deg configurations, V3 achieves the best lift-to-drag ratio (`L/D = 5.25`) while cutting wingtip deflection by 33.2% and tip twist by 15.4% relative to V1. V4 delivers 1,113.9 N of downforce at 70 m/s (+52.4% over V1) at `L/D = 4.18`. All results are **solution-verified through simulation, convergence checks, and analytical cross-checks; they are not yet experimentally test-validated.**

| Headline Metric | Value |
|---|---|
| Wingspan / root chord | 1,400 mm / 260 mm (tip: 230 mm swept; 260 mm V2) |
| Assembly mass (solid CAD) | 14.63–15.62 kg across V1–V4 (~6.3 kg estimated hollow flight build) |
| Part count | 7 closed bodies per variant (CFRP wing & endplates; 7075-T6 uprights & clevises) |
| Best 8 deg aero efficiency | V3 Wide Stance: `L/D = 5.25` (745.4 N downforce, 142.0 N drag at 70 m/s) |
| Maximum downforce | V4 High-Load Gurney: 1,113.9 N downforce, 266.3 N drag (`L/D = 4.18` at 70 m/s) |
| Leading-edge throat separation | 0.00% across all sweep cases and the yaw study |
| Peak 7075-T6 stress (70 m/s, 1× / 2× gust) | V1: 47.8 / 87.9 MPa (SF 10.5 / 5.7); V3: 40.9 / 75.3 MPa (SF 12.3 / 6.7) |
| Wingtip deflection (70 m/s, 1×) | V1: 1.405 mm (-0.234 deg twist); V3: 0.939 mm (-0.198 deg twist) |
| First natural frequency (solid / hollow V1) | 27.3 Hz lateral sway (solid) / 47.0 Hz (equivalent-mass hollow) |
| Validation status | Solution-verified; not experimentally test-validated |

<p align="center"><em><strong>Table 1.</strong> Summary of key geometry, aerodynamic, structural, and modal metrics for the Rev B GT swan-neck rear wing.</em></p>

---

## 2. Design Objectives and Iterative Evolution

The rear wing was developed around four core engineering goals:

1. **Unobstructed suction surface:** Eliminate underside pylons by routing the structural support forward of the leading edge and attaching solely through top-mounted clevis saddles.
2. **Aero-structural efficiency:** Compare planform sweep, upright stance, and an integral Gurney flap on a shared mounting architecture to balance downforce, drag, and wingtip stiffness.
3. **Serviceable, CNC-ready mounting:** Consolidate each upright blade, clevis tongue, and base footplate into a single 5-axis machined 7075-T6 billet part paired with coaxial shear-bolt clevises.
4. **Manufacturing readiness:** Pair the parametric 3D CAD assembly with a complete ASME Y14.5-2018 engineering drawing package and verified structural margins prior to fabrication.

Across three major stages, the architecture evolved from an early dual-element DRS concept into a streamlined, monolithic swan-neck GT wing:

| Early DRS Concept | Initial Swan-Neck Master | Final Rev B Architecture |
|---|---|---|
| <img src="archive/screenshots/closed_iso.png" alt="Early dual-element DRS rear wing concept" width="100%"> | <img src="archive/screenshots/master_iso.png" alt="Initial single-element GT swan-neck concept" width="100%"> | <img src="renders/gt_rear_wing/01_hero_front_34.webp" alt="Final Rev B GT swan-neck rear wing" width="100%"> |
| Dual-element concept with tall rectangular endplates, C-shaped top arches, and a centerline actuator pod. | Single-element GT swan-neck with separate footplates, blocky upper clevises, a visible centerline seam, and a slight arch inflection. | Seven closed bodies per variant: monolithic 7075-T6 uprights with R2.0 root fillets, beveled aero clevises, smooth cubic-spline arch throat, and G1-continuous swept CFRP mainplane. |

<p align="center"><em><strong>Figure 2.</strong> Design evolution from the initial dual-element DRS concept (left) through the first single-element swan-neck prototype (center) to the final Rev B architecture (right).</em></p>

---

## 3. Mechanical Architecture and Materials

Each variant comprises seven closed solid bodies built in SolidCraft: one inverted cambered CFRP mainplane, two 5 mm swept CFRP endplates, two monolithic 7075-T6 aluminum swan-neck uprights, and two anodized 7075-T6 upper clevis saddles. The right-handed coordinate frame places `+X` aft, `+Y` right, and `+Z` up, with `Z = 0` on the trunk mounting plane and `X = 0` at the wing leading-edge datum.

The monolithic upright integrates the 12 mm curved blade, two triangular weight-relief pockets (R6.0 corner radii), an R2.0 root fillet, and a tapered base footplate (`170 × 54 × 14 mm`) carrying four M8 mounting holes. Its upper tongue slips into the 12.50 mm clevis slot (0.25 mm nominal running clearance per side) and transfers shear and moment through two coaxial `Ø8.00 H7` precision shoulder bolts. The clevis cheeks use 35 deg leading and trailing aero bevels and 0.8 mm edge chamfers, with their contoured bottom faces bonded directly to the wing pressure skin. Figure 3 shows the full exploded assembly.

<p align="center">
  <img src="renders/gt_rear_wing/05_exploded_wing.webp" alt="Exploded view of the seven Rev B rear wing bodies" width="100%">
</p>
<p align="center"><em><strong>Figure 3.</strong> Exploded assembly showing the seven solid bodies: CFRP mainplane and endplates, monolithic 7075-T6 swan-neck uprights, and anodized upper clevis saddles. Reference M8 hardware is excluded from modeled mass.</em></p>

Closer views highlight the load path through the leading-edge throat, the machined upright blade, and the plain swept endplate geometry:

| Rear Three-Quarter | Clevis & Throat Macro | Swan-Neck Upright | Endplate |
|---|---|---|---|
| <img src="renders/gt_rear_wing/02_rear_34_flap.webp" alt="Rear three-quarter render of V1 wing" width="100%"> | <img src="renders/gt_rear_wing/04_macro_slot_gap.webp" alt="Macro render of clevis saddle and leading-edge throat" width="100%"> | <img src="renders/gt_rear_wing/06_parts/part_swan_neck_upright.webp" alt="Isolated monolithic swan-neck upright" width="100%"> | <img src="renders/gt_rear_wing/06_parts/part_endplate.webp" alt="Isolated plain swept carbon endplate" width="100%"> |

<p align="center"><em><strong>Figure 4.</strong> Subsystem views: rear three-quarter profile, 85 mm macro of the upper clevis saddle and clear leading-edge throat (17.5–18.8 mm across variants), isolated 5-axis machined upright with lightening pockets, and 5 mm plain swept carbon endplate.</em></p>

### 3.1 Materials and Mass Allocation

Solid CAD mass assumes uniform isotropic densities to establish a conservative structural baseline. A realistic autoclave flight build uses hollow CFRP skins over an internal foam or honeycomb core with local hardpoints, reducing total assembly mass to roughly **6.3 kg** (~3.1 kg mainplane). Table 2 summarizes the assigned materials and modeled solid masses for the V1 baseline.

| Material | E (GPa) | Poisson's Ratio | Density (kg/m³) | Yield / Allowable (MPa) | V1 Solid Mass (kg) | Assigned Components |
|---|---:|---:|---:|---:|---:|---|
| CFRP (quasi-isotropic) | 70.0 | 0.30 | 1,550 | Core/bond-limited | 11.88 | Mainplane (`wing_main`), left & right endplates |
| 7075-T6 Aluminum | 71.7 | 0.33 | 2,810 | 503 (yield) | 2.82 | Monolithic swan-neck uprights, upper clevis saddles |
| Structural Adhesive (bondline) | N/A | N/A | N/A | 20 (shear) / 15 (peel) | N/A | Clevis-to-mainplane and endplate-to-tip joints |
| **Total (solid CAD)** | | | | | **14.70** | **7 closed bodies** (~6.3 kg estimated flight build) |

<p align="center"><em><strong>Table 2.</strong> Material properties, strength allowables, and solid CAD mass breakdown for V1 Swept Baseline (totals for V2–V4: 15.62 kg, 14.68 kg, and 14.63 kg).</em></p>

### 3.2 Engineering Drawings

A three-sheet ASME Y14.5-2018 A3 drawing package (Rev B2, ISO 2768-mK general tolerances, third-angle projection) documents the V4 high-load configuration, including Section A-A through the upright centerline, full GD&T datum schemes on the footplate and clevis slot, `Ø8.00 H7` coaxial shear-bolt bores, and anodize masking notes for the structural bond surface.

| Sheet 1: Assembly (`RW-101-ASSY`) | Sheet 2: Swan-Neck Upright (`RW-101-001`) | Sheet 3: Upper Clevis (`RW-101-002`) |
|---|---|---|
| <img src="drawings/RW-101-ASSY_revB2.png" alt="Sheet 1 Assembly Drawing" width="100%"> | <img src="drawings/RW-101-001_revB2.png" alt="Sheet 2 Swan-Neck Upright Drawing" width="100%"> | <img src="drawings/RW-101-002_revB2.png" alt="Sheet 3 Upper Clevis Drawing" width="100%"> |

<p align="center"><em><strong>Figure 5.</strong> Three-sheet ASME Y14.5-2018 A3 drawing package covering the top-level assembly, monolithic 7075-T6 upright, and contoured upper clevis mount. Combined vector PDF: <a href="drawings/swan_neck_wing_drawing_package_revB2.pdf"><code>drawings/swan_neck_wing_drawing_package_revB2.pdf</code></a>.</em></p>

---

## 4. Parametric Variants

All four variants share the same 1,400 mm span, 260 mm root chord, 5 mm swept endplate style, and monolithic upright family, allowing clean isolation of planform sweep, upright stance, and Gurney-flap effects. Every variant satisfies zero pairwise interference, closed watertight solids (7 of 7), G1 centerline symmetry, and a minimum leading-edge throat clearance well above the 8.0 mm target.

| V1 Swept Baseline | V2 Straight Track | V3 Wide Stance | V4 High-Load Gurney |
|---|---|---|---|
| <img src="screenshots/v1_swept_baseline_top_planform.png" alt="V1 swept baseline top planform" width="100%"> | <img src="screenshots/v2_straight_track_top_planform.png" alt="V2 straight track top planform" width="100%"> | <img src="screenshots/v3_wide_stance_top_planform.png" alt="V3 wide stance top planform" width="100%"> | <img src="screenshots/v4_high_load_gurney_top_planform.png" alt="V4 high-load Gurney top planform" width="100%"> |

<p align="center"><em><strong>Figure 6.</strong> Top planform comparison of the four parametric Rev B configurations showing sweep, constant-chord profile, widened upright stance, and trailing-edge Gurney flap.</em></p>

| Variant | Planform (Root / Tip) | AoA (deg) | Stance (mm) | Gurney (mm) | Projected Area (m²) | Throat Clearance (mm) | Solid Mass (kg) |
|---|---|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | Swept crescent (260 / 230 mm) | 8.0 | 680 | 0 | 0.3469 | 18.00 | 14.70 |
| V2 Straight Track | Unswept (260 / 260 mm) | 8.0 | 680 | 0 | 0.3607 | 18.83 | 15.62 |
| V3 Wide Stance | Swept crescent (260 / 230 mm) | 8.0 | 980 | 0 | 0.3469 | 17.49 | 14.68 |
| V4 High-Load Gurney | Swept crescent (260 / 230 mm) | 12.0 | 680 | 12 | 0.3435 | 17.99 | 14.63 |

<p align="center"><em><strong>Table 3.</strong> Key geometric parameters and clearances for the four Rev B wing variants. Leading-edge height is 240 mm above <code>Z = 0</code> (lowest V4 point: 224.8 mm; max V4 height: 318.8 mm).</em></p>

---

## 5. Aerodynamic, Structural, and Modal Verification

### 5.1 External Aerodynamics (CFD)

External flow was solved in AK-Vortex using 3D D3Q19 Lattice Boltzmann LES (Smagorinsky `Cs = 0.14`, Bouzidi sub-grid no-slip walls) on a half-span domain (`1.905 × 0.84 × 0.42 m`, `635 × 280 × 140 = 24.89M` cells, uniform `dx = 3.00 mm`). At this spacing, the 260 mm chord spans 86.7 cells, the 5 mm endplates span 2 solid voxels, the 18 mm leading-edge throat spans 8 sampled fluid cells (6.3 nominal), and the 12 mm V4 Gurney flap spans 5 measured solid cells. Each variant ran 15 convective chord transits at `Re = 200,000` with forces time-averaged over the final 5 transits (running-mean drift 0.18–0.33%, well under 1.0%). Dimensional forces at 30, 50, and 70 m/s scale with dynamic pressure (`ρ = 1.225 kg/m³`).

| Variant | Downforce (N) | Drag (N) | `C_L` | `C_D` | `L/D` | Suction Sep. (%) | Throat Sep. (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 731.0 | 142.1 | 0.702 | 0.136 | 5.14 | 9.88 | 0.00 |
| V2 Straight Track | 769.5 | 148.4 | 0.711 | 0.137 | 5.18 | 10.75 | 0.00 |
| V3 Wide Stance | 745.4 | 142.0 | 0.716 | 0.136 | 5.25 | 9.52 | 0.00 |
| V4 High-Load Gurney | 1,113.9 | 266.3 | 1.080 | 0.258 | 4.18 | 15.39 | 0.00 |

<p align="center"><em><strong>Table 4.</strong> Time-averaged aerodynamic performance at 70 m/s (<code>dx = 3.00 mm</code>). At 30 / 50 m/s, downforce scales to 134.3 / 372.9 N (V1), 141.3 / 392.6 N (V2), 136.9 / 380.3 N (V3), and 204.6 / 568.3 N (V4).</em></p>

| Variant | Mainplane (N) | Endplates (N) | Uprights & Clevises (N) | Gurney (N) | Total Drag (N) |
|---|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 114.9 | 2.1 | 25.1 | 0.0 | 142.1 |
| V2 Straight Track | 121.0 | 2.1 | 25.3 | 0.0 | 148.4 |
| V3 Wide Stance | 115.3 | 2.0 | 24.7 | 0.0 | 142.0 |
| V4 High-Load Gurney | 205.5 | 2.9 | 28.9 | 29.0 | 266.3 |

<p align="center"><em><strong>Table 5.</strong> Component drag breakdown at 70 m/s. The uprights and clevises contribute roughly 25–29 N of parasitic drag; the V4 Gurney adds 29.0 N (10.9% of total drag).</em></p>

**Key flow findings:**
- **Clear swan-neck throat:** Zero separated area and zero reverse tangential flow inside the leading-edge throat band across all sweep cases and the yaw run.
- **Support-station wake dip:** Mean sectional downforce directly beneath the upright (`Y = 340 mm`) drops 5.1% for V1 (510 vs 537 N/m), 5.7% for V2 (524 vs 556 N/m), and 8.8% for V4 (768 vs 842 N/m) relative to adjacent bays. Spanwise integration matches total surface downforce within `6.7e-6%`.
- **Gurney stagnation:** At `dx = 3.00 mm`, the V4 upper pressure curve cleanly captures positive stagnation (`Cp = 0.34–0.50`) ahead of the Gurney flap near `x/c = 0.94–0.97`.

**Grid sensitivity (V1 at 70 m/s):** Comparing the refined `dx = 3.00 mm` grid against an initial `dx = 6.25 mm` baseline reveals a significant resolution shift — showing the coarse baseline was not yet grid-converged:

| Grid | `dx` (mm) | Chord Cells | Total Cells | `C_L` | `C_D` | `L/D` | Downforce (N) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 6.25 | 41.6 | 8.92M | 0.458 | 0.132 | 3.47 | 476.4 |
| Refined | 3.00 | 86.7 | 24.89M | 0.702 | 0.136 | 5.14 | 731.0 |

<p align="center"><em><strong>Table 6.</strong> V1 grid-sensitivity check at 70 m/s. Refining from 6.25 mm to 3.00 mm shifts <code>C_L</code> by +53.4%, <code>C_D</code> by +3.5%, and <code>L/D</code> by +48.2%.</em></p>

**Crosswind yaw study (V4, 50 m/s, 5 deg):** Because a full-span `3.0–3.5 mm` grid (~15 GB) exceeded host memory limits, yaw was evaluated on a memory-capped `dx = 6.09 mm` full-span grid (`313 × 276 × 69 = 5.96M` cells, drift 0.008%). Results should be treated as **trend evidence only**, as the 5 mm endplates span a single voxel:

| Downforce (N) | Drag (N) | Sideforce (N) | `C_L` | `C_D` | `L/D` | Suction Sep. (%) | Yaw Moment `M_z` (N·m) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 386.4 | 115.7 | 11.16 | 0.734 | 0.220 | 3.34 | 5.54 (5.77 lee / 5.31 wind) | -1.06 |

<p align="center"><em><strong>Table 7.</strong> V4 5 deg crosswind yaw at 50 m/s on the memory-capped full-span grid. Endplate sideforce (4.06 N) is under-resolved and not claimed as quantitatively accurate.</em></p>

### 5.2 One-Way FSI and Structural Margins

Time-averaged `dx = 3.00 mm` surface pressures for V1 and V3 were mapped onto half-span quadratic Tet10 meshes in CrucibleFEA (`Y = 0` symmetry, footplate bottom faces fixed at `Z = 0`) and solved at 30, 50, and 70 m/s plus a 2× aerodynamic gust at 70 m/s (with 1g gravity). Vertical load mapping agrees within 1.28% (V1) and 1.24% (V3), while drag mapping differs by 8.35% / 8.26% due to sharp-edge sampling differences. Every solve satisfied global force and moment equilibrium within `8.75e-7` and `1.02e-6` respectively.

| Variant | Load Case (70 m/s) | Mid Defl. (mm) | Tip Defl. (mm) | Tip Twist (deg) | Root Fillet (MPa) | Pocket Corner (MPa) | Global Al Peak (MPa) | Min Al SF | Bond Shear (MPa) | Bond Comp. Peel (MPa) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept | 1× nominal | 0.983 | 1.405 | -0.234 | 3.78 | 6.52 | 47.77 | 10.5 | 6.90 | -15.83 |
| V1 Swept | 2× gust | 1.813 | 2.585 | -0.430 | 7.06 | 12.11 | 87.91 | 5.7 | 12.66 | -29.01 |
| V3 Wide | 1× nominal | 1.063 | 0.939 | -0.198 | 5.14 | 7.32 | 40.89 | 12.3 | 8.90 | -15.10 |
| V3 Wide | 2× gust | 1.969 | 1.723 | -0.364 | 9.62 | 13.64 | 75.30 | 6.7 | 16.36 | -27.70 |

<p align="center"><em><strong>Table 8.</strong> Refined-load one-way FSI summary at 70 m/s (7075-T6 yield: 503 MPa; adhesive allowables: 20 MPa shear, 15 MPa tensile peel). Clevis bolt bearing remains below 4.0 MPa even under the 2× gust.</em></p>

Widening the stance from 680 mm (V1) to 980 mm (V3) cuts wingtip deflection by **33.2%**, tip twist by **15.4%**, and global peak aluminum stress by **14.4%** at 70 m/s. Because load shifts inboard, mid-span deflection rises **+8.2%**, root fillet stress increases **+36.2%**, and pocket corner stress rises **+12.2%**. Note that peak compressive bondline peel magnitudes under the 2× gust (27.7–29.0 MPa) exceed the 15 MPa tensile peel reference limit; actual compressive peel allowables should be verified during coupon testing.

| Mesh Level | Nodes | Tet10 Elements | DOFs | Tip Defl. (mm) | Root Fillet (MPa) | Global Al Peak (MPa) |
|---|---:|---:|---:|---:|---:|---:|
| Coarse | 11,128 | 5,412 | 33,384 | 1.291 | 1.39 | 40.84 |
| Medium | 26,523 | 13,595 | 79,569 | 1.405 | 3.78 | 47.77 |
| Fine | 72,253 | 42,440 | 216,759 | 1.321 | 3.99 | 50.05 |

<p align="center"><em><strong>Table 9.</strong> Three-mesh Tet10 convergence for V1 at 70 m/s. Medium-to-fine shifts are -6.0% on tip deflection, +5.6% on root fillet stress, and +4.8% on global aluminum peak; the local fillet remains mildly mesh-sensitive.</em></p>

### 5.3 Modal Analysis (Solid vs. Hollow Core)

Unloaded full-span natural frequencies were extracted for V1 and V3 with solid CFRP density, plus an equivalent-mass hollow sensitivity run for V1 (`6.30 kg` total mass, scaling CFRP density to match a hollow foam-core flight layup).

| Mode | V1 Solid, 14.66 kg (Hz) | V3 Solid, 14.68 kg (Hz) | V1 Hollow Equiv., 6.30 kg (Hz) | Primary Mode Shape (V1) |
|---:|---:|---:|---:|---|
| 1 | 27.3 | 27.7 | 47.0 | First lateral sway |
| 2 | 49.7 | 54.2 | 90.0 | First vertical bending |
| 3 | 97.3 | 90.0 | 177.4 | First antisymmetric roll bending |
| 4 | 99.0 | 146.9 | 181.1 | Second vertical bending |
| 5 | 187.5 | 215.4 | 330.4 | Second antisymmetric roll / local lateral |
| 6 | 211.8 | 254.3 | 370.5 | First torsional twist |

<p align="center"><em><strong>Table 10.</strong> First six wrist/footplate-fixed natural frequencies. Reducing the mainplane to a realistic hollow flight mass raises the fundamental sway mode from 27.3 Hz to 47.0 Hz and vertical bending from 49.7 Hz to 90.0 Hz.</em></p>

### 5.4 Analytical Cross-Checks

Closed-form sanity checks confirm the order of magnitude and scaling of both simulation suites:
- **Finite-wing lifting line (`AR = 5.4`, `e = 0.85`):** Gives a 3D lift slope of `4.376 /rad`, predicting `C_L = 0.611` at 8 deg (vs. `0.702–0.716` from cambered CFD) and `C_L = 0.917` at 12 deg (vs. `1.080` with the integral Gurney flap).
- **Upright cantilever beam check:** Hand-computed root bending moments at 70 m/s are 77.1 N·m (V1), 81.2 N·m (V2), 78.1 N·m (V3), and 122.9 N·m (V4), yielding nominal section bending stresses of 1.76–2.92 MPa — consistent with the nominal 3D FEA stress field away from local fillet and bolt concentrations.
- **Automated solver checks:** All regression test suites pass (AK-Vortex: 66/66 passed; CrucibleFEA: 94/94 passed).

### 5.5 Verification Figures

<p align="center">
  <img src="analysis/figures/fig1_aero_efficiency_polar.png" alt="Aero efficiency polar of downforce coefficient versus drag coefficient" width="100%">
</p>
<p align="center"><em><strong>Figure 7.</strong> Aerodynamic efficiency polar at <code>dx = 3.00 mm</code>. V3 leads the 8 deg variants at <code>L/D = 5.25</code>; V4 trades efficiency (<code>4.18</code>) for substantially higher downforce.</em></p>

<p align="center">
  <img src="analysis/figures/fig2_spanwise_load_distribution.png" alt="Spanwise downforce distribution for V1, V2, and V4" width="100%">
</p>
<p align="center"><em><strong>Figure 8.</strong> Spanwise downforce distribution at 70 m/s illustrating the modest local wake dip (5.1–8.8%) beneath the upright station without piercing the suction underside.</em></p>

<p align="center">
  <img src="analysis/figures/fig3_chordwise_cp_curves.png" alt="Chordwise pressure coefficient curves" width="100%">
</p>
<p align="center"><em><strong>Figure 9.</strong> Chordwise pressure coefficient distributions at mid-span and directly beneath the upright station at 70 m/s, including positive stagnation ahead of the V4 Gurney flap.</em></p>

<p align="center">
  <img src="analysis/figures/fig4_structural_stiffness.png" alt="V1 and V3 deflection and aeroelastic twist versus speed" width="100%">
</p>
<p align="center"><em><strong>Figure 10.</strong> One-way FSI wingtip deflection and aeroelastic twist across speed, showing the 33.2% tip-stiffness gain from widening the upright stance to 980 mm (V3).</em></p>

<p align="center">
  <img src="analysis/figures/fig5a_cfd_fields.png" alt="Time-averaged CFD flow field contours" width="100%">
</p>
<p align="center"><em><strong>Figure 11.</strong> Time-averaged flow fields at <code>dx = 3.00 mm</code>: suction-side <code>C_p</code>, swan-neck throat velocity and vorticity, and downstream endplate tip vortex.</em></p>

<p align="center">
  <img src="analysis/figures/fig5b_fsi_upright_stress.png" alt="V1 and V3 upright von Mises stress contours" width="100%">
</p>
<p align="center"><em><strong>Figure 12.</strong> Upright outer-cheek von Mises stress contours at 70 m/s (1× nominal) on the quadratic Tet10 surface mesh for V1 and V3.</em></p>

<p align="center">
  <img src="analysis/figures/fig6_yaw_study.png" alt="V4 crosswind yaw sideforce, suction, and separation" width="85%">
</p>
<p align="center"><em><strong>Figure 13.</strong> V4 5 deg crosswind yaw at 50 m/s (memory-capped 5.96M-cell grid): sideforce split, leeward vs. windward suction, and separation area.</em></p>

### 5.6 Solver Assumptions

- **Single Reynolds number scaling:** One converged `Re = 200,000` simulation per variant is scaled by dynamic pressure to 30, 50, and 70 m/s; Reynolds-number effects across speed are not modeled.
- **Standalone wing domain:** CFD excludes the car body, trunk deck wake, and rear diffuser interaction; actual installed downforce and balance will differ.
- **One-way FSI & isotropic CFRP:** Wing aeroelastic twist (`-0.20` to `-0.43 deg`) is not fed back into CFD. Static FSI models the mainplane as solid isotropic CFRP (conservative mass, upper-bound stiffness), while the hollow modal run scales density to match flight mass without explicitly modeling a sandwich core.
- **Thin geometric features:** The 2 mm blunt trailing edge and 2 mm Gurney plate thickness lie below the 3.00 mm CFD voxel pitch; the 5 mm endplates drop to a single voxel in the memory-capped yaw run.

---

## 6. Limitations, Validation Status, and Future Work

All engineering claims in this report are **solution-verified** (converged, equilibrium-checked, and cross-checked against analytical models), **not experimentally test-validated**. No wind-tunnel, track strain-gauge, adhesive coupon, or impact-hammer modal data currently exist for this hardware.

Recommended next steps before production sign-off:

1. **Full V4 structural FSI & bondline testing:** Run dedicated one-way FSI on the V4 high-load configuration (1,114 N at 70 m/s) and experimentally determine the compressive peel allowable of the clevis-to-CFRP adhesive bondline.
2. **Grid refinement & yaw resolution:** Complete a three-grid GCI study for the external aerodynamics (addressing the 53.4% `C_L` shift between 6.25 mm and 3.00 mm) and re-run the V4 crosswind yaw case at `dx = 3.0–3.5 mm` on higher-memory hardware.
3. **Orthotropic composite layup modeling:** Replace the solid isotropic CFRP idealization with an explicit ply-stack sandwich model (skins, foam/honeycomb core, and local hardpoints) to capture true panel stiffness, interlaminar shear, and buckling margins.
4. **Physical prototyping & track correlation:** Instrument a flight-weight prototype with load cells/strain gauges, conduct bench modal tap testing against Table 10, and correlate installed downforce and drag on track with the rear bodywork in place.

---

## Appendix: Artifacts and Reproducibility

| Deliverable | Location |
|---|---|
| Full technical analysis report | [`analysis/REPORT.md`](analysis/REPORT.md) |
| Analysis datasets & metrics (JSON / CSV) | [`analysis/metrics/`](analysis/metrics/), [`analysis/data/`](analysis/data/) |
| Verification figures (300 DPI PNG) | [`analysis/figures/`](analysis/figures/) |
| Parametric CAD & STEP exports (V1–V4) | [`variants/`](variants/) |
| ASME Y14.5-2018 drawing package (Rev B2) | [`drawings/`](drawings/) |
| Geometry & mass audit summary | [`audit/verification.json`](audit/verification.json) |
| Variant comparison notes | [`docs/variant_comparison.md`](docs/variant_comparison.md) |
| Studio renders (Cycles PNG/WebP) | [`renders/gt_rear_wing/`](renders/gt_rear_wing/) |
| Matched CAD screenshots | [`screenshots/`](screenshots/) |
| Legacy concepts & superseded revisions | [`archive/`](archive/) |

<details>
<summary><strong>Reproduce the CFD, FSI, figures, and report</strong></summary>

```sh
bash scripts/run_cfd_cases.sh
python3 scripts/run_fsi_study.py
bash scripts/run_all_analysis.sh
```

</details>
