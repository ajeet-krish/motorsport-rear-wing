# GT Swan-Neck Rear Wing

A parametric four-variant rear wing assembly modeled in SolidCraft for closed-wheel GT use, with a clear swan-neck upright throat, an unobstructed suction underside, bonded upper clevis saddles, and seven named closed bodies per variant. Revision B locks the 3D geometry; Revision B2 is the released three-sheet ASME Y14.5-2018 A3 drafting package for the V4 high-load release configuration. This README is the project engineering report and presents the promoted dx = 3.00 mm Protocol A external CFD study, one-way FSI, Tet10 mesh convergence, modal FEA with hollow foam-core sensitivity, analytical sanity checks, verification evidence, design implications, and standards traceability.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-Parametric_CAD-2F6F8F?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5-2018-1F883D?style=flat-square" />
  <img src="https://img.shields.io/badge/ISO_2768-mK_General_Tolerances-8250DF?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-Exports-555555?style=flat-square" />
  <img src="https://img.shields.io/badge/CFD-Protocol_A_dx_3.0_mm-18A6B8?style=flat-square" />
  <img src="https://img.shields.io/badge/FSI-One_Way_Tet10-6C757D?style=flat-square" />
  <img src="https://img.shields.io/badge/Modal_FEA-Solid_and_Hollow-6C757D?style=flat-square" />
</p>

**Document status:** Revision B geometry (locked), Rev B2 drawings (FOR MFG), analysis pass promoted to dx = 3.00 mm Protocol A CFD, refined-load one-way FSI, three-mesh Tet10 convergence, and modal/hollow modal sensitivity. **Model credibility status:** solution-verified with conservation, equilibrium, grid-sensitivity, mesh-sensitivity, and regression-test evidence; not test-validated because no wind-tunnel, track, strain-gauge, or modal test data exist in the project. All aerodynamic and structural performance values in this README come from the promoted dx = 3.00 mm CFD cases and the refined-load FSI and modal runs.

| Document control | Value |
|---|---|
| Document | Engineering technical report and project README |
| Geometry | Revision B, locked, four variants plus master reference |
| Drawings | Rev B2, three-sheet ASME Y14.5-2018 A3 package, status FOR MFG |
| Analysis baseline | Protocol A LBM-LES dx = 3.00 mm, Re = 200,000, 15 chord transits, final-5-transit average; one-way FSI on V1 and V3; three-mesh Tet10 check; solid and hollow modal FEA; memory-capped V4 yaw study |
| Validation status | Solution-verified; not test-validated |
| Primary evidence | `analysis/REPORT.md`, `audit/verification.json`, `analysis/metrics/`, `analysis/figures/` |
| Revision history | First pass: baseline 6.25 mm LBM sweep, coarse FSI, and modal study. Second pass: promoted dx = 3.00 mm CFD for V1 to V4, refined-load FSI, mesh convergence, analytical corrections, figure and report refresh. Documentation pass: README restructured as an analysis-first engineering report with detailed CAD and drawing notes moved to appendices. |

---

## Visual Overview

### Portfolio Renders

<table>
  <tr>
    <td width="50%" align="center">
      <img src="renders/gt_rear_wing/01_hero_front_34.webp" alt="GT swan-neck rear wing front-right three-quarter studio render" width="100%"/>
      <br/>
      <em>Hero front-right three-quarter: twill CFRP mainplane and endplates, satin 7075-T6 swan-neck uprights, and crimson anodized upper clevises.</em>
    </td>
    <td width="50%" align="center">
      <img src="renders/gt_rear_wing/02_rear_34_flap.webp" alt="GT swan-neck rear wing rear-right three-quarter studio render" width="100%"/>
      <br/>
      <em>Rear-right three-quarter: single mainplane trailing edge, endplate profile, swan-neck arch, and upper clevis saddles. V1 has no upper flap.</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="renders/gt_rear_wing/04_macro_slot_gap.webp" alt="Macro render of the crimson clevis saddle, swan-neck nose, and leading-edge throat" width="100%"/>
      <br/>
      <em>85 mm macro of the left crimson clevis saddle, machined swan-neck nose, and clear leading-edge throat.</em>
    </td>
    <td width="50%" align="center">
      <img src="renders/gt_rear_wing/05_exploded_wing.webp" alt="Exploded view of the seven Rev B bodies" width="100%"/>
      <br/>
      <em>Exploded view of the seven Rev B bodies: mainplane, endplates, swan-neck uprights, and upper clevises. No invented flap, ribs, spar, or bolts.</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="renders/gt_rear_wing/06_parts/part_swan_neck_upright.webp" alt="Isolated billet swan-neck upright with paired crimson clevis" width="100%"/>
      <br/>
      <em>Monolithic billet swan-neck upright with paired crimson clevis: weight-relief pockets, R2.0 root fillet, footplate, and aero leading edge.</em>
    </td>
    <td width="50%" align="center">
      <img src="renders/gt_rear_wing/06_parts/part_endplate.webp" alt="Isolated plain swept carbon endplate" width="100%"/>
      <br/>
      <em>Plain swept carbon endplate showing its profile and 5 mm thickness, with no mounting bosses, louvers, or adjustment slots.</em>
    </td>
  </tr>
</table>

<p align="center"><em>Blender Cycles renders on V1 Swept Baseline Rev B geometry at 256 samples with AgX Medium High Contrast. Full-resolution PNGs, README-embedded WebP copies, and camera and lighting data are in <code>renders/gt_rear_wing/</code> with <code>manifest.json</code>.</em></p>

### Rev B2 Drawing Package Previews

<table>
  <tr>
    <td width="33%" align="center">
      <img src="drawings/RW-101-ASSY_revB2.png" alt="Sheet 1 RW-101-ASSY Rev B2 assembly drawing" width="100%"/>
      <br/>
      <em>Sheet 1, RW-101-ASSY: release assembly, Section A-A, BOM, and variant table</em>
    </td>
    <td width="33%" align="center">
      <img src="drawings/RW-101-001_revB2.png" alt="Sheet 2 RW-101-001 Rev B2 swan-neck upright drawing" width="100%"/>
      <br/>
      <em>Sheet 2, RW-101-001: monolithic upright, base hole pattern, and tongue controls</em>
    </td>
    <td width="33%" align="center">
      <img src="drawings/RW-101-002_revB2.png" alt="Sheet 3 RW-101-002 Rev B2 upper clevis drawing" width="100%"/>
      <br/>
      <em>Sheet 3, RW-101-002: upper clevis, slot controls, coaxial shear-bolt bores, and bonding profile</em>
    </td>
  </tr>
</table>

<p align="center"><em>Rev B2 ASME Y14.5-2018 A3 drawing package. Document status FOR MFG; combined vector PDF at <code>drawings/swan_neck_wing_drawing_package_revB2.pdf</code>.</em></p>

### CFD and FEA Analysis Highlights

<table>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/figures/fig1_aero_efficiency_polar.png" alt="Aero efficiency polar of downforce coefficient versus drag coefficient" width="100%"/>
      <br/>
      <em>Figure 1. Protocol A efficiency polar at dx = 3.00 mm: V3 leads on L/D at 5.25; V4 adds downforce at a drag penalty.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/figures/fig2_spanwise_load_distribution.png" alt="Spanwise downforce distribution for V1, V2, and V4" width="100%"/>
      <br/>
      <em>Figure 2. Spanwise downforce at 70 m/s: local support-station reductions of 5.1% to 8.8% without piercing the suction underside.</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/figures/fig3_chordwise_cp_curves.png" alt="Chordwise pressure coefficient curves at mid-span and under the upright" width="100%"/>
      <br/>
      <em>Figure 3. Chordwise Cp at 70 m/s: refined-grid curves and clean V4 Gurney upper-surface stagnation near the trailing edge.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/figures/fig4_structural_stiffness.png" alt="V1 and V3 deflection and aeroelastic twist versus speed" width="100%"/>
      <br/>
      <em>Figure 4. Refined-load FSI stiffness: V3 cuts wingtip deflection 33.2% and tip twist 15.4% at 70 m/s.</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/figures/fig5a_cfd_fields.png" alt="Time-averaged suction Cp, throat velocity, vorticity, and tip vortex fields" width="100%"/>
      <br/>
      <em>Figure 5. Time-averaged fields at dx = 3.00 mm: suction Cp, throat velocity, dimensionless vorticity, and coherent endplate-wake tip vortex.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/figures/fig5b_fsi_upright_stress.png" alt="V1 and V3 upright outer-cheek von Mises stress contours" width="100%"/>
      <br/>
      <em>Figure 6. V1 and V3 upright von Mises stress at 70 m/s on the actual Tet10 outer-cheek triangles; colorbar maximum is the true global aluminum peak.</em>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="analysis/figures/fig6_yaw_study.png" alt="V4 crosswind yaw sideforce, leeward suction, and separation comparison" width="70%"/>
      <br/>
      <em>Figure 7. V4 5 degree yaw at 50 m/s on the memory-capped full-span grid: sideforce split, leeward and windward suction, and separation area. Endplate sideforce is trend evidence only because the 5 mm endplates span one solid voxel.</em>
    </td>
  </tr>
</table>

---

## Contents

1. [Project Summary](#project-summary)
2. [Product Breakdown](#product-breakdown)
3. [Configuration, Drawings, and Manufacturing Summary](#configuration-drawings-and-manufacturing-summary)
4. [Analysis Requirements and Verification Basis](#analysis-requirements-and-verification-basis)
5. [CFD Analysis](#cfd-analysis)
6. [Structural FSI and Modal FEA](#structural-fsi-and-modal-fea)
7. [Analysis Verification and Quality Gates](#analysis-verification-and-quality-gates)
8. [Design Implications and Real-World Usage](#design-implications-and-real-world-usage)
9. [Limitations and Risks](#limitations-and-risks)
10. [Standards Traceability](#standards-traceability)
11. [References](#references)
12. [Reproducibility and Project Structure](#reproducibility-and-project-structure)
13. [Documentation](#documentation)
14. [CAD Geometry Reference Views](#cad-geometry-reference-views)
15. [Appendices](#appendices)

---

## Project Summary

The GT swan-neck rear wing is a 1400 mm span inverted wing assembly for a closed-wheel GT car. A conventional underside pylon interrupts the suction surface and promotes underside separation. The Rev B architecture moves the support ahead of the wing leading edge, arches over the leading edge through a clear throat, and carries the wing through an upper clevis saddle bonded to the pressure side. The suction underside remains uninterrupted across the full span.

Four parametric variants share the Rev B manufacturing architecture: a swept crescent baseline (V1), a straight constant-chord planform (V2), a wide 980 mm stance (V3), and a 12 degree high-load configuration with an integral 12 mm Gurney flap (V4). The wing and endplates are CFRP; the monolithic swan-neck uprights and upper clevises are 7075-T6 aluminum. Revision B locks the geometry. Revision B2 releases the three-sheet ASME Y14.5-2018 drawing package for the V4 release configuration without changing the geometry.

The external aerodynamics are solved with AK-Vortex 3D LBM-LES at Re = 200,000 on a promoted dx = 3.00 mm half-span grid with 24.89 million cells, 15 convective chord transits, and final-5-transit time averaging. One-way FSI maps the time-averaged pressure onto a CrucibleFEA 3D quadratic Tet10 assembly mesh for V1 and V3 at 30, 50, and 70 m/s plus a 2x aero gust at 70 m/s. Modal FEA covers the full span for V1 and V3, with an equivalent-mass hollow foam-core sensitivity for V1. All model results are solution-verified and not experimentally validated.

### Decision Summary

| Decision item | Result | Design effect |
|---|---|---|
| Best 8 degree efficiency | V3 Wide Stance, L/D = 5.25, 745.4 N downforce and 142.0 N drag at 70 m/s | Best lift-to-drag balance of the 8 degree variants; wide stance also cuts wingtip deflection 33.2% and tip twist 15.4% relative to V1 |
| Highest 8 degree downforce | V2 Straight Track, 769.5 N downforce and 148.4 N drag at 70 m/s, L/D = 5.18 | +38.6 N downforce over V1 for +6.3 N drag, with the largest 8 degree planform area and highest dry mass at 15.615 kg |
| Balanced 8 degree baseline | V1 Swept Baseline, 731.0 N downforce, 142.1 N drag, L/D = 5.14 | Lowest root fillet and pocket stress of the FSI variants; baseline for stiffness and aero comparisons |
| Maximum-downforce configuration | V4 High-Load Gurney, 1113.9 N downforce, 266.3 N drag, L/D = 4.18 | +382.9 N downforce (+52.4%) for +124.2 N drag (+87.4%) relative to V1; highest suction separation at 15.39%; full V4 FSI was not run |
| Wide-stance structural trade | V3 tip deflection -33.2%, tip twist -15.4%, global Al peak -14.4%; mid-span deflection +8.2%, root fillet +36.2%, pocket corner +12.2% | Load is carried further inboard; specify root fillet and pocket inspection or local reinforcement if V3 is released, and verify the mid-span deflection increase against aeroelastic requirements |
| Crosswind yaw evidence | V4 5 degree yaw at 50 m/s: 11.16 N sideforce, 5.54% separation on memory-capped grid | Trend only; 5 mm endplates span one solid voxel at dx = 6.09 mm, so endplate sideforce is not claimed realistic |
| Credibility status | Solution-verified; not test-validated | Perform wind-tunnel or track force, strain, modal, and bondline tests before production sign-off |

### Headline Performance at 70 m/s (Protocol A, dx = 3.00 mm)

| Variant | Downforce (N) | Drag (N) | C_L | C_D | L/D | Suction sep. (%) | Dry CAD mass (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 731.0 | 142.1 | 0.702 | 0.136 | 5.14 | 9.88 | 14.701 |
| V2 Straight Track | 769.5 | 148.4 | 0.711 | 0.137 | 5.18 | 10.75 | 15.615 |
| V3 Wide Stance | 745.4 | 142.0 | 0.716 | 0.136 | 5.25 | 9.52 | 14.681 |
| V4 High-Load Gurney | 1113.9 | 266.3 | 1.080 | 0.258 | 4.18 | 15.39 | 14.628 |

Dimensional forces at 30, 50, and 70 m/s scale strictly by q_inf = 0.5 rho U^2 from the single converged Re = 200,000 solution per variant, so C_L and C_D are speed-invariant by construction. Dry CAD mass uses CFRP at 1550 kg/m3 and 7075-T6 at 2810 kg/m3; the FSI/modal analysis mesh reports approximately 14.66 kg for V1 because of discretized material integration and interface sharing, and the hollow foam-core sensitivity uses an equivalent total mass of 6.30 kg.

### Headline Structural Response at 70 m/s (Refined-Load One-Way FSI)

| Variant | Load | Tip defl. (mm) | Tip twist (deg) | Root fillet (MPa) | Pocket corner (MPa) | Global Al (MPa) | Global Al SF | Bond peak shear (MPa) | Bond peak compressive peel (MPa) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 1x | 1.405 | -0.234 | 3.78 | 6.52 | 47.77 | 10.5 | 6.90 | -15.83 |
| V1 Swept Baseline | 2x gust | 2.585 | -0.430 | 7.06 | 12.11 | 87.91 | 5.7 | 12.66 | -29.01 |
| V3 Wide Stance | 1x | 0.939 | -0.198 | 5.14 | 7.32 | 40.89 | 12.3 | 8.90 | -15.10 |
| V3 Wide Stance | 2x gust | 1.723 | -0.364 | 9.62 | 13.64 | 75.30 | 6.7 | 16.36 | -27.70 |

Yield allowable for 7075-T6 is 503 MPa; bondline allowables are 20 MPa shear and 15 MPa peel. The 2x gust compressive peel magnitudes of 27.7 to 29.0 MPa exceed the 15 MPa tensile peel allowable if assessed against the same limit; a compressive peel allowable and test correlation remain open. Full 8-case results are in Section 6 and in `analysis/REPORT.md`.

---

## Product Breakdown

The Rev B assembly contains seven closed solid bodies per variant: one mainplane, two endplates, two monolithic swan-neck uprights, and two upper clevis mounts. The V4 mainplane includes the integral 12 mm Gurney flap. Reference fasteners are listed in the drawing BOM and excluded from computed dry mass.

| Subsystem | Geometry | Function |
|---|---|---|
| `wing_main` | 1400 mm span inverted cambered mainplane, 260 mm root chord, 230 mm tip chord, 2.0 mm blunt trailing edge; V2 tip chord 260 mm; V4 integral 12 mm Gurney | Primary downforce surface; upper pressure skin receives bonded clevis saddles and endplates |
| `endplate_left/right` | 5 mm swept plates, 340 mm nominal length, 155 mm nominal height | Tip-load control and wake closure; spanwise end constraint |
| `swan_neck_upright_left/right` | Monolithic 7075-T6 curved blade, upper tongue, tapered base footplate, two triangular lightening pockets, R2.0 root fillet; 12 mm blade thickness | Carries wing bending and drag into the trunk mounting plane through four M8 base clearances per footplate |
| `clevis_bracket_left/right` | U-channel saddle, 12.50 mm slot over 12.00 mm tongue, 10.75 mm cheeks, 35 degree aero bevel noses, 0.8 mm edge chamfers, 2X coaxial Ø8.00 H7 shear-bolt bores | Bonds to the wing pressure side and transfers wing reactions through two coaxial M8 shoulder shear bolts into the upright tongue |
| Reference hardware | 2X M8 precision shoulder clevis shear bolts with locknuts per side; 4X M8 base bolts per footplate | Interface definition; not modeled as solid bodies; excluded from computed mass |

### Key Dimensions

| Parameter | Value |
|---|---|
| Wingspan | 1400.0 mm |
| Root chord / tip chord | 260.0 mm / 230.0 mm; V2 tip chord 260.0 mm |
| Leading-edge sweep offset | 35.0 mm at tip for V1, V3, V4; 0 mm for V2 |
| Angle of attack | 8.0 deg for V1 to V3; 12.0 deg for V4 |
| Upright stance, center to center | 680.0 mm for V1, V2, V4; 980.0 mm for V3 |
| Wing leading-edge height | 240.0 mm parameter datum; V4 lowest point 224.8 mm |
| Endplate envelope | 340.0 mm nominal length, 155.0 mm nominal height, 5.0 mm thickness |
| Base footplate envelope | 170.0 mm length, 54.0 mm width, 14.0 mm height, tapered R8 nose |
| Maximum V4 assembly height | 318.80 mm above Z = 0 |
| Leading-edge throat clearance | V1 18.002 mm, V2 18.828 mm, V3 17.486 mm, V4 17.991 mm; minimum target 8.0 mm |
| Tongue to slot running clearance | 0.250 mm per side at nominal |
| Root fillet radius | R2.0 mm |
| Clevis slot width | 12.50 mm nominal over the 12.00 mm upright tongue |
| General tolerances | ISO 2768-mK; ASME Y14.5-2018 GD&T |
| Material basis | CFRP 1550 kg/m3 for mainplane and endplates; 7075-T6 2810 kg/m3 for uprights and clevises |
| Coordinate system | X chordwise positive aft, Y spanwise positive right, Z vertical positive up; Z = 0 trunk mounting plane, wing leading-edge datum at X = 0 |

The exact solid CAD mass is 14.701 kg for V1, 15.615 kg for V2, 14.681 kg for V3, and 14.628 kg for V4. The realistic hollow autoclave flight build is estimated at approximately 3.1 kg for the mainplane and approximately 6.3 kg for the total assembly; the hollow modal sensitivity and the drawings record this solid versus flight-build mass distinction.

---

## Configuration, Drawings, and Manufacturing Summary

### Variant Configurations

| Variant | Planform | AoA (deg) | Stance (mm) | Gurney (mm) | Projected area (m2) | Wetted aero area (m2) | Dry mass (kg) | Throat clearance (mm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | Swept crescent, 260 / 230 mm | 8.0 | 680 | 0 | 0.34687 | 1.0601 | 14.701 | 18.002 |
| V2 Straight Track | Unswept, 260 / 260 mm | 8.0 | 680 | 0 | 0.36072 | 1.0876 | 15.615 | 18.828 |
| V3 Wide Stance | Swept crescent, 260 / 230 mm | 8.0 | 980 | 0 | 0.34687 | 1.0580 | 14.681 | 17.486 |
| V4 High-Load Gurney | Swept crescent, 260 / 230 mm, integral Gurney | 12.0 | 680 | 12 | 0.34354 | 1.0922 | 14.628 | 17.991 |

The four variants share the same wing span, root chord, endplate architecture, and upright family. V2 changes the planform to a constant chord and raises mass by 0.914 kg over V1. V3 moves the uprights 300 mm apart, shortening the effective wing cantilever and changing the stiffness and stress distribution. V4 adds 4 degrees incidence and the integral 12 mm Gurney flap while retaining the V1 stance.

### Bill of Materials and Mass Basis

| Assembly group | Material | V1 (cm3) | V2 (cm3) | V3 (cm3) | V4 (cm3) | Manufacturing route |
|---|---|---:|---:|---:|---:|---|
| `wing_main`, integral Gurney on V4 | CFRP | 7301.35 | 7881.41 | 7301.35 | 7342.23 | Autoclave CFRP skin with internal foam or honeycomb core and local hardpoints |
| Endplates, 2X total | CFRP | 363.80 | 362.41 | 363.80 | 363.80 | Autoclave CFRP, bonded to wing tip faces |
| Swan-neck uprights, 2X total, footplates included | 7075-T6 | 910.64 | 916.93 | 903.52 | 861.70 | 5-axis CNC from 7075-T6 billet; hard anodize MIL-A-8625 Type III |
| Upper clevis mounts, 2X total | 7075-T6 | 92.93 | 92.78 | 93.09 | 93.51 | 5-axis CNC from 7075-T6; bond face masked before anodize |
| Modeled total | Mixed | 8669.72 | 9253.53 | 8661.76 | 8661.24 | Seven closed bodies per variant; reference fasteners excluded |

### Rev B2 Drawing Package and Release Status

Three standalone single-sheet A3 landscape sheets at Revision Rev B2 were generated from the V4 Rev B release geometry without changing the aerodynamic shapes or upright spacing. Each sheet is released as vector PDF and 300 DPI PNG at 4961 x 3508 pixels with Third-Angle Projection, ASME Y14.5-2018 interpretation, ISO 2768-mK general tolerances, document status FOR MFG, designer Ajeet Krishnasamy, and date 2026-12-17.

| Sheet | File | Content | Key release controls |
|---|---|---|---|
| 1 | `drawings/RW-101-ASSY_revB2.pdf` | Release assembly, top planform, front view, Section A-A through Y = -340, isometric reference, BOM, variant table, general notes | Exact solid CAD masses (mainplane 11380.5 g, total 14.628 kg), 18.0 mm minimum throat callout, hip and height callouts clear of geometry |
| 2 | `drawings/RW-101-001_revB2.pdf` | Monolithic swan-neck upright and footplate | Datum A flatness 0.05, base holes true position Ø0.10/Ø0.20, 12.00 mm tongue fit -0.05/-0.15, 2X Ø8.00 H7 reamed shear-bolt holes, R2.0 root blend, MIL-A-8625 Type III |
| 3 | `drawings/RW-101-002_revB2.pdf` | Upper clevis mount | Datum A slot-side flatness 0.025, coaxial bore position Ø0.05 to A and B across both cheeks, 12.50 mm slot +0.15/+0.05, 35 degree aero bevels, bottom bonding profile 0.15 to A, B, C, bond face masked during anodize |

The merged vector package is `drawings/swan_neck_wing_drawing_package_revB2.pdf`. Superseded Rev B drawing files are archived under `archive/drawings_revB/`. Detailed datum, tolerance, GD&T and sheet notes are preserved in Appendix B.

### CAD Build and Quality Checks

| Check | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Closed watertight bodies | 7 of 7 | 7 of 7 | 7 of 7 | 7 of 7 |
| Pairwise solid interferences | 0 | 0 | 0 | 0 |
| Clevis tongue to slot side clearance (mm) | 0.250 | 0.250 | 0.250 | 0.250 |
| Leading-edge throat clearance (mm) | 18.002 | 18.828 | 17.486 | 17.991 |
| Root fillet radius (mm) | 2.0 | 2.0 | 2.0 | 2.0 |
| Clevis nose bevel angle (deg) | 35 | 35 | 35 | 35 |
| Clevis outer edge chamfer (mm) | 0.8 | 0.8 | 0.8 | 0.8 |
| Centerline G1 symmetry | PASS | PASS | PASS | PASS |

The parametric CAD, STEP export matrix, legacy archive notes, and the full geometry verification data are in Appendix A and `audit/verification.json`.

### Manufacturing and DFM Summary

- Monolithic 7075-T6 uprights combine blade, clevis tongue, and base footplate into one 5-axis machined part. The R2.0 root blend is machined before finish; the triangular lightening pockets reduce mass while leaving the blade and footplate load path intact.
- Upper clevises use 35 degree leading and trailing aero bevels, planar cheek tops, 0.8 mm exposed edge chamfers, and a 12.50 mm slot over the 12.00 mm tongue for 0.25 mm per side running clearance. Assembly note requires shimming the slot to 0.10 mm maximum clearance if the nominal clearance is retained.
- The wing is an autoclave CFRP shell with local clevis and tip hardpoints; endplates and clevis saddles are bonded. The released V4 drawing retains slice solid CAD masses for traceability and states the hollow foam-core flight-build mass basis.
- All four variants are closed, watertight, interference-free, symmetric about Y = 0, and clear of the leading-edge throat target. The clean single-shell CFD wall STEP is generated from a temporary clearance-closed fuse; the assembly STEP retains the seven named bodies.

### Study Data Package

| Data or document | Contents |
|---|---|
| `analysis/REPORT.md` | Full CFD, FSI, modal, analytical and grid-independence report with methods, tables and limitations |
| `analysis/metrics/cfd_metrics.json` | 12 sweep cases plus yaw case, component drag, separation, suction retention and force-history drift |
| `analysis/metrics/fsi_metrics.json` | 8 one-way FSI cases, equilibrium residuals and wide-stance gains |
| `analysis/metrics/modal_metrics.json` | Full-span modal results for V1 and V3 plus V1 hollow sensitivity |
| `analysis/metrics/fea_verification.json` | Reaction equilibrium table and three-mesh Tet10 convergence |
| `analysis/metrics/analytical_checks.json` | Lifting-line and cantilever hand checks |
| `analysis/metrics/grid_independence.json` | V1 coarse versus refined grid comparison and resolution checks |
| `analysis/metrics/resolution_checks.json` | Per-variant drift, endplate, throat, chord and Gurney checks plus memory-capped yaw count |
| `analysis/figures/` | Seven regenerated 300 DPI analysis figures |
| `audit/verification.json` | Machine-readable Rev B geometry, mass, area, body closure and drawing audit data |

---

## Analysis Requirements and Verification Basis

### Industry Reporting Basis

The report structure was checked against published CAD, CFD, and FEA reporting guidance. The following requirements are treated as project reporting requirements, not formal certification:

- **Document and configuration control:** identify revision, release status, configuration, data package, and change history so a reader can trace the reported results to the released geometry. Sources: ASME Y14.100, ISO 10007, ANSI/NISO Z39.18.
- **Intended use and scope:** state the decisions the model supports, what is included and excluded, and the quantities of interest. Sources: ASME V&V 10-2019, ASME V&V 20-2009, NASA-STD-7009B.
- **CAD release basis:** state body count, closure, interference, reference coordinate system, mass properties, material assumptions, projection, tolerances, and drawing status. Sources: ASME Y14.5-2018, ASME Y14.24, ISO 2768-mK, MIL-STD-31000B.
- **CFD method and boundary conditions:** report objective, geometry simplifications, grid resolution, boundary and initial conditions, equations and physical models, numerical settings, iterative convergence, spatial and temporal resolution, and sensitivity to models and parameters. Sources: AIAA G-077-1998 (R2002), ASME V&V 20-2009 (R2021), NASA Glenn CFD reporting guidance.
- **CFD verification and discretization uncertainty:** distinguish code verification from solution verification; report convergence, mesh sensitivity, and where possible a three-grid GCI or equivalent discretization error estimate. Sources: ASME V&V 20-2009, Celik et al. 2008, AIAA G-077-1998.
- **FEA method and verification:** report idealization, element type, material properties, boundary conditions, loads, mesh convergence, reaction equilibrium, and an independent analytical or alternative check. Sources: ASME V&V 10-2019 (R2025), NAFEMS FEA guidance, NASA-STD-7009B.
- **Validation and credibility:** explicitly state whether the results are validated against independent experimental data, quantify numerical and input uncertainty where available, disclose assumptions and limitations, and avoid claiming credibility factors that were not assessed. Sources: ASME V&V 20-2009, ASME V&V 10-2019, ASME V&V 40-2018, NASA-STD-7009B.
- **Conclusions and decision impact:** report the engineering meaning, design implications, residual risk, and next verification actions in the report itself. Sources: ANSI/NISO Z39.18-2005 (R2010), ASME V&V 10-2019, NASA-HDBK-7009B.

### Requirement-to-Evidence Matrix

| ID | Requirement or acceptance criterion | Verification method | Result | Basis or source |
|---|---|---|---|---|
| R1 | Rev B geometry locked; seven closed watertight bodies per variant; zero pairwise interference; centerline G1 symmetry | SolidCraft rebuild, body closure and interference checks, audit JSON | PASS for V1 to V4 | Project geometry requirement; ASME Y14.5-2018; ASME Y14.100-2017 |
| R2 | Rev B2 three-sheet ASME Y14.5-2018 A3 drawing package, status FOR MFG, ISO 2768-mK general tolerance | Drawing build, vector PDF merge, sheet and visual checks | PASS; package `drawings/swan_neck_wing_drawing_package_revB2.pdf` | ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ISO 2768-mK |
| R3 | Protocol A CFD at dx = 3.00 mm for V1 to V4: Re = 200,000, 15 chord transits, final-5-transit average, running-mean drift below 1.0% | AK-Vortex LBM-LES; force-history drift in post-processing | PASS; drift 0.18% to 0.33% across the four variants | Project Protocol A gate; ASME V&V 20-2009; AIAA G-077-1998 |
| R4 | Resolved grid geometry: 5 mm endplates at least 2 solid voxels; 18.8 mm throat at least 6 fluid cells; chord 85 to 100 cells; V4 12 mm Gurney resolved | Solid-mask sampling and geometry checks | PASS; endplates 2 voxels, throat 8 sampled cells (6.3 nominal), chord 86.7 cells, V4 Gurney nominal 4 cells and measured 5 cells | Project mesh resolution requirement |
| R5 | Spanwise integral of dFz/dy matches mainplane-plus-Gurney downforce within 1.0% on V1 to V4 | Numerical integration of 25 mm bins against surface total | PASS; maximum error 6.68e-06% | Project spanwise self-check |
| R6 | Grid sensitivity documented with V1 6.25 mm baseline versus 3.00 mm refined case | Same Protocol A solver on both grids; relative shifts reported | PASS as documented sensitivity; relative to baseline C_L +53.4%, C_D +3.5%, L/D +48.2%, downforce +53.4%; baseline is not fully grid-converged | ASME V&V 20-2009; Celik et al. 2008 GCI concept |
| R7 | V4 full-span 5 degree yaw at 50 m/s integrated on the finest grid that fits memory | AK-Vortex full-span LBM-LES; solid-mask endplate check | Completed with limitation; memory-capped dx = 6.09 mm, 5.96M cells, 5 mm endplates span 1 voxel, drift 0.008%; endplate sideforce not claimed realistic | Project yaw requirement; disclosed memory limitation |
| R8 | One-way FSI maps promoted 3.00 mm time-averaged pressures onto V1 and V3 at 30, 50, 70 m/s and 2x gust at 70 m/s | AK-Vortex surface JSON to CrucibleFEA FSI mapper and solver | Complete; vertical load mapping error 1.28%/1.24%; drag mapping error 8.35%/8.26% due wetted surface treatment; drag mapping accepted as a documented limitation | Project FSI mapping requirement; ASME V&V 10-2019 |
| R9 | Global reaction force and moment equilibrium below 0.1% for every FSI solve | Assembled Tet10 internal forces versus applied RHS | PASS; maximum relative residuals 8.75e-07 force and 1.02e-06 moment across 8 solves | Project FEA equilibrium gate; ASME V&V 10-2019 |
| R10 | Three-mesh Tet10 convergence on V1 at 70 m/s | Coarse 11,128, medium 26,523, and fine 72,253 node analyses; shifts reported relative to coarse and medium | Complete; medium-to-fine shifts: tip -6.0%, root fillet +5.6%, global Al +4.8%; local root fillet remains mesh-sensitive | ASME V&V 10-2019; NASA-STD-7009B |
| R11 | Full-span unloaded modal FEA with hollow foam-core sensitivity | Solid V1 and V3 first six modes; V1 equivalent-mass hollow first six modes | Complete; solid V1 27.3 to 211.8 Hz; V3 27.7 to 254.3 Hz; hollow V1 47.0 to 370.5 Hz | Project modal requirement; ASME V&V 10-2019 |
| R12 | Analytical cross-checks for finite-wing lifting line and upright cantilever beam | Closed-form lifting-line slope and cantilever arithmetic on promoted 70 m/s forces | PASS; a_3d = 4.376 /rad gives C_L = 0.611 at 8 deg and 0.917 at 12 deg; cantilever arithmetic exact | Project analytical check; Abbott and von Doenhoff |
| R13 | Solver and driver automated regression tests | Cargo test in AK-Vortex including ignored validation tests; CrucibleFEA `FEA_Tests` | PASS; AK-Vortex 66 passed, 0 failed, 0 ignored; CrucibleFEA 94 passed | Software quality verification; NASA-STD-7009B |
| R14 | Static strength and bondline allowables | Refined-load FSI peak stresses and tractions against 7075-T6 yield 503 MPa and bond allowables 20 MPa shear, 15 MPa peel | PASS for 7075-T6 and shear/tensile peel; 2x gust compressive peel magnitude 27.7 to 29.0 MPa exceeds 15 MPa tensile limit if applied to compression; compressive allowable and test validation open | Project structural gate; material allowables |
| R15 | Validation against independent experimental data | Wind-tunnel, track, strain, modal, and bondline test evidence | OPEN; no experimental data exist in the project; results are solution-verified only | ASME V&V 20-2009; ASME V&V 10-2019; NASA-STD-7009B |

### Credibility Statement

The models are solution-verified: the CFD cases have iterative and running-mean convergence evidence, resolution checks, and a documented grid-sensitivity comparison; the FEA cases have global reaction equilibrium, a three-mesh sensitivity study, an independent cantilever hand check, and modal checks; the solver and FEA drivers have passing regression tests. Formal ASME V&V 20/10 validation uncertainty, NASA-STD-7009B capability and results factor ratings, and risk acceptance are not claimed because no experimental validation data and no formal GCI study across three grids exist for the full wing. The limitations in Section 9 define the credibility boundary.

---

## CFD Analysis

### Scope and Method

- **Cases:** four variants at 30, 50, and 70 m/s, q_inf scaled from one Protocol A solution per variant at Re = 200,000; plus V4 full-span 5 degree yaw at 50 m/s.
- **Solver:** AK-Vortex 3D D3Q19 LBM-LES with Bouzidi sub-grid no-slip walls, Smagorinsky LES with Cs = 0.14, free-slip bottom and side boundaries, uniform +X velocity inlet, and zero-gauge pressure outlet.
- **Promoted grid:** half-span tunnel 1.905 m x 0.84 m x 0.42 m, 635 x 280 x 140 cells = 24,892,000 cells, dx = 3.00 mm, reference chord 0.26 m = 86.7 cells, lattice inflow U_lat = 0.12, tau = 0.500156 with regularized collision (min_tau 0.50002, omega_max 1.99995).
- **Time integration:** 10,833 steps equal to 15.0 convective chord transits; quantities averaged over the final 5 transits from step 7222 with 16 time samples. Running-mean drift is 0.18% to 0.33% across V1 to V4, below the 1.0% gate.
- **Scaling:** dimensional forces at 30, 50, and 70 m/s use rho = 1.225 kg/m3 and q_inf = 0.5 rho U^2; C_L and C_D are speed-invariant by construction. Reference areas are 0.34687 m2 for V1 and V3, 0.36072 m2 for V2, and 0.34354 m2 for V4.
- **Component classification:** surface samples are classified by nearest CAD body; component drag, downforce, suction separation, and chordwise pressure are integrated on the body surfaces.

### Speed-Sweep Results (Protocol A, dx = 3.00 mm)

| Variant | Speed (m/s) | Downforce (N) | Drag (N) | C_L | C_D | L/D | M_y clevis (Nm) | Suction sep. (%) | Throat sep. (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 30 | 134.3 | 26.1 | 0.702 | 0.136 | 5.14 | 0.89 | 9.88 | 0.00 |
| V1 Swept Baseline | 50 | 372.9 | 72.5 | 0.702 | 0.136 | 5.14 | 2.46 | 9.88 | 0.00 |
| V1 Swept Baseline | 70 | 731.0 | 142.1 | 0.702 | 0.136 | 5.14 | 4.82 | 9.88 | 0.00 |
| V2 Straight Track | 30 | 141.3 | 27.3 | 0.711 | 0.137 | 5.18 | 1.03 | 10.75 | 0.00 |
| V2 Straight Track | 50 | 392.6 | 75.7 | 0.711 | 0.137 | 5.18 | 2.86 | 10.75 | 0.00 |
| V2 Straight Track | 70 | 769.5 | 148.4 | 0.711 | 0.137 | 5.18 | 5.61 | 10.75 | 0.00 |
| V3 Wide Stance | 30 | 136.9 | 26.1 | 0.716 | 0.136 | 5.25 | -0.11 | 9.52 | 0.00 |
| V3 Wide Stance | 50 | 380.3 | 72.5 | 0.716 | 0.136 | 5.25 | -0.30 | 9.52 | 0.00 |
| V3 Wide Stance | 70 | 745.4 | 142.0 | 0.716 | 0.136 | 5.25 | -0.58 | 9.52 | 0.00 |
| V4 High-Load Gurney | 30 | 204.6 | 48.9 | 1.080 | 0.258 | 4.18 | 3.33 | 15.39 | 0.00 |
| V4 High-Load Gurney | 50 | 568.3 | 135.9 | 1.080 | 0.258 | 4.18 | 9.23 | 15.39 | 0.00 |
| V4 High-Load Gurney | 70 | 1113.9 | 266.3 | 1.080 | 0.258 | 4.18 | 18.11 | 15.39 | 0.00 |

The leading-edge swan-neck throat band shows 0.00% separated area and 0.00% maximum reverse tangential velocity across all 12 sweep cases and the yaw case. The suction-side separation area fraction spans 9.52% to 15.39%. The V2 straight planform produces 5.3% more downforce than V1 for 4.4% more drag. V4 produces 52.4% more downforce and 87.4% more drag than V1, for L/D = 4.18.

### Component Drag Breakdown at 70 m/s

| Variant | Mainplane (N) | Endplates (N) | Uprights and clevises (N) | Gurney (N) | Total (N) |
|---|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 114.9 | 2.1 | 25.1 | 0.0 | 142.1 |
| V2 Straight Track | 121.0 | 2.1 | 25.3 | 0.0 | 148.4 |
| V3 Wide Stance | 115.3 | 2.0 | 24.7 | 0.0 | 142.0 |
| V4 High-Load Gurney | 205.5 | 2.9 | 28.9 | 29.0 | 266.3 |

The mainplane dominates drag. The monolithic uprights and clevises add about 25 to 29 N per case, a result of the frontal area of the swan-neck support and the clevis saddle. The V4 Gurney flap contributes 29.0 N of drag, about 10.9% of V4 total drag, while adding downforce.

### Spanwise Load, Suction Retention, and Gurney Behaviour

- The spanwise dFz/dy curves in Figure 2 show the swan-neck support-station dip clearly. Mean sectional downforce under the upright station is 5.1% lower than adjacent bays for V1 (510 versus 537 N/m), 5.7% lower for V2 (524 versus 556 N/m), and 8.8% lower for V4 (768 versus 842 N/m). The suction underside remains unobstructed, but the local support wake and clevis flow produce spanwise nonuniformity that matters for wing root and tip load distribution.
- Leading-edge suction mean Cp at the upright station Y = 340 mm is -0.710 for V1 versus -0.801 at mid-span (retention ratio 0.89, minimum-Cp ratio 0.74), -0.716 versus -0.809 for V2 (ratio 0.88, minimum ratio 0.80), and -0.917 versus -0.904 for V4 (ratio 1.01, minimum ratio 0.87).
- V4 trailing-edge suction-side mean Cp is -0.485 versus -0.344 for V1 at mid-span and -0.904 over the leading-edge suction zone. The refined V4 upper pressure curve shows positive Gurney stagnation of about 0.34 to 0.50 near x/c = 0.94 to 0.97 instead of the earlier coarse-grid negative spike. The geometric upper classification excludes the vertical aft-facing wake face; the integral 12 mm Gurney height is nominally 4 cells and measured 5 solid cells above the local reference in the dx = 3.00 mm mask.
- The spanwise integral assertion passes on every variant: integrated mainplane-plus-Gurney downforce matches surface integration with maximum error 6.68e-06%, well below the 1.0% gate.

![Spanwise downforce distribution](analysis/figures/fig2_spanwise_load_distribution.png)

*Figure 2. Spanwise downforce distribution at 70 m/s for V1, V2, and V4 with integrated mainplane-plus-Gurney downforce in the legend.*

![Chordwise pressure coefficient curves](analysis/figures/fig3_chordwise_cp_curves.png)

*Figure 3. Chordwise Cp at 70 m/s for mid-span and the upright station, with clean V4 Gurney trailing-edge classification.*

### Crosswind Yaw Case (V4, 50 m/s, 5 deg)

The full-span V4 yaw case was attempted on the refined grid. The 3.0 to 3.5 mm full-span grids exceeded the available solver memory cap (estimated 15.0 GB against a 1.9 GB admitted cap in the current environment; earlier yaw attempts were killed during memory pressure). The finest stable grid that fit was 313 x 276 x 69 = 5.96 million cells at dx = 6.09 mm, 15 chord transits, final-5-transit average, running-mean drift 0.008%.

| Yaw metric | Value |
|---|---:|
| Downforce (N) | 386.4 |
| Drag (N) | 115.7 |
| Sideforce (N) | 11.16 |
| C_L | 0.734 |
| C_D | 0.220 |
| L/D | 3.34 |
| Yaw moment about Z (Nm) | -1.06 |
| Suction separation area (%) | 5.54 |
| Leeward (+Y) separation (%) | 5.77 |
| Windward (-Y) separation (%) | 5.31 |
| Leeward (+Y) mean suction Cp | -0.626 |
| Windward (-Y) mean suction Cp | -0.632 |
| Endplate sideforce (N) | 4.06 |
| Mainplane sideforce (N) | -7.12 |
| Uprights and clevises sideforce (N) | 14.65 |
| Gurney sideforce (N) | -0.43 |

The 5 mm endplates span only 1 solid voxel on the dx = 6.09 mm grid. The endplate sideforce is therefore not called realistic and is reported as a trend only. The yaw case records the memory limitation and exact endplate voxel count in this subsection, Section 9, and Appendix C. A refined yaw run at 3.0 to 3.5 mm requires a larger memory allocation or a domain decomposition workflow.

![Yaw study](analysis/figures/fig6_yaw_study.png)

*Figure 7. V4 yaw sideforce breakdown, leeward versus windward suction, and separation area on the memory-capped full-span grid.*

### Grid Independence and Resolution Checks

| V1 grid at 70 m/s | dx (mm) | Chord cells | Cells | C_L | C_D | L/D | Downforce (N) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline 6.25 mm | 6.25 | 41.6 | 8,921,088 | 0.458 | 0.132 | 3.47 | 476.4 |
| Promoted 3.00 mm | 3.00 | 86.7 | 24,892,000 | 0.702 | 0.136 | 5.14 | 731.0 |

The shifts relative to the 6.25 mm baseline, using (refined - baseline) / baseline, are C_L +53.4%, C_D +3.5%, L/D +48.2%, and downforce +53.4%. The baseline 6.25 mm grid is therefore not fully grid-converged. The promoted 3.00 mm grid is the master sweep for V1 to V4; V1 retains the 6.25 mm case only as the grid-independence benchmark. The large shift is a numerical resolution effect, not a geometry change, and it is carried into the limitations.

| Variant | Endplate (solid voxels) | Throat (sampled fluid cells) | Chord (cells) | V4 Gurney | Final drift (%) |
|---|---:|---:|---:|---|---:|
| V1 | 2 | 8 (nominal 6.3) | 86.7 | n/a | 0.207 |
| V2 | 2 | 8 (nominal 6.3) | 86.7 | n/a | 0.175 |
| V3 | 2 | 8 (nominal 6.3) | 86.7 | n/a | 0.333 |
| V4 | 2 | 8 (nominal 6.3) | 86.7 | nominal 4 cells, measured 5 cells | 0.184 |
| V4 yaw | 1 | n/a | 42.7 | n/a | 0.008 |

The mesh resolution gates for V1 to V4 pass: 5 mm endplates span 2 solid voxels, the 18.8 mm swan-neck throat has 8 sampled fluid cells (nominal 6.3 cells), the 260 mm chord spans 86.7 cells, and the V4 Gurney vertical resolution is nominal 4 cells with a measured 5-cell solid column. The thin 2 mm chordwise Gurney plate is below the 3 mm voxel pitch and is captured intermittently across the span; this is documented as a model limitation for V4.

![CFD field contours](analysis/figures/fig5a_cfd_fields.png)

*Figure 5. Time-averaged dx = 3.00 mm suction Cp, swan-neck throat velocity and dimensionless vorticity, and downstream tip-vortex field. Inlet-band mean |V|/U_inf is 0.9789 for V1 and 0.9810 for V2, inside the 0.97 to 1.03 gate.*

### CFD Interpretation and Design Findings

- V4 generates the highest downforce by a large margin, 1113.9 N at 70 m/s, with a 52.4% downforce increase over V1. The cost is a 87.4% drag increase, L/D reduction from 5.14 to 4.18, suction separation increase from 9.88% to 15.39%, and a 29.0 N Gurney drag increment. V4 is a maximum-downforce configuration, not an efficiency configuration.
- V3 has the highest L/D at 5.25 among the 8 degree variants with 745.4 N downforce and 142.0 N drag, and the lowest suction separation at 9.52%. V2 has the highest 8 degree downforce at 769.5 N and the highest L/D after V3 at 5.18, but it is the heaviest variant at 15.615 kg and uses the largest planform area.
- The swan-neck geometry keeps the throat clear: zero separated throat area and zero reverse tangential velocity on every sweep and yaw case. The spanwise load is not perfectly uniform: upright-station sectional downforce is 5.1% to 8.8% lower than adjacent bays, which should be included in root, clevis and wing-hardpoint load cases.
- The V1 grid-sensitivity shift is large: C_L changes 53.4% and L/D 48.2% between 6.25 mm and 3.00 mm. The promoted dx = 3.00 mm results are the design basis of this report, but a three-grid GCI and an independent solver cross-check remain recommended before certification.
- The yaw case is memory-limited, not an experimental or high-fidelity sideforce result. The 11.16 N sideforce and 5.54% suction separation are trend evidence; the refined 3.0 to 3.5 mm yaw grid remains a follow-up action.

---

## Structural FSI and Modal FEA

### Scope and Method

- **One-way FSI:** the Protocol A time-averaged surface pressure fields for V1 and V3 are mapped onto the Rev B half-span assembly Tet10 mesh at 30, 50, and 70 m/s plus a 2x aero gust at 70 m/s with gravity held at 1g. V2 and V4 have CFD and analytical beam/cantilever checks but no full one-way FSI in this study.
- **Mesh and elements:** 3D quadratic Tet10 elements with 79,569 DOFs on the medium V1 mesh (26,523 nodes, 13,595 elements), Y = 0 symmetry plane, and upright footplate bottom faces fixed at Z = 0. The fine V1 mesh has 72,253 nodes, 44,240 Tet10 elements, and 216,759 DOFs; the coarse mesh has 11,128 nodes, 5,412 elements, and 33,384 DOFs.
- **Materials:** 7075-T6 aluminum E = 71.7 GPa, nu = 0.33, rho = 2810 kg/m3, yield 503 MPa; quasi-isotropic solid CFRP E = 70 GPa, nu = 0.30, rho = 1550 kg/m3. The solid CFRP model is an upper-bound stiffness and mass idealization; the hollow foam-core sensitivity scales CFRP density by 0.295 to a total mass of 6.299 kg (3.500 kg CFRP plus 2.799 kg aluminum).
- **Bondline and bearing:** interface traction t = sigma n on internal aluminum-to-CFRP faces; peel = t dot n, shear = |t - peel n|; allowables 20 MPa shear and 15 MPa peel. Clevis shear-bolt bearing uses equal two-bolt sharing with d = 8 mm, tongue t = 12 mm, and cheek t = 10.75 mm.
- **Equilibrium:** element internal forces from all Tet10 elements are assembled and compared with the applied RHS; reaction forces and moments summed over constrained symmetry and footplate DOFs are reported for every solve with a 0.1% gate.
- **Mapping conservation:** vertical load mapping error is 1.28% for V1 and 1.24% for V3; drag mapping error is 8.35% and 8.26% because the FEA wetted surface and the CFD surface sample set treat sharp edges and intersections differently. The FSI results are therefore primary for vertical pressure-driven bending and stress, while drag-driven effects have larger mapping uncertainty.

### One-Way FSI Results

| Variant | Speed (m/s) | Load | Mid-span defl. (mm) | Tip defl. (mm) | Mid-span twist (deg) | Tip twist (deg) | Root fillet (MPa) | Pocket corner (MPa) | Global Al (MPa) | Global Al SF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | 30 | 1x | 0.305 | 0.443 | -0.073 | -0.073 | 1.10 | 1.96 | 15.00 | 33.5 |
| V1 | 50 | 1x | 0.576 | 0.828 | -0.137 | -0.137 | 2.17 | 3.79 | 28.11 | 17.9 |
| V1 | 70 | 1x | 0.983 | 1.405 | -0.233 | -0.234 | 3.78 | 6.52 | 47.77 | 10.5 |
| V1 | 70 | 2x gust | 1.813 | 2.585 | -0.428 | -0.430 | 7.06 | 12.11 | 87.91 | 5.7 |
| V3 | 30 | 1x | 0.323 | 0.299 | -0.062 | -0.062 | 1.49 | 2.17 | 12.80 | 39.3 |
| V3 | 50 | 1x | 0.619 | 0.555 | -0.117 | -0.116 | 2.95 | 4.23 | 24.04 | 20.9 |
| V3 | 70 | 1x | 1.063 | 0.939 | -0.199 | -0.198 | 5.14 | 7.32 | 40.89 | 12.3 |
| V3 | 70 | 2x gust | 1.969 | 1.723 | -0.367 | -0.364 | 9.62 | 13.64 | 75.30 | 6.7 |

| Variant | Speed (m/s) | Load | Bearing tongue (MPa) | Bond mean peel (MPa) | Bond peak tensile peel (MPa) | Bond peak compressive peel (MPa) | Bond peak shear (MPa) | Force residual | Moment residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | 30 | 1x | 0.35 | -0.13 | 0.32 | -5.06 | 2.20 | 8.69e-07 | 1.02e-06 |
| V1 | 50 | 1x | 0.97 | -0.23 | 0.59 | -9.37 | 4.08 | 8.56e-07 | 1.02e-06 |
| V1 | 70 | 1x | 1.91 | -0.39 | 1.00 | -15.83 | 6.90 | 8.39e-07 | 9.82e-07 |
| V1 | 70 | 2x gust | 3.82 | -0.71 | 1.83 | -29.01 | 12.66 | 8.75e-07 | 1.02e-06 |
| V3 | 30 | 1x | 0.36 | -0.16 | 0.40 | -4.81 | 2.81 | 5.19e-07 | 5.01e-07 |
| V3 | 50 | 1x | 0.99 | -0.30 | 0.77 | -8.92 | 5.24 | 5.18e-07 | 4.88e-07 |
| V3 | 70 | 1x | 1.95 | -0.50 | 1.31 | -15.10 | 8.90 | 5.30e-07 | 4.76e-07 |
| V3 | 70 | 2x gust | 3.89 | -0.91 | 2.41 | -27.70 | 16.36 | 5.43e-07 | 4.94e-07 |

All eight solves pass the reaction equilibrium gate: maximum relative force residual is 8.75e-07 and maximum relative moment residual is 1.02e-06, both far below 0.1%. At 70 m/s V1 has the higher global aluminum peak stress at 47.77 MPa (SF 10.5 against 503 MPa yield), while V3 lowers the global peak to 40.89 MPa (SF 12.3) and reduces tip deflection by 33.2% and tip twist by 15.4%. The trade is higher V3 mid-span deflection (+8.2%), root fillet stress (+36.2%), and pocket corner stress (+12.2%), because the wide stance carries more load inboard. At 2x gust all FEA stresses remain well below 7075-T6 yield, but the bondline compressive peel magnitudes reach 27.7 to 29.0 MPa against a 15 MPa tensile peel allowable if the same limit is applied; compressive peel allowables and joint tests are required.

![Structural stiffness comparison](analysis/figures/fig4_structural_stiffness.png)

*Figure 4. Refined-load FSI bending and aeroelastic twist for V1 and V3 from 30 to 70 m/s; open symbols are the 2x gust at 70 m/s.*

![FSI upright stress contours](analysis/figures/fig5b_fsi_upright_stress.png)

*Figure 6. V1 and V3 upright von Mises stress at 70 m/s on the actual exterior Tet10 outer-cheek triangles; colorbar maximum is the true global aluminum peak (47.8 MPa).*

### Three-Mesh Tet10 Convergence (V1, 70 m/s)

| Mesh | Nodes | Tet10 | DOFs | Tip defl. (mm) | Root fillet (MPa) | Global Al (MPa) |
|---|---:|---:|---:|---:|---:|---:|
| Coarse | 11,128 | 5,412 | 33,384 | 1.291 | 1.39 | 40.84 |
| Medium | 26,523 | 13,595 | 79,569 | 1.405 | 3.78 | 47.77 |
| Fine | 72,253 | 42,440 | 216,759 | 1.321 | 3.99 | 50.05 |

Shifts relative to coarse are tip +8.9%, root fillet +172.1%, and global peak +17.0%; relative to medium, tip -6.0%, root fillet +5.6%, and global peak +4.8%. The tip deflection is non-monotonic between medium and fine, while root fillet and global peak continue to rise. The medium mesh is used for the production FSI matrix; the local root fillet is mesh-sensitive because the coarse mesh does not resolve the R2.0 blend, so a local submodel or finer fillet mesh is recommended before final fatigue or static sign-off.

### Modal FEA

| Configuration | Nodes | Total mass (kg) | Mode 1 | Mode 2 | Mode 3 | Mode 4 | Mode 5 | Mode 6 |
|---|---:|---:|---|---|---|---|---|---|
| V1 solid CAD | 52,849 | 14.66 | 27.3 Hz lateral sway | 49.7 Hz vertical bending | 97.3 Hz antisymmetric roll | 99.0 Hz second vertical bending | 187.5 Hz second roll | 211.8 Hz torsional twist |
| V3 solid CAD | 52,505 | 14.68 | 27.7 Hz lateral sway | 54.2 Hz vertical bending | 90.0 Hz second vertical bending | 146.9 Hz antisymmetric roll | 215.4 Hz third vertical bending | 254.3 Hz second roll |
| V1 hollow foam-core | 52,849 | 6.30 | 47.0 Hz lateral sway | 90.0 Hz vertical bending | 177.4 Hz antisymmetric roll | 181.1 Hz second vertical bending | 330.4 Hz upright local lateral | 370.5 Hz torsional twist |

The full-span modal models fix both footplates at Z = 0 and analyze unloaded undamped free vibration. The solid V1 first lateral sway at 27.3 Hz sits just above the 10 to 20 Hz road wheel-hop band, and first vertical bending at 49.7 Hz is well above it. V3 raises first vertical bending to 54.2 Hz. The equivalent hollow foam-core build, with a realistic 6.30 kg assembly mass, raises first lateral sway to 47.0 Hz and first vertical bending to 90.0 Hz because of the reduced composite mass; this is a mass sensitivity, not a validated layup model. Solid V1 first torsional twist at 211.8 Hz lies in a typical high-revving engine firing range; V3 shows bending, roll and lateral modes before 255 Hz with no separate pure torsional mode in the first six.

### Analytical Sanity Checks

Finite-wing lifting-line slope uses AR = 5.4, a_0 = 2 pi, e = 0.85: a_3d = 2 pi / (1 + 2/(e AR)) = 4.376 /rad. The corrected slope gives C_L = 0.611 at 8 deg and 0.917 at 12 deg.

| Case at 70 m/s | C_L CFD | C_L lifting line | Implied effective AoA (deg) | C_D CFD | C_Di (e = 0.85) | C_Di / C_D |
|---|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 0.702 | 0.611 | 9.19 | 0.136 | 0.0342 | 0.250 |
| V2 Straight Track | 0.711 | 0.611 | 9.31 | 0.137 | 0.0350 | 0.256 |
| V3 Wide Stance | 0.716 | 0.611 | 9.37 | 0.136 | 0.0356 | 0.261 |
| V4 High-Load Gurney | 1.080 | 0.917 | 14.14 | 0.258 | 0.0809 | 0.313 |

The thick cambered inverted section carries additional camber lift, so the implied effective angle of attack of 9.2 to 14.1 deg is the direct comparison metric. Induced drag is 25.0% to 31.3% of total drag, consistent with the bluff upright and support drag that the lifting-line model does not represent.

The upright footplate cantilever hand calculation uses the V1 reference root blade section: depth 147.8 mm, blade thickness 12.0 mm, c = 73.91 mm, I_y = 3.23e+06 mm4. M = F_z,upright d_reach + F_x,upright h_wing and sigma = M c / I_y; d_reach and h_wing are variant specific.

| Case at 70 m/s | F_z upright (N) | F_x upright (N) | d_reach (mm) | h_wing (mm) | M (Nm) | sigma reference (MPa) | sigma variant section (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 365.5 | 71.1 | 165.4 | 235.0 | 77.13 | 1.76 | 1.76 |
| V2 Straight Track | 384.8 | 74.2 | 165.7 | 235.0 | 81.19 | 1.86 | 1.83 |
| V3 Wide Stance | 372.7 | 71.0 | 164.7 | 235.0 | 78.07 | 1.79 | 1.80 |
| V4 High-Load Gurney | 556.9 | 133.2 | 163.0 | 241.1 | 122.87 | 2.81 | 2.92 |

All rows use exact arithmetic M = F_z d_reach + F_x h_wing and sigma = M c / I_y. The FSI root fillet and pocket peaks exceed the nominal beam stress because of the local R2.0 blend and load-transfer geometry; the global aluminum peak occurs at the arch and clevis load-transfer region.

---

## Analysis Verification and Quality Gates

| Gate or check | Target | Measured result | Status |
|---|---:|---|---|
| Geometry closure and interference | 7 of 7 closed, 0 interferences | All four variants pass | PASS |
| Protocol A drift | below 1.0% | 0.18% to 0.33% across V1 to V4 | PASS |
| CFD resolution | endplate >= 2 voxels, throat >= 6 cells, chord 85 to 100 | 2 voxels, 8 sampled cells, 86.7 cells; V4 Gurney nominal 4, measured 5 | PASS |
| Spanwise integral | below 1.0% | maximum error 6.68e-06% | PASS |
| Grid independence | documented | V1 relative baseline shifts C_L +53.4%, C_D +3.5%, L/D +48.2%, downforce +53.4%; baseline 6.25 mm not converged | PASS as documented sensitivity |
| Yaw run | V4 5 deg at 50 m/s | memory-capped dx = 6.09 mm, 1 endplate voxel, drift 0.008% | COMPLETE WITH LIMITATION |
| FSI vertical mapping | below 2.0% | downforce error 1.28%/1.24% for V1/V3 | PASS |
| FSI drag mapping | below 2.0% | drag error 8.35%/8.26% | OPEN LIMITATION |
| FSI reaction equilibrium | below 0.1% | max force residual 8.75e-07, moment residual 1.02e-06 | PASS |
| Three-mesh Tet10 convergence | documented | medium to fine: tip -6.0%, root fillet +5.6%, global Al +4.8% | COMPLETE, ROOT MESH-SENSITIVE |
| Modal FEA | first six modes, solid and hollow | 27.3 to 254.3 Hz solid; 47.0 to 370.5 Hz hollow V1 | PASS |
| Analytical checks | closed-form cross-checks | lifting line and cantilever arithmetic exact; 25.0% to 31.3% induced drag share | PASS |
| Automated solver tests | all pass | AK-Vortex 66 passed, 0 failed, 0 ignored; CrucibleFEA 94 passed | PASS |
| Experimental validation | independent test data | no wind tunnel, track, strain or modal tests | OPEN, NOT VALIDATED |

**Credibility and validation statement (NASA-STD-7009B, ASME V&V 10-2019, ASME V&V 20-2009):** the models are solution-verified with documented conservation, equilibrium, grid-sensitivity, mesh-sensitivity and regression-test evidence. Validation against independent experimental data has not been performed. Formal NASA-STD-7009B capability and results factors, formal ASME V&V 20 validation uncertainty, and risk acceptance are not claimed; the limitations and open items in Section 9 define the current credibility boundary. Backup data are in `analysis/REPORT.md`, `analysis/metrics/`, `analysis/figures/`, and `audit/verification.json`.

---

## Design Implications and Real-World Usage

### Variant Selection and Aero-Structural Tradeoff

| Selection criterion | Recommended variant | Quantitative basis | Design consequence |
|---|---|---|---|
| Highest 8 degree L/D | V3 Wide Stance | L/D = 5.25, 745.4 N downforce, 142.0 N drag at 70 m/s | Best efficiency plus wide-stance stiffness; root fillet and pocket stress rise, so inspect or locally reinforce the R2.0 root blend |
| Highest 8 degree downforce | V2 Straight Track | 769.5 N downforce, 148.4 N drag, L/D = 5.18 at 70 m/s | +38.6 N over V1 for +6.3 N drag, larger 0.36072 m2 planform, heaviest variant at 15.615 kg; no full FSI result |
| Lowest stiffness demand | V1 Swept Baseline | Tip deflection 1.405 mm, root fillet 3.78 MPa, pocket 6.52 MPa at 70 m/s | Baseline for stiffness and root stress; V3 reduces tip deflection 33.2% but increases root fillet 36.2% |
| Maximum downforce overall | V4 High-Load Gurney | 1113.9 N downforce, 266.3 N drag, L/D = 4.18 at 70 m/s | +52.4% downforce and +87.4% drag over V1; highest suction separation and largest beam check stress; requires V4 FSI and bondline validation before release |
| Aeroelastic tip control | V3 Wide Stance | Tip deflection 0.939 mm and tip twist -0.198 deg at 70 m/s versus V1 1.405 mm and -0.234 deg | Better tip control and lower global upright peak; monitor higher mid-span deflection, root fillet and pocket stress |
| Drag-sensitive endurance use | V3 Wide Stance or V1 Swept Baseline | V3 L/D = 5.25, V1 L/D = 5.14, both 142 N drag | Avoid V4 unless the extra 382.9 N downforce is needed for the circuit or use case |

### Aeroelastic and Structural Guidance

- **Tip control versus root stress:** the wide-stance V3 reduces wingtip deflection by 33.2% and tip twist by 15.4% at 70 m/s and lowers global aluminum peak stress by 14.4%, but shifts load inboard: mid-span deflection rises 8.2%, root fillet stress rises 36.2%, and pocket corner stress rises 12.2%. The root fillet is the critical local hotspot; a local mesh refinement or submodel should precede release if V3 is selected.
- **Bondline and compressive peel:** bondline peak shear remains below the 20 MPa allowable in all eight FSI cases (maximum 16.36 MPa at V3 2x gust), and tensile peel remains below 15 MPa (maximum 2.41 MPa). The compressive peak reaches -29.01 MPa for V1 and -27.70 MPa for V3 at 2x gust. A compressive peel allowable is not defined in the project; the design should follow the bond manufacturer's compressive limit or be validated by coupon testing. The bond mean peel is small (-0.91 MPa at worst).
- **Material safety margin:** global 7075-T6 peak stress is 47.77 MPa at V1 70 m/s (SF 10.5) and 40.89 MPa at V3 70 m/s (SF 12.3); 2x gust peaks are 87.91 and 75.30 MPa (SF 5.7 and 6.7) against the 503 MPa yield allowable. These margins apply to the current linear elastic model and do not include fatigue, stress concentration at the local R2.0 fillet, or joint preload effects.
- **Modal and road excitation:** solid V1 first lateral sway is 27.3 Hz and first vertical bending 49.7 Hz; V3 raises vertical bending to 54.2 Hz. The hollow mass sensitivity raises the first two modes to 47.0 and 90.0 Hz. The first V1 torsional twist at 211.8 Hz sits in a high-revving engine firing range; avoid coincidence or add damping if V1 is used with an engine order near that band. One-way FSI tip twist remains below 0.25 deg at 70 m/s and below 0.43 deg at 2x gust, so flutter risk is low at the study load levels, though no dynamic aeroelastic or two-way FSI analysis was performed.
- **Swan-neck spanwise load:** upright-station sectional downforce is 5.1% (V1), 5.7% (V2), and 8.8% (V4) lower than adjacent bays. Use this nonuniformity in wing-hardpoint, root and clevis load cases; do not assume a uniform spanwise pressure distribution.
- **V4 high-load application:** V4 delivers 1113.9 N at 70 m/s, 52.4% more downforce than V1, at the cost of 87.4% more drag, 15.39% suction separation, and 18.11 Nm clevis pitch moment. It is suited to low-drag-penalty circuits or a high-downforce package, not endurance or efficiency-led use. A full V4 FSI run and a refined V4 yaw study are required before using V4 structural margins or crosswind sideforce in vehicle balance decisions.

### Operating Envelope and Real-World Usage Guidance

| Parameter | Value or range | Design use |
|---|---|---|
| Application | Closed-wheel GT race car rear wing | Uninterrupted suction underside with upper pressure-side clevis load transfer |
| Freestream speeds analyzed | 30, 50, 70 m/s (108, 180, 252 km/h) | Track speed sweep; forces scale with q_inf |
| Peak downforce at 70 m/s | V1 731.0 N, V2 769.5 N, V3 745.4 N, V4 1113.9 N | Balance, tire load, and rear-axle downforce target |
| L/D at 70 m/s | V1 5.14, V2 5.18, V3 5.25, V4 4.18 | Power and drag budget |
| Peak tip deflection at 70 m/s | V1 1.405 mm, V3 0.939 mm | Aero balance change with speed and vehicle roll |
| Peak 2x gust tip twist | V1 0.430 deg, V3 0.364 deg | Aeroelastic stability check; one-way FSI only |
| Solid CAD dry mass | V1 14.701 kg, V2 15.615 kg, V3 14.681 kg, V4 14.628 kg | STEP and FEA traceability |
| Hollow flight-build estimate | approximately 6.3 kg total assembly | Production mass planning; not a validated layup model |
| 7075-T6 yield allowable | 503 MPa | Static strength reference |
| Bondline allowables | 20 MPa shear, 15 MPa tensile peel; compressive limit open | Joint design and coupon testing |

**Real-world usage.** This wing is intended for closed-wheel GT application where the swan-neck arch removes the conventional underside pylon from the suction surface and the upper clevis transfers load into the pressure side. The data support V3 as the balanced 8 degree choice for efficiency and tip control, V2 for maximum 8 degree downforce where the added mass and 0.36072 m2 planform are acceptable, V1 as the baseline and lowest-root-stress reference, and V4 as a high-load configuration for circuits or balance targets that justify its drag and separation penalty. The models are solution-verified but not test-validated. Wind-tunnel or track force measurements, strain gauges at the upright root and clevis, modal hammer testing, and bondline shear and compressive peel coupons are recommended before production sign-off.

### Recommended Next Steps

| Action | Priority | Basis |
|---|---|---|
| Run a full V4 FSI case and check V4 root fillet, pocket and bondline margins | High | V4 carries 1113.9 N at 70 m/s and the largest clevis moment; only V1 and V3 have refined-load FSI |
| Define a compressive peel allowable or test the bonded joint in compression | High | 2x gust compressive peel reaches 27.7 to 29.0 MPa against a 15 MPa tensile reference |
| Validate forces, strains and modes experimentally | High | Current models are solution-verified only; no wind tunnel, track or modal test data exist |
| Run a full-span yaw case at dx = 3.0 to 3.5 mm on a larger memory or domain-decomposed solver | Medium | Current yaw grid is memory-capped at dx = 6.09 mm and the 5 mm endplates span one solid voxel |
| Perform a three-grid GCI study and an independent CFD cross-check | Medium | V1 C_L shifts 53.4% between 6.25 mm and 3.00 mm; no formal GCI was performed |
| Refine the local root fillet mesh or submodel | Medium | Medium-to-fine root fillet stress increases 5.6% and coarse-to-medium 172.1%; local hotspot is mesh-sensitive |
| Test or model the hollow composite layup rather than the solid CFRP upper bound | Medium | Solid model mass is 14.66 kg versus 6.30 kg hollow equivalent; stiffness and modal frequencies change |
| Evaluate unsteady aeroelastic or two-way FSI once test data exist | Low | Current FSI is one-way with mapped pressures and shows tip twist below 0.43 deg |

---

## Limitations and Risks

- **No experimental validation:** no wind-tunnel force, track load, strain-gauge, modal-hammer or bondline test data exist. ASME V&V 20-2009 and ASME V&V 10-2019 validation is not satisfied; results are solution-verified and unvalidated.
- **CFD grid sensitivity:** V1 C_L changes 53.4%, C_D 3.5%, L/D 48.2% and downforce 53.4% from the 6.25 mm baseline to the 3.00 mm refined grid. The baseline is not grid-converged and no formal three-grid GCI exists for V1 to V4. The promoted dx = 3.00 mm results are the current design basis, but residual discretization uncertainty remains, especially for V4 where the Gurney flap is a thin 2 mm chordwise feature on a 3 mm grid.
- **V4 Gurney resolution:** the 12 mm Gurney height is nominal 4 cells and measured 5 solid cells, but the 2 mm chordwise plate is below the 3 mm cell pitch and is captured intermittently across the span. V4 downforce, drag and separation are solution trends, not a fully resolved thin-plate geometry prediction.
- **Memory-capped yaw case:** full-span 3.0 to 3.5 mm grids exceeded the available solver memory; the reported yaw case uses the finest stable grid dx = 6.09 mm with 1-voxel endplates. The 11.16 N sideforce and 4.06 N endplate sideforce are not called realistic and must not be used for vehicle balance certification.
- **One-way FSI and mapping:** FSI is one-way, so it neglects aeroelastic load redistribution and two-way coupling. Only V1 and V3 have FSI; V2 and V4 have no full FSI. Vertical load mapping is conserved to 1.28%/1.24%, but drag mapping error is 8.35%/8.26% because the CFD and FEA wetted surfaces treat intersections and sharp edges differently.
- **FEA model idealizations:** CFRP is a quasi-isotropic solid upper bound; the actual hollow foam-core layup has different stiffness, mass and local hardpoint behavior. The medium mesh is used for the production matrix; local root fillet stress is mesh-sensitive, with +172.1% coarse-to-medium and +5.6% medium-to-fine shifts. The modal and FSI models are linear elastic and undamped; no fatigue, bolt preload, contact slip, or thermal load is included.
- **Bondline compression:** the 2x gust compressive peel magnitude exceeds the 15 MPa tensile peel reference. The compressive allowable is not defined in the project and must be confirmed against the adhesive datasheet or coupon tests.
- **Aerodynamic domain idealization:** the tunnel has a free-slip bottom and no modeled car body, wheels, ground boundary layer, or rotating wheel wake. The four variants share the same far-field conditions; real vehicle installation, yaw balance and pitch sensitivity require full-car or wind-tunnel validation. The wing geometry is fixed and rigid in the CFD model.
- **Swan-neck spanwise nonuniformity:** upright-station sectional downforce is 5.1% to 8.8% lower than adjacent bays. The position and loading of the upright and clevis are represented in the surface sample classification, but the root-local stress and wing-hardpoint load redistribution need a finer structural submodel.
- **Mass basis:** the solid CAD mass of 14.63 to 15.62 kg is a STEP and FEA traceability basis; the hollow autoclave flight build is estimated at approximately 6.3 kg total. Modal results are reported for both the solid and hollow equivalent models, but the hollow model is not a detailed layup or core-crush analysis.
- **Reference fasteners:** M8 shoulder shear bolts and base bolts are not modeled as solid bodies; bearing stress uses an equal two-bolt sharing assumption. Bolt preload, friction, hole clearance and fatigue are not modeled.
- **Version and standards scope:** the analysis is a comparative Rev B study, not a certified load case. The drawings cite ASME Y14.5-2018 and ISO 2768-mK; confirm the responsible drawing standard and general-tolerance edition before the next drawing revision.

---

## Standards Traceability

This table maps report sections to the standards and guidance used for structure, configuration control, verification and credibility. It is a methodological traceability matrix, not a claim of formal certification. Paywalled standards were used through official scope pages and published guidance summaries.

| Report section | Must state | Primary standards and sources |
|---|---|---|
| Document control, revision and configuration | Geometry revision, drawing release status, change history, data package | ASME Y14.100-2017; ASME Y14.35-2025; ISO 10007:2017; MIL-STD-31000B; ANSI/NISO Z39.18-2005 (R2010) |
| Summary, decisions, conclusions | Best estimate, credibility, intended use, where backup data live | ANSI/NISO Z39.18-2005 (R2010); NASA-STD-7009B |
| Scope, intended use, requirements | What is analyzed and excluded; requirement-to-evidence trace | ASME V&V 10-2019; ASME V&V 20-2009; NASA/SP-2016-6105 Rev 2; ASME V&V 40-2018 |
| Configuration, geometry, tolerances | Geometry revision, seven bodies, STEP exports, drawing package, GD&T, general tolerance | ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ASME Y14.41-2026; ISO 10303-242:2022; ISO 2768-mK |
| CAD model quality | Closed solids, single shell, zero interference, mass properties, symmetry | Engineering QA; NASA-STD-7009B credibility concept; ISO/IEC/IEEE 15288:2023 |
| Assumptions and idealizations | Explicit assumptions, sensitivities, unmodeled physics | NASA-STD-7009B; ASME V&V 10-2019; ASME V&V 20-2009; AIAA G-077-1998 |
| CFD and LBM method | Objective, geometry simplifications, grid, boundary conditions, equations, collision and LES model, time averaging | ASME V&V 20-2009 (R2021); AIAA G-077-1998 (R2002); NASA-STD-7009B; NASA Glenn CFD reporting guidance |
| CFD verification and grid sensitivity | Running-mean convergence, resolution checks, grid sensitivity and GCI status | ASME V&V 20-2009; Celik et al. 2008; NASA-STD-7009B |
| CFD validation status | Comparison with independent data or explicit not-validated statement | ASME V&V 20-2009; AIAA G-077-1998; NASA-STD-7009B |
| FEA method and materials | Tet10 mesh, materials, ties, loads, mass basis, bondline and bearing checks | ASME V&V 10-2019 (R2025); NAFEMS FEA guidance; NASA-STD-7009B; MMPDS |
| FEA verification and validation | Reaction equilibrium, three-mesh convergence, analytical checks, validation gap | ASME V&V 10-2019; NASA-STD-7009B; GSFC-STD-7000B; NAFEMS FEA guidance |
| Uncertainty and sensitivity | Sources, method, quantitative or qualitative estimate, or explicit none | NASA-STD-7009B; ASME V&V 20-2009; ASME VVUQ 1-2022 |
| Credibility assessment | Capability and results factors, gaps, risk acceptance | NASA-STD-7009B Appendix E; ASME V&V 40-2018 |
| Limitations, risks and caveats | Unmet criteria, violated assumptions, defects, residual risk | NASA-STD-7009B; ASME V&V 20-2009; ASME V&V 10-2019 |
| Traceability, references, appendices | Requirements matrix, file index, data pedigree, glossary | MIL-STD-31000B; ISO 10007:2017; NASA-STD-7009B; ASME VVUQ 1-2022 |

**Interpretation.** ASME V&V 20-2009 defines verification and validation for CFD and heat transfer; ASME V&V 10-2019 applies the same distinction to computational solid mechanics; AIAA G-077-1998 requires identification of spatial, temporal, iterative and programming errors and recommends systematic grid and time-step refinement; Celik et al. 2008 gives the standard three-grid GCI reporting procedure; NASA-STD-7009B requires explicit credibility assessment and disclosure of gaps; ASME V&V 40-2018 provides risk-informed credibility logic. This project uses these as reporting and verification guidance and does not claim formal compliance or certification.

---

## References

**Standards and government guidance**

1. ANSI/NISO Z39.18-2005 (R2010), *Scientific and Technical Reports: Preparation, Presentation, and Preservation*, National Information Standards Organization. https://www.niso.org/publications/z39.18-2005-r2010
2. ASME Y14.5-2018, *Dimensioning and Tolerancing*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing/2018
3. ASME Y14.100-2017, *Engineering Drawing Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-100-engineering-drawing-practices
4. ASME Y14.24-2020, *Types and Applications of Engineering Drawings*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-24-types-applications-engineering-drawings
5. ASME Y14.34-2013, *Associated Lists*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-34-associated-lists
6. ASME Y14.35-2025, *Revision of Engineering Product Definition Datasets and Associated Documents*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-35-revision-engineering-drawings-associated-documents
7. ASME Y14.41-2026, *Digital Product Definition Data Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-41-digital-product-definition-data-practices
8. ISO 10303-242:2022, *Industrial automation systems and integration: Product data representation and exchange, Part 242: Managed model-based 3D engineering*, ISO. https://www.iso.org/standard/84667.html
9. ASME V&V 20-2009 (R2021), *Standard for Verification and Validation in Computational Fluid Dynamics and Heat Transfer*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-fluid-dynamics-and-heat-transfer
10. AIAA G-077-1998 (2002), *Guide for the Verification and Validation of Computational Fluid Dynamics Simulations*, AIAA. https://doi.org/10.2514/4.472855
11. Celik, I.B., Ghia, U., Roache, P.J., Freitas, C.J., Coleman, H., and Raad, P.E., "Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications," *ASME Journal of Fluids Engineering*, 130(7):078001, 2008. https://doi.org/10.1115/1.2960953
12. ASME V&V 10-2019 (R2025), *Standard for Verification and Validation in Computational Solid Mechanics*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-solid-mechanics
13. ASME V&V 40-2018, *Assessing Credibility of Computational Modeling through Verification and Validation: Application to Medical Devices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/assessing-credibility-of-computational-modeling-through-verification-and-validation-application-to-medical-devices
14. ASME VVUQ 1-2022, *Verification, Validation, and Uncertainty Quantification Terminology in Computational Modeling and Simulation*, ASME. https://www.asme.org/codes-standards/publications-information/verification-validation-uncertainty
15. NASA-STD-7009B, *Standard for Models and Simulations*, NASA, 2024-03-05. https://standards.nasa.gov/standard/NASA/NASA-STD-7009
16. NASA-HDBK-7009B, *Models and Simulations Handbook*, NASA, 2026-02-03. https://standards.nasa.gov/standard/NASA/NASA-HDBK-7009
17. NASA Glenn Research Center, *Tutorial on CFD Verification and Validation*, 2021. https://www.grc.nasa.gov/www/wind/valid/tutorial/tutorial.html
18. NASA Glenn Research Center, *Reporting the Results of a CFD Simulation*, TFAWS 2007. https://www.grc.nasa.gov/www/wind/TFAWS2007/Conducting-Reporting.pdf
19. ISO 10007:2017, *Quality management: Guidelines for configuration management*, ISO. https://www.iso.org/standard/10007
20. MIL-STD-31000B, *Technical Data Packages*, U.S. Department of Defense, 2018-10-31. https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=276980
21. ISO 2768-mK, project general-tolerance drawing note; confirm the applicable edition before the next drawing revision. https://www.iso.org/standard/7748.html
22. NAFEMS, *A Designer's Guide to Simulation with Finite Element Analysis*, R0098. https://www.nafems.org/publications/resource_center/r0098/
23. NASA/SP-2016-6105 Rev 2, *NASA Systems Engineering Handbook*, NASA. https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf
24. NASA-STD-5001B w/Change 3, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA. https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf
25. MMPDS, *Metallic Materials Properties Development and Standardization*, Federal Aviation Administration and participating agencies. https://www.mmpds.org/

**Technical and project references**

26. Abbott, I.H. and von Doenhoff, A.E., *Theory of Wing Sections*, Dover Publications (lifting-line and airfoil section reference).
27. Katz, J., *Race Car Aerodynamics: Designing for Speed*, Bentley Publishers (closed-wheel aerodynamic context).
28. MIL-A-8625, *Anodic Coatings for Aluminum and Aluminum Alloys*, Type III hard anodize.
29. SolidCraft documentation for parametric modeling, topology inspection, interference checking, and STEP export.
30. AK-Vortex documentation and workspace tests for 3D D3Q19 LBM-LES, time averaging, surface pressure sampling, and FSI mapping.
31. CrucibleFEA documentation and tests for 3D Tet10 elasticity, reaction equilibrium, modal drivers, and GT wing FSI drivers.
32. Project reports: [`analysis/REPORT.md`](analysis/REPORT.md) (full CFD, FSI, modal, analytical and grid-independence report); [`analysis/metrics/`](analysis/metrics/) (machine-readable CFD, FSI, modal, and verification metrics); [`docs/variant_comparison.md`](docs/variant_comparison.md) (variant comparison and geometry evidence); [`audit/verification.json`](audit/verification.json) (machine-readable geometry audit).

---

## Reproducibility and Project Structure

### Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft MCP and desktop app | Parametric solid modeling, revolved and lofted wing surfaces, uprights, endplates, clevises, topology and interference checks, STEP export |
| SolidCraft CLI | Headless rebuild, geometry metrics, and STEP export verification |
| Python | Geometry audit, screenshot composition, drawing generation, CFD/FSI post-processing, plotting, report generation |
| Blender | Matched Rev B CAD and detail render sets with CFRP and aluminum material assignments |
| AK-Vortex | 3D D3Q19 LBM-LES external aero, time-averaged surface pressure and velocity fields, full-span yaw, FSI-pressure mapping |
| CrucibleFEA | 3D quadratic Tet10 one-way FSI, reaction equilibrium, modal analysis, hollow mass sensitivity, mesh convergence |
| Cargo and C++ test harness | Solver and FEA regression tests |

### Reproducing the Build and Analysis

```bash
# Rebuild and verify Rev B CAD and drawings
uv run --with reportlab --with pymupdf --with numpy python scripts/generate_drawings.py all

# Rebuild the matched CAD screenshot set
MESH_DIR=<stl_dir> blender --background --factory-startup --python scripts/render_blender.py -- scripts/render_jobs.json <raw_dir>
RAW_DIR=<raw_dir> python scripts/compose_screenshots.py

# Run promoted dx = 3.0 mm Protocol A cases (V1 to V4 plus memory-capped yaw) and 6.25 mm V1 benchmark
bash scripts/run_cfd_cases.sh

# Map refined pressures and run the 8 one-way FSI cases plus the three-mesh convergence check
python3 scripts/run_fsi_study.py

# Rebuild post-processing, figures, report, README snapshot, grid and resolution checks
bash scripts/run_all_analysis.sh

# Solver and FEA regression tests
cd /Users/ajeet/Projects/aerodynamics/AK-Vortex && cargo test --workspace --release -- --include-ignored --test-threads=1
cd /Users/ajeet/Projects/Crucible-FEA && ./build/FEA_Tests
```

The CFD inputs live under `/Users/ajeet/Projects/aerodynamics/AK-Vortex/cases/` with outputs under `output/`. CrucibleFEA outputs live under `/Users/ajeet/Projects/Crucible-FEA/output/gt_wing_study/`. Workspace analysis scripts are in `scripts/`; metrics and figures are in `analysis/`. The `README.md` snapshot block at the end is maintained by `scripts/update_readme.py`; the narrative report is maintained directly in `README.md`.

### Project Structure

```text
motorsport-rear-wing/
├── README.md                    primary engineering report (this document)
├── AGENTS.md                    workspace instructions and conventions
├── gt_wing_master_clean.sc       parametric master model
├── gt_wing_master_clean.step     master STEP export
├── variants/
│   └── v1_swept_baseline/        native .sc, assembly STEP, CFD wall STEP, CFD wall clean STEP
│       v2_straight_track/
│       v3_wide_stance/
│       v4_high_load_gurney/
├── renders/
│   └── gt_rear_wing/             Cycles portfolio renders (PNG and WebP), part close-ups, manifest.json
├── exports/                      Rev B GLB exports for V1 to V4
├── screenshots/                  matched CAD isometrics, planforms, side profiles, detail close-ups
├── drawings/                     Rev B2 ASME Y14.5-2018 A3 PDF and PNG sheets
├── archive/                      legacy models, Rev B drawings, earlier screenshot and preview iterations
├── references/                   GT wing and swan-neck reference images
├── audit/
│   └── verification.json         machine-readable Rev B geometry, mass and drawing audit
├── docs/
│   └── variant_comparison.md     variant comparison and mass evidence
├── analysis/
│   ├── REPORT.md                 detailed CFD, FSI, modal, analytical and grid-independence report
│   ├── data/                     processed NPZ, chordwise Cp, spanwise load, CFD and FSI CSV
│   ├── figures/                  seven 300 DPI analysis figures
│   ├── metrics/                  CFD, FSI, modal, verification, analytical, grid and resolution JSON
│   └── reference/                component point clouds and study reference data
└── scripts/
    ├── run_cfd_cases.sh          promoted Protocol A CFD cases plus coarse benchmark
    ├── run_fsi_study.py          FSI pressure mapping, 8 solves, mesh convergence
    ├── run_all_analysis.sh       full post-processing, figures, report and README pipeline
    ├── cfd_study_postprocess.py  CFD metrics, component forces, separation, spanwise, chordwise Cp
    ├── fsi_postprocess.py        FSI aggregation and equilibrium gate
    ├── fea_verification.py       FEA equilibrium and mesh convergence metrics
    ├── modal_postprocess.py      modal metric aggregation
    ├── analytical_checks.py      lifting-line and cantilever checks
    ├── derive_metrics.py         spanwise dip, suction retention, Gurney recovery
    ├── grid_independence.py      V1 coarse versus refined grid check
    ├── resolution_checks.py      endplate, throat, chord, Gurney and drift checks
    ├── build_figures.py          seven figure groups
    ├── build_report.py           analysis/REPORT.md generator
    ├── update_readme.py          appendix snapshot updater
    ├── generate_drawings.py      Rev B2 drawing package generator
    ├── render_blender.py         matched screenshot render driver
    ├── compose_screenshots.py    screenshot compositor
    └── convert_t4_to_t10.py      fine-mesh elevation helper
```

---

## Documentation

| Document | Contents |
|---|---|
| [`README.md`](README.md) | Primary engineering report: visual overview, CAD summary, analysis requirements, CFD, FSI, modal FEA, verification gates, design implications, limitations, standards traceability, references and appendices |
| [`analysis/REPORT.md`](analysis/REPORT.md) | Detailed CFD, one-way FSI, modal FEA, analytical checks and grid-independence report with methods and full tables |
| [`analysis/figures/`](analysis/figures/) | Seven regenerated 300 DPI figures: aero polar, spanwise load, chordwise Cp, structural stiffness, CFD fields, FSI upright stress, yaw study |
| [`analysis/metrics/`](analysis/metrics/) | Machine-readable CFD, FSI, modal, analytical, grid-independence, resolution and FEA verification metrics |
| [`audit/verification.json`](audit/verification.json) | Rev B geometry closure, body volumes, mass, area, clearance, symmetry and drawing audit evidence |
| [`docs/variant_comparison.md`](docs/variant_comparison.md) | Variant geometry, mass, area, clearances and check summary |
| `drawings/` | Released Rev B2 ASME Y14.5-2018 A3 package: three vector PDFs, three 300 DPI PNG previews, merged package PDF; Rev B archive is in `archive/drawings_revB/` |
| `renders/gt_rear_wing/` | Blender Cycles portfolio renders: hero views, throat macro, exploded seven-body view, part close-ups, WebP copies, and `manifest.json` |
| `screenshots/` | Matched CAD renders: hero isometrics, four-variant planforms and side profiles, and engineering detail close-ups |
| `archive/` | Legacy models, superseded Rev B drawings, earlier screenshot iterations, and older variant previews |
| `AGENTS.md` | Project commands, conventions and structure notes |

---

## CAD Geometry Reference Views

### Variant Geometry Comparison

<table>
  <tr>
    <td width="25%" align="center">
      <img src="screenshots/v1_swept_baseline_top_planform.png" alt="V1 swept baseline planform" width="100%"/>
      <br/>
      <em>V1 Swept Baseline: swept crescent, 8 deg, 680 mm stance</em>
    </td>
    <td width="25%" align="center">
      <img src="screenshots/v2_straight_track_top_planform.png" alt="V2 straight track planform" width="100%"/>
      <br/>
      <em>V2 Straight Track: constant 260 mm chord, 8 deg, 680 mm stance</em>
    </td>
    <td width="25%" align="center">
      <img src="screenshots/v3_wide_stance_top_planform.png" alt="V3 wide stance planform" width="100%"/>
      <br/>
      <em>V3 Wide Stance: swept crescent, 8 deg, 980 mm stance</em>
    </td>
    <td width="25%" align="center">
      <img src="screenshots/v4_high_load_gurney_top_planform.png" alt="V4 high-load Gurney planform" width="100%"/>
      <br/>
      <em>V4 High-Load Gurney: swept crescent, 12 deg, 12 mm Gurney</em>
    </td>
  </tr>
</table>

### Engineering Detail Close-Ups

<table>
  <tr>
    <td width="33%" align="center">
      <img src="screenshots/detail_clevis_swan_neck.png" alt="Streamlined upper clevis and swan-neck arch detail" width="100%"/>
      <br/>
      <em>Upper clevis and swan-neck arch: 35 degree aero bevels, planar cheek tops, and clear throat over the leading edge.</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/detail_upright_footplate.png" alt="CNC upright lightening pockets, root fillet, and base footplate detail" width="100%"/>
      <br/>
      <em>Monolithic 7075-T6 upright: triangular lightening pockets, R2.0 root blend, and tapered footplate bolt pattern.</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/detail_v4_gurney_flap.png" alt="V4 integral Gurney flap and endplate junction detail" width="100%"/>
      <br/>
      <em>V4 integral 12 mm Gurney flap and endplate junction at the trailing edge.</em>
    </td>
  </tr>
</table>

---

## Appendices

<details>
<summary>Appendix A: Detailed CAD Geometry, Mass Breakdown, Geometry Verification, and STEP Exports</summary>

### Coordinate System and Material Basis

The coordinate system is right-handed: X chordwise positive aft, Y spanwise positive right, Z vertical positive up, with Z = 0 at the trunk mounting plane and the wing leading-edge datum at X = 0. Mass uses CFRP at 1550 kg/m3 for `wing_main` and the endplates and 7075-T6 aluminum at 2810 kg/m3 for the monolithic uprights and clevises. The 7075-T6 density supersedes the earlier 6061-T6 assumption. Reference fasteners are listed as REF and excluded from dry mass.

### Rev B Geometry Changes Applied to All Variants

1. **Monolithic upright:** each `pylon_*` and `mount_foot_*` pair is unioned into `swan_neck_upright_left/right`; each variant has seven named closed bodies.
2. **Clevis DFM:** cheeks use a planar top face, 35 degree leading and trailing aero bevels, 0.80 mm exposed outer edge chamfers, and a 12.50 mm slot over the 12.00 mm tongue (0.25 mm per side).
3. **Arch smoothing:** the pylon profile uses dense cubic spline sampling with a circular throat arc centered on the wing leading edge, blended into a tangent rear edge; the previous rear-edge inflection is removed.
4. **Root blend:** a 2.0 mm fillet runs around the upright-to-footplate loop while preserving the Z = 0 mounting plane and bolt-hole rims.
5. **Footplate setback:** the upright base front is moved 4 mm aft for a full-width fillet land without changing the footplate footprint or bolt pattern.

### Detailed Variant Mass and Volume Table

| Component | Material | V1 (cm3) | V2 (cm3) | V3 (cm3) | V4 (cm3) |
|---|---|---:|---:|---:|---:|
| `wing_main`, integral Gurney on V4 | CFRP | 7301.35 | 7881.41 | 7301.35 | 7342.23 |
| Endplates, 2X total | CFRP | 363.80 | 362.41 | 363.80 | 363.80 |
| Swan-neck uprights, 2X total, footplates included | 7075-T6 | 910.64 | 916.93 | 903.52 | 861.70 |
| Upper clevis mounts, 2X total | 7075-T6 | 92.93 | 92.78 | 93.09 | 93.51 |
| Modeled total | Mixed | 8669.72 | 9253.53 | 8661.76 | 8661.24 |

The exact dry mass is 14.701 kg (V1), 15.615 kg (V2), 14.681 kg (V3), and 14.628 kg (V4). The realistic hollow autoclave flight build is approximately 3.1 kg for the mainplane and approximately 6.3 kg for the total assembly.

### Extended Geometry Verification Table

| Check | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Closed watertight bodies | 7 of 7 | 7 of 7 | 7 of 7 | 7 of 7 |
| Pairwise solid interferences | 0 | 0 | 0 | 0 |
| Clevis tongue to slot side clearance (mm) | 0.250 | 0.250 | 0.250 | 0.250 |
| Leading-edge throat clearance (mm) | 18.002 | 18.828 | 17.486 | 17.991 |
| Root fillet radius (mm) | 2.0 | 2.0 | 2.0 | 2.0 |
| Clevis nose bevel (deg) | 35 | 35 | 35 | 35 |
| Clevis outer edge chamfer (mm) | 0.8 | 0.8 | 0.8 | 0.8 |
| Clevis slot width (mm) | 12.50 | 12.50 | 12.50 | 12.50 |
| Centerline G1 symmetry | PASS | PASS | PASS | PASS |
| Minimum upright-to-wing clearance at tongue (mm) | 3.667 | 3.694 | 3.664 | 3.655 |

Centerline G1 symmetry was verified on `wing_main` for all variants: the lofted surface is continuous across Y = 0 with no midspan seam edge or kink. Throat clearance is the minimum radial distance between the inner throat arc and the wing leading edge over the 12 mm upright thickness band.

### STEP Export Matrix

| Export | V1 | V2 | V3 | V4 | Purpose |
|---|---|---|---|---|---|
| Native parametric model | `variants/<variant>/<variant>.sc` | Yes | Yes | Yes | Parametric source with appearances and Rev B timeline |
| Assembly STEP | `variants/<variant>/<variant>_assembly.step` | Yes | Yes | Yes | Seven named closed solids for structural mapping |
| CFD wall STEP | `variants/<variant>/<variant>_cfd_wall.step` | Yes | Yes | Yes | Single watertight outer shell for external aerodynamic meshing |
| CFD wall clean STEP | `variants/<variant>/<variant>_cfd_wall_clean.step` | Yes | Yes | Yes | Same single-shell external wall export |
| Master model | `gt_wing_master_clean.sc` and `.step` | Synchronised to V1 Rev B | | | Master reference copy |

The CFD wall STEP files are generated from a temporary clearance-closed fuse so the external shell is one closed watertight solid; the assembly STEP retains the 0.25 mm clearance and seven separate bodies. Legacy `gt_wing_baseline_swept.*` and `swan_neck_wing_drs.*` remain in the repository under `archive/models/`.

### Matched Side Profile Comparison

| | |
|---|---|
| ![V1 side profile](screenshots/v1_swept_baseline_side_xz.png) **V1 Swept Baseline** | ![V2 side profile](screenshots/v2_straight_track_side_xz.png) **V2 Straight Track** |
| ![V3 side profile](screenshots/v3_wide_stance_side_xz.png) **V3 Wide Stance** | ![V4 side profile](screenshots/v4_high_load_gurney_side_xz.png) **V4 High-Load Gurney** |

All sixteen variant report views in `screenshots/` were rendered from the Rev B STL exports with matte charcoal CFRP `#2B303A` and satin aluminum `#B8C0C8`, 12 percent uniform framing margin, horizontal top planform span, and hidden endplates on side profiles.

</details>

<details>
<summary>Appendix B: Detailed Rev B2 Drawing Package and GD&T Notes</summary>

### Sheet 1: RW-101-ASSY, Assembly

The assembly sheet contains top planform, front view, Section A-A through the upright and clevis centerline at Y = -340, an isometric reference with hidden lines removed, BOM, four-variant configuration table, general notes, and non-crossing item balloons 1 through 5 for mainplane, endplates, swan-neck uprights, upper clevis mounts, and integral Gurney flap. The Rev B2 sheet retains exact solid CAD masses (mainplane 11380.5 g, total 14.628 kg), places the 18.0 mm minimum throat callout clear of upright hatching, separates the 37.9 and 33.9 mm chain values from the leading-edge-to-clevis header, and gives the 12 mm Gurney height callout clear space away from Balloon 5.

### Sheet 2: RW-101-001, Swan-Neck Upright

| Datum or control | Feature | Applied tolerance |
|---|---|---|
| Datum A | Flat bottom mounting plane of base footplate at Z = 0 | Flatness 0.05 |
| Datum B | Primary front left base mounting bolt hole | Perpendicularity Ø0.05 to A |
| Datum C | Secondary rear left base mounting bolt hole | True Position Ø0.10 to A and B |
| Remaining base holes, 2X | Opposite side base mounting holes | True Position Ø0.20 (M) to A, B, C |
| Blade centerplane and tongue faces | Upright blade and clevis tongue faces | Perpendicularity 0.10 to A; Symmetry/Position 0.15 to A, B, C |
| 2X upper clevis shear-bolt holes | Tongue shear-bolt holes | Parallelism Ø0.05 to Datum A; True Position Ø0.10 (M) to A, B, C |

The sheet controls the 12.00 mm tongue thickness with fit tolerance -0.05/-0.15 for slip fit in the 12.50 mm clevis slot, the Ø8.00 H7 (+0.015/-0.000) reamed shear-bolt bores, 1.5D minimum edge distance, and both pocket envelopes with R6.0 corner radii. General tolerance is ISO 2768-mK. Surface finish is Ra 1.6 µm on Datum A, clevis tongue faces, and shear-bolt bores, and Ra 3.2 µm elsewhere. Break sharp edges 0.5 mm maximum. Finish is hard black anodize per MIL-A-8625 Type III, masking shear-bolt bores if reamed fit.

Rev B2 clean-up: the 2X upper shear-bolt bores are specified as Ø8.00 H7 (+0.015/-0.000) REAMED THRU for M8 precision shoulder bolts, matching Sheet 3 identically; the Detail C frame is Parallelism Ø0.05 to Datum A; the three bottom-view feature control frames attach directly to Datum B, Datum C, and the 2X Ø8.50 THRU (M8 CLEARANCE) remaining-holes callout; the 329.4 mm overall length is reference (329.4) with 164.1 + 165.3 = 329.4; cutting plane B-B is one straight vertical axis through the footplate and upright blade; and the duplicate 27.50 mm pitch appears only inside Detail C.

### Sheet 3: RW-101-002, Upper Clevis Mount

| Datum or control | Feature | Applied tolerance |
|---|---|---|
| Datum A | Primary slot side cheek inner face | Flatness 0.025 |
| Datum B | Front coaxial shear-bolt bore axis, 2X coaxial | Perpendicularity Ø0.025 to A |
| Datum C | Rear coaxial shear-bolt bore axis, 2X coaxial | True Position Ø0.05 to A and B; coaxiality across both cheeks controlled by Position Ø0.05 to A and B on the bore callout |
| Opposing inner slot cheek face | Second slot side wall | Parallelism 0.05 to A |
| Contoured bottom airfoil interface | Bottom bonding contour | Profile of a Surface 0.15 to A, B, C |

The slot width is 12.50 mm with +0.15/+0.05 clearance over the upright tongue. General tolerance is ISO 2768-mK. Surface finish is Ra 1.6 µm on inner slot faces and coaxial bores, Ra 3.2 µm elsewhere. Grit blast or abrade the bottom contour before structural bonding. Finish is hard black anodize per MIL-A-8625 Type III with the bottom bonding face masked. Rev B2 clean-up: the shear-bolt callout matches Sheet 2 as 2X Ø8.00 H7 (+0.015/-0.000) REAMED THRU with the coaxial Position Ø0.05 to A and B frame stacked beneath it on the Side View; the overall width is reference (34.0) with 10.75 + 12.50 + 10.75 = 34.00; Manufacturing Note 5 requires shimming the slot to 0.10 mm maximum clearance at assembly if the nominal 0.25 mm per side CAD clearance is retained; the 35 degree aero bevel leader terminates on the beveled leading-edge face; Datum A and the Flatness 0.025 leader are separated on Section D-D; the Profile 0.15 to A, B, C leader terminates directly on the bottom contoured airfoil mating surface; and the 3.6 mm floor thickness callout sits in clear slot whitespace outside the hatching.

All three sheets carry Third-Angle Projection, millimetre units, ASME Y14.5-2018 interpretation, ISO 2768-mK general tolerances, document status FOR MFG, Revision Rev B2, designer Ajeet Krishnasamy, date 2026-12-17, computed CAD masses, and sheet numbering 1 OF 3 through 3 OF 3. Cutting planes A-A, B-B, and D-D are shown on their parent views and Detail C has a dashed boundary circle on Sheet 2. Every feature control frame and datum flag attaches by leader arrow, extension line, or direct placement beneath its size dimension. Vertical dimension text is offset beside each vertical dimension line and aligned text breaks the line behind it. The general note that pattern dimensions for true-position features are basic per ASME Y14.5-2018 appears on each sheet, and the Sheet 2 base construction hole pattern uses boxed basic dimensions.

</details>

<details>
<summary>Appendix C: Auto-generated Analysis Snapshot (scripts/update_readme.py)</summary>

<!-- ANALYSIS_RESULTS_START -->

### 8.1 Completed CFD, One-Way FSI, and Modal Study (Rev B)

Full report: [analysis/REPORT.md](analysis/REPORT.md). Figures: `analysis/figures/`. Metrics: `analysis/metrics/`.

- Promoted CFD grid: dx = 3.00 mm, 635 x 280 x 140 cells (24.89M cells), Protocol A Re = 200,000, 15 chord transits, final-5-transit time averaging.

| 70 m/s case | Downforce (N) | Drag (N) | C_L | C_D | L/D | Suction sep. area % | Throat sep. area % |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 731.0 | 142.1 | 0.702 | 0.136 | 5.14 | 9.88 | 0.00 |
| V2 Straight Track | 769.5 | 148.4 | 0.711 | 0.137 | 5.18 | 10.75 | 0.00 |
| V3 Wide Stance | 745.4 | 142.0 | 0.716 | 0.136 | 5.25 | 9.52 | 0.00 |
| V4 High-Load Gurney | 1113.9 | 266.3 | 1.080 | 0.258 | 4.18 | 15.39 | 0.00 |

- One-way FSI at 70 m/s (7075-T6 uprights, fixed footplates): V1 mid-span deflection 0.983 mm, tip deflection 1.405 mm, mid-span twist -0.233 deg, tip twist -0.234 deg, root fillet peak 3.78 MPa, pocket corner peak 6.52 MPa.
- V3 wide stance at 70 m/s: mid-span deflection 1.063 mm, tip deflection 0.939 mm, mid-span twist -0.199 deg, tip twist -0.198 deg, root fillet peak 5.14 MPa, pocket corner peak 7.32 MPa.
- Wide-stance change vs V1: tip deflection -33.2%, mid-span deflection 8.2%, wingtip twist -15.4%, root fillet stress 36.2%, pocket corner stress 12.2%, global aluminum peak -14.4% (negative is a reduction).

- Full-span modal first six modes: V1: 27.3 Hz first lateral sway, 49.7 Hz first vertical bending, 97.3 Hz first antisymmetric wing bending (roll), 99.0 Hz second vertical bending, 187.5 Hz second antisymmetric wing bending (roll), 211.8 Hz first torsional twist; V3: 27.7 Hz first lateral sway, 54.2 Hz first vertical bending, 90.0 Hz second vertical bending, 146.9 Hz first antisymmetric wing bending (roll), 215.4 Hz third vertical bending, 254.3 Hz second antisymmetric wing bending (roll).

- Crosswind yaw case (V4, 50 m/s, 5 deg): downforce 386.4 N, drag 115.7 N, sideforce 11.16 N, suction separation 5.54% (leeward 5.77%, windward 5.31%). Memory-capped full-span grid dx = 6.09 mm; 5 mm endplates span 1 solid voxel(s), below the 2-voxel target and not claimed realistic.

- FSI equilibrium gate: 8 solves, maximum relative force residual 8.75e-07 and moment residual 1.02e-06 (gate < 0.1%).

- Grid independence (V1, 70 m/s), relative to baseline ((refined - baseline)/baseline): 6.25 mm vs refined dx = 3.00 mm; C_L shift 53.4%, C_D shift 3.5%, L/D shift 48.2%; refined mesh resolution: endplate 2 solid voxels, throat 6.3 fluid cells, chord 86.7 cells.

Reproduce: `bash scripts/run_cfd_cases.sh` (promoted dx = 3.00 mm Protocol A cases plus the 6.25 mm V1 benchmark), then `python3 scripts/run_fsi_study.py` and `bash scripts/run_all_analysis.sh` (see analysis/REPORT.md Section 9 for modal and analytical commands).

<!-- ANALYSIS_RESULTS_END -->

</details>
