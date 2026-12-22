"""Staged Blender render suite for the locked GT Swan-Neck Rear Wing Rev B.

Runs headlessly with Blender 5.2.3 LTS and Apple Silicon Cycles Metal GPU.

Usage:
  blender -b --factory-startup --python scripts/render_gt_rear_wing.py -- --mode draft
  blender -b --factory-startup --python scripts/render_gt_rear_wing.py -- --mode final
  blender -b --factory-startup --python scripts/render_gt_rear_wing.py -- --mode final --shots 01_hero_front_34

Strict CAD scope: only the seven Rev B bodies from V1 Swept Baseline are rendered.
The locked CAD files are untouched.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import studio_base as sb  # noqa: E402

BASE_GLB = ROOT / "exports" / "v1_swept_baseline_revb.glb"
FINAL_DIR = ROOT / "renders" / "gt_rear_wing"
DRAFT_DIR = FINAL_DIR / "drafts"

BODY_NAMES = [
    "wing_main",
    "endplate_left",
    "endplate_right",
    "swan_neck_upright_left",
    "swan_neck_upright_right",
    "clevis_bracket_left",
    "clevis_bracket_right",
]

SHOTS = [
    {
        "id": "01_hero_front_34",
        "file": "01_hero_front_34.png",
        "variant": "base",
        "preset": "dark_studio",
        "resolution": (2400, 1800),
        "lens": 50.0,
        "cam_dir": (-0.50, 0.55, 0.50),
        "target": (0.06, 0.0, 0.18),
        "dof": False,
        "macro_catchlight": False,
        "description": "High front-right 3/4 hero view of V1 looking down toward the rear wing, showing the carbon mainplane, billet swan-neck uprights, and crimson clevises.",
    },
    {
        "id": "02_rear_34_flap",
        "file": "02_rear_34_flap.png",
        "variant": "base",
        "preset": "dark_studio",
        "resolution": (2400, 1800),
        "lens": 50.0,
        "cam_dir": (0.55, 0.80, 0.12),
        "dof": False,
        "macro_catchlight": False,
        "description": "Rear-right 3/4 view of the single mainplane trailing edge, endplate profile, swan-neck arch, and crimson clevises. No upper flap or slot gap exists on V1.",
    },
    {
        "id": "04_macro_slot_gap",
        "file": "04_macro_slot_gap.png",
        "variant": "base",
        "preset": "dark_studio",
        "resolution": (2400, 1800),
        "lens": 85.0,
        "cam_dir": (-0.72, -0.62, -0.04),
        "target": (0.10, -0.34, 0.255),
        "frame_radius": 0.17,
        "light_objects": ["clevis_bracket_left", "swan_neck_upright_left", "wing_main"],
        "dof": True,
        "fstop": 8.0,
        "macro_catchlight": True,
        "description": "Tight 85 mm macro of the left crimson clevis saddle, machined swan-neck nose, and leading-edge throat. No slot gap exists on V1.",
    },
    {
        "id": "05_exploded_wing",
        "file": "05_exploded_wing.png",
        "variant": "base",
        "preset": "light_editorial",
        "resolution": (2560, 1440),
        "lens": 40.0,
        "cam_dir": (-0.82, -0.50, 0.24),
        "fill_height": 0.90,
        "fill_width": 0.95,
        "dof": False,
        "macro_catchlight": False,
        "moves": {
            "endplate_left": (0.0, -0.220, 0.0),
            "endplate_right": (0.0, 0.220, 0.0),
            "clevis_bracket_left": (0.0, 0.0, 0.085),
            "clevis_bracket_right": (0.0, 0.0, 0.085),
            "swan_neck_upright_left": (0.0, 0.0, 0.190),
            "swan_neck_upright_right": (0.0, 0.0, 0.190),
        },
        "description": "Wide 16:9 exploded view of the seven real Rev B bodies: mainplane anchored, endplates outward +/-220 mm Y, clevises +85 mm Z, uprights +190 mm Z. No flap, ribs, spar, or bolts.",
    },
    {
        "id": "06_parts/part_swan_neck_upright",
        "file": "06_parts/part_swan_neck_upright.png",
        "variant": "base",
        "preset": "dark_studio",
        "resolution": (2400, 1800),
        "lens": 85.0,
        "cam_dir": (-0.55, -0.78, 0.30),
        "frame_objects": ["swan_neck_upright_left", "clevis_bracket_left"],
        "hide_others": True,
        "dof": True,
        "fstop": 8.0,
        "macro_catchlight": True,
        "description": "Isolated left billet swan-neck upright with its paired crimson clevis in assembled relation. Shows weight-relief pockets, root fillet, footplate, and aero leading edge.",
    },
    {
        "id": "06_parts/part_endplate",
        "file": "06_parts/part_endplate.png",
        "variant": "base",
        "preset": "light_editorial",
        "resolution": (2400, 1800),
        "lens": 85.0,
        "cam_dir": (-0.65, 0.72, 0.22),
        "frame_objects": ["endplate_right"],
        "hide_others": True,
        "dof": True,
        "fstop": 8.0,
        "macro_catchlight": False,
        "description": "Isolated plain swept carbon endplate showing its profile and 5 mm thickness. Rev B CAD has no mounting bosses, louvers, or flap-angle adjustment slots.",
    },
]


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    parser = argparse.ArgumentParser(description="Render the GT rear wing staged suite")
    parser.add_argument("--mode", choices=["draft", "final", "both"], default="final")
    parser.add_argument(
        "--shots", nargs="*", default=None, help="Optional shot ids to render"
    )
    parser.add_argument("--draft-width", type=int, default=960)
    parser.add_argument("--draft-samples", type=int, default=64)
    parser.add_argument("--final-samples", type=int, default=256)
    return parser.parse_args(argv)


def import_assembly():
    if not BASE_GLB.exists():
        raise FileNotFoundError(f"Missing V1 GLB: {BASE_GLB}")
    bpy.ops.import_scene.gltf(filepath=str(BASE_GLB))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    return meshes


def assign_suite_materials(objects, mats):
    for obj in objects:
        name = obj.name
        if name == "wing_main":
            sb.apply_material(obj, mats["carbon_2x2_twill"])
        elif name.startswith("endplate"):
            sb.apply_material(obj, mats["carbon_2x2_twill_xz"])
        elif name.startswith("swan_neck"):
            sb.apply_material(obj, mats["al_7075_satin"])
        elif name.startswith("clevis"):
            sb.apply_material(obj, mats["anodized_crimson"])
        else:
            raise KeyError(f"Unexpected body in assembly: {name}")


def apply_moves(objects, moves):
    if not moves:
        return
    by_name = {o.name: o for o in objects}
    for name, offset in moves.items():
        if name not in by_name:
            raise KeyError(f"Move target {name!r} not found")
        by_name[name].matrix_world = (
            Matrix.Translation(Vector(offset)) @ by_name[name].matrix_world
        )


def render_shot(shot: dict, mode: str, args):
    is_draft = mode == "draft"
    if is_draft:
        w, h = shot["resolution"]
        scale = args.draft_width / float(w)
        resolution = (args.draft_width, max(1, round(h * scale)))
        samples = args.draft_samples
        adaptive = 0.020
        out_dir = DRAFT_DIR
        out_path = out_dir / shot["file"]
        png_path = out_path.with_name(out_path.stem + "_draft.png")
    else:
        resolution = shot["resolution"]
        samples = args.final_samples
        adaptive = 0.012
        out_dir = FINAL_DIR
        png_path = out_dir / shot["file"]

    sb.clear_scene()
    scene = sb.setup_scene(
        resolution=resolution,
        samples=samples,
        adaptive_threshold=adaptive,
        transparent=False,
    )
    mats = sb.create_material_library()
    objects = import_assembly()
    assign_suite_materials(objects, mats)
    apply_moves(objects, shot.get("moves", {}))

    by_name = {o.name: o for o in objects}
    frame_names = shot.get("frame_objects")
    hide_others = shot.get("hide_others", False)
    if hide_others and frame_names:
        keep = set(frame_names)
        for obj in objects:
            if obj.name not in keep:
                obj.hide_render = True
    visible = [o for o in objects if not o.hide_render]
    if frame_names:
        frame_objs = [by_name[n] for n in frame_names if n in by_name]
    else:
        frame_objs = visible

    target = shot.get("target")
    if target is not None:
        target = Vector(target)
    frame_radius = shot.get("frame_radius")
    if target is not None and frame_radius is not None:
        cam_info = sb.setup_camera(
            lens=shot["lens"],
            cam_dir=shot["cam_dir"],
            target=target,
            frame_radius=frame_radius,
            resolution=resolution,
            fill_height=shot.get("fill_height", 0.78),
            fill_width=shot.get("fill_width", 0.90),
            mode=shot.get("camera_mode", "PERSP"),
            dof=shot.get("dof", False),
            fstop=shot.get("fstop", 8.0),
            focus_point=target,
        )
    else:
        cam_info = sb.setup_camera(
            lens=shot["lens"],
            cam_dir=shot["cam_dir"],
            target=target,
            objects=frame_objs,
            resolution=resolution,
            fill_height=shot.get("fill_height", 0.78),
            fill_width=shot.get("fill_width", 0.90),
            mode=shot.get("camera_mode", "PERSP"),
            dof=shot.get("dof", False),
            fstop=shot.get("fstop", 8.0),
        )

    light_names = shot.get("light_objects")
    if light_names:
        light_objs = [
            by_name[n]
            for n in light_names
            if n in by_name and not by_name[n].hide_render
        ]
    else:
        light_objs = visible
    lo, hi = sb.world_bbox(light_objs)
    light_radius = max(hi - lo) * 0.5

    rig = sb.build_studio(
        shot["preset"],
        cam_info["target"],
        shot["cam_dir"],
        light_radius,
        macro_catchlight=shot.get("macro_catchlight", False),
        transparent=False,
    )

    png_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sb.render_png(str(png_path), scene=scene)
    render_seconds = time.time() - t0
    webp_path = None
    if not is_draft:
        webp_path = str(png_path.with_suffix(".webp"))
        sb.save_webp_from_png(str(png_path), webp_path, quality=90, scene=scene)

    info = {
        "id": shot["id"],
        "file": shot["file"],
        "mode": mode,
        "variant": shot["variant"],
        "preset": shot["preset"],
        "resolution": list(resolution),
        "samples": samples,
        "adaptive_threshold": adaptive,
        "lens_mm": shot["lens"],
        "camera_dir": list(shot["cam_dir"]),
        "camera_distance_m": round(cam_info["distance"], 4),
        "fill_width": round(cam_info["fill_width"], 4),
        "fill_height": round(cam_info["fill_height"], 4),
        "dof": shot.get("dof", False),
        "fstop": shot.get("fstop"),
        "macro_catchlight": shot.get("macro_catchlight", False),
        "lights": [l.name for l in rig["lights"]],
        "render_seconds": round(render_seconds, 2),
        "png": str(png_path.relative_to(ROOT)),
        "webp": str(Path(webp_path).relative_to(ROOT)) if webp_path else None,
        "description": shot["description"],
    }
    print("SHOT_DONE", json.dumps(info), flush=True)
    return info


def main():
    args = parse_args()
    selected = SHOTS
    if args.shots:
        selected = [s for s in SHOTS if s["id"] in args.shots]
        if not selected:
            raise SystemExit(f"No shots matched {args.shots}")

    if args.mode == "both":
        modes = ["draft", "final"]
    else:
        modes = [args.mode]

    results = []
    for mode in modes:
        for shot in selected:
            results.append(render_shot(shot, mode, args))

    if "final" in modes:
        manifest_path = FINAL_DIR / "manifest.json"
        payload = {
            "project": "GT Swan-Neck Rear Wing Rev B",
            "variant": "V1 Swept Baseline",
            "cad_scope": "Strict seven-body Rev B CAD only; no invented flap, ribs, spar, bolts, louvers, or adjustment slots.",
            "blender": bpy.app.version_string,
            "renderer": "CYCLES",
            "device": "GPU (Metal)",
            "view_transform": "AgX",
            "look": "AgX - Medium High Contrast",
            "denoiser": "OPENIMAGEDENOISE",
            "denoising_input_passes": "RGB_ALBEDO_NORMAL",
            "final_samples": args.final_samples,
            "adaptive_threshold": 0.012,
            "webp_quality": 90,
            "material_map": {
                "wing_main": "carbon_2x2_twill",
                "endplate_left": "carbon_2x2_twill_xz",
                "endplate_right": "carbon_2x2_twill_xz",
                "swan_neck_upright_left": "al_7075_satin",
                "swan_neck_upright_right": "al_7075_satin",
                "clevis_bracket_left": "anodized_crimson",
                "clevis_bracket_right": "anodized_crimson",
            },
            "exploded_offsets_mm": {
                "endplate_left": [0, -220, 0],
                "endplate_right": [0, 220, 0],
                "clevis_bracket_left": [0, 0, 85],
                "clevis_bracket_right": [0, 0, 85],
                "swan_neck_upright_left": [0, 0, 190],
                "swan_neck_upright_right": [0, 0, 190],
            },
            "shots": results,
        }
        manifest_path.write_text(json.dumps(payload, indent=2) + "\n")
        print("MANIFEST", str(manifest_path), flush=True)


if __name__ == "__main__":
    main()
