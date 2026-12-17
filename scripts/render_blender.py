import bpy, math, sys, json, os
import numpy as np
from mathutils import Vector, Matrix

ROOT = "/Users/ajeet/Projects/CAD/motorsport-rear-wing"
MESH = os.environ.get(
    "MESH_DIR",
    "/private/var/folders/g8/ljmpg71538qc912yf7295l_80000gn/T/opencode/revb/mesh2",
)
args = sys.argv[sys.argv.index("--") + 1 :]
jobs = json.load(open(args[0]))
outdir = args[1]
os.makedirs(outdir, exist_ok=True)
only = set(args[2:]) if len(args) > 2 else None

BODIES = [
    "wing_main",
    "endplate_left",
    "endplate_right",
    "swan_neck_upright_left",
    "swan_neck_upright_right",
    "clevis_bracket_left",
    "clevis_bracket_right",
]
CFRP = {"wing_main", "endplate_left", "endplate_right"}


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def make_mat(name, hexcol, metallic, rough, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    r, g, b = [int(hexcol[i : i + 2], 16) / 255.0 for i in (1, 3, 5)]
    bs.inputs["Base Color"].default_value = (
        srgb_to_linear(r),
        srgb_to_linear(g),
        srgb_to_linear(b),
        1,
    )
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough
    if alpha < 1.0:
        bs.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "DITHERED"
    return m


def setup_world(sc, strength=1.0):
    world = bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.78, 0.83, 0.90, 1)
    bg.inputs[1].default_value = strength


def area_light(sc, name, loc, energy, size, color=(1, 1, 1), target=(60, 0, 150)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.shape = "DISK"
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (
        (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()
    )


def add_lights(sc, target):
    # Soft, balanced four-light studio rig: no hot specular glare, even coverage on the top face.
    area_light(sc, "Key", (520, -1100, 1450), 70000, 1600, target=target)
    area_light(
        sc, "Fill", (-1100, -750, 900), 68000, 1800, (0.86, 0.92, 1.0), target=target
    )
    area_light(
        sc, "Rim", (300, 1200, 1000), 48000, 1500, (1.0, 0.96, 0.92), target=target
    )
    area_light(
        sc, "Under", (0, -300, -850), 22000, 1500, (0.90, 0.94, 1.0), target=target
    )


def render_job(job, outdir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(job.get("samples", 48))
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    W, H = job["res"]
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    setup_world(sc, job.get("world_strength", 1.0))
    v = job["variant"]
    objs = []
    for b in BODIES:
        fp = f"{MESH}/{v}__{b}.stl"
        bpy.ops.wm.stl_import(filepath=fp)
        o = bpy.context.selected_objects[0]
        o.data.materials.clear()
        alpha = job.get("alpha", {}).get(b, 1.0)
        if b in CFRP:
            m = make_mat("CFRP_" + b, "#2B303A", 0.0, 0.72, alpha)
        else:
            m = make_mat("ALU_" + b, "#B8C0C8", 0.50, 0.44, alpha)
        o.data.materials.append(m)
        if any(o.name.endswith(h) for h in job.get("hide", [])):
            o.hide_render = True
        objs.append(o)
    pts = []
    for o in objs:
        if job.get("hide") and o.name.endswith(tuple(job["hide"])):
            continue
        n = len(o.data.vertices)
        arr = np.empty(n * 3, dtype=np.float32)
        o.data.vertices.foreach_get("co", arr)
        arr = arr.reshape(n, 3)
        M = np.array(o.matrix_world)
        arr = arr @ M[:3, :3].T + M[:3, 3]
        if n > 40000:
            arr = arr[:: max(1, n // 40000)]
        pts.append(arr)
    P = np.vstack(pts)
    if job.get("target"):
        T = Vector(job["target"])
    else:
        T = Vector(
            (
                (P[:, 0].min() + P[:, 0].max()) / 2,
                (P[:, 1].min() + P[:, 1].max()) / 2,
                (P[:, 2].min() + P[:, 2].max()) / 2,
            )
        )
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam_data.clip_start = 1.0
    cam_data.clip_end = 30000.0
    cam_data.lens = job.get("lens", 70)
    is_ortho = job.get("mode", "persp") == "ortho"
    if is_ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = job.get("ortho_scale", 2000.0)
    else:
        cam_data.type = "PERSP"
        cam_data.sensor_width = 36.0
        cam_data.sensor_fit = "HORIZONTAL"
    yaw = job.get("yaw", 0.0)
    pitch = job.get("pitch", 0.0)
    special = job.get("special")
    if special == "top":
        R = np.array([0.0, -1.0, 0.0])
        U = np.array([1.0, 0.0, 0.0])
        B = np.array([0.0, 0.0, 1.0])
    elif special == "side":
        R = np.array([1.0, 0.0, 0.0])
        U = np.array([0.0, 0.0, 1.0])
        B = np.array([0.0, -1.0, 0.0])
    else:
        d = np.array(
            [
                math.sin(yaw) * math.cos(pitch),
                -math.cos(yaw) * math.cos(pitch),
                math.sin(pitch),
            ]
        )
        R = np.cross(np.array([0.0, 0.0, 1.0]), d)
        R /= np.linalg.norm(R)
        U = np.cross(d, R)
        B = d
    q = P - np.array(T)
    if job.get("fit", True):
        margin = job.get("margin", 0.12)
        target_frac = 1 - 2 * margin
        if is_ortho:
            xc = q @ R
            yc = q @ U
            ex = xc.max() - xc.min()
            ey = yc.max() - yc.min()
            if W >= H:
                oscale = max(ex / target_frac, ey * (W / H) / target_frac)
            else:
                oscale = max(ey / target_frac, ex * (H / W) / target_frac)
            cam_data.ortho_scale = oscale
            cx = (xc.max() + xc.min()) / 2
            cy = (yc.max() + yc.min()) / 2
            T = Vector(np.array(T) + R * cx + U * cy)
            pos = np.array(T) + B * 5000.0
        else:
            fov_x = 2 * math.atan(18.0 / cam_data.lens)
            tanx = math.tan(fov_x / 2)
            tany = tanx * H / W
            xc = q @ R
            yc = q @ U
            zc = q @ B
            req_x = zc + np.abs(xc) / (target_frac * tanx)
            req_y = zc + np.abs(yc) / (target_frac * tany)
            D = max(req_x.max(), req_y.max()) * 1.01
            pos = np.array(T) + B * D
    else:
        pos = np.array(T) + B * job.get("distance", 2000.0)
    M = Matrix(
        (
            (R[0], U[0], B[0], pos[0]),
            (R[1], U[1], B[1], pos[1]),
            (R[2], U[2], B[2], pos[2]),
            (0, 0, 0, 1),
        )
    )
    cam.matrix_world = M
    add_lights(sc, T)
    fp = f"{outdir}/{job['name']}_raw.png"
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print("RENDERED", job["name"], fp)


for job in jobs:
    if only and job["name"] not in only:
        continue
    render_job(job, outdir)
