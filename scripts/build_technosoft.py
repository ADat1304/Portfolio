"""Build src/model/technosoft.blend: Technosoft Building, 15 Duy Tan, Hanoi.

blender -b --factory-startup --python scripts/build_technosoft.py -- <bold serif .ttf>
Proportions are estimated from photos (9 floors, about 500 m2 each). The right and back
sides were not visible in any reference, so they simply repeat the window bands.
"""
from pathlib import Path
import math
import random
import sys
import bpy

OUT = Path(__file__).resolve().parents[1] / "src" / "model" / "technosoft.blend"
FONT = sys.argv[sys.argv.index("--") + 1]
random.seed(15)

W, D = 13.0, 10.0                 # half width / half depth in metres, front faces -Y
BAND0, PITCH, GLASS_H = 9.0, 3.3, 1.9
ROWS = 7
ROOF = BAND0 + PITCH * ROWS       # 32.1
FASCIA, BEAM = 32.8, 34.7

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
root = bpy.data.collections.new("TECHNOSOFT")
scene.collection.children.link(root)

COLORS = {
    "Cream": (0.72, 0.56, 0.38), "Joint": (0.50, 0.38, 0.25), "Slate": (0.055, 0.058, 0.075),
    "Plaque": (0.12, 0.12, 0.14), "Silver": (0.50, 0.51, 0.50), "Frame": (0.42, 0.45, 0.45),
    "GlassTeal": (0.03, 0.27, 0.36), "GlassDark": (0.03, 0.09, 0.12), "GlassCurtain": (0.36, 0.40, 0.36),
    "GlassPale": (0.25, 0.55, 0.48), "White": (0.8, 0.8, 0.76), "Paving": (0.36, 0.37, 0.37),
    "Red": (0.62, 0.02, 0.015), "Blue": (0.06, 0.12, 0.38), "Leaf": (0.06, 0.22, 0.035), "Pot": (0.42, 0.06, 0.03),
}
mats = {}
for name, rgb in COLORS.items():
    m = bpy.data.materials.new(f"MAT_{name}")
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 0.15 if name.startswith("Glass") else 0.65
    mats[name] = m

groups = {}


def mesh_part(group, verts, faces, mat):
    v, f, k = groups.setdefault(group, ([], [], []))
    base = len(v)
    v += verts
    f += [tuple(base + i for i in face) for face in faces]
    k += [mat] * len(faces)


def box(group, x0, x1, y0, y1, z0, z1, mat):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    verts = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    mesh_part(group, verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)


def on(face, u0, u1, z0, z1, mat, d0=-0.35, d1=0.0, group=None):
    """Box on a facade: u runs along the wall, d is the distance out from it."""
    group = group or f"Facade_{face}"
    if face in ("Left", "Right"):      # corners belong to the front and back walls
        u0, u1 = max(u0, -D - d0), min(u1, D + d0)
    if face == "Front": box(group, u0, u1, -D - d0, -D - d1, z0, z1, mat)
    if face == "Back": box(group, u0, u1, D + d0, D + d1, z0, z1, mat)
    if face == "Left": box(group, -W - d0, -W - d1, u0, u1, z0, z1, mat)
    if face == "Right": box(group, W + d0, W + d1, u0, u1, z0, z1, mat)


def window(face, u0, u1, z0, z1, panes, glass=None):
    step = (u1 - u0) / panes
    for i in range(panes):
        tone = glass or random.choices(["GlassTeal", "GlassDark", "GlassCurtain"], [6, 2, 2])[0]
        on(face, u0 + i * step, u0 + (i + 1) * step, z0, z1, tone, -0.36, -0.24)
        if i:
            on(face, u0 + i * step - 0.04, u0 + i * step + 0.04, z0, z1, "Frame", -0.26, -0.14)
    on(face, u0, u1, z0, z0 + 0.1, "Frame", -0.26, -0.1)


def facade(face, u0, u1, bays, rows, panes):
    """Cream wall between u0 and u1 with recessed windows in every bay of every row."""
    edges = [u0, *[e for bay in bays for e in bay], u1]
    for z0, z1 in rows:
        for a, b in zip(edges[::2], edges[1::2]):
            on(face, a, b, z0, z1, "Cream")
        for a, b in bays:
            window(face, a, b, z0, z1, panes)
    zs = [z for row in rows for z in row]
    for z0, z1 in zip(zs[1::2], [*zs[2::2], ROOF]):
        on(face, u0, u1, z0, z1, "Cream")
        for a, b in bays:                         # stone panel joints
            for u in (a, (a + b) / 2, b):
                on(face, u - 0.03, u + 0.03, z0, z1, "Joint", -0.1, 0.012)


UPPER = [(BAND0 + PITCH * i, BAND0 + PITCH * i + GLASS_H) for i in range(ROWS)]
FULL = [(1.2, 3.6), (5.2, 7.4), *UPPER]
BAYS = [(-11.9, -6.0), (-5.5, 0.1), (0.6, 6.0), (6.5, 12.2)]

# Core, with a recess behind the entrance
box("Core", -W + .35, W - .35, -D + .35, D - .35, 4.3, ROOF, "Slate")
box("Core", -W + .35, -5.5, -D + .35, D - .35, 0, 4.3, "Slate")
box("Core", 0.1, W - .35, -D + .35, D - .35, 0, 4.3, "Slate")
box("Core", -5.5, 0.1, -D + 2.6, D - .35, 0, 4.3, "Slate")

# Upper floors
facade("Front", -W, W, BAYS, UPPER, 6)
facade("Left", -D, -4.6, [(-9.1, -5.0)], FULL, 4)
facade("Left", 0.8, D, [(1.4, 9.1)], FULL, 7)
facade("Right", -D, D, [(-8.8, -3.2), (-2.6, 2.6), (3.2, 8.8)], FULL, 5)
facade("Back", -W, W, [(-12.0, -6.4), (-5.8, -.3), (.3, 5.8), (6.4, 12.0)], FULL, 5)
for face, spans in {"Left": [(-D, -4.6), (0.8, D)], "Right": [(-D, D)], "Back": [(-W, W)]}.items():
    for a, b in spans:
        on(face, a, b, 0, 1.2, "Slate", -0.35, 0.03)

# Left side: dark stair slab rising above the roof, with a slit of windows behind it
box("Stair_Slab", -W - 1.0, -W + 2.2, -4.6, -0.6, 0, 35.6, "Slate")
on("Left", -0.6, 0.8, 0, ROOF, "Slate", -0.35, -0.1)
for z0, z1 in FULL:
    on("Left", -0.4, 0.6, z0, z1, "GlassTeal", -0.2, -0.04)

# Podium: slate band and columns, two-storey glass on the right
on("Front", -W, -12.0, 0, BAND0, "Cream")
on("Front", 12.3, W, 0, BAND0, "Cream")
on("Front", -12.0, 12.3, 7.4, BAND0, "Slate", -0.35, 0.06)
on("Front", -11.95, -9.6, 7.5, BAND0 - .1, "Plaque", 0, 0.14)
for u in (-5.75, 0.35, 6.25):
    on("Front", u - 0.42, u + 0.42, 0, 7.6, "Slate", -0.35, 0.12)
for a, b in BAYS[:3]:
    on("Front", a, b, 4.2, 4.95, "Slate")
    window("Front", a, b, 4.95, 7.4, 4, "GlassPale")
for a, b in (BAYS[0], BAYS[2]):
    window("Front", a, b, 0.9, 4.2, 4, "GlassPale")
    on("Front", a, b, 0, 0.9, "Slate")
on("Front", 6.5, 12.3, 0, 0.9, "Slate")
window("Front", 6.5, 12.3, 0.9, 7.4, 4, "GlassPale")
on("Front", 6.5, 12.3, 4.3, 4.6, "White", -0.26, -0.16)

# Entrance: recessed doors, raised floor and steps
box("Entrance", -5.5, 0.1, -D - 0.1, -D + 2.7, 0, 0.9, "Slate")
box("Entrance", -5.5, 0.1, -D + 0.1, -D + 2.6, 4.1, 4.3, "White")
box("Entrance", -5.4, 0.0, -D + 2.45, -D + 2.62, 0.9, 4.1, "GlassDark")
for i in range(6):
    x = -5.4 + i * 1.08
    box("Entrance", x - .05, x + .05, -D + 2.35, -D + 2.5, 0.9, 4.1, "Silver")
for i in range(5):
    box("Entrance", -6.2, 0.8, -D - 0.1 - (i + 1) * 0.42, -D - 0.1 - i * 0.42, 0, 0.9 - (i + 1) * 0.15, "Slate" if i % 2 else "Plaque")

# Canopy with a rounded nose, overhanging the left corner
N = 10
nose = [(-D - 2.6 - 0.9 * math.sin(math.pi * i / N), 4.6 + 0.36 * math.cos(math.pi * i / N)) for i in range(N + 1)]
profile = [(-D + 0.1, 4.96), *nose, (-D + 0.1, 4.24)]
n = len(profile)
verts = [(x, y, z) for x in (-14.8, 6.7) for y, z in profile]
sides = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
mesh_part("Canopy", verts, [*sides, tuple(range(n)), tuple(reversed(range(n, 2 * n)))], "Silver")

# Roof: sign fascia, then the open concrete frame
on("Front", -W, W, ROOF, FASCIA, "Cream", -0.6, 0)
on("Left", -D, -4.6, ROOF, FASCIA, "Cream", -0.6, 0)
on("Left", 0.8, D, ROOF, FASCIA, "Cream", -0.6, 0)
on("Right", -D, D, ROOF, FASCIA, "Cream", -0.6, 0)
on("Back", -W, W, ROOF, FASCIA, "Cream", -0.6, 0)
box("Roof", -W + .5, W - .5, -D + .5, D - .5, ROOF - .1, ROOF + .15, "Paving")
for u in (-12.6, -5.75, 0.35, 6.25, 12.6):
    on("Front", u - 0.4, u + 0.4, FASCIA, 34.1, "Cream", -0.8, 0, "Roof")
on("Right", -3.4, -2.6, FASCIA, 34.1, "Cream", -0.8, 0, "Roof")
on("Front", -W - .3, W + .3, 34.1, BEAM, "Cream", -1.3, 0.3, "Roof")
box("Roof", -W - .3, -W + 1.3, -D + 1.3, -4.6, 34.1, BEAM, "Cream")
box("Roof", W - 1.3, W + .3, -D + 1.3, -2.4, 34.1, BEAM, "Cream")
box("Roof", -3.5, 5, 1.5, 7.5, ROOF, 35.4, "Cream")
box("Roof", -3.8, 5.3, 1.2, 7.8, 35.4, 35.7, "Joint")
for x in (7, 9.2):
    box("Roof", x, x + 1.5, 2.5, 4, ROOF, 33.7, "Silver")

# Dark ledges framing the top right window
z0, z1 = UPPER[-1]
for z in (z0 - 0.3, z1):
    on("Front", 6.4, W + 0.8, z, z + 0.3, "Slate", -0.1, 0.9, "Ledge")
    box("Ledge", W - .1, W + .8, -D + .1, -D + 1.8, z, z + 0.3, "Slate")

# Site
box("Paving", -17, 17, -16, 12, -0.5, 0, "Paving")


def ball(group, x, y, z, r, mat, squash=1.0):
    seg, ring = 14, 8
    v = [(x + r * math.sin(math.pi * j / ring) * math.cos(2 * math.pi * i / seg),
          y + r * math.sin(math.pi * j / ring) * math.sin(2 * math.pi * i / seg),
          z - r * squash * math.cos(math.pi * j / ring)) for j in range(1, ring) for i in range(seg)]
    v += [(x, y, z - r * squash), (x, y, z + r * squash)]
    low, high = len(v) - 2, len(v) - 1
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
         for j in range(ring - 2) for i in range(seg)]
    f += [(low, (i + 1) % seg, i) for i in range(seg)]
    top = (ring - 2) * seg
    f += [(top + i, top + (i + 1) % seg, high) for i in range(seg)]
    mesh_part(group, v, f, mat)


for x in (-7.6, 2.2, 9.4):
    ball("Plants", x, -D - 2.3, 0.45, 0.62, "Pot", 0.75)
    ball("Plants", x, -D - 2.3, 1.75, 1.0, "Leaf")

for name, (v, f, k) in groups.items():
    me = bpy.data.meshes.new(f"SM_{name}")
    me.from_pydata(v, [], f)
    used = sorted(set(k))
    for mat in used:
        me.materials.append(mats[mat])
    for poly, mat in zip(me.polygons, k):
        poly.material_index = used.index(mat)
        poly.use_smooth = name == "Plants"
    assert not me.validate(), name
    root.objects.link(bpy.data.objects.new(f"SM_{name}", me))

# Signs become meshes so the file does not depend on a font
font = bpy.data.fonts.load(FONT)
for body, u, z, width, mat in (("TECHNOSOFT", -11.3, 31.05, 10.4, "Red"), ("BUILDING", 0.7, 31.2, 4.6, "Blue")):
    curve = bpy.data.curves.new(f"SIGN_{body}", "FONT")
    curve.body, curve.font, curve.resolution_u, curve.extrude = body, font, 3, 0.09
    curve.materials.append(mats[mat])
    text = bpy.data.objects.new(f"SIGN_{body}", curve)
    root.objects.link(text)
    bpy.context.view_layer.update()
    scale = width / text.dimensions.x
    me = bpy.data.meshes.new_from_object(text.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(text)
    sign = bpy.data.objects.new(f"SIGN_{body}", me)
    sign.scale = (scale, scale, 1)
    sign.rotation_euler = (math.pi / 2, 0, 0)
    sign.location = (u, -D - 0.12, z)
    root.objects.link(sign)
bpy.data.fonts.remove(font)

# Preview camera and light (left out of the web export)
extra = bpy.data.collections.new("PREVIEW")
scene.collection.children.link(extra)
target = bpy.data.objects.new("Target", None); target.location = (0, 0, 16); extra.objects.link(target)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); cam.data.lens = 50
cam.location = (-46, -76, 30); extra.objects.link(cam); scene.camera = cam
track = cam.constraints.new("TRACK_TO"); track.target = target
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.2; sun.data.angle = 0.1
sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); extra.objects.link(sun)
scene.world = bpy.data.worlds.new("World"); scene.world.use_nodes = True
bg = next(x for x in scene.world.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.55, 0.68, 0.85, 1); bg.inputs["Strength"].default_value = 0.7
scene.render.resolution_x, scene.render.resolution_y = 1000, 900

bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
print("SAVED", OUT, "triangles", sum(len(p.vertices) - 2 for o in root.objects for p in o.data.polygons))
