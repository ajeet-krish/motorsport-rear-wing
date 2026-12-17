# GT Swan-Neck Rear Wing: Rev B Release Technical Report

## 1. Title and Executive Summary

This report documents the Rev B release of the GT swan-neck rear wing CAD assembly, the four variant CFD and FSI reference configurations, the ASME Y14.5-2018 drawing package, and the verification evidence behind the released geometry.

A rear wing on a closed-wheel GT car must generate downforce with the lowest and cleanest possible suction surface while carrying the resulting bending and drag loads into the trunk structure. A conventional underside pylon interrupts that suction surface, promotes separation at the wing underside, and reduces usable downforce. The swan-neck architecture resolves this conflict: the upright stands ahead of the wing leading edge, arches over the leading edge with a clear throat gap, and transfers load into the mainplane through an upper clevis saddle bonded to the pressure side of the wing. The wing suction underside remains uninterrupted across the full span.

The Rev B geometry update consolidates manufacturing detail without changing the aerodynamic planform or the variant study intent: the pylon and base footplate are now one monolithic 7075-T6 swan-neck upright with an R2.0 root blend; the upper clevis has 35 degree aero bevel noses, 0.8 mm exposed outer edge chamfers, continuous planar cheek top faces, and a 12.50 mm tongue slot giving 0.25 mm axial clearance per side over the 12.00 mm upright tongue; and the swan-neck arch profile has been rebuilt as a smooth tangent spline and arc profile with the rear edge inflection removed. All four variants remain closed, watertight, interference-free, and symmetric about the vehicle centerplane.

The released coordinate system is right-handed with the origin at the trunk mounting plane below the wing leading edge reference:

| Axis | Direction | Reference |
|---|---|---|
| X | Chordwise, positive toward the trailing edge | Wing leading edge at X = 0 |
| Y | Spanwise, positive to the right | Vehicle centerplane at Y = 0 |
| Z | Vertical, positive up | Trunk mounting plane at Z = 0 |

All dimensional data are in millimetres and degrees. Mass is reported in kilograms using CFRP at 1550 kg/m3 and 7075-T6 aluminum at 2810 kg/m3.

The Rev B release candidate is `v4_high_load_gurney`, documented by autonomous drawing package `drawings/swan_neck_wing_drawing_package_revB.pdf`. The package is authorised for manufacturing as a drawing status of FOR MFG with approval marked N/A for review. The four study variants are:

- V1 Swept Baseline: swept crescent planform, 8 degree incidence, 680 mm upright stance, no Gurney flap.
- V2 Straight Track: unswept constant-chord planform, 8 degree incidence, 680 mm stance, no Gurney flap.
- V3 Wide Stance: swept crescent planform, 8 degree incidence, 980 mm stance, no Gurney flap.
- V4 High-Load Gurney: swept crescent planform, 12 degree incidence, 680 mm stance, integral 12 mm Gurney flap.

## 2. Hero Figures

![V4 high-load swan-neck rear wing front three-quarter view](screenshots/v4_high_load_gurney_iso_front.png)

*Figure 1. V4 high-load release configuration, front three-quarter view. Mainplane and endplates are matte CFRP charcoal; monolithic uprights and upper clevises are satin 7075-T6 aluminum.*

![V4 high-load swan-neck rear wing rear three-quarter view](screenshots/v4_high_load_gurney_iso_rear.png)

*Figure 2. V4 high-load release configuration, rear three-quarter view showing the unobstructed suction underside and trailing edge.*

## 3. Design Requirements and Coordinate System

| Requirement | Rev B Value or Basis |
|---|---|
| Overall wingspan | 1400.0 mm |
| Root chord / tip chord | 260.0 mm / 230.0 mm (V2 tip chord 260.0 mm) |
| Leading-edge sweep offset | 35.0 mm at tip for V1, V3, V4; 0 mm for V2 |
| Nominal angle of attack | 8.0 degrees for V1 to V3; 12.0 degrees for V4 |
| Wing leading-edge height above mounting plane | 240.0 mm parameter datum, wing lowest point 224.8 mm on V4 |
| Upright stance, center to center | 680.0 mm for V1, V2, V4; 980.0 mm for V3 |
| Endplate envelope | 340.0 mm nominal length, 155.0 mm nominal height, 5.0 mm thickness |
| Base footplate envelope | 170.0 mm nominal length, 54.0 mm width, 14.0 mm height, tapered R8 nose |
| Maximum V4 assembly height | 318.80 mm above Z = 0 at endplate top |
| Leading-edge throat clearance target | at least 8.0 mm; measured minimum 17.486 mm on V3 |
| Tongue to slot running clearance target | 0.25 mm per side at nominal; measured 0.250 mm |
| Target load basis | External downforce and drag load case mapped from CFD surface pressure and shear through one-way FSI; comparative study basis, not a certified load case |
| General tolerances | ISO 2768-mK; ASME Y14.5-2018 for GD&T interpretation |

### Material Property Assumptions

| Material | Density | Applied Components |
|---|---:|---|
| Autoclave CFRP composite | 1550 kg/m3 | `wing_main`, `endplate_left`, `endplate_right`, integral V4 Gurney flap |
| 7075-T6 aluminum alloy | 2810 kg/m3 | `swan_neck_upright_left/right`, `clevis_bracket_left/right` |
| Reference steel fasteners | Not modeled | Clevis shear bolts and base mounting bolts; listed as REF in the drawing BOM and excluded from computed dry mass |

The 7075-T6 density supersedes the earlier 6061-T6 2700 kg/m3 assumption used in the pre-Rev B notes. The geometry revision and material update change the V4 dry assembly mass from the legacy 14.603 kg estimate to 14.628 kg.

## 4. Parametric Variant Matrix

All values in this section are measured from the final Rev B CAD files and recorded in `audit/verification.json`.

| Variant | Span (mm) | Root / Tip Chord (mm) | LE Sweep (mm / deg) | AoA (deg) | Upright Stance (mm) | Gurney (mm) | Projected Planform Area (m2) | Wetted Aero Area (m2) | Dry Mass (kg) |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| V1 Swept Baseline | 1400 | 260 / 230 | 35 / 2.862 | 8 | 680 | 0 | 0.34687 | 1.0601 | 14.701 |
| V2 Straight Track | 1400 | 260 / 260 | 0 / 0.000 | 8 | 680 | 0 | 0.36072 | 1.0876 | 15.615 |
| V3 Wide Stance | 1400 | 260 / 230 | 35 / 2.862 | 8 | 980 | 0 | 0.34687 | 1.0580 | 14.681 |
| V4 High-Load Gurney | 1400 | 260 / 230 | 35 / 2.862 | 12 | 680 | 12 | 0.34354 | 1.0922 | 14.628 |

### Component Volumes

| Component | Material | V1 (cm3) | V2 (cm3) | V3 (cm3) | V4 (cm3) |
|---|---|---:|---:|---:|---:|
| Mainplane `wing_main`, integral Gurney on V4 | CFRP | 7301.35 | 7881.41 | 7301.35 | 7342.23 |
| Endplates, 2X total | CFRP | 363.80 | 362.41 | 363.80 | 363.80 |
| Swan-neck uprights, 2X total, footplates included | 7075-T6 | 910.64 | 916.93 | 903.52 | 861.70 |
| Upper clevis mounts, 2X total | 7075-T6 | 92.93 | 92.78 | 93.09 | 93.51 |
| Modeled total | Mixed | 8669.72 | 9253.53 | 8661.76 | 8661.24 |

The dry mass of each variant is the sum of CFRP and 7075-T6 masses from these exact CAD volumes. The V1 CFRP mass is 11.881 kg and aluminum mass is 2.820 kg; V2 is 12.778 kg CFRP and 2.837 kg aluminum; V3 is 11.881 kg CFRP and 2.800 kg aluminum; V4 is 11.944 kg CFRP and 2.684 kg aluminum.

### Matched Planform Comparison

| | |
|---|---|
| ![V1 planform](screenshots/v1_swept_baseline_top_planform.png) **V1 Swept Baseline** | ![V2 planform](screenshots/v2_straight_track_top_planform.png) **V2 Straight Track** |
| ![V3 planform](screenshots/v3_wide_stance_top_planform.png) **V3 Wide Stance** | ![V4 planform](screenshots/v4_high_load_gurney_top_planform.png) **V4 High-Load Gurney** |

### Matched Side Profile Comparison

| | |
|---|---|
| ![V1 side profile](screenshots/v1_swept_baseline_side_xz.png) **V1 Swept Baseline** | ![V2 side profile](screenshots/v2_straight_track_side_xz.png) **V2 Straight Track** |
| ![V3 side profile](screenshots/v3_wide_stance_side_xz.png) **V3 Wide Stance** | ![V4 side profile](screenshots/v4_high_load_gurney_side_xz.png) **V4 High-Load Gurney** |

All sixteen variant views in `screenshots/` were rendered from the Rev B STL exports under matched studio lighting with 11.9 to 14.2 percent measured margin on each side of the content bounding box.

## 5. Mechanical Architecture and DFM Analysis

### Aerodynamic and Structural Load Path

The upper clevis is bonded to local composite hardpoints on the wing pressure side and carries the wing lift and drag reactions through two coaxial 6.50 mm shear bolts into the upright tongue. The tongue is an integral feature of the swan-neck upright. Bending from the wing offset and drag load travels down the upright blade, through the R2.0 root blend, into the horizontal base footplate, and through four M8 base mounting clearances into the trunk mounting plane at Z = 0.

The suction underside is never pierced by a support. The upright arch is a constant radius throat around the wing leading-edge station: 22.782 mm on V1 and V4, 23.419 mm on V2, and 22.095 mm on V3. The resulting minimum radial clearance to the wing leading edge across the upright thickness band is 18.002 mm on V1, 18.828 mm on V2, 17.486 mm on V3, and 17.991 mm on V4. All exceed the 8.0 mm minimum target and leave the lower surface and its boundary layer uninterrupted.

The clevis tongue sits at 4.0 mm normal offset from the wing upper surface at the tongue underside. The 0.25 mm per side axial running clearance between the 12.00 mm tongue and the 12.50 mm clevis slot prevents a press fit or galling after hard anodize while keeping the shear bolts in bearing rather than binding the joint. The bolts are tightened with nylon-insert locknuts.

### Component Breakdown and Manufacturing Plan

| Assembly Group | Rev B Configuration | Manufacturing Route |
|---|---|---|
| Mainplane `wing_main` | Single inverted high-camber element lofted through three span stations, 2.0 mm blunt trailing edge, integral full-span Gurney flap on V4 | Autoclave cured CFRP skin with internal foam or honeycomb core; local hardpoints at clevis and tip interfaces; bonded endplates and clevis saddles |
| Endplates, `endplate_left/right` | 5 mm swept hexagonal plates conforming to local tip chord pitch | Autoclave cured CFRP, bonded to wing tip faces |
| Swan-neck uprights, `swan_neck_upright_left/right` | Monolithic 7075-T6 part combining the curved upright blade, upper clevis tongue, and tapered base footplate; R2.0 root fillet; two triangular weight-relief through pockets | 5-axis CNC machined from 7075-T6 billet; pockets and root blend machined before finish; hard black anodize per MIL-A-8625 Type III with shear-bolt bores masked if reamed |
| Upper clevis mounts, `clevis_bracket_left/right` | U-channel saddle with 12.50 mm slot, 10.75 mm cheek walls, 3.8 mm nominal floor, 35 degree aero bevel noses at leading and trailing ends, 0.8 mm chamfers on exposed outer edges, 2X coaxial 6.50 mm H7 bores | 5-axis CNC machined from 7075-T6; contoured bottom surface abraded or grit blasted before structural epoxy bonding; hard black anodize per MIL-A-8625 Type III with bonding face masked |
| Reference hardware | 2X clevis shear bolts with nylon-insert locknuts per side; 4X M8 base bolts per footplate | Purchased steel or aerospace alloy hardware; not modeled in CAD; excluded from dry mass |

Rev B geometry changes applied to all four variants:

1. Monolithic upright: each `pylon_*` and `mount_foot_*` pair is unioned into `swan_neck_upright_left/right`. Each variant now has seven bodies: `wing_main`, `endplate_left`, `endplate_right`, `swan_neck_upright_left`, `swan_neck_upright_right`, `clevis_bracket_left`, and `clevis_bracket_right`.
2. Clevis DFM: cheek profile rebuilt with a straight planar top face per cheek and 35 degree leading and trailing aero bevels. Exposed outer edges are chamfered 0.80 mm, excluding bolt bores and the inner slot. The slot is cut and carved with a 0.25 mm tool offset, giving a 12.50 mm slot over the 12.00 mm tongue.
3. Arch smoothing: the pylon profile was reconstructed with dense cubic spline sampling on the outer profile and a circular throat arc centred on the leading-edge station with radius `pylon_arch_r`, blended into a tangent rear edge. The previous local rear-edge inflection behind the upper pocket is removed.
4. Root blend: a 2.0 mm fillet runs around the full closed loop where the upright blade meets the footplate top face, preserving the Z = 0 mounting plane and all bolt-hole rims.
5. Base footplate and pylon front clearance: the upright base front was moved 4 mm aft relative to the legacy profile to provide a full width fillet land on the tapered footplate nose without altering the footplate footprint or bolt pattern.

### Engineering Detail Close-Up Gallery

![Streamlined upper clevis and swan-neck arch detail](screenshots/detail_clevis_swan_neck.png)

*Figure 3. V4 streamlined upper clevis with 35 degree aero bevels, planar cheek top faces, coaxial shear-bolt bores, and smooth swan-neck arch over the leading edge.*

![CNC upright pockets, root fillet, and base footplate detail](screenshots/detail_upright_footplate.png)

*Figure 4. V4 monolithic 7075-T6 upright showing the triangular weight-relief pockets, R2.0 root fillet, and the base footplate bolt pattern; the inset shows the full four-hole base pattern from the underside.*

![V4 trailing edge Gurney flap and endplate junction detail](screenshots/detail_v4_gurney_flap.png)

*Figure 5. V4 integral 12 mm Gurney flap region at the trailing edge and endplate junction.*

## 6. Geometry Verification and CAD Audit

The audit below was measured on the final Rev B SolidCraft files and is stored in `audit/verification.json`.

| Check | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Closed watertight bodies | 7 of 7 | 7 of 7 | 7 of 7 | 7 of 7 |
| Pairwise solid interferences | 0 | 0 | 0 | 0 |
| Clevis tongue to slot side clearance (mm) | 0.250 | 0.250 | 0.250 | 0.250 |
| Leading-edge throat clearance (mm) | 18.002 | 18.828 | 17.486 | 17.991 |
| Root fillet radius (mm) | 2.0 | 2.0 | 2.0 | 2.0 |
| Clevis nose bevel angle (deg) | 35 | 35 | 35 | 35 |
| Clevis outer edge chamfer (mm) | 0.8 | 0.8 | 0.8 | 0.8 |
| Clevis slot width (mm) | 12.50 | 12.50 | 12.50 | 12.50 |
| Centerline G1 symmetry | PASS | PASS | PASS | PASS |
| Minimum clearance between upright and wing at tongue (mm) | 3.667 | 3.694 | 3.664 | 3.655 |

Centerline symmetry was verified on `wing_main` for all variants. The lofted wing surface is continuous across the vehicle centerplane with no midspan seam edge; the spanwise sweep, chord and dihedral distributions are even functions of Y, and surface normal sampling across Y = 0 shows G1 tangency with no sharp midspan kink on the swept variants V1, V3, and V4, or the straight V2 variant.

The throat clearance values are the minimum radial distance between the concave inner throat cylinder and the wing leading-edge surface over the 12 mm upright thickness band, measured on the high-resolution wing tessellation and the final upright arc radius.

### STEP Export Matrix

| Export | V1 | V2 | V3 | V4 | Purpose |
|---|---|---|---|---|---|
| Native parametric model | `variants/<variant>/<variant>.sc` | Yes | Yes | Yes | Parametric source with appearances and Rev B timeline |
| Assembly STEP | `variants/<variant>/<variant>_assembly.step` | Yes | Yes | Yes | Seven named closed solids for structural mapping |
| CFD wall STEP | `variants/<variant>/<variant>_cfd_wall.step` | Yes | Yes | Yes | Single watertight outer shell for external aerodynamic meshing |
| CFD wall clean STEP | `variants/<variant>/<variant>_cfd_wall_clean.step` | Yes | Yes | Yes | Same single-shell external wall export |
| Master model | `gt_wing_master_clean.sc` and `.step` | Synchronised to V1 Rev B | | | Master reference copy |

The CFD wall STEP files are generated from a temporary clearance-closed fuse of the Rev B bodies so the external aerodynamic shell is one closed watertight solid. The assembly and part files retain the 0.25 mm running clearance and the separate named bodies. The legacy files `gt_wing_baseline_swept.*` and `swan_neck_wing_drs.*` are retained unchanged as archive.

## 7. ASME Y14.5 Engineering Drawings and GD&T Strategy

Three standalone single-sheet A3 landscape sheets were generated from the V4 Rev B release geometry and exported as vector PDF and 300 DPI PNG at 4961 x 3508 pixels. The PDFs contain vector linework and embedded text with zero raster images. The merged package is `drawings/swan_neck_wing_drawing_package_revB.pdf`.

### Sheet 1: RW-101-ASSY, Assembly

![RW-101-ASSY sheet preview](drawings/RW-101-ASSY.png)

The assembly sheet contains top planform, front view, Section A-A through the upright and clevis centerline at Y = -340, and an isometric reference view with hidden lines removed. It includes the BOM, the four-variant configuration table, the four specified general assembly notes, the general basic-dimension note, and non-crossing item balloons 1 through 5 for mainplane, endplates, swan-neck uprights, upper clevis mounts, and integral Gurney flap.

### Sheet 2: RW-101-001, Swan-Neck Upright

![RW-101-001 sheet preview](drawings/RW-101-001.png)

| Datum or Control | Feature | Applied Tolerance |
|---|---|---|
| Datum A | Flat bottom mounting plane of base footplate at Z = 0 | Flatness 0.05 |
| Datum B | Primary front left base mounting bolt hole | Perpendicularity Ø0.05 to A |
| Datum C | Secondary rear left base mounting bolt hole | True Position Ø0.10 to A and B |
| Remaining base holes, 2X | Opposite side base mounting holes | True Position Ø0.20 (M) to A, B, C |
| Blade centerplane and tongue faces | Upright blade and clevis tongue faces | Perpendicularity 0.10 to A; Symmetry/Position 0.15 to A, B, C |
| 2X upper clevis shear-bolt holes | Tongue shear-bolt holes | Perpendicularity Ø0.05 to tongue cheek face; True Position Ø0.10 (M) to A, B, C |

The sheet also controls the 12.00 mm tongue thickness with a fit tolerance of -0.05 / -0.15 for slip fit inside the 12.50 mm clevis slot, the 6.50 mm H7 reamed bores, the 1.5D minimum edge distance, and both pocket envelopes with R6.0 corner radii. General tolerance is ISO 2768-mK. Surface finish is Ra 1.6 µm on Datum A, clevis tongue faces, and shear-bolt bores, and Ra 3.2 µm elsewhere. Break sharp edges 0.5 mm maximum. Finish is hard black anodize per MIL-A-8625 Type III, masking shear-bolt bores if reamed fit.

### Sheet 3: RW-101-002, Upper Clevis Mount

![RW-101-002 sheet preview](drawings/RW-101-002.png)

| Datum or Control | Feature | Applied Tolerance |
|---|---|---|
| Datum A | Primary slot side cheek inner face | Flatness 0.025 |
| Datum B | Front coaxial shear-bolt bore axis, 2X coaxial | Perpendicularity Ø0.025 to A |
| Datum C | Rear coaxial shear-bolt bore axis, 2X coaxial | True Position Ø0.05 to A and B; Coaxiality across both cheeks |
| Opposing inner slot cheek face | Second slot side wall | Parallelism 0.05 to A |
| Contoured bottom airfoil interface | Bottom bonding contour | Profile of a Surface 0.15 to A, B, C |

The slot width is dimensioned 12.50 mm with +0.15 / +0.05 clearance over the upright tongue. General tolerance is ISO 2768-mK. Surface finish is Ra 1.6 µm on inner slot faces and coaxial bores, and Ra 3.2 µm elsewhere. Grit blast or abrade the bottom contour before structural bonding. Finish is hard black anodize per MIL-A-8625 Type III with the bottom bonding face masked.

All three sheets carry Third-Angle Projection symbols, millimetre units, ASME Y14.5-2018 interpretation, ISO 2768-mK general tolerances, document status FOR MFG, Revision Rev B, designer Ajeet Krishnasamy, date 2026-12-17, exact computed CAD masses, and sheet numbering 1 OF 3 through 3 OF 3. Cutting planes A-A, B-B and D-D are shown on their parent views and detail C has a dashed boundary circle on Sheet 2 side view. Every feature control frame and datum flag is attached by leader arrow, extension line, or direct placement beneath its size dimension. The general note that all pattern dimensions controlling true position features are basic per ASME Y14.5-2018 appears on each sheet, and the base construction hole pattern on Sheet 2 uses boxed basic dimensions.

## 8. Aerodynamic CFD and Structural FSI Analysis Hand-Off

The external aerodynamic hand-off geometry for each variant is the single closed shell `variants/<variant>/<variant>_cfd_wall_clean.step` or `variants/<variant>/<variant>_cfd_wall.step`. The shell is zero-gap and watertight, with the integral V4 Gurney flap included in `v4_high_load_gurney_cfd_wall_clean.step`. Structural and fluid-structure load mapping uses the seven named bodies in `variants/<variant>/<variant>_assembly.step`:

1. CFD geometry preparation: import the single-shell wall STEP into the external flow domain and mesh the wing, uprights, endplates and clevises as no-slip walls. The suction underside remains unobstructed.
2. External aerodynamic simulation: apply a freestream inlet velocity and outlet pressure boundary on a domain sized for ground-clearance external flow; use the projected planform area in Section 4 as the reference area for normalised lift, downforce and drag coefficients. The four variants share identical far-field boundary conditions and mesh strategy for side-by-side comparison.
3. Pressure and shear mapping: map CFD surface pressure and wall shear onto the named bodies of the assembly STEP for one-way FSI. The upper clevis and tongue interface is the primary shear transfer path; the four base footplate bolt rims and flat bottom plane at Z = 0 are the fixed structural boundary.
4. Structural FEA: fix the four base mounting hole regions and Z = 0 footplate plane, apply mapped aerodynamic pressure and shear, and evaluate upright root stress at the R2.0 fillet, tongue bearing stress at the 6.50 mm shear bolts, and wing deflection at the tip endplates.
5. Verification loop: compare variant rankings for downforce, drag, mass, maximum deflection and root stress, and feed any required local reinforcement back into hardpoint sizing without altering the suction-side surface.

No CFD or FSI result notebooks are committed in this repository at the Rev B release; the geometry, STEP exports, audit data and this hand-off specification are complete, and the simulation results remain a downstream hand-off task. Reproduction steps:

1. Validate any native model with the SolidCraft CLI evaluation command on the variant `.sc` file and inspect body closure, volume and mass.
2. Regenerate all drawing PDFs and 300 DPI PNGs by installing `reportlab` and `pymupdf` in the Python environment and running `python scripts/generate_drawings.py all`, then merge the three single-sheet PDFs into the package PDF.
3. Regenerate the matched screenshot set by running the Blender render definitions and `python scripts/compose_screenshots.py` with the final STL exports.

## References

1. ASME Y14.5-2018, Dimensioning and Tolerancing.
2. ISO 2768-1 and ISO 2768-2, General tolerances, class mK.
3. Katz, J., Race Car Aerodynamics: Designing for Speed, Bentley Publishers.
4. Abbott, I. H. and von Doenhoff, A. E., Theory of Wing Sections, Dover Publications.
5. MIL-A-8625, Anodic Coatings for Aluminum and Aluminum Alloys, Type III hard anodize.
6. SolidCraft parametric CAD command reference and native document format used for the Rev B build.

## Project Structure

- `README.md`: this technical report.
- `audit/verification.json`: exact Rev B verification, mass, area, clearance and deliverable audit data.
- `docs/variant_comparison.md`: variant comparison table mirrored from the audit.
- `gt_wing_master_clean.sc` and `.step`: master model synchronised to V1 Rev B.
- `variants/<variant>/`: Rev B native `.sc`, assembly STEP, CFD wall STEP, CFD wall clean STEP, and the retained legacy close-up screenshots in each variant folder.
- `drawings/`: three standalone A3 vector PDFs, three 300 DPI PNG previews, and the merged Rev B package PDF.
- `screenshots/`: sixteen matched variant report views and three detail close-ups.
- `scripts/`: reproducible drawing, screenshot composition, geometry slice and audit helper inputs.
- `references/`: GT wing and swan-neck reference images.
- `gt_wing_baseline_swept.sc/.step` and `swan_neck_wing_drs.sc/.step`: retained pre-Rev B archive files.
