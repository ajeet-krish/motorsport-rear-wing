# GT Swan-Neck Rear Wing CAD

A parametric 9-body single-element GT rear wing assembly modeled in SolidCraft for comparative external CFD and one-way FSI studies. The master model supports rapid variant generation through named parameters, with swept and straight planforms, adjustable pylon stance, and an optional Gurney flap. All variants are watertight, interference-free, and exported as named-body assembly STEP files plus single-shell CFD wall STEP files.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-CAD-2f6fb4?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-AP214-6b7280?style=flat-square" />
  <img src="https://img.shields.io/badge/CFD-Reference_Geometry-0f766e?style=flat-square" />
  <img src="https://img.shields.io/badge/FEA-One_Way_FSI-7c3aed?style=flat-square" />
</p>

## Demo

<!-- BUILD VIDEO PLACEHOLDER: replace with assets/video/gt_wing_build.mp4 -->
> MEDIA PLACEHOLDER: build video not yet captured. Planned file: `assets/video/gt_wing_build.mp4`

<!-- HERO SCREENSHOT PLACEHOLDER: replace with assets/screenshots/master_iso.png -->
> MEDIA PLACEHOLDER: hero isometric render. Planned file: `assets/screenshots/master_iso.png`

## Project Summary

This project is a parametric CAD baseline for a single-element GT motorsport rear wing, intended for comparing several aerodynamic and structural configurations under identical CFD and one-way FSI boundary conditions. The assembly stands on two trunk-mounted feet fixed at the Z = 0 mounting datum and uses a single inverted NACA 6412-derived high-camber section with 2.0 mm blunt trailing edge. The three-station loft produces a swept, tapered crescent planform with a smooth quadratic span distribution, and all hardware is generated from the same master parameter set.

The design supports four validation variants: a swept baseline, an unswept straight planform, a wide-stance pylon configuration, and a high-load configuration with increased angle of attack and a vertical 12 mm Gurney flap. Every variant keeps the same nine body names so downstream structural loads and CFD surfaces can be mapped consistently. The wing is treated as CFRP at 1550 kg/m3 and the pylon, foot, and clevis hardware as 6061-T6 aluminum at 2700 kg/m3 for preliminary mass estimates.

## CAD Build Breakdown

### 1. Parametric Master Setup

The master file is `gt_wing_master_clean.sc`. All geometry is driven by named parameters:

| Group | Parameters |
|---|---|
| Wing planform | `wing_span`, `center_chord`, `tip_chord`, `tip_sweep_x`, `tip_dihedral_z`, `wing_aoa_deg`, `wing_z_height` |
| Wing details | `te_thickness`, `gurney_height` |
| Pylon station | `pylon_spacing`, `pylon_thickness`, `pylon_y`, `pylon_section_chord`, `pylon_le_x`, `pylon_le_z` |
| Feet | `foot_length`, `foot_width`, `foot_height` |
| Endplates | `endplate_thickness`, `endplate_length`, `endplate_height` |
| Clevis / arm details | `clevis_s0`, `clevis_floor`, `clevis_top_offset`, `arm_bottom_offset`, `arm_top_offset`, `pylon_arch_r` |

The lofted wing chord and sweep vary quadratically along span with the factor `(2*Y/wing_span)^2`, so pylon, clevis, and foot helpers are linked directly to the local wing section at `Y = +/-(pylon_spacing/2)`.

### 2. Wing Build

The wing is built as a three-station loft at Y = -700 mm, 0, and +700 mm.

- Each section uses four profile curves: a smooth upper spline, a smooth lower spline, a tangent leading-edge arc, and a 2.0 mm vertical trailing-edge line.
- Center station chord is `center_chord` with LE at X = 0, Z = `wing_z_height`.
- Tip stations use `tip_chord`, shifted aft by `tip_sweep_x` and vertically by `tip_dihedral_z`.
- `wing_main` has 6 to 12 faces depending on variant, with the airfoil surfaces classified as smooth splines and no faceted polyline strips.
- The V4 Gurney flap is added as a full-span vertical plate fused into `wing_main`, preserving the 9-body rule.

### 3. Structural Hardware Build

- **Pylons**: Extruded 12 mm thick XZ profiles with a smeared triangulated A-frame leg, two rounded triangular truss pockets (R6 corner arcs, 20.4 mm minimum rib, 35 mm diagonal strut separation), and a thick swan-neck arch with minimum 20.0 mm normal throat depth and R2.5 chamfered leading and trailing edges.
- **Clevis brackets**: 26 mm thick conformal saddle blocks trimmed flush to the actual wing upper surface, open-top U-channel slot 12.0 mm wide with 4.0 mm floor, capturing the pylon arm with 2.0 mm top recess. Cross-bolt holes are 2 x 6.5 mm through each cheek and arm at +14.0 mm normal.
- **Mounting feet**: 170 mm x 54 mm x 14 mm tapered planform feet seated flush on Z = 0, with 4 x 8.5 mm M8 clearance holes per foot at X = -120 mm and -40 mm, Y = +/-15 mm, center-to-perimeter edge distance at least 12.0 mm.
- **Endplates**: 5 mm thick compact swept hexagonal GT plates conforming to the local wing chord pitch, with R8 corner rounds, 35 mm nose overhang ahead of the local tip LE, and rear bevel past the tip TE.

### 4. Finishing and Assembly Verification

- Pylons are pocket-cut and chamfered, clevises are boolean-trimmed to the wing and boolean-carved to capture the arm, and the wing-tip and foot mating faces remain untouched.
- Every variant is checked with `measure`, face topology inspection, and pairwise `inspect.interference` plus `inspect.clearance`:
  - 9 closed watertight bodies
  - 0 solid interference
  - 0.000 mm flush contact at wing-to-endplate, clevis-to-wing, pylon-to-clevis, and pylon-to-foot interfaces
  - positive pylon-to-wing clearance around the upper surface, leading edge, and lower suction side

### 5. Variant Generation

Variants are generated from the master file by changing parameter values only. V4 additionally adds the Gurney flap as a fused feature inside `wing_main`, using the same lofted trailing-edge curve and the vertical `gurney_height` parameter.

## Product and Variant Comparison

| Variant | Description | Wing Faces | Projected XY Area (m2) | Wing Volume (cm3) | Structural Volume (cm3) | Est. Total Mass (kg) | Status |
|---|---|---:|---:|---:|---:|---:|---|
| `v1_swept_baseline` | Swept crescent baseline, AoA 8 deg, no Gurney | 8 | 0.34680 | 7301.35 | 1012.15 | 14.614 | PASS |
| `v2_straight_track` | Unswept straight planform, constant 260 mm chord | 6 | 0.36066 | 7881.41 | 1005.77 | 15.493 | PASS |
| `v3_wide_stance` | Swept baseline with pylon spacing 980 mm | 8 | 0.34680 | 7301.35 | 1018.70 | 14.631 | PASS |
| `v4_high_load_gurney` | Swept baseline, AoA 12 deg, 12 mm Gurney flap | 12 | 0.34350 | 7342.23 | 984.86 | 14.603 | PASS |

### Mass and Material Assumptions

| Group | Material | Density | Components |
|---|---|---|---|
| Wing and endplates | CFRP | 1550 kg/m3 | `wing_main`, `endplate_left`, `endplate_right` |
| Structural hardware | 6061-T6 aluminum | 2700 kg/m3 | `pylon_left`, `pylon_right`, `mount_foot_left`, `mount_foot_right`, `clevis_bracket_left`, `clevis_bracket_right` |

Structural volume in the variant table is the sum of pylons, feet, and clevises. Endplate volume is 363.80 cm3 for V1, V3, and V4, and 362.41 cm3 for V2.

## Screenshots

<!-- SCREENSHOT GALLERY PLACEHOLDER: replace each placeholder with a matched camera render -->
> MEDIA PLACEHOLDER: four matched variant renders are planned for each variant:
> `iso_front.png`, `side_xz.png`, `top_xy.png`, and `clevis_closeup.png`

| View | V1 Swept | V2 Straight | V3 Wide Stance | V4 Gurney |
|---|---|---|---|---|
| Front-quarter isometric | Placeholder | Placeholder | Placeholder | Placeholder |
| Side XZ | Placeholder | Placeholder | Placeholder | Placeholder |
| Top XY planform | Placeholder | Placeholder | Placeholder | Placeholder |
| Clevis close-up | Placeholder | Placeholder | Placeholder | Placeholder |

The verified source captures currently exist in each variant folder under `variants/<variant_code>/` and master close-ups under `screenshots/`.

## Build Video

<!-- VIDEO PLACEHOLDER: add screen recording of master build and variant generation -->
> MEDIA PLACEHOLDER: build video not yet captured.
> Planned sequence: master parameter setup, wing loft, pylon and clevis build, fixes, four variant changes, interference checks, and STEP exports.

Planned asset paths:

- `assets/video/gt_wing_build.mp4`
- `assets/video/gt_wing_build.gif` for web embedding

## Engineering Drawings

<!-- DRAWINGS PLACEHOLDER: add exported 2D assembly and component drawings -->
> MEDIA PLACEHOLDER: engineering drawings not yet created.

Planned drawing set:

- `drawings/gt_wing_master_assembly.pdf`: overall planform, side profile, and section stations
- `drawings/gt_wing_pylon_clevis_detail.pdf`: pylon throat thickness, truss pockets, clevis slot, and bolt pattern
- `drawings/gt_wing_foot_pattern.pdf`: tapered foot planform, R8 corners, 4 x M8 hole pattern, edge distances
- `drawings/gt_wing_variant_matrix.pdf`: parameter and mass comparison sheet

## Verification and Export Summary

Each variant was exported in two forms:

| Export | Purpose | Status |
|---|---|---|
| `<variant_code>_assembly.step` | 9 named solid bodies for structural FEA and mapping | PASS for all 4 |
| `<variant_code>_cfd_wall.step` | Single fused watertight outer shell for CFD wall meshing | PASS for all 4 |
| `<variant_code>.sc` | Native SolidCraft parametric design | PASS for all 4 |

Checks applied to all variants:

| Check | Result |
|---|---|
| Closed watertight bodies | 9 of 9 per variant |
| Solid interference count | 0 |
| Mating contact gaps | 0.000 mm at all structural interfaces |
| Pylon to wing upper clearance | 3.94 to 3.98 mm minimum |
| Leading-edge and lower-suction radial clearance | at least 22 mm by construction |
| V2 endplate nose margin | preserved at 35 mm ahead of unswept tip LE |
| V3 pylon and foot Y centers | +/-490 mm, clear of endplate inner faces by 183 mm |
| V4 Gurney containment | 12 mm tall vertical plate fused into wing, within endplate height |

## Bill of Materials

| # | Body | Material | Density (kg/m3) | Quantity |
|---|---|---|---:|---:|
| 1 | `wing_main` | CFRP | 1550 | 1 |
| 2 | `endplate_left` | CFRP | 1550 | 1 |
| 3 | `endplate_right` | CFRP | 1550 | 1 |
| 4 | `pylon_left` | 6061-T6 aluminum | 2700 | 1 |
| 5 | `pylon_right` | 6061-T6 aluminum | 2700 | 1 |
| 6 | `mount_foot_left` | 6061-T6 aluminum | 2700 | 1 |
| 7 | `mount_foot_right` | 6061-T6 aluminum | 2700 | 1 |
| 8 | `clevis_bracket_left` | 6061-T6 aluminum | 2700 | 1 |
| 9 | `clevis_bracket_right` | 6061-T6 aluminum | 2700 | 1 |

## Planned CFD and One-Way FSI Workflow

| Step | Description | Status |
|---|---|---|
| CFD geometry preparation | Export and mesh the single-body `_cfd_wall.step` outer shell | Geometry ready |
| External aerodynamics | Compare projected XY reference area normalized CL and CD across V1 to V4 | Planned |
| Pressure mapping | Map CFD surface pressure and shear onto named-body FEA geometry | Planned |
| Structural FEA | Fixed trunk foot faces at Z = 0, apply aero loads, validate strength and stiffness | Planned |
| Design comparison | Rank variants by downforce, drag, mass, and structural response | Planned |

## Media Assets

| Asset | Format | Description | Status |
|---|---|---|---|
| Master isometric render | PNG | 9-body master assembly overview | Placeholder |
| Variant screenshots | PNG | 4 matched views x 4 variants | Placeholder |
| Build video | MP4 / GIF | Parametric build and verification walkthrough | Placeholder |
| Engineering drawings | PDF | Assembly, pylon clevis detail, foot pattern, variant matrix | Placeholder |
| Existing verification captures | PNG | Source renders currently stored in `screenshots/` and `variants/` | Available |

## Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft | Parametric CAD modeling, boolean operations, variants, STEP export |
| STEP AP214 | Named-body assembly exchange and CFD fused wall export |
| Markdown | Project documentation and variant comparison |
| CFD / FEA | External aerodynamics and one-way fluid-structure interaction comparison |

## Project Structure

- `README.md`: project overview and variant summary
- `.gitignore`: local OS and editor ignores
- `gt_wing_master_clean.sc`: clean parametric master design
- `gt_wing_master_clean.step`: master STEP export
- `gt_wing_baseline_swept.sc` / `.step`: pre-clean baseline archive
- `swan_neck_wing_drs.sc` / STEP files: earlier two-element DRS concept
- `references/`: GT wing reference images
- `screenshots/`: master and earlier design verification renders
- `variants/`:
  - `v1_swept_baseline/`
  - `v2_straight_track/`
  - `v3_wide_stance/`
  - `v4_high_load_gurney/`
  - each folder holds the native variant, assembly STEP, CFD wall STEP, and four matched screenshots
- `assets/`: planned media directory for hero renders and build video
- `drawings/`: planned engineering drawing directory

## References

1. NACA 4-digit airfoil geometry, Abbott and von Doenhoff, Theory of Wing Sections.
2. SolidCraft parametric modeling reference documentation.
3. ASME Y14.5-2018, Dimensioning and Tolerancing.
4. GT wing and swan-neck pylon reference images in `references/`.
