"""
Render de estudio (Cycles, fondo transparente) de cada `out/<pieza>/model.glb`.

    blender -b -P render.py -- out
"""
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
ANGLES = {"front": -90, "hero": -55, "side": -20}  # grados alrededor de la pieza


def aim(obj, target=Vector((0, 0, 0))):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def area(loc, size, power, color=(1, 1, 1)):
    data = bpy.data.lights.new("area", "AREA")
    data.size, data.energy, data.color = size, power, color
    obj = bpy.data.objects.new("area", data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    aim(obj)


def use_gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        found = [d for d in prefs.devices if d.type == kind]
        for d in prefs.devices:
            d.use = d.type == kind
        if found:
            return "GPU"
    return "CPU"


def render(glb: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(glb))
    meshes = [o for o in scene.objects if o.type == "MESH"]
    bpy.context.view_layer.update()

    # Centrar y normalizar a 2 unidades para que luces y cámara valgan para todas.
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector(min(p[i] for p in pts) for i in range(3))
    hi = Vector(max(p[i] for p in pts) for i in range(3))
    root = bpy.data.objects.new("root", None)
    scene.collection.objects.link(root)
    for o in [o for o in scene.objects if o.parent is None and o is not root]:
        o.parent = root
    k = 2 / max(hi - lo)
    root.scale = (k, k, k)
    root.location = -(lo + hi) / 2 * k
    for o in meshes:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))

    # Luz principal suave, relleno y dos contraluces con los azules del sitio.
    area((-3, -4, 4), 3, 350)
    area((4, -3, 1.5), 4, 120)
    area((3.5, 3.5, 3), 2, 400, (0.25, 0.45, 1.0))
    area((-4, 3, 1), 2, 250, (0.4, 0.35, 1.0))
    world = bpy.data.worlds.new("studio")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.87, 1, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 85
    scene.collection.objects.link(cam)
    scene.camera = cam

    scene.render.engine = "CYCLES"
    scene.cycles.device = use_gpu()
    scene.cycles.samples = 768
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 2400
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    print(f"[render] {glb.parent.name} en {scene.cycles.device}", flush=True)

    for name, deg in ANGLES.items():
        a = deg * pi / 180
        cam.location = (8 * cos(a), 8 * sin(a), 3.2)
        aim(cam)
        scene.render.filepath = str(glb.with_name(f"render-{name}.png"))
        bpy.ops.render.render(write_still=True)


models = sorted(OUT.glob("*/model.glb"))
if not models:
    sys.exit("[render] no hay model.glb")
for m in models:
    render(m)
