"""Reusable headless Blender studio rendering framework for Apple Silicon.

Targets Blender 5.2.3 LTS with Cycles Metal GPU. Provides:
- Two studio presets: dark_studio and light_editorial
- Transparent PNG cutout support
- A procedural PBR material library with micro-bevel normals
- A camera-relative key, fill, rim, and optional macro catchlight rig
- Auto-framing camera helpers with perspective and orthographic modes
- PNG and WebP output helpers at portfolio aspect ratios

All dimensions are metres in Blender. CAD source files are never modified.
"""

from __future__ import annotations

import math
import os
from typing import Iterable, Sequence

import bpy
from mathutils import Vector

MM = 0.001

# ---------------------------------------------------------------------------
# Output presets and studio presets
# ---------------------------------------------------------------------------

OUTPUT_PRESETS = {
    "hero_4x3": (2400, 1800),
    "card_1x1": (1920, 1920),
    "banner_16x9": (2560, 1440),
}

STUDIO_PRESETS = {
    "dark_studio": {
        "cyclorama_hex": "#12141a",
        "floor_roughness": 0.42,
        "floor_specular": 0.0,
        "world_hex": "#12141a",
        "world_strength": 0.10,
        "key_kelvin": 5600,
        "fill_kelvin": 4200,
        "rim_kelvin": 6500,
        "key_energy": 220.0,
        "fill_energy": 56.0,
        "rim_energy": 300.0,
        "dual_rim": True,
        "key_size": 1.9,
        "fill_size": 2.3,
        "rim_size": 1.1,
        "catchlight_energy": 80.0,
        "backdrop_wash_energy": 200.0,
        "exposure": 0.0,
    },
    "light_editorial": {
        "cyclorama_hex": "#eceef2",
        "floor_roughness": 0.62,
        "floor_specular": 0.12,
        "world_hex": "#eceef2",
        "world_strength": 0.50,
        "key_kelvin": 5600,
        "fill_kelvin": 4200,
        "rim_kelvin": 6500,
        "key_energy": 85.0,
        "fill_energy": 60.0,
        "rim_energy": 65.0,
        "dual_rim": False,
        "key_size": 2.2,
        "fill_size": 2.6,
        "rim_size": 1.4,
        "catchlight_energy": 28.0,
        "backdrop_wash_energy": 130.0,
        "exposure": -0.80,
    },
}

# ---------------------------------------------------------------------------
# Colour helpers
# ---------------------------------------------------------------------------


def srgb_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(
    hex_colour: str, alpha: float = 1.0
) -> tuple[float, float, float, float]:
    value = hex_colour.lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Expected a 6 digit hex colour, got {hex_colour!r}")
    r, g, b = (int(value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), alpha)


def kelvin_to_linear_rgb(kelvin: float) -> tuple[float, float, float]:
    """Approximate blackbody colour in linear RGB for studio light tinting."""
    temp = max(1000.0, min(40000.0, kelvin)) / 100.0
    if temp <= 66.0:
        r = 255.0
        g = 99.4708025861 * math.log(temp) - 161.1195681661
        if temp <= 19.0:
            b = 0.0
        else:
            b = 138.5177312231 * math.log(temp - 10.0) - 305.0447927307
    else:
        r = 329.698727446 * ((temp - 60.0) ** -0.1332047592)
        g = 288.1221695283 * ((temp - 60.0) ** -0.0755148492)
        b = 255.0
    return tuple(srgb_to_linear(max(0.0, min(255.0, x)) / 255.0) for x in (r, g, b))


# ---------------------------------------------------------------------------
# Material library
# ---------------------------------------------------------------------------

# Each entry is a Principled BSDF recipe. Additional node detail is built by
# create_material based on the grain, brushing, and weave keys.
MATERIAL_LIBRARY = {
    "al_7075_satin": {
        "hex": "#cfd4dc",
        "metallic": 0.95,
        "roughness": 0.26,
        "bevel_mm": 0.25,
        "grain": {
            "scale": 1800.0,
            "strength": 0.10,
            "distance": 0.00008,
            "rough_range": (0.24, 0.28),
        },
    },
    "ss_316l_machined": {
        "hex": "#c4c9cf",
        "metallic": 0.98,
        "roughness": 0.20,
        "bevel_mm": 0.22,
        "brushed": {
            "scale": (4.0, 900.0, 900.0),
            "strength": 0.16,
            "distance": 0.00010,
        },
        "anisotropic": 0.70,
    },
    "steel_17_4ph_polished": {
        "hex": "#e2e6ec",
        "metallic": 1.0,
        "roughness": 0.10,
        "bevel_mm": 0.15,
    },
    "anodized_dark_slate": {
        "hex": "#262a33",
        "metallic": 0.88,
        "roughness": 0.34,
        "bevel_mm": 0.30,
        "grain": {
            "scale": 2200.0,
            "strength": 0.08,
            "distance": 0.00006,
            "rough_range": (0.32, 0.36),
        },
    },
    "anodized_cobalt": {
        "hex": "#1d63dc",
        "metallic": 0.88,
        "roughness": 0.28,
        "bevel_mm": 0.30,
        "grain": {
            "scale": 2000.0,
            "strength": 0.07,
            "distance": 0.00006,
            "rough_range": (0.26, 0.30),
        },
    },
    "anodized_signal_orange": {
        "hex": "#e85a1c",
        "metallic": 0.85,
        "roughness": 0.26,
        "bevel_mm": 0.30,
        "grain": {
            "scale": 2000.0,
            "strength": 0.07,
            "distance": 0.00006,
            "rough_range": (0.24, 0.28),
        },
    },
    "anodized_crimson": {
        "hex": "#c82333",
        "metallic": 0.88,
        "roughness": 0.26,
        "bevel_mm": 0.30,
        "grain": {
            "scale": 2000.0,
            "strength": 0.07,
            "distance": 0.00006,
            "rough_range": (0.24, 0.28),
        },
    },
    "anodized_teal": {
        "hex": "#0fa3b1",
        "metallic": 0.88,
        "roughness": 0.28,
        "bevel_mm": 0.30,
        "grain": {
            "scale": 2000.0,
            "strength": 0.07,
            "distance": 0.00006,
            "rough_range": (0.26, 0.30),
        },
    },
    "brass_c360": {
        "hex": "#d4a23a",
        "metallic": 0.98,
        "roughness": 0.22,
        "bevel_mm": 0.22,
        "grain": {
            "scale": 1600.0,
            "strength": 0.09,
            "distance": 0.00008,
            "rough_range": (0.20, 0.24),
        },
    },
    "copper_winding": {
        "hex": "#b85d2e",
        "metallic": 0.98,
        "roughness": 0.20,
        "bevel_mm": 0.20,
        "grain": {
            "scale": 1400.0,
            "strength": 0.12,
            "distance": 0.00009,
            "rough_range": (0.18, 0.22),
        },
    },
    "carbon_2x2_twill": {
        "hex": "#1a1d22",
        "metallic": 0.0,
        "roughness": 0.30,
        "bevel_mm": 0.35,
        "weave": {"frequency": 230.0, "plane": "XY", "rough_range": (0.22, 0.38)},
        "coat_weight": 0.25,
        "coat_roughness": 0.08,
    },
    "silicone_charcoal": {
        "hex": "#1e2128",
        "metallic": 0.0,
        "roughness": 0.78,
        "bevel_mm": 0.35,
        "grain": {
            "scale": 1100.0,
            "strength": 0.12,
            "distance": 0.00010,
            "rough_range": (0.74, 0.82),
        },
    },
    "fluid_sapphire_glass": {
        "hex": "#1ca3ec",
        "metallic": 0.0,
        "roughness": 0.05,
        "bevel_mm": 0.15,
        "transmission": 0.88,
        "ior": 1.333,
        "volume_absorption": {"hex": "#0a5f93", "density": 1.8},
    },
    "acrylic_clear_lid": {
        "hex": "#f5f8fc",
        "metallic": 0.0,
        "roughness": 0.03,
        "bevel_mm": 0.15,
        "transmission": 0.94,
        "ior": 1.49,
    },
}


def _set_input(node, name: str, value) -> None:
    if name in node.inputs:
        node.inputs[name].default_value = value


def _add_bevel(nodes, links, bsdf, radius_mm: float):
    bevel = nodes.new("ShaderNodeBevel")
    bevel.label = "Micro Bevel"
    bevel.location = (-520, -260)
    _set_input(bevel, "Radius", radius_mm * MM)
    if hasattr(bevel, "samples"):
        try:
            bevel.samples = 4
        except Exception:
            pass
    return bevel


def _add_grain(nodes, links, bsdf, bevel, grain: dict):
    geometry = nodes.new("ShaderNodeNewGeometry")
    geometry.location = (-1180, 60)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-980, 60)
    _set_input(mapping, "Scale", (grain["scale"], grain["scale"], grain["scale"]))
    links.new(geometry.outputs["Position"], mapping.inputs["Vector"])

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-760, 80)
    _set_input(noise, "Scale", 1.0)
    _set_input(noise, "Detail", 2.0)
    _set_input(noise, "Roughness", 0.55)
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (-300, -300)
    _set_input(bump, "Strength", grain["strength"])
    _set_input(bump, "Distance", grain["distance"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bevel.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    rough = nodes.new("ShaderNodeMapRange")
    rough.location = (-520, 120)
    _set_input(rough, "From Min", 0.0)
    _set_input(rough, "From Max", 1.0)
    _set_input(rough, "To Min", grain["rough_range"][0])
    _set_input(rough, "To Max", grain["rough_range"][1])
    links.new(noise.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])


def _add_brushed(nodes, links, bsdf, bevel, brushed: dict, anisotropic: float):
    geometry = nodes.new("ShaderNodeNewGeometry")
    geometry.location = (-1180, 60)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-980, 60)
    _set_input(mapping, "Scale", brushed["scale"])
    links.new(geometry.outputs["Position"], mapping.inputs["Vector"])

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-760, 80)
    _set_input(noise, "Scale", 1.0)
    _set_input(noise, "Detail", 1.0)
    _set_input(noise, "Roughness", 0.5)
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (-300, -300)
    _set_input(bump, "Strength", brushed["strength"])
    _set_input(bump, "Distance", brushed["distance"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bevel.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    _set_input(bsdf, "Anisotropic", anisotropic)
    _set_input(bsdf, "Anisotropic Rotation", 0.0)


def _add_weave(nodes, links, bsdf, bevel, weave: dict):
    plane = weave.get("plane", "XY")
    frequency = weave["frequency"]

    geometry = nodes.new("ShaderNodeNewGeometry")
    geometry.location = (-1420, 120)
    separate = nodes.new("ShaderNodeSeparateXYZ")
    separate.location = (-1240, 120)
    links.new(geometry.outputs["Position"], separate.inputs["Vector"])

    combine = nodes.new("ShaderNodeCombineXYZ")
    combine.location = (-1060, 120)
    links.new(separate.outputs["X"], combine.inputs["X"])
    if plane == "XZ":
        links.new(separate.outputs["Z"], combine.inputs["Y"])
    else:
        links.new(separate.outputs["Y"], combine.inputs["Y"])

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-880, 120)
    _set_input(mapping, "Scale", (frequency, frequency, 1.0))
    links.new(combine.outputs["Vector"], mapping.inputs["Vector"])

    uv = nodes.new("ShaderNodeSeparateXYZ")
    uv.location = (-700, 120)
    links.new(mapping.outputs["Vector"], uv.inputs["Vector"])

    def math_node(operation: str, a, b, loc):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        node.location = loc
        links.new(a, node.inputs[0])
        if b is not None:
            links.new(b, node.inputs[1])
        return node

    add_uv = math_node("ADD", uv.outputs["X"], uv.outputs["Y"], (-520, 220))
    sub_uv = math_node("SUBTRACT", uv.outputs["X"], uv.outputs["Y"], (-520, 40))

    phase = math.pi * 0.5  # 4-tow repeat for a 2x2 twill approximation
    add_phase = math_node("MULTIPLY", add_uv.outputs["Value"], None, (-360, 220))
    add_phase.inputs[1].default_value = phase
    sub_phase = math_node("MULTIPLY", sub_uv.outputs["Value"], None, (-360, 40))
    sub_phase.inputs[1].default_value = phase

    sin_a = math_node("SINE", add_phase.outputs["Value"], None, (-200, 220))
    sin_b = math_node("SINE", sub_phase.outputs["Value"], None, (-200, 40))
    weave_mul = math_node(
        "MULTIPLY", sin_a.outputs["Value"], sin_b.outputs["Value"], (-40, 130)
    )

    weave_norm = nodes.new("ShaderNodeMapRange")
    weave_norm.location = (120, 220)
    _set_input(weave_norm, "From Min", -1.0)
    _set_input(weave_norm, "From Max", 1.0)
    _set_input(weave_norm, "To Min", 0.0)
    _set_input(weave_norm, "To Max", 1.0)
    links.new(weave_mul.outputs["Value"], weave_norm.inputs["Value"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (320, 320)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_to_linear_rgba("#12151a")
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = hex_to_linear_rgba("#262b34")
    links.new(weave_norm.outputs["Result"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    rough = nodes.new("ShaderNodeMapRange")
    rough.location = (120, 20)
    _set_input(rough, "From Min", 0.0)
    _set_input(rough, "From Max", 1.0)
    _set_input(rough, "To Min", weave["rough_range"][0])
    _set_input(rough, "To Max", weave["rough_range"][1])
    links.new(weave_norm.outputs["Result"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (320, -260)
    _set_input(bump, "Strength", 0.28)
    _set_input(bump, "Distance", 0.00016)
    links.new(weave_norm.outputs["Result"], bump.inputs["Height"])
    links.new(bevel.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def create_material(
    name: str, spec: dict | None = None, weave_plane: str | None = None
):
    """Create a procedural Principled material from the shared library."""
    if spec is None:
        if name not in MATERIAL_LIBRARY:
            raise KeyError(f"Unknown material {name!r}")
        spec = dict(MATERIAL_LIBRARY[name])
    else:
        spec = dict(spec)
    if weave_plane and "weave" in spec:
        spec["weave"] = dict(spec["weave"])
        spec["weave"]["plane"] = weave_plane

    mat = bpy.data.materials.get(name)
    if mat is not None:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (620, 80)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 80)
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    base_rgba = hex_to_linear_rgba(spec["hex"])
    _set_input(bsdf, "Base Color", base_rgba)
    _set_input(bsdf, "Metallic", spec.get("metallic", 0.0))
    _set_input(bsdf, "Roughness", spec.get("roughness", 0.5))
    _set_input(bsdf, "IOR", spec.get("ior", 1.45))
    if "transmission" in spec:
        _set_input(bsdf, "Transmission Weight", spec["transmission"])
    if "coat_weight" in spec:
        _set_input(bsdf, "Coat Weight", spec["coat_weight"])
    if "coat_roughness" in spec:
        _set_input(bsdf, "Coat Roughness", spec["coat_roughness"])
    if "anisotropic" in spec:
        _set_input(bsdf, "Anisotropic", spec["anisotropic"])

    bevel = _add_bevel(nodes, links, bsdf, spec.get("bevel_mm", 0.25))

    if "weave" in spec:
        _add_weave(nodes, links, bsdf, bevel, spec["weave"])
    elif "brushed" in spec:
        _add_brushed(
            nodes, links, bsdf, bevel, spec["brushed"], spec.get("anisotropic", 0.5)
        )
    elif "grain" in spec:
        _add_grain(nodes, links, bsdf, bevel, spec["grain"])
    else:
        links.new(bevel.outputs["Normal"], bsdf.inputs["Normal"])

    if "volume_absorption" in spec:
        vol = spec["volume_absorption"]
        absorption = nodes.new("ShaderNodeVolumeAbsorption")
        absorption.location = (320, -240)
        _set_input(absorption, "Color", hex_to_linear_rgba(vol["hex"]))
        _set_input(absorption, "Density", vol["density"])
        links.new(absorption.outputs["Volume"], output.inputs["Volume"])

    return mat


def create_material_library() -> dict[str, bpy.types.Material]:
    """Build all 14 library materials plus the XZ carbon variant."""
    library = {name: create_material(name) for name in MATERIAL_LIBRARY}
    library["carbon_2x2_twill_xz"] = create_material(
        "carbon_2x2_twill_xz",
        spec=MATERIAL_LIBRARY["carbon_2x2_twill"],
        weave_plane="XZ",
    )
    return library


def apply_material(obj, material) -> None:
    obj.data.materials.clear()
    obj.data.materials.append(material)


def assign_materials(objects: Iterable, mapping: dict[str, object]) -> None:
    """Assign materials by object name prefix or exact name."""
    for obj in objects:
        for key, mat in mapping.items():
            if obj.name == key or obj.name.startswith(key):
                apply_material(obj, mat)
                break


# ---------------------------------------------------------------------------
# Scene, render, and colour management setup
# ---------------------------------------------------------------------------


def enable_metal_gpu() -> None:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    found = False
    for device in prefs.devices:
        if device.type == "METAL":
            device.use = True
            found = True
        else:
            device.use = False
    if not found:
        raise RuntimeError("No Cycles Metal GPU device found")


def setup_scene(
    resolution: tuple[int, int] = OUTPUT_PRESETS["hero_4x3"],
    samples: int = 256,
    adaptive_threshold: float = 0.012,
    transparent: bool = False,
    preview_samples: int | None = None,
):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    enable_metal_gpu()
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples if preview_samples is None else preview_samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = adaptive_threshold
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    try:
        scene.cycles.denoising_prefilter = "ACCURATE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False

    scene.render.resolution_x = resolution[0]
    scene.render.resolution_y = resolution[1]
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    return scene


def configure_world(preset: dict) -> bpy.types.World:
    scene = bpy.context.scene
    world = bpy.data.worlds.get("StudioWorld")
    if world is None:
        world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputWorld")
    background = nodes.new("ShaderNodeBackground")
    background.inputs["Color"].default_value = hex_to_linear_rgba(preset["world_hex"])
    background.inputs["Strength"].default_value = preset["world_strength"]
    links.new(background.outputs["Background"], output.inputs["Surface"])
    return world


# ---------------------------------------------------------------------------
# Seamless cyclorama
# ---------------------------------------------------------------------------


def create_cyclorama(
    preset: dict,
    radius: float = 6.5,
    cove_radius: float = 1.6,
    wall_height: float = 6.0,
):
    """Create a revolved seamless studio bowl around the origin."""
    name = "StudioCyclorama"
    existing = bpy.data.objects.get(name)
    if existing is not None:
        bpy.data.objects.remove(existing, do_unlink=True)

    profile: list[tuple[float, float]] = [(0.0, 0.0)]
    steps_floor = 8
    for i in range(1, steps_floor + 1):
        profile.append((radius * i / steps_floor, 0.0))
    steps_cove = 14
    for i in range(1, steps_cove + 1):
        angle = (math.pi * 0.5) * i / steps_cove
        profile.append(
            (
                radius + cove_radius * math.sin(angle),
                cove_radius * (1.0 - math.cos(angle)),
            )
        )
    steps_wall = 6
    for i in range(1, steps_wall + 1):
        profile.append(
            (
                radius + cove_radius,
                cove_radius + (wall_height - cove_radius) * i / steps_wall,
            )
        )

    segments = 96
    verts = []
    faces = []
    for s in range(segments):
        theta = 2.0 * math.pi * s / segments
        c, sn = math.cos(theta), math.sin(theta)
        for r, z in profile:
            verts.append((r * c, r * sn, z))
    ring = len(profile)
    for s in range(segments):
        s_next = (s + 1) % segments
        for i in range(ring - 1):
            a = s * ring + i
            b = s_next * ring + i
            c = s_next * ring + i + 1
            d = s * ring + i + 1
            faces.append((a, b, c, d))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True

    mat = bpy.data.materials.get("StudioCycloramaMat")
    if mat is not None:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new("StudioCycloramaMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    _set_input(bsdf, "Base Color", hex_to_linear_rgba(preset["cyclorama_hex"]))
    _set_input(bsdf, "Roughness", preset["floor_roughness"])
    _set_input(bsdf, "Metallic", 0.0)
    _set_input(bsdf, "Specular IOR Level", preset.get("floor_specular", 0.22))
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# Camera and light helpers
# ---------------------------------------------------------------------------


def _normalize(vec: Sequence[float]) -> Vector:
    v = Vector(vec)
    if v.length == 0:
        raise ValueError("Zero length vector")
    return v.normalized()


def camera_basis(cam_dir: Sequence[float]):
    """Return right, up, forward for a camera placed along cam_dir from target."""
    direction = _normalize(cam_dir)
    forward = -direction
    world_up = Vector((0.0, 0.0, 1.0))
    if abs(forward.dot(world_up)) > 0.999:
        world_up = Vector((0.0, 1.0, 0.0))
    right = forward.cross(world_up).normalized()
    up = right.cross(forward).normalized()
    return right, up, forward


def world_bbox(objects: Sequence[bpy.types.Object]):
    if not objects:
        raise ValueError("world_bbox needs at least one object")
    lo = Vector((float("inf"), float("inf"), float("inf")))
    hi = Vector((float("-inf"), float("-inf"), float("-inf")))
    for obj in objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        for corner in obj.bound_box:
            p = obj.matrix_world @ Vector(corner)
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    if lo.x == float("inf"):
        raise ValueError("No renderable mesh objects in world_bbox")
    return lo, hi


def bbox_points(lo: Vector, hi: Vector) -> list[Vector]:
    return [
        Vector((x, y, z))
        for x in (lo.x, hi.x)
        for y in (lo.y, hi.y)
        for z in (lo.z, hi.z)
    ]


def add_area_light(
    name: str,
    location: Vector,
    target: Vector,
    energy: float,
    size: float,
    kelvin: float,
):
    data = bpy.data.lights.new(name, type="AREA")
    data.shape = "DISK"
    data.energy = energy
    data.size = size
    data.color = kelvin_to_linear_rgb(kelvin)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (target - location).to_track_quat("-Z", "Y").to_euler()
    return obj


def build_studio(
    preset_name: str,
    target: Vector,
    cam_dir: Sequence[float],
    scene_radius: float,
    macro_catchlight: bool = False,
    transparent: bool = False,
    cyclorama: bool = True,
):
    """Build the preset cyclorama and camera-relative light rig."""
    if preset_name not in STUDIO_PRESETS:
        raise KeyError(f"Unknown studio preset {preset_name!r}")
    preset = STUDIO_PRESETS[preset_name]
    configure_world(preset)
    scene = bpy.context.scene
    scene.view_settings.exposure = preset.get("exposure", 0.0)

    if cyclorama and not transparent:
        create_cyclorama(preset)
    else:
        existing = bpy.data.objects.get("StudioCyclorama")
        if existing is not None:
            existing.hide_render = True

    right, up, _forward = camera_basis(cam_dir)
    rig_radius = max(0.9, scene_radius * 2.2)
    energy_scale = (rig_radius / 1.5) ** 2
    target = Vector(target)

    key_pos = (
        target
        + _normalize(cam_dir) * (0.75 * rig_radius)
        - right * (0.85 * rig_radius)
        + up * (1.55 * rig_radius)
    )
    fill_pos = (
        target
        + _normalize(cam_dir) * (0.65 * rig_radius)
        + right * (1.25 * rig_radius)
        + up * (0.30 * rig_radius)
    )
    rim_left_pos = (
        target
        - _normalize(cam_dir) * (1.10 * rig_radius)
        - right * (1.05 * rig_radius)
        + up * (0.95 * rig_radius)
    )
    rim_right_pos = (
        target
        - _normalize(cam_dir) * (1.10 * rig_radius)
        + right * (1.05 * rig_radius)
        + up * (0.95 * rig_radius)
    )

    lights = []
    lights.append(
        add_area_light(
            "Key_5600K",
            key_pos,
            target,
            preset["key_energy"] * energy_scale,
            preset["key_size"] * rig_radius,
            preset["key_kelvin"],
        )
    )
    lights.append(
        add_area_light(
            "Fill_4200K",
            fill_pos,
            target,
            preset["fill_energy"] * energy_scale,
            preset["fill_size"] * rig_radius,
            preset["fill_kelvin"],
        )
    )
    lights.append(
        add_area_light(
            "Rim_6500K_L",
            rim_left_pos,
            target,
            preset["rim_energy"] * energy_scale,
            preset["rim_size"] * rig_radius,
            preset["rim_kelvin"],
        )
    )
    if preset["dual_rim"]:
        lights.append(
            add_area_light(
                "Rim_6500K_R",
                rim_right_pos,
                target,
                preset["rim_energy"] * 0.78 * energy_scale,
                preset["rim_size"] * rig_radius,
                preset["rim_kelvin"],
            )
        )
    else:
        lights.append(
            add_area_light(
                "Rim_6500K_R_soft",
                rim_right_pos,
                target,
                preset["rim_energy"] * 0.45 * energy_scale,
                preset["rim_size"] * 1.3 * rig_radius,
                preset["rim_kelvin"],
            )
        )

    if macro_catchlight:
        catch_pos = (
            target
            + _normalize(cam_dir) * (0.95 * rig_radius)
            - right * (0.35 * rig_radius)
            - up * (0.15 * rig_radius)
        )
        lights.append(
            add_area_light(
                "MacroCatchlight",
                catch_pos,
                target,
                preset["catchlight_energy"] * energy_scale,
                0.28 * rig_radius,
                5600,
            )
        )

    wash_energy = preset.get("backdrop_wash_energy", 0.0)
    if wash_energy > 0.0:
        wash_pos = (
            target - _normalize(cam_dir) * (1.8 * rig_radius) + up * (2.8 * rig_radius)
        )
        wash_aim = (
            target - _normalize(cam_dir) * (5.0 * rig_radius) + up * (1.2 * rig_radius)
        )
        lights.append(
            add_area_light(
                "BackdropWash",
                wash_pos,
                wash_aim,
                wash_energy * max(0.65, energy_scale),
                3.0 * rig_radius,
                preset["rim_kelvin"],
            )
        )

    return {
        "preset": preset,
        "lights": lights,
        "rig_radius": rig_radius,
        "target": target,
    }


def setup_camera(
    lens: float = 50.0,
    cam_dir: Sequence[float] = (-0.72, -0.62, 0.30),
    target: Vector | None = None,
    objects: Sequence[bpy.types.Object] | None = None,
    points: Sequence[Vector] | None = None,
    frame_radius: float | None = None,
    resolution: tuple[int, int] = OUTPUT_PRESETS["hero_4x3"],
    fill_height: float = 0.78,
    fill_width: float = 0.90,
    mode: str = "PERSP",
    dof: bool = False,
    fstop: float = 8.0,
    focus_point: Vector | None = None,
    name: str = "StudioCamera",
):
    """Create and auto-frame a camera around a bbox, points, or radius."""
    scene = bpy.context.scene
    W, H = resolution
    direction = _normalize(cam_dir)

    if points is not None:
        pts = [Vector(p) for p in points]
        if target is None:
            lo = Vector(
                (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
            )
            hi = Vector(
                (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
            )
            target = (lo + hi) * 0.5
    elif objects is not None:
        lo, hi = world_bbox(objects)
        if target is None:
            target = (lo + hi) * 0.5
        pts = bbox_points(lo, hi)
    elif target is not None and frame_radius is not None:
        target = Vector(target)
        pts = bbox_points(
            target - Vector((frame_radius, frame_radius, frame_radius)),
            target + Vector((frame_radius, frame_radius, frame_radius)),
        )
    else:
        raise ValueError("Provide objects, points, or target plus frame_radius")

    if (
        frame_radius is not None
        and target is not None
        and points is None
        and objects is None
    ):
        target = Vector(target)
        pts = bbox_points(
            target - Vector((frame_radius, frame_radius, frame_radius)),
            target + Vector((frame_radius, frame_radius, frame_radius)),
        )

    target = Vector(target)
    right, up, forward = camera_basis(direction)

    # Build camera object
    existing = bpy.data.objects.get(name)
    if existing is not None:
        bpy.data.objects.remove(existing, do_unlink=True)
    cam_data = bpy.data.cameras.new(name)
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_data.lens = lens
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100.0

    if mode == "ORTHO":
        cam_data.type = "ORTHO"
        xs = [(p - target).dot(right) for p in pts]
        ys = [(p - target).dot(up) for p in pts]
        ex = max(xs) - min(xs)
        ey = max(ys) - min(ys)
        if W >= H:
            ortho_scale = max(ex / fill_width, ey / fill_height * (W / H))
        else:
            ortho_scale = max(ey / fill_height, ex / fill_width * (H / W))
        cam_data.ortho_scale = ortho_scale
        # Recentre target on projected bbox center
        cx = (max(xs) + min(xs)) * 0.5
        cy = (max(ys) + min(ys)) * 0.5
        target = target + right * cx + up * cy
        distance = max(1.0, max((p - target).dot(direction) for p in pts) + 2.0)
    else:
        cam_data.type = "PERSP"
        tan_x = (cam_data.sensor_width * 0.5) / lens
        tan_y = tan_x * (H / W)
        req = []
        for p in pts:
            rel = p - target
            xc = rel.dot(right)
            yc = rel.dot(up)
            zc = rel.dot(direction)
            req.append(zc + abs(xc) / (fill_width * tan_x))
            req.append(zc + abs(yc) / (fill_height * tan_y))
        distance = max(req) * 1.02
        # Guard against numerical degeneracy
        distance = max(distance, 0.05)

    cam_obj.location = target + direction * distance
    cam_obj.rotation_euler = (
        (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    )

    if dof:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = fstop
        focus = Vector(focus_point) if focus_point is not None else target
        cam_data.dof.focus_distance = (focus - cam_obj.location).length
        cam_data.dof.aperture_blades = 7
    else:
        cam_data.dof.use_dof = False

    # Report achieved fill fractions for inspection
    xs = [(p - target).dot(right) for p in pts]
    ys = [(p - target).dot(up) for p in pts]
    zs = [(p - target).dot(direction) for p in pts]
    if mode == "ORTHO":
        width_fill = (max(xs) - min(xs)) / (
            cam_data.ortho_scale * (W / max(W, H))
            if W >= H
            else cam_data.ortho_scale * (W / H)
        )
        height_fill = (max(ys) - min(ys)) / (
            cam_data.ortho_scale * (H / W) if W >= H else cam_data.ortho_scale
        )
    else:
        tan_x = (cam_data.sensor_width * 0.5) / lens
        tan_y = tan_x * (H / W)
        width_fill = 0.0
        height_fill = 0.0
        for p in pts:
            rel = p - target
            depth = distance - rel.dot(direction)
            width_fill = max(width_fill, abs(rel.dot(right)) / (depth * tan_x))
            height_fill = max(height_fill, abs(rel.dot(up)) / (depth * tan_y))

    return {
        "camera": cam_obj,
        "target": target,
        "distance": distance,
        "fill_width": width_fill,
        "fill_height": height_fill,
    }


# ---------------------------------------------------------------------------
# Rendering and output
# ---------------------------------------------------------------------------


def render_png(path: str, scene=None) -> str:
    scene = scene or bpy.context.scene
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def save_webp_from_png(
    png_path: str, webp_path: str, quality: int = 90, scene=None
) -> str:
    """Convert an existing PNG to a real WebP file at the requested quality."""
    scene = scene or bpy.context.scene
    os.makedirs(os.path.dirname(os.path.abspath(webp_path)), exist_ok=True)
    image = bpy.data.images.load(png_path, check_existing=False)
    old_view = (
        scene.view_settings.view_transform,
        scene.view_settings.look,
        scene.view_settings.exposure,
        scene.view_settings.gamma,
    )
    old_format = scene.render.image_settings.file_format
    old_mode = scene.render.image_settings.color_mode
    old_quality = getattr(scene.render.image_settings, "quality", 90)
    try:
        image.colorspace_settings.name = "sRGB"
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0
        scene.view_settings.gamma = 1.0
        scene.render.image_settings.file_format = "WEBP"
        scene.render.image_settings.color_mode = (
            "RGBA" if image.channels == 4 else "RGB"
        )
        scene.render.image_settings.quality = quality
        image.save_render(webp_path, scene=scene)
    finally:
        scene.view_settings.view_transform = old_view[0]
        scene.view_settings.look = old_view[1]
        scene.view_settings.exposure = old_view[2]
        scene.view_settings.gamma = old_view[3]
        scene.render.image_settings.file_format = old_format
        scene.render.image_settings.color_mode = old_mode
        scene.render.image_settings.quality = old_quality
        bpy.data.images.remove(image)
    return webp_path


def render_with_webp(png_path: str, quality: int = 90, scene=None) -> tuple[str, str]:
    scene = scene or bpy.context.scene
    render_png(png_path, scene=scene)
    webp_path = os.path.splitext(png_path)[0] + ".webp"
    save_webp_from_png(png_path, webp_path, quality=quality, scene=scene)
    return png_path, webp_path


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
