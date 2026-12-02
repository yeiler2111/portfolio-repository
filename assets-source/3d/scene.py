"""
Piezas 3D del portafolio, modeladas por código y renderizadas con Cycles.

    blender -b -P scene.py -- <carpeta-salida> [--only hero,tocata] [--size 1600] [--samples 256]

PNG cuadrado con fondo transparente: la misma pieza sirve para tema claro, oscuro y móvil.
Con `--frames N` sale el bucle de cada pieza en `frames/<pieza>/`; la imagen fija es su cuadro 0.
Las capturas de Tocata y Ecoplayas se leen de `img/`, junto a este script.
"""
import argparse
import random
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
IMG = HERE / "img"
M = {}
ANIM = []  # funciones f(t) con t en [0, 1); todas vuelven a su estado inicial en t = 1


# --- materiales -------------------------------------------------------------

def rgb(h):
    """Hex sRGB a lineal, que es lo que espera Cycles."""
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def mat(name, color, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(color)
    for k, v in inputs.items():
        b.inputs[k.replace("_", " ")].default_value = v
    M[name] = m


def glow(name, color, power):
    mat(name, color, Emission_Strength=power)
    M[name].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = rgb(color)


def materials():
    M.clear()
    mat("white", "fafcff", Roughness=0.28, Coat_Weight=0.5)
    mat("blue", "1d5cf0", Metallic=0.75, Roughness=0.27, Coat_Weight=0.4)
    mat("indigo", "4f46e5", Metallic=0.7, Roughness=0.28, Coat_Weight=0.4)
    mat("sky", "60a5fa", Metallic=0.35, Roughness=0.3, Coat_Weight=0.5)
    mat("navy", "0c1a44", Metallic=0.4, Roughness=0.32, Coat_Weight=0.6)
    mat("dark", "1a2238", Metallic=0.6, Roughness=0.38)
    mat("steel", "c3cee0", Metallic=1.0, Roughness=0.24)
    mat("gold", "e8b763", Metallic=1.0, Roughness=0.25)
    mat("rubber", "0b1020", Roughness=0.6)
    mat("sand", "ecc98a", Roughness=0.9)
    mat("water", "1fa5cf", Roughness=0.08, Transmission_Weight=0.55, IOR=1.33)
    mat("red", "ef4444", Roughness=0.35, Coat_Weight=0.4)
    mat("teal", "14b8a6", Metallic=0.4, Roughness=0.3, Coat_Weight=0.5)
    mat("leaf", "2f9e63", Roughness=0.6)
    mat("glass", "a9ccff", Roughness=0.16, Transmission_Weight=1.0, IOR=1.4, Coat_Weight=0.3)
    glow("g_cyan", "38d5f5", 5)
    glow("g_blue", "3b82f6", 4)
    glow("g_teal", "2dd4bf", 5)
    glow("g_white", "e6f0ff", 1.6)
    glow("g_pink", "e879f9", 3)
    glow("g_request", "ff6a00", 1.5)
    glow("g_response", "00d060", 1.3)

    # Arena con grano fino.
    nt = M["sand"].node_tree
    noise, bump = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    noise.inputs["Scale"].default_value = 60
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


# --- primitivas ---------------------------------------------------------------

def add(mesh, material, loc=(0, 0, 0), parent=None, bevel=0.0, rot=(0, 0, 0)):
    o = bpy.data.objects.new("o", mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, rot, parent
    if material:
        mesh.materials.append(M[material])
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 4, "ANGLE"
        mod.angle_limit, mod.harden_normals = radians(40), True
    return o


def box(size, loc, material, r=0.03, corner=0.0, parent=None, rot=(0, 0, 0)):
    """Caja con aristas suaves. `loc` es el centro de la base; `corner` redondea la planta."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], (v.co.z + 0.5) * size[2]))
    if corner:
        vertical = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
        bmesh.ops.bevel(bm, geom=vertical, offset=corner, segments=10, profile=0.5, affect="EDGES")
    me = bpy.data.meshes.new("box")
    bm.to_mesh(me)
    bm.free()
    return add(me, material, loc, parent, min(r, min(size) * 0.45), rot)


def cyl(radius, h, loc, material, r=0.02, parent=None, rot=(0, 0, 0), top=None, seg=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=radius,
                          radius2=radius if top is None else top, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    me = bpy.data.meshes.new("cyl")
    bm.to_mesh(me)
    bm.free()
    return add(me, material, loc, parent, min(r, h * 0.4, radius * 0.4), rot)


def ball(radius, loc, material, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=radius)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me)
    bm.free()
    return add(me, material, loc, parent)


def tube(points, radius, material, parent=None, smooth=False):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, 6, True
    sp = cu.splines.new("BEZIER" if smooth else "POLY")
    pts = sp.bezier_points if smooth else sp.points
    pts.add(len(points) - 1)
    for p, co in zip(pts, points):
        if smooth:
            p.co, p.handle_left_type, p.handle_right_type = co, "AUTO", "AUTO"
        else:
            p.co = (*co, 1)
    o = bpy.data.objects.new("tube", cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(M[material])
    o.parent = parent
    return o


def empty(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("empty", None)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, [radians(a) for a in rot], parent
    return o


def screen(w, h, loc, file, parent=None):
    """Captura real sobre un plano que mira a -Y. Recorta para llenar sin deformar."""
    img = bpy.data.images.load(str(IMG / file))
    iw, ih = img.size
    u = min(1, (w / h) / (iw / ih))
    v = min(1, (iw / ih) / (w / h))
    me = bpy.data.meshes.new("screen")
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0.5 - u / 2, 1 - v), (0.5 + u / 2, 1 - v), (0.5 + u / 2, 1), (0.5 - u / 2, 1)]):
        uv.data[i].uv = c
    m = bpy.data.materials.new(file)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex, em, out = (nt.nodes.new(n) for n in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    tex.image, em.inputs["Strength"].default_value = img, 0.7
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    me.materials.append(m)
    o = bpy.data.objects.new("screen", me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.parent = loc, parent
    return o


def phone(h, loc, rot, file):
    w = h * 0.48
    p = empty(loc, rot)
    box((w, 0.13, h), (0, 0, 0), "steel", r=0.05, parent=p)
    box((w * 0.965, 0.02, h * 0.982), (0, -0.066, h * 0.009), "rubber", r=0.008, parent=p)
    screen(w * 0.9, h * 0.94, (0, -0.079, h * 0.03), file, p)
    return p


def objects():
    return set(bpy.context.scene.objects)


def grab(before, pivot=(0, 0, 0)):
    """Agrupa lo creado desde `before` para moverlo junto alrededor de `pivot`."""
    new = [o for o in objects() - before if o.parent is None]
    g = empty(pivot)
    for o in new:
        o.parent = g
        o.location -= Vector(pivot)
    return g


def bump(t, a, b):
    """Sube de 0 a 1 y baja a 0 entre `a` y `b`."""
    return sin(pi * (t - a) / (b - a)) ** 2 if a < t < b else 0


def ease(t, a, b):
    x = min(max((t - a) / (b - a), 0), 1)
    return x * x * (3 - 2 * x)


def along(points, u):
    """Punto a la fracción `u` de una polilínea."""
    pts = [Vector(q) for q in points]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    left = u * total
    for a, b in zip(pts, pts[1:]):
        if left <= (b - a).length:
            return a.lerp(b, left / (b - a).length)
        left -= (b - a).length
    return pts[-1]


# --- piezas (la cámara mira desde +X, -Y, +Z) ---------------------------------

def slab(z, material, h=0.3, size=4.4, light="g_blue"):
    """Bandeja de metal con una línea de luz en el canto y tornillos."""
    p = empty((0, 0, z))
    box((size, size, h * 0.42), (0, 0, 0), material, r=0.035, corner=0.5, parent=p)
    box((size - 0.07, size - 0.07, h * 0.18), (0, 0, h * 0.41), light, r=0.005, corner=0.47, parent=p)
    box((size, size, h * 0.42), (0, 0, h * 0.58), material, r=0.035, corner=0.5, parent=p)
    k = size / 2 - 0.36
    for x in (-k, k):
        for y in (-k, k):
            cyl(0.1, 0.04, (x, y, h), "steel", parent=p)
            box((0.12, 0.022, 0.012), (x, y, h + 0.035), "rubber", r=0.002, parent=p, rot=(0, 0, 0.6))
    return p, h


def hero():
    rnd = random.Random(7)

    # Nube: servidores con rejillas, luces de estado y ventiladores.
    p, t = slab(0, "indigo")
    for i in range(3):
        y = -1.2 + i * 1.12
        box((3.3, 0.94, 0.6), (-0.1, y, t), "dark", r=0.04, corner=0.06, parent=p)
        box((3.12, 0.8, 0.03), (-0.1, y, t + 0.595), "steel", r=0.01, corner=0.05, parent=p)
        for j in range(16):
            box((0.05, 0.56, 0.012), (-1.5 + j * 0.115, y, t + 0.622), "rubber", r=0.004, parent=p)
        for fx in (0.65, 1.2):
            cyl(0.24, 0.02, (fx, y, t + 0.62), "rubber", parent=p)
            fan = empty((fx, y, t + 0.635), parent=p)
            for b in range(7):
                box((0.19, 0.055, 0.02), (0.11 * cos(b * 2 * pi / 7), 0.11 * sin(b * 2 * pi / 7), 0),
                    "sky", r=0.004, parent=fan, rot=(0.35, 0, b * 2 * pi / 7))
            ANIM.append(lambda t, fan=fan: setattr(fan, "rotation_euler", (0, 0, 2 * pi * 5 * t)))
            cyl(0.06, 0.05, (fx, y, t + 0.63), "steel", parent=p)
        for side in range(4):
            box((0.02, 0.1, 0.07), (1.555, y - 0.28 + side * 0.18, t + 0.36), ("g_teal", "g_teal", "g_blue", "g_cyan")[side], r=0.004, parent=p)
        box((0.02, 0.66, 0.05), (1.555, y, t + 0.18), "steel", r=0.005, parent=p)
    for j in range(9):
        box((0.22, 0.02, 0.34), (-1.45 + j * 0.34, -1.675, t + 0.14), "rubber" if j % 3 else "g_blue", r=0.01, parent=p)

    # Nube posada sobre los servidores: dice qué es esta capa sin leer la etiqueta.
    for x, y, rr in ((-1.36, -1.35, 0.25), (-0.98, -1.2, 0.43), (-0.5, -1.22, 0.36), (-0.14, -1.35, 0.23), (-0.82, -1.45, 0.29), (-0.46, -1.46, 0.27)):
        ball(rr, (x, y, 0.98 + rr), "white")

    # API y datos: placa con procesador, pistas, memoria y bases de datos.
    p, t = slab(2.4, "blue", light="g_cyan")
    board = p
    box((3.9, 3.9, 0.05), (0, 0, t), "navy", r=0.01, corner=0.36, parent=p)
    z = t + 0.05
    taken = [(0, 0, 1.0), (1.3, -1.25, 0.6), (-1.3, 1.25, 0.7), (1.3, 1.25, 0.62), (-1.3, -1.25, 0.62)]
    for k in range(-4, 5):
        s = k * 0.12
        far = 1.75 - 0.07 * abs(k)
        for a, b in (((0.6, s), (far, s * 1.5)), ((-0.6, s), (-far, s * 1.5)), ((s, 0.6), (s * 1.5, far)), ((s, -0.6), (s * 1.5, -far))):
            horizontal = abs(a[0]) == 0.6
            mid = (0.85 * (1 if a[0] > 0 else -1), a[1]) if horizontal else (a[0], 0.85 * (1 if a[1] > 0 else -1))
            knee = (mid[0] * 1.12, b[1]) if horizontal else (b[0], mid[1] * 1.12)
            lit = k % 3 == 0
            tube([(*q, z + 0.008) for q in (a, mid, knee, b)], 0.016 if lit else 0.011, "g_cyan" if lit else "gold", p)
            cyl(0.03, 0.02, (*b, z), "gold", r=0.005, parent=p, seg=16)
    box((1.3, 1.3, 0.1), (0, 0, z), "dark", r=0.02, corner=0.06, parent=p)
    box((1.16, 1.16, 0.04), (0, 0, z + 0.09), "g_cyan", r=0.005, corner=0.06, parent=p)
    box((1.12, 1.12, 0.17), (0, 0, z + 0.12), "steel", r=0.05, corner=0.1, parent=p)
    box((0.62, 0.62, 0.02), (0, 0, z + 0.285), "blue", r=0.008, corner=0.08, parent=p)
    for x, y in ((1.3, 1.25), (-1.3, -1.25)):
        for i in range(3):
            cyl(0.42, 0.17, (x, y, z + i * 0.23), "white", r=0.03, parent=p)
            cyl(0.395, 0.07, (x, y, z + 0.165 + i * 0.23), "g_blue", r=0.004, parent=p)
        cyl(0.42, 0.05, (x, y, z + 0.69), "sky", r=0.02, parent=p)
    for i in range(4):
        box((0.1, 1.05, 0.42), (-1.65 + i * 0.22, 1.2, z), "navy", r=0.01, parent=p)
        for j in range(4):
            box((0.13, 0.18, 0.22), (-1.65 + i * 0.22, 0.8 + j * 0.26, z + 0.13), "rubber", r=0.01, parent=p)
    for i in range(3):
        for j in range(3):
            cyl(0.12, 0.2, (1.0 + i * 0.3, -1.55 + j * 0.3, z), "steel" if (i + j) % 2 else "indigo", r=0.02, parent=p, seg=32)
    for _ in range(260):
        x, y = rnd.uniform(-1.8, 1.8), rnd.uniform(-1.8, 1.8)
        if any(abs(x - a) < c and abs(y - b) < c for a, b, c in taken) or min(abs(x), abs(y)) < 0.8:
            continue
        box(rnd.choice([(0.1, 0.05, 0.04), (0.05, 0.1, 0.04), (0.14, 0.09, 0.06)]), (x, y, z), rnd.choice(["steel", "rubber", "gold"]), r=0.006, parent=p)

    # Interfaz: vidrio esmerilado con una aplicación en relieve.
    p = empty((0, 0, 4.6))
    top = p
    box((4.4, 4.4, 0.2), (0, 0, 0), "glass", r=0.05, corner=0.5, parent=p)
    z = 0.26
    box((3.75, 3.75, 0.08), (0, 0, z), "white", r=0.025, corner=0.2, parent=p)
    z += 0.08
    box((3.5, 0.34, 0.05), (0, 1.62, z), "blue", r=0.015, corner=0.1, parent=p)
    for i, c in enumerate(("red", "gold", "g_teal")):
        cyl(0.06, 0.04, (-1.58 + i * 0.19, 1.62, z + 0.04), c, r=0.01, parent=p, seg=24)
    box((1.3, 0.13, 0.03), (0.3, 1.62, z + 0.045), "white", r=0.01, corner=0.05, parent=p)
    box((0.85, 3.05, 0.05), (-1.32, -0.16, z), "navy", r=0.015, corner=0.1, parent=p)
    for i in range(6):
        box((0.12, 0.12, 0.03), (-1.56, 1.05 - i * 0.42, z + 0.05), "g_cyan" if i == 1 else "sky", r=0.01, corner=0.03, parent=p)
        box((0.4, 0.07, 0.02), (-1.2, 1.05 - i * 0.42, z + 0.05), "white", r=0.006, parent=p)
    box((2.45, 1.45, 0.1), (0.5, 0.62, z + 0.12), "indigo", r=0.03, corner=0.13, parent=p)
    chart = [(-0.5, 0.2), (-0.15, 0.55), (0.2, 0.4), (0.6, 0.85), (1.0, 0.7), (1.5, 1.12)]
    tube([(x, y, z + 0.27) for x, y in chart], 0.035, "g_white", p, smooth=True)
    for x, y in chart[1::2]:
        ball(0.075, (x, y, z + 0.27), "g_cyan", p)
    box((1.15, 1.25, 0.1), (-0.15, -0.95, z + 0.06), "sky", r=0.03, corner=0.13, parent=p)
    bars = []
    for i, hh in enumerate((0.22, 0.42, 0.32, 0.6)):
        bars.append(box((0.16, 0.16, hh), (-0.52 + i * 0.25, -0.95, z + 0.16), ("blue", "indigo", "blue", "g_cyan")[i], r=0.03, parent=p))
    box((1.15, 0.72, 0.1), (1.15, -0.68, z + 0.06), "white", r=0.03, corner=0.12, parent=p)
    cyl(0.17, 0.05, (0.82, -0.68, z + 0.16), "blue", parent=p)
    for i in range(3):
        box((0.5 - i * 0.12, 0.07, 0.02), (1.3 - i * 0.06, -0.52 - i * 0.16, z + 0.16), "sky", r=0.006, parent=p)
    box((1.15, 0.4, 0.14), (1.15, -1.37, z + 0.06), "blue", r=0.04, corner=0.18, parent=p)
    box((0.55, 0.07, 0.02), (1.15, -1.37, z + 0.2), "g_white", r=0.006, parent=p)

    # Pilares y haces de datos: unen las tres capas.
    posts = [cyl(0.045, 4.45, (x, y, 0.25), "steel", r=0.01, seg=24) for x in (-1.84, 1.84) for y in (-1.84, 1.84)]
    beams = [cyl(0.014, 1.75, (x, y, 3.0), "g_cyan", r=0.002, seg=12)
             for x, y in ((0.4, 0.4), (0, 0), (-0.4, -0.4), (0.4, -0.4), (-0.4, 0.4))]

    def stack(t):
        """La pila se comprime para caber en el cubo y vuelve a abrirse."""
        c = squeeze(t)
        board.location.z = 2.4 - 0.65 * c
        top.location.z = 4.6 - 1.17 * c
        for o in posts:
            o.scale.z = 1 - 0.27 * c
        for o in beams:
            o.scale.z = 1 - 0.6 * c
        for i, o in enumerate(bars):  # los datos llegan con la respuesta
            o.scale.z = 1 - 0.75 * (ease(t, 0.08, 0.12) - ease(t, 0.89 + i * 0.015, 0.94 + i * 0.015))
    ANIM.append(stack)

    # Paquetes de datos: suben por los pilares, de la nube a la interfaz.
    for i, (x, y) in enumerate(((1.84, 1.84), (-1.84, 1.84), (-1.84, -1.84), (1.84, -1.84))):
        for j in range(3):
            b = ball(0.085, (x, y, 0.4), "g_cyan")
            ANIM.append(lambda t, b=b, o=(i / 4 + j) / 3: setattr(
                b.location, "z", 0.4 + (4.1 - 1.2 * squeeze(t)) * ((2 * t + o) % 1)))

    cube_shell()
    request()


def squeeze(t):
    return ease(t, 0.02, 0.08) - ease(t, 0.34, 0.42)


def cube_shell(n=9, side=4.4, half=2.42, z0=-0.12):
    """El cubo del logo: caras de baldosas que se arman y se deshacen en ola."""
    step = side / n
    mid = z0 + half
    faces = (((0, 0, 1), "sky"), ((0, -1, 0), "blue"), ((1, 0, 0), "indigo"), ((0, 1, 0), "blue"), ((-1, 0, 0), "indigo"))
    for normal, skin in faces:
        nv = Vector(normal)
        for i in range(n):
            for j in range(n):
                a, b = (i - (n - 1) / 2) * step, (j - (n - 1) / 2) * step
                d = step - 0.018
                if normal[2]:
                    home, size = Vector((a, b, mid + half)), (d, d, 0.1)
                    wave = 0.35 * (i + (n - 1 - j)) / (2 * n - 2)
                else:
                    home = nv * half + Vector((a * abs(nv.y), a * abs(nv.x), mid + b))
                    size = (d, 0.1, d) if nv.y else (0.1, d, d)
                    wave = 0.3 + 0.7 * ((n - 1 - j) + 0.35 * abs(a / step)) / ((n - 1) * 1.175)
                o = box(size, home, skin, r=0.022)
                offset = Vector((0, 0, size[2] / 2))
                axis = 0 if nv.y or nv.z else 1

                def tile(t, o=o, home=home - offset, offset=offset, nv=nv, w=wave, axis=axis):
                    k = ease(t, 0.07 + 0.07 * w, 0.11 + 0.07 * w) - ease(t, 0.24 + 0.09 * w, 0.29 + 0.09 * w)
                    f = max(k, 0.001)
                    o.scale = (f, f, f)
                    o.location = home + nv * 0.35 * (1 - k) + offset * (1 - f)
                    o.rotation_euler[axis] = 1.6 * (1 - k)
                ANIM.append(tile)


def request():
    """Una petición baja de la interfaz a la nube y la respuesta vuelve con los datos."""
    route = [  # (t, punto); las etiquetas de la web se encienden con estos mismos tiempos
        (0.44, (1.15, -1.37, 5.3)), (0.47, (1.15, -1.37, 5.45)), (0.51, (0.4, -0.4, 5.4)), (0.56, (0.4, -0.4, 3.2)),
        (0.60, (0.75, 0.0, 3.2)), (0.64, (1.3, 0.75, 3.2)), (0.68, (1.3, 1.25, 3.75)), (0.72, (0.1, -0.9, 3.35)),
        (0.75, (-0.7, -2.0, 3.3)), (0.78, (-0.7, -2.1, 1.5)), (0.83, (-0.7, -2.0, 1.5)), (0.90, (-0.7, -2.0, 5.2)),
        (0.94, (-0.15, -0.95, 5.8)),
    ]

    def at(t):
        for (t0, p0), (t1, p1) in zip(route, route[1:]):
            if t <= t1:
                return Vector(p0).lerp(Vector(p1), ease(t, t0, t1))
        return Vector(route[-1][1])

    for skin, start, stop in (("g_request", 0.44, 0.82), ("g_response", 0.82, 0.94)):
        for i in range(12):
            b = ball(0.17 * (1 - i / 13), route[0][1], skin)

            def fly(t, b=b, lag=i * 0.0035, start=start, stop=stop):
                u = t - lag
                f = max(ease(u, start, start + 0.015) - ease(u, stop, stop + 0.015), 0.001)
                b.location, b.scale = at(u), (f, f, f)
            ANIM.append(fly)


def alegra():
    skins = ["blue", "white", "sky", "indigo", "white", "blue", "glass"]
    for x in range(3):
        for y in range(3):
            for z in range(3):
                if (x, y, z) == (2, 1, 1):
                    continue
                home = Vector((x, y, z)) * 1.07
                g = empty(home)
                box((1, 1, 1), (0, 0, 0), skins[(x * 2 + y * 3 + z * 5) % 7], r=0.09, parent=g)
                if (x + y + z) % 2 == 0:  # marca grabada en las cuatro caras
                    for q in range(4):
                        f = empty((0, 0, 0), (0, 0, 90 * q), g)
                        box((0.4, 0.02, 0.07), (0, -0.5, 0.6), "g_blue", r=0.004, parent=f)
                        box((0.25, 0.02, 0.07), (-0.075, -0.5, 0.42), "steel", r=0.004, parent=f)
                if z == 2 and (x + y) % 2:
                    cyl(0.2, 0.05, (0, 0, 0.99), "steel", parent=g)
                out = Vector((x - 1, y - 1, z - 1)) * 0.42
                ANIM.append(lambda t, g=g, home=home, out=out, d=0.03 * z: setattr(g, "location", home + out * bump(t, 0.16 + d, 0.78 + d)))
    # Módulo que encaja, con conectores encendidos.
    m = empty((3.75, 1.07, 1.07))
    box((1, 1, 1), (0, 0, 0), "teal", r=0.09, parent=m)
    for dy in (-0.25, 0.25):
        for dz in (0.28, 0.72):
            cyl(0.07, 0.95, (-1.4, dy, dz), "g_teal", rot=(0, pi / 2, 0), seg=24, parent=m)
    box((0.02, 0.5, 0.5), (0.5, 0, 0.25), "steel", r=0.005, parent=m)
    ANIM.append(lambda t: setattr(m.location, "x", 3.75 - 1.61 * (ease(t, 0.58, 0.76) - ease(t, 0.87, 1))))


def tocata():
    box((5, 2.5, 0.42), (0, 0, 0), "dark", r=0.06, corner=0.18)
    box((4.8, 2.3, 0.03), (0, 0, 0.415), "navy", r=0.01, corner=0.12)
    box((4.9, 0.02, 0.05), (0, -1.25, 0.2), "g_pink", r=0.004)
    for x in (-1.55, 1.55):
        cyl(0.84, 0.09, (x, 0.12, 0.44), "steel", r=0.03)
        cyl(0.76, 0.06, (x, 0.12, 0.52), "rubber", r=0.02)
        n0 = objects()
        cyl(0.42, 0.03, (x, 0.12, 0.575), "indigo", r=0.01)
        cyl(0.12, 0.04, (x, 0.12, 0.6), "g_pink", r=0.01)
        box((0.04, 0.28, 0.02), (x, 0.65, 0.575), "g_white", r=0.004)
        box((0.3, 0.05, 0.02), (x + 0.2, 0.12, 0.6), "g_white", r=0.004)
        disc = grab(n0, (x, 0.12, 0))
        ANIM.append(lambda t, disc=disc: setattr(disc, "rotation_euler", (0, 0, -2 * pi * 4 * t)))
        for i in range(4):
            box((0.28, 0.2, 0.07), (x - 0.54 + i * 0.36, -0.95, 0.44), ("g_blue", "g_pink", "g_cyan", "indigo")[i], r=0.03, corner=0.04)
    for i in range(3):
        x = -0.36 + i * 0.36
        box((0.05, 0.95, 0.01), (x, -0.5, 0.445), "rubber", r=0.002)
        fader = box((0.22, 0.13, 0.13), (x, -0.75 + i * 0.27, 0.45), "white", r=0.03)
        ANIM.append(lambda t, f=fader, i=i: setattr(f.location, "y", -0.48 + 0.3 * sin(2 * pi * (t * (i + 1) + i / 3))))
        for j in range(3):
            cyl(0.09, 0.15, (x, 0.22 + j * 0.3, 0.44), "sky" if j == i else "steel", seg=32)
    # Pantalla del DJ con la biblioteca real.
    p = empty((0, 1.55, 0.1), (-8, 0, 0))
    box((4.5, 0.12, 2.5), (0, 0, 0.1), "steel", r=0.05, parent=p)
    box((4.4, 0.02, 2.4), (0, -0.061, 0.15), "rubber", r=0.008, parent=p)
    screen(4.22, 2.2, (0, -0.075, 0.25), "tocata-dj.webp", p)
    box((4.5, 0.5, 0.1), (0, 1.65, 0), "steel", r=0.03)
    # Teléfono de la mesa y micrófono.
    ph = phone(2.1, (3.15, -0.75, 0.05), (-12, 0, 18), "tocata-mesas.jpeg")
    ANIM.append(lambda t: setattr(ph.location, "z", 0.12 - 0.07 * cos(4 * pi * t)))
    for i in range(4):  # canciones pedidas
        n0 = objects()
        box((0.5, 0.06, 0.5), (0, 0, -0.25), ("indigo", "red", "blue", "teal")[i], r=0.02, corner=0.02)
        ball(0.07, (-0.06, -0.05, -0.08), "white")
        box((0.03, 0.04, 0.24), (0, -0.05, -0.08), "white", r=0.005)
        card = grab(n0)

        def fly(t, card=card, o=i / 4):
            u = (t + o) % 1
            a, b, c = Vector((3.1, -1.1, 1.5)), Vector((2.6, -1.2, 3.6)), Vector((0.6, 1.2, 2.2))
            card.location = a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u ** 2
            card.scale = [max(0.001, min(1, 7 * u, 7 * (1 - u)))] * 3
            card.rotation_euler = (0, 0, 0.3 + 0.45 * sin(2 * pi * u))
        ANIM.append(fly)
    m = empty((-1.9, -1.85, 0.3), (0, 90, -6))
    cyl(0.13, 1.5, (0, 0, 0), "dark", top=0.19, parent=m)
    cyl(0.23, 0.1, (0, 0, 1.48), "steel", parent=m)
    ball(0.31, (0, 0, 1.78), "steel", m)


def ehealth():
    box((2.0, 1.2, 0.1), (0, 0.2, 0), "white", r=0.04, corner=0.3)
    box((0.4, 0.14, 1.0), (0, 0.4, 0.08), "steel", r=0.05)
    p = empty((0, 0.2, 0.6), (-4, 0, 0))
    box((4.6, 0.18, 2.85), (0, 0, 0), "white", r=0.07, parent=p)
    box((4.38, 0.02, 2.63), (0, -0.092, 0.11), "navy", r=0.008, parent=p)
    y = -0.11
    box((2.0, 0.05, 1.5), (-1.08, y, 1.06), "sky", r=0.02, parent=p)
    ball(0.27, (-1.08, y - 0.06, 1.98), "white", p)
    body = ball(0.5, (-1.08, y - 0.02, 1.26), "blue", p)
    body.scale = (1, 0.35, 0.72)
    box((0.4, 0.05, 0.28), (-0.4, y - 0.05, 2.16), "indigo", r=0.015, parent=p)
    # Corte radiológico: costillas luminosas.
    box((2.0, 0.05, 1.5), (1.08, y, 1.06), "rubber", r=0.02, parent=p)
    tube([(1.08, y - 0.05, 1.2), (1.08, y - 0.05, 2.42)], 0.045, "g_white", p)
    for i in range(5):
        zz, w = 2.28 - i * 0.21, 0.5 + 0.06 * i
        for s in (-1, 1):
            tube([(1.08, y - 0.05, zz), (1.08 + s * w * 0.75, y - 0.05, zz + 0.03), (1.08 + s * w, y - 0.05, zz - 0.2)], 0.027, "g_cyan", p, smooth=True)
    pulse = [(-2.0, 0.6), (-1.1, 0.6), (-0.95, 0.72), (-0.8, 0.6), (-0.6, 0.6), (-0.45, 0.95), (-0.28, 0.25), (-0.12, 0.6), (0.6, 0.6), (0.75, 0.72), (0.9, 0.6), (2.0, 0.6)]
    tube([(x, y - 0.05, z) for x, z in pulse], 0.03, "g_teal", p)
    beat = ball(0.09, (-2, y - 0.07, 0.6), "g_white", p)
    ANIM.append(lambda t: setattr(beat, "location", along([(x, y - 0.07, z) for x, z in pulse], (3 * t) % 1)))
    scan = box((1.9, 0.03, 0.035), (1.08, y - 0.09, 1.1), "g_teal", r=0.004, parent=p)
    ANIM.append(lambda t: setattr(scan.location, "z", 1.8 - 0.68 * cos(4 * pi * t)))
    n0 = objects()
    box((1.15, 1.15, 0.3), (1.55, -0.95, 0), "blue", r=0.08, corner=0.2)
    box((0.24, 0.76, 0.06), (1.55, -0.95, 0.29), "white", r=0.025)
    box((0.76, 0.24, 0.06), (1.55, -0.95, 0.292), "white", r=0.025)
    kit = grab(n0, (1.55, -0.95, 0))

    def hop(t):
        kit.location.z = 0.45 * bump(t, 0.1, 0.9)
        kit.rotation_euler = (0.9 * bump(t, 0.1, 0.9), 0, 2 * pi * ease(t, 0.1, 0.9))
    ANIM.append(hop)
    n0 = objects()
    # Estetoscopio.
    tube([(-2.0, -0.6, 0.12), (-1.0, -0.75, 0.1), (-0.2, -1.2, 0.1), (-0.6, -1.9, 0.1), (-1.4, -1.8, 0.12)], 0.07, "indigo", smooth=True)
    cyl(0.33, 0.14, (-1.6, -1.75, 0), "steel", r=0.04)
    cyl(0.25, 0.03, (-1.6, -1.75, 0.135), "white")
    for dy in (-0.28, 0.28):
        tube([(-2.0, -0.6, 0.12), (-2.35, -0.6 + dy * 0.7, 0.12), (-2.85, -0.6 + dy, 0.12)], 0.045, "steel", smooth=True)
        ball(0.09, (-2.87, -0.6 + dy, 0.12), "rubber")
    grab(n0).location = (0.75, 0.25, 0)


def public_sector():
    box((5.4, 5.4, 0.28), (0, 0, 0), "blue", r=0.05, corner=0.45)
    box((5.2, 5.2, 0.03), (0, 0, 0.275), "navy", r=0.01, corner=0.38)
    rnd = random.Random(3)
    for i in range(11):  # prestadores de la red
        for j in range(11):
            x, y = -2.3 + i * 0.46, -2.3 + j * 0.46
            if x < 1.2 and y > -1.35 or (x > 0.6 and y < -0.8):
                continue
            h = rnd.choice((0.08, 0.14, 0.26))
            pin = empty((x, y, 0.3))
            cyl(0.085, h + 0.25, (0, 0, -0.25), "steel", seg=24, parent=pin)
            cyl(0.087, 0.04, (0, 0, h), "g_teal" if rnd.random() < 0.3 else "g_blue", seg=24, parent=pin)
            far = Vector((x + 0.65, y - 0.7)).length
            ANIM.append(lambda t, pin=pin, far=far: setattr(pin.location, "z", 0.3 + 0.22 * max(0, sin(2 * pi * (2 * t - far / 3))) ** 2))
    bx, by = -0.65, 0.7
    box((3.1, 3.1, 1.9), (bx, by, 0.3), "white", r=0.05, corner=0.1)
    box((3.2, 3.2, 0.08), (bx, by, 2.17), "steel", r=0.02, corner=0.1)
    tower = empty()
    box((2.0, 2.0, 1.25), (bx, by, 2.2), "white", r=0.05, corner=0.1, parent=tower)
    box((2.1, 2.1, 0.08), (bx, by, 3.42), "steel", r=0.02, corner=0.1, parent=tower)
    box((1.9, 1.9, 0.06), (bx, by, 2.2), "g_cyan", r=0.01, corner=0.1)
    ANIM.append(lambda t: setattr(tower.location, "z", 0.55 * bump(t, 0.15, 0.85)))
    for half, n, z0, rows in ((1.55, 6, 0.75, 2), (1.0, 4, 2.4, 2)):
        step = (half * 2 - 0.3) / n
        for r in range(rows):
            for i in range(n):
                o = -half + 0.15 + step * (i + 0.5)
                g = "g_white" if rnd.random() < 0.45 else "blue"
                wz, own = z0 + r * 0.62 * (0.85 if half == 1.0 else 1), tower if half == 1.0 else None
                for e in (-half, half):
                    box((step * 0.66, 0.04, 0.4), (bx + o, by + e, wz), g, r=0.01, parent=own)
                    box((0.04, step * 0.66, 0.4), (bx + e, by + o, wz), g, r=0.01, parent=own)
    box((0.9, 0.5, 0.06), (bx, by - 1.75, 0.8), "blue", r=0.02)
    box((0.7, 0.06, 0.46), (bx, by - 1.57, 0.3), "g_white", r=0.01)
    box((0.36, 1.2, 0.1), (bx, by, 3.5), "g_blue", r=0.03, parent=tower)
    box((1.2, 0.36, 0.1), (bx, by, 3.502), "g_blue", r=0.03, parent=tower)
    # ICFES: pila de resultados en PDF.
    for i in range(9):
        box((1.15, 1.5, 0.05), (1.65 + rnd.uniform(-0.04, 0.04), -1.7, 0.3 + i * 0.065), "white", r=0.012, corner=0.04, rot=(0, 0, rnd.uniform(-0.06, 0.06)))
    z = 0.3 + 9 * 0.065
    n0 = objects()
    box((1.15, 1.5, 0.05), (1.65, -1.7, z), "white", r=0.012, corner=0.04)
    box((0.42, 0.2, 0.03), (1.37, -1.12, z + 0.045), "red", r=0.01, corner=0.04)
    for i in range(6):
        box((0.85 - 0.18 * (i % 2), 0.055, 0.02), (1.65 - 0.09 * (i % 2), -1.4 - i * 0.15, z + 0.045), "sky", r=0.005)
    sheet = grab(n0, (1.65, -1.7, z))

    def lift(t):
        sheet.location.z = z + 1.1 * bump(t, 0.1, 0.9)
        sheet.rotation_euler = (0.5 * bump(t, 0.1, 0.9), 0, 2 * pi * ease(t, 0.15, 0.85))
    ANIM.append(lift)


def ecoplayas():
    box((5.2, 5.2, 0.55), (0, 0, -0.6), "steel", r=0.06, corner=0.5)
    box((3.5, 5.0, 0.36), (0.75, 0, -0.12), "sand", r=0.1, corner=0.35)
    box((1.75, 5.0, 0.22), (-1.65, 0, -0.1), "water", r=0.05, corner=0.35)
    for k in range(3):  # espuma
        foam = tube([(-0.95 - k * 0.45 + 0.1 * sin(i * 1.7 + k), -2.2 + i * 0.55, 0.14 if k else 0.2) for i in range(9)], 0.045 - k * 0.01, "white", smooth=True)
        ANIM.append(lambda t, f=foam, k=k: setattr(f.location, "x", 0.11 * sin(2 * pi * (2 * t - k / 3))))
    # Transecto con banderines.
    for y in (-1.5, 0.95):
        tube([(-0.5, y, 0.27), (2.3, y, 0.27)], 0.022, "g_white")
        for x in (-0.5, 0.45, 1.4, 2.3):
            cyl(0.025, 0.7, (x, y, 0.2), "steel", seg=16)
            box((0.3, 0.02, 0.18), (x + 0.16, y, 0.7), "g_teal" if x < 0 else "blue", r=0.004)
    for x in (0.45, 1.4):
        tube([(x, -1.5, 0.27), (x, 0.95, 0.27)], 0.018, "g_white")
    # Sombrilla.
    s = empty((2.05, 1.0, 0.2), (4, 12, 0))
    cyl(0.035, 1.9, (0, 0, 0), "steel", parent=s, seg=24)
    cyl(0.85, 0.42, (0, 0, 1.45), "blue", r=0, top=0.05, parent=s, seg=10)
    cyl(0.87, 0.05, (0, 0, 1.42), "white", r=0.01, parent=s, seg=10)
    # Residuos que se cuentan.
    b = empty((-0.2, -0.75, 0.5), (0, 90, 25))
    b.scale = (1.9, 1.9, 1.9)
    cyl(0.13, 0.5, (0, 0, 0), "glass", parent=b, seg=32)
    cyl(0.13, 0.16, (0, 0, 0.5), "glass", top=0.055, parent=b, seg=32)
    cyl(0.065, 0.08, (0, 0, 0.66), "blue", parent=b, seg=24)
    c = empty((1.55, -0.45, 0.46), (0, 90, -50))
    c.scale = (1.7, 1.7, 1.7)
    cyl(0.13, 0.42, (0, 0, 0), "red", r=0.03, parent=c, seg=32)
    cyl(0.12, 0.02, (0, 0, 0.42), "steel", parent=c, seg=32)
    d = box((0.5, 0.4, 0.34), (0.1, 0.45, 0.22), "gold", r=0.02, rot=(0, 0, 0.5))
    for i, o in enumerate((b, c, d)):
        ring = cyl(0.42, 0.02, (o.location.x, o.location.y, 0.24), "g_teal", r=0.004)
        z0, turn = o.location.z, o.rotation_euler.z

        def count(t, o=o, ring=ring, z0=z0, turn=turn, a=0.05 + i * 0.28):
            k = bump(t, a, a + 0.36)
            o.location.z, o.rotation_euler.z = z0 + 0.75 * k, turn + 2 * pi * ease(t, a, a + 0.36)
            ring.scale = (max(k, 0.001), max(k, 0.001), 1 if k > 0.01 else 0.001)
        ANIM.append(count)
    ph = phone(3.3, (0.75, 1.55, 0.18), (-8, 0, 22), "ecoplayas.jpeg")
    ANIM.append(lambda t: setattr(ph.location, "z", 0.28 - 0.1 * cos(4 * pi * t)))


PIECES = {
    "hero": hero, "alegra": alegra, "tocata": tocata,
    "global-ehealth": ehealth, "public-sector": public_sector, "ecoplayas": ecoplayas,
}
# Dirección de cámara: las piezas con pantalla se miran más de frente.
VIEW = {"hero": (1, -1.12, 0.92), "tocata": (0.24, -1, 0.5), "global-ehealth": (0.2, -1, 0.42), "ecoplayas": (0.62, -1, 0.62)}

# Giro: vuelta completa, o vaivén en grados si la pieza tiene una pantalla que debe verse.
SWING = {"tocata": 24, "global-ehealth": 30, "ecoplayas": 28}


# Giro a medida: el hero muestra el logo de frente y da la vuelta con la petición.
TURN = {"hero": lambda t: -2 * pi * ease(t, 0.36, 1)}


# --- estudio ------------------------------------------------------------------

def area(loc, target, size, power, color="ffffff"):
    d = bpy.data.lights.new("area", "AREA")
    d.size, d.energy, d.color = size, power, rgb(color)[:3]
    o = bpy.data.objects.new("area", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def use_gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == kind
        if any(d.use for d in prefs.devices):
            return "GPU"
    return "CPU"


def cycles(size, samples):
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.engine = "CYCLES"
    scene.cycles.device = use_gpu()
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoising_use_gpu = True
    scene.render.use_persistent_data = True
    scene.cycles.sample_clamp_indirect = 8
    scene.cycles.transmission_bounces = 10
    scene.render.image_settings.file_format = "PNG"
    return scene


def assembly(name, root):
    """Devuelve f(t): la pieza se arma de la nada (t = 0) a su posición de reposo (t = 1)."""
    items = [o for o in root.children]
    if name == "global-ehealth":  # el monitor se arma por partes
        panel = max(items, key=lambda o: len(o.children))
        items.remove(panel)
        items += panel.children

    def low(o):
        z = [(o.matrix_world @ Vector(c)).z for o in (o, *o.children_recursive) if o.type in ("MESH", "CURVE") for c in o.bound_box]
        return min(z) if z else 0
    items.sort(key=low)
    last = max(items, key=lambda o: o.location.x) if name == "alegra" else None  # el módulo encaja al final
    lo, hi = low(items[0]), low(items[-1])
    parts = []
    for k, o in enumerate(items):
        u = 0.5 * k / (len(items) - 1) + 0.5 * (low(o) - lo) / (hi - lo)
        if o is last:
            u = 1
        elif last:
            u *= 0.8
        curve = o.type == "CURVE"
        if curve:
            u = 0.75 + 0.25 * u
        home = o.location.copy()
        away = (home - Vector((1.07, 1.07, 1.07))) * 0.6 + Vector((0, 0, 0.5)) if name == "alegra" else Vector((0, 0, 0.9))
        parts.append((o, u, curve, home, away, o.scale.copy(), o.rotation_euler.copy()))

    def f(t):
        for o, u, curve, home, away, scale, turn in parts:
            k = ease(t, 0.66 * u, 0.66 * u + 0.34)
            if curve:  # los trazos se dibujan
                o.data.bevel_factor_end = k
                o.scale = scale * (1 if k > 0.01 else 0.001)
                continue
            o.scale = scale * max(k, 0.001)
            o.location = home + away * (1 - k)
            if name == "alegra":
                o.rotation_euler = (turn.x, turn.y, turn.z + 1.57 * (1 - k))
        bpy.context.view_layer.update()
    return f


def portrait(out, size, samples, frames, nx=96, ny=144, px=26, py=12):
    """La foto se vuelve un muro de piezas, se levanta en azul y vuelve a ser la foto.

    En t = 0 y t = 1 el muro está plano y coincide al píxel con la foto, que en la web está debajo.
    """
    import numpy as np
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = cycles(size, samples)
    img = bpy.data.images.load(str(IMG / "portrait.webp"))
    img.colorspace_settings.name = "Non-Color"
    iw, ih = img.size
    pix = np.array(img.pixels[:], dtype=np.float32).reshape(ih, iw, 4)[..., 0]
    h, w = ih // ny, iw // nx
    lum = pix[:h * ny, :w * nx].reshape(ny, h, nx, w).mean((1, 3))
    lum = np.pad(lum, ((py, py), (px, px)), mode="edge")  # margen para que el giro no enseñe el borde
    NY, NX = lum.shape
    gray = np.where(lum <= 0.04045, lum / 12.92, ((lum + 0.055) / 1.055) ** 2.4)
    tone = np.clip((lum - 0.03) / 0.72, 0, 1)
    stops = np.array([rgb(c)[:3] for c in ("050b22", "12308f", "2563eb", "7db4ff", "ffffff")])
    n0 = np.minimum((tone * 4).astype(int), 3)
    fr = (tone * 4 - n0)[..., None]
    blue = stops[n0] * (1 - fr) + stops[n0 + 1] * fr

    st = 4.8 / nx
    ii, jj = np.meshgrid(np.arange(NX), np.arange(NY))
    cx, cz = (ii - NX / 2 + 0.5) * st, (jj - NY / 2 + 0.5) * st
    n = NX * NY
    corner = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], dtype=np.float32)
    quads = [(a + e, a + (e + 1) % 4, a + 4 + (e + 1) % 4, a + 4 + e) for a in (0, 4) for e in range(4)] + [(8, 9, 10, 11)]
    me = bpy.data.meshes.new("pins")
    me.from_pydata([(0, 0, 0)] * (12 * n), [], [tuple(12 * k + v for v in q) for k in range(n) for q in quads])
    ca = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    m = bpy.data.materials.new("pins")
    m.use_nodes = True
    nt = m.node_tree
    pb, mo = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    vc, em, mix = (nt.nodes.new(k) for k in ("ShaderNodeVertexColor", "ShaderNodeEmission", "ShaderNodeMixShader"))
    vc.layer_name = "c"
    pb.inputs["Roughness"].default_value, pb.inputs["Specular IOR Level"].default_value = 0.7, 0.1
    nt.links.new(vc.outputs["Color"], pb.inputs["Base Color"])
    nt.links.new(vc.outputs["Color"], em.inputs["Color"])
    nt.links.new(vc.outputs["Alpha"], mix.inputs[0])  # alfa 0 = foto tal cual, 1 = pieza iluminada
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(pb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], mo.inputs["Surface"])
    me.materials.append(m)
    wall = bpy.data.objects.new("wall", me)
    scene.collection.objects.link(wall)

    # Onda desde la cara.
    dist = np.hypot((ii - px) / nx - 0.53, ((jj - py) / ny - 0.8) * 1.5)
    dist = dist / dist.max()

    def smooth(x):
        x = np.clip(x, 0, 1)
        return x * x * (3 - 2 * x)

    def pose(t):
        e = smooth((t - 0.04 - 0.2 * dist) / 0.16) - smooth((t - 0.58 - 0.2 * dist) / 0.18)
        ring = np.exp(-((dist - (1.9 * (t - 0.08))) / 0.07) ** 2) + np.exp(-((dist - (1.9 * (t - 0.5))) / 0.07) ** 2)
        hh = e * (0.04 + 0.2 * tone + 0.16 * ring)
        v = np.zeros((NY, NX, 12, 3), dtype=np.float32)
        for a, q, y in ((0, 0.5 - 0.03 * e, 0.0 * hh), (4, 0.5 - 0.03 * e, -np.maximum(hh - 0.006, 0)), (8, 0.5 - 0.075 * e, -hh)):
            v[:, :, a:a + 4, 0] = cx[..., None] + corner[:, 0] * (q * st)[..., None]
            v[:, :, a:a + 4, 1] = y[..., None]
            v[:, :, a:a + 4, 2] = cz[..., None] + corner[:, 1] * (q * st)[..., None]
        me.vertices.foreach_set("co", v.ravel())
        c = np.ones((NY, NX, 12, 4), dtype=np.float32)
        c[..., :3] = (gray[..., None] * (1 - e[..., None]) + blue * e[..., None])[:, :, None, :]
        c[..., 3] = e[..., None]
        ca.data.foreach_set("color", c.ravel())
        me.update()
        wall.rotation_euler.z = radians(20) * sin(2 * pi * t) * sin(pi * t)

    area((-5, -6, 5), (0, 0, 0), 4, 520)
    area((6, -5, -1), (0, 0, 0), 4, 160, "8fb4ff")
    world = bpy.data.worlds.new("w")
    scene.world, world.use_nodes = world, True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = rgb("8fa8e0")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit, cam.data.sensor_width, cam.data.lens = "HORIZONTAL", 36, 90
    cam.location, cam.rotation_euler = (0, -4.8 * 90 / 36, 0), (pi / 2, 0, 0)
    scene.render.resolution_y = size * ny // nx
    scene.view_settings.view_transform = "Standard"
    for k in range(frames):
        pose(k / (frames - 1))
        scene.render.filepath = str(out / "frames" / "portrait" / f"{k:03d}.png")
        bpy.ops.render.render(write_still=True)


def render(name, out, size, samples, frames, intro):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    materials()
    ANIM.clear()
    PIECES[name]()
    bpy.context.view_layer.update()

    solids = [o for o in scene.objects if o.type in ("MESH", "CURVE")]
    corners = [o.matrix_world @ Vector(c) for o in solids for c in o.bound_box]
    mx, my = ((min(p[i] for p in corners) + max(p[i] for p in corners)) / 2 for i in (0, 1))
    if name == "alegra":
        mx = my = 1.07  # gira sobre el centro del cubo, no sobre el del módulo
    root = empty((mx, my, 0))
    for o in list(scene.objects):
        if o.parent is None and o is not root:
            o.parent = root
            o.matrix_parent_inverse = Matrix.Translation((-mx, -my, 0))

    def pose(t):
        for f in ANIM:
            f(t)
        swing = SWING.get(name)
        if name in TURN:
            root.rotation_euler.z = TURN[name](t)
        else:
            root.rotation_euler.z = radians(swing) * sin(2 * pi * t) if swing else 2 * pi * t
        bpy.context.view_layer.update()

    # El encuadre abarca todo el recorrido: nada se sale ni cambia de escala.
    pts = []
    for i in range(24):
        pose(i / 24)
        pts += [o.matrix_world @ Vector(c) for o in solids if o.matrix_world.median_scale > 0.05 for c in o.bound_box]
    pose(0)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c, k = (lo + hi) / 2, max(hi - lo) / 5

    def at(x, y, z):
        return c + Vector((x, y, z)) * k

    e = k * k
    area(at(-5, -6, 7), c, 5 * k, 900 * e)                    # principal, suave
    area(at(7, -4, 2.5), c, 5 * k, 320 * e, "dbe7ff")         # relleno
    area(at(5, 6, 5), c, 3 * k, 900 * e, "6ea8ff")            # contraluz azul
    area(at(-7, 3, 2), c, 3 * k, 600 * e, "8b7dff")           # contraluz índigo
    w = bpy.data.worlds.new("studio")
    scene.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = rgb("cfdcf5")
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera, cam.data.lens = cam, 70
    d = Vector(VIEW.get(name, (1, -1.1, 0.75))).normalized()
    cam.location = c + d * 20 * k
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = scene.render.resolution_y = size
    bpy.context.view_layer.update()
    loc, _ = cam.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [v for p in pts for v in p])
    cam.location = loc + d * (loc - c).length * 0.03
    cam.data.clip_end = 1000
    bpy.context.view_layer.update()
    uv = [world_to_camera_view(scene, cam, p) for p in pts]
    xs, ys = [q.x for q in uv], [q.y for q in uv]
    cam.data.shift_x = (min(xs) + max(xs)) / 2 - 0.5
    cam.data.shift_y = (min(ys) + max(ys)) / 2 - 0.5
    cam.data.lens *= 0.95 / max(max(xs) - min(xs), max(ys) - min(ys))
    cam.data.shift_x *= cam.data.lens / 70
    cam.data.shift_y *= cam.data.lens / 70

    cycles(size, samples)
    scene.render.film_transparent = True
    scene.cycles.film_transparent_glass = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.7
    print(f"[render] {name} en {scene.cycles.device}", flush=True)
    if intro:
        build = assembly(name, root)
        for i in range(intro):
            build(i / intro)
            scene.render.filepath = str(out / "intro" / name / f"{i:03d}.png")
            bpy.ops.render.render(write_still=True)
        return
    if not frames:
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        return
    for i in range(frames):
        pose(i / frames)
        scene.render.filepath = str(out / "frames" / name / f"{i:03d}.png")
        bpy.ops.render.render(write_still=True)


ap = argparse.ArgumentParser()
ap.add_argument("out", type=Path)
ap.add_argument("--only", default=",".join(PIECES))
ap.add_argument("--size", type=int, default=1600)
ap.add_argument("--samples", type=int, default=256)
ap.add_argument("--frames", type=int, default=0, help="cuadros del bucle; 0 = imagen fija")
ap.add_argument("--intro", type=int, default=0, help="cuadros del armado de la pieza")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
a.out.mkdir(parents=True, exist_ok=True)
for n in a.only.split(","):
    if n == "portrait":  # solo existe como animación: --only portrait --frames 100
        portrait(a.out.resolve(), a.size, a.samples, a.frames)
    else:
        render(n, a.out.resolve(), a.size, a.samples, a.frames, a.intro)
