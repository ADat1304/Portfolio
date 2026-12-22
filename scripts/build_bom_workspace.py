"""Build src/model/bom_workspace.blend and public/models/bom-workspace.glb: the workspace layout, restyled for Bom.

blender -b src/model/clay_workspace_animated.blend --python scripts/build_bom_workspace.py
"""
import bpy, ctypes, math, os
from pathlib import Path
import numpy as np
from mathutils import Matrix, Quaternion, Vector
try:
    ctypes.CDLL('/run/host/usr/lib64/libdraco.so.9', mode=ctypes.RTLD_GLOBAL)  # Flatpak Blender needs the host Draco
except OSError:
    pass

ROOT = Path(__file__).resolve().parents[1]
S = bpy.context.scene
OLD = bpy.data.objects['Armature']
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
rot = lambda axis, deg: Quaternion(axis, math.radians(deg))
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a))))

# ---------- room: keep the props, freeze the skinned ones facing the desk, drop the old character ----------
OLD.animation_data.action = bpy.data.actions['typing']
OLD.animation_data.action_slot = bpy.data.actions['typing'].slots[0]
S.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()
CHAIR_BASE = ('Chair pneumatic', 'Chair star', 'Chair caster')
CHAIR_TOP = ('Chair seat', 'Back support', 'Ergonomic', 'Lumbar', 'Armrest', 'Chair armrest')
props = {}
for o in [o for o in S.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]:
    bone = 'PROP_ChairBase' if o.name.startswith(CHAIR_BASE) else 'PROP_ChairSwivel' if o.name.startswith(CHAIR_TOP) else 'PROP_Mouse' if o.name == 'Mouse' else None
    if bone:
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); mesh.transform(o.matrix_world)
        props[o.name] = (mesh, bone)
for o in list(S.objects):
    if o.name in props or o.type in {'ARMATURE', 'LIGHT', 'CAMERA'} or o.name.startswith(('REF_', 'Deki_')) or (o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)):
        bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)

def move(names, offset):
    for o in S.objects:
        if o.type == 'MESH' and o.name.startswith(names):
            o.matrix_world = Matrix.Translation(offset) @ o.matrix_world
move(('Keyboard', 'Spacebar'), (.03, -.025, 0)); move(('Mouse mat',), (.04, -.015, 0))
bpy.data.objects['Back wall'].scale.z *= 1.6  # portrait screens see above the old top edge

for o in S.objects:  # the black/red theme lives in per-object overrides; fall back to the shared materials
    for slot in o.material_slots: slot.link = 'DATA'
PALETTE = {
    'Floor • ivory biscuit': (.46, .21, .07), 'Walls • oat clay': (.055, .085, .24), 'Wood • honey ash': (.52, .235, .075),
    'Porcelain • warm matte': (.86, .72, .52), 'Tech • warm charcoal': (.05, .06, .13), 'Chair • muted petrol': (.56, .035, .03),
    'Rug • apricot': (.52, .03, .03), 'Rug • woven cream': (.86, .68, .42), 'Rug • saffron': (.06, .085, .27),
    'Hair • cocoa': (.105, .045, .021), 'Coral red': (.83, .12, .08), 'Soft cornflower': (.24, .33, .72),
    'Leaf • eucalyptus': (.17, .42, .13), 'Cork • warm granular': (.5, .27, .11), 'Sticky • dusty rose': (.9, .47, .41),
    'Potting soil': (.1, .057, .03), 'Screen • midnight': (.016, .035, .055),
    'Lantern red': (.75, .05, .025), 'Lantern gold': (.8, .42, .08), 'Cloud': (.24, .31, .68),
    'Night sky': (.1, .2, .5), 'Moon glow': (1, .82, .45), 'Lacquer red': (.42, .03, .025), 'Warm wood dark': (.2, .075, .03),
    'Blossom': (.95, .55, .06), 'Terracotta': (.55, .19, .08),
}
def paint(mat, color, glow=0):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes; nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial'); bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    mat.node_tree.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs['Base Color'].default_value = (*color, 1); bsdf.inputs['Roughness'].default_value = .8
    bsdf.inputs['Emission Color'].default_value = (*color, 1); bsdf.inputs['Emission Strength'].default_value = glow
    return bsdf
def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)
for name, color in PALETTE.items():
    paint(material(name), color, {'Lantern red': .9, 'Moon glow': .9, 'Night sky': .35}.get(name, 0))
# The penguin and the pencils need their own yellow now that the rug's saffron is navy.
paint(material('Warm yellow'), (.86, .43, .06))
for o in S.objects:
    if o.type == 'MESH' and o.name.startswith(('Penguin', 'Colored pencil', 'Pinned sticky')):
        for slot in o.material_slots:
            if slot.material and slot.material.name == 'Rug • saffron':
                slot.link = 'OBJECT'; slot.material = bpy.data.materials['Warm yellow']

def add(name, mat, primitive, **kw):
    primitive(**kw); o = bpy.context.object; o.name = name
    o.data.materials.append(bpy.data.materials[mat]); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o
def lantern(x, y, z, r):
    ops = bpy.ops.mesh
    body = add('Lantern', 'Lantern red', ops.primitive_uv_sphere_add, segments=32, ring_count=16, radius=r, location=(x, y, z)); body.scale.z = .82
    for v in body.data.vertices:  # paper ribs
        a = math.atan2(v.co.y, v.co.x); k = 1 + .035 * math.cos(a * 8); v.co.x *= k; v.co.y *= k
    for dz in (.8, -.8):
        add('Lantern cap', 'Lantern gold', ops.primitive_cylinder_add, vertices=24, radius=r * .5, depth=r * .16, location=(x, y, z + dz * r))
    add('Lantern cord', 'Lantern gold', ops.primitive_cylinder_add, vertices=8, radius=.006, depth=2.5 - z - .8 * r, location=(x, y, (2.5 + z + .8 * r) / 2))
    add('Lantern tassel', 'Lantern gold', ops.primitive_cone_add, vertices=12, radius1=r * .2, radius2=r * .06, depth=r * .8, location=(x, y, z - 1.25 * r))
    light = bpy.data.lights.new('Lantern glow', 'POINT'); light.color = (1, .5, .2); light.energy = 2.2
    lo = bpy.data.objects.new('Lantern glow', light); lo.location = (x - .05, y - .3, z - .1); S.collection.objects.link(lo)
lantern(-1.24, 2.1, 2.08, .15); lantern(.3, 2.05, 2.2, .11)
fill = bpy.data.lights.new('Face fill', 'POINT'); fill.color = (1, .82, .62); fill.energy = 3.2
fo = bpy.data.objects.new('Face fill', fill); fo.location = (-2.5, -.75, 1.75); S.collection.objects.link(fo)
def cloud(x, z, s):
    """Raised swirl like the one on Bom's tunic; 'wall' in its name keeps it out of the camera framing box."""
    curve = bpy.data.curves.new('Wall cloud', 'CURVE'); curve.dimensions = '3D'; curve.bevel_depth = .045 * s; curve.use_fill_caps = True
    def swirl(cx, cz, r, turns, flip):
        pts = [(cx + flip * r * (1 - .8 * t) * math.cos(-math.pi / 2 + t * turns * 2 * math.pi), cz + r * (1 - .8 * t) * math.sin(-math.pi / 2 + t * turns * 2 * math.pi)) for t in (i / 40 for i in range(41))]
        return pts
    for pts in (swirl(-.3, .05, .25, 1.4, -1), swirl(.12, .17, .37, 1.5, 1), swirl(.62, -.01, .19, 1.3, 1), [(-.75, -.2), (.95, -.2)], [(-.35, -.32), (.6, -.32)]):
        sp = curve.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for p, (a, b) in zip(sp.points, pts): p.co = (a * s, 0, b * s, 1)
    tmp = bpy.data.objects.new('tmp', curve); S.collection.objects.link(tmp)
    o = bpy.data.objects.new('Wall cloud', bpy.data.meshes.new_from_object(tmp)); bpy.data.objects.remove(tmp); S.collection.objects.link(o)
    o.location = (x, 2.33, z); o.data.materials.clear(); o.data.materials.append(bpy.data.materials['Cloud'])
cloud(1.2, 2.3, .42); cloud(1.95, 1.98, .32)

# Right side: a corner wall and furniture. 'Decor' / 'wall' names stay out of the site's framing box, so Bom stays centred.
CORNER = 2.45
def box(name, mat, lo, hi, bevel=.02):
    lo, hi = Vector(lo), Vector(hi)
    o = add(name, mat, bpy.ops.mesh.primitive_cube_add, size=1, location=(lo + hi) / 2); o.scale = hi - lo
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = o.modifiers.new('Bevel', 'BEVEL'); m.width = bevel; m.segments = 3; m.harden_normals = True; bpy.ops.object.modifier_apply(modifier='Bevel')
    return o
box('Side wall', 'Walls • oat clay', (CORNER, -2.46, -.1), (CORNER + .12, 2.48, 5.2), .005)
box('Decor skirting', 'Wood • honey ash', (CORNER - .03, -2.46, 0), (CORNER, 2.33, .11), .008)
box('Decor skirting back', 'Wood • honey ash', (.0, 2.31, 0), (CORNER, 2.34, .11), .008)
# round moon window
WY, WZ, WR = .75, 1.72, .56
def disc(name, mat, x, radius, depth, y=WY, z=WZ):
    return add(name, mat, bpy.ops.mesh.primitive_cylinder_add, vertices=64, radius=radius, depth=depth, location=(x, y, z), rotation=(0, math.pi / 2, 0))
disc('Decor window night', 'Night sky', CORNER - .005, WR, .02)
disc('Decor moon', 'Moon glow', CORNER - .02, .15, .01, WY + .17, WZ + .17)
add('Decor window ring', 'Lacquer red', bpy.ops.mesh.primitive_torus_add, major_segments=64, minor_segments=12, major_radius=WR, minor_radius=.05, location=(CORNER - .03, WY, WZ), rotation=(0, math.pi / 2, 0))
for d in (-.2, .2):
    h = math.sqrt(WR ** 2 - d ** 2)
    box('Decor window bar', 'Lacquer red', (CORNER - .05, WY + d - .013, WZ - h), (CORNER - .025, WY + d + .013, WZ + h), .005)
    box('Decor window bar', 'Lacquer red', (CORNER - .05, WY - h, WZ + d - .013), (CORNER - .025, WY + h, WZ + d + .013), .005)
# cabinet beside the desk
box('Decor cabinet', 'Wood • honey ash', (.55, 1.88, .1), (1.72, 2.3, .74), .03)
box('Decor cabinet top', 'Warm wood dark', (.5, 1.84, .74), (1.77, 2.32, .8), .02)
for i in range(2):
    x = .6 + i * .55
    box('Decor cabinet door', 'Porcelain • warm matte', (x, 1.86, .17), (x + .51, 1.89, .68), .012)
    add('Decor cabinet knob', 'Lantern gold', bpy.ops.mesh.primitive_uv_sphere_add, segments=16, ring_count=8, radius=.025, location=(x + (.45 if i == 0 else .06), 1.845, .43))
for x in (.62, 1.65): box('Decor cabinet foot', 'Warm wood dark', (x - .04, 1.92, 0), (x + .04, 2.2, .1), .01)
def lathe(name, mat, x, y, z, profile):
    n = 32; verts = [(x + q * math.cos(a), y + q * math.sin(a), z + h) for q, h in profile for a in (i * 2 * math.pi / n for i in range(n))]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(profile) - 1) for i in range(n)] + [tuple(reversed(range(n)))]
    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    o = bpy.data.objects.new(name, m); S.collection.objects.link(o); m.materials.append(bpy.data.materials[mat])
lathe('Decor vase', 'Soft cornflower', 1.42, 2.08, .8, [(.05, 0), (.1, .06), (.115, .14), (.08, .23), (.04, .28), (.055, .32), (.04, .32), (.035, .26)])
def tube(name, mat, pts, radius):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = radius; c.use_fill_caps = True; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, v in zip(sp.points, pts): q.co = (*v, 1)
    t = bpy.data.objects.new('tmp', c); S.collection.objects.link(t); o = bpy.data.objects.new(name, bpy.data.meshes.new_from_object(t)); bpy.data.objects.remove(t)
    S.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(bpy.data.materials[mat])
for k, (dx, dz) in enumerate(((-.24, .42), (.02, .55), (.2, .38))):  # apricot blossom branches
    a = Vector((1.42, 2.08, 1.08)); e = a + Vector((dx, -.04, dz)); pts = [a.lerp(e, t) + Vector((.03 * math.sin(t * 6 + k), 0, 0)) for t in (0, .25, .5, .75, 1)]
    tube('Decor branch', 'Warm wood dark', pts, .009)
    for j, q in enumerate(pts[1:]):
        add('Decor blossom', 'Blossom', bpy.ops.mesh.primitive_ico_sphere_add, subdivisions=2, radius=.032 + .008 * (j % 2), location=q + Vector((.03 * (-1) ** j, -.02, .01)))
lathe('Decor teapot', 'Lacquer red', .92, 2.05, .8, [(.05, 0), (.09, .03), (.1, .08), (.075, .13), (.03, .15), (.02, .16), (.022, .18), (.001, .19)])
tube('Decor teapot spout', 'Lacquer red', [(1.0, 2.04, .86), (1.05, 2.03, .89), (1.08, 2.03, .94)], .014)
for x in (.72, 1.14): lathe('Decor teacup', 'Porcelain • warm matte', x, 1.98, .8, [(.02, 0), (.035, .02), (.042, .06), (.034, .06), (.028, .02)])
# corner plant
lathe('Decor plant pot', 'Terracotta', 2.08, 1.9, 0, [(.13, 0), (.19, .28), (.21, .3), (.21, .36), (.18, .36), (.17, .3)])
for i in range(11):
    a = i * 2.4; lean = .16 + .04 * (i % 3); h = .95 - .05 * i; root = Vector((2.08, 1.9, .32)); d = Vector((math.cos(a), math.sin(a) * .8, 0))
    tip = root + d * lean + Vector((0, 0, h)); tip.x = min(tip.x, CORNER - .2)
    tube('Decor plant stem', 'Leaf • eucalyptus', [root, root.lerp(tip, .5) - d * .03, tip], .011)
    leaf = add('Decor plant leaf', 'Leaf • eucalyptus', bpy.ops.mesh.primitive_uv_sphere_add, segments=16, ring_count=10, radius=1, location=tip)
    leaf.scale = (.17, .09, .016); leaf.rotation_euler = (0, .45 - .08 * i, math.atan2(d.y, d.x))
# bench under the window
box('Decor bench', 'Wood • honey ash', (CORNER - .52, -.15, .3), (CORNER - .04, 1.35, .38), .02)
for y in (-.05, 1.17): box('Decor bench leg', 'Warm wood dark', (CORNER - .48, y, 0), (CORNER - .08, y + .08, .3), .012)
box('Decor bench cushion', 'Rug • apricot', (CORNER - .5, -.12, .38), (CORNER - .06, 1.32, .47), .04)
for y, m in ((.1, 'Porcelain • warm matte'), (1.05, 'Lantern gold')):
    q = box('Decor pillow', m, (CORNER - .27, y - .19, .48), (CORNER - .1, y + .19, .84), .07); q.rotation_euler.y = .2
glow = bpy.data.lights.new('Moon light', 'POINT'); glow.color = (.55, .68, 1); glow.energy = 1.6
go = bpy.data.objects.new('Moon light', glow); go.location = (CORNER - .5, WY, WZ); S.collection.objects.link(go)

# ---------- Bom: scaled to the chair, facing the desk ----------
with bpy.data.libraries.load(str(ROOT / 'src/model/bom_character.blend')) as (src, dst):
    dst.objects = ['Bom_Body', 'Bom_Rig']
body, rig = dst.objects
greeting = rig.animation_data.action
PIVOT = Vector((-1.224, .65, 0)); SIZE = 1.35; HIPS = Vector((-1.224, .795, .715 + .01 * SIZE))
for o in (body, rig): S.collection.objects.link(o)
place = Matrix.Translation(Vector((HIPS.x, HIPS.y, 0))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(SIZE, 4)
body.data.transform(place); rig.data.transform(place)
bsdf = next(n for n in body.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for link in list(body.data.materials[0].node_tree.links):  # colour map only: the site renders matte clay
    if link.to_node == bsdf and link.to_socket.name != 'Base Color': body.data.materials[0].node_tree.links.remove(link)
bsdf.inputs['Metallic'].default_value = 0; bsdf.inputs['Roughness'].default_value = .85
body.data.materials[0].name = 'Bom'; body.name = 'Bom'; rig.name = 'Armature'

bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for name, head in (('PROP_ChairBase', PIVOT), ('PROP_ChairSwivel', PIVOT + Vector((0, 0, .52))), ('PROP_Mouse', Vector((-.95, 1.105, .84)))):
    b = eb.new(name); b.head = head; b.tail = head + Vector((0, 0, .1))
eb['hips'].parent = eb['PROP_ChairSwivel']; eb.remove(eb['root'])
for s in 'LR':
    h = eb['hand.' + s]; f = eb.new('fingers.' + s); f.head = h.head.lerp(h.tail, .6); f.tail = h.tail + (h.tail - h.head) * .15; f.parent = h
KNOT = Vector((HIPS.x, HIPS.y + .135 * SIZE, .335 * SIZE))
for name, up, down, dad in (('sash.1', 0, .08, 'hips'), ('sash.2', .08, .16, 'sash.1')):
    b = eb.new(name); b.head = KNOT - Vector((0, 0, up * SIZE)); b.tail = KNOT - Vector((0, 0, down * SIZE)); b.parent = eb[dad]
bpy.ops.object.mode_set(mode='OBJECT')
rest = {b.name: b.matrix_local.to_quaternion() for b in rig.data.bones}
head = {b.name: b.head_local.copy() for b in rig.data.bones}
axis = {b.name: (b.tail_local - b.head_local).normalized() for b in rig.data.bones}
length = {b.name: b.length for b in rig.data.bones}
palm = {'R': Vector((-.6562, -.4340, -.6173)), 'L': Vector((.6562, -.4340, -.6173))}  # measured palm normals
for s in 'LR': palm[s] = (palm[s] - axis['hand.' + s] * palm[s].dot(axis['hand.' + s])).normalized()
for s in 'LR':  # finger weights: past the knuckles, leaving the thumb to the hand
    hg = body.vertex_groups['hand.' + s]; fg = body.vertex_groups.new(name='fingers.' + s)
    side = axis['hand.' + s].cross(palm[s]) * (1 if s == 'R' else -1)
    for v in body.data.vertices:
        w = next((g.weight for g in v.groups if g.group == hg.index), 0)
        if w < .5: continue
        p = v.co - head['hand.' + s]
        k = smooth(.5, .75, p.dot(axis['hand.' + s]) / length['hand.' + s]) * (1 - smooth(.035, .05, p.dot(side)))
        if k > .01: fg.add([v.index], w * k, 'REPLACE'); hg.add([v.index], w * (1 - k), 'REPLACE')
hips = body.vertex_groups['hips']  # seated thighs must not drag the sash: fade them out below it
for v in body.data.vertices:
    keep = 1 - smooth(.25, .33, v.co.z / SIZE)
    for g in [(g.group, g.weight) for g in v.groups if body.vertex_groups[g.group].name.startswith(('thigh', 'shin'))]:
        if keep < 1:
            body.vertex_groups[g[0]].add([v.index], g[1] * keep, 'REPLACE'); hips.add([v.index], g[1] * (1 - keep), 'ADD')
# The sash tails hang in front of the legs: give them their own bones so they drape over the lap.
tex = next(n for n in body.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE').image
px = np.empty(tex.size[0] * tex.size[1] * 4, dtype=np.float32); tex.pixels.foreach_get(px); px = px.reshape(tex.size[1], tex.size[0], 4)
uv = body.data.uv_layers.active.data; votes = {}
for p in body.data.polygons:
    u = sum((uv[l].uv for l in p.loop_indices), Vector((0, 0))) / p.loop_total
    c = px[int(u.y * tex.size[1]) % tex.size[1], int(u.x * tex.size[0]) % tex.size[0]]
    for i in p.vertices: votes.setdefault(i, []).append(c[0] > .25 and c[1] < c[0] * .42 and c[2] < c[0] * .42)
sash = [body.vertex_groups.new(name=n) for n in ('sash.1', 'sash.2')]
for v in body.data.vertices:
    z = v.co.z / SIZE
    if sum(votes[v.index]) / len(votes[v.index]) < .5 or z > .345 or (v.co.y - HIPS.y) / SIZE < .11: continue
    a, b = 1 - smooth(.315, .345, z), 1 - smooth(.235, .275, z)
    for g in [(g.group, g.weight) for g in v.groups]: body.vertex_groups[g[0]].add([v.index], g[1] * (1 - a), 'REPLACE')
    sash[0].add([v.index], a * (1 - b), 'REPLACE'); sash[1].add([v.index], a * b, 'REPLACE')
for name, (mesh, bone) in props.items():
    if bone == 'PROP_ChairSwivel' and name.startswith(('Back support', 'Ergonomic', 'Lumbar')): mesh.transform(Matrix.Translation((0, .1, 0)))
    if bone == 'PROP_Mouse': mesh.transform(Matrix.Translation((.04, -.025, 0)))
    o = bpy.data.objects.new(name, mesh); S.collection.objects.link(o)
    o.vertex_groups.new(name=bone).add(range(len(mesh.vertices)), 1, 'REPLACE')
    o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig

# ---------- poses ----------
parent = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
order = [b.name for b in rig.data.bones]
order.sort(key=lambda n: len(rig.data.bones[n].parent_recursive))
def basis(a, b): return Matrix((a, b, a.cross(b))).transposed()
class Pose:
    """World-space bone rotations (from rest) with a tiny FK, facing the desk; the swivel is applied last."""
    def __init__(self): self.R = {}; self.pos = {}
    def r(self, n): return self.R.get(n) or (self.r(parent[n]) if parent[n] else Quaternion())
    def at(self, n):
        if n == 'hips': return HIPS.copy()
        p = parent[n]; return self.at(p) + self.r(p) @ (head[n] - head[p])
    def arm(self, s, wrist, fingers, normal, curl=0):
        up, fo, ha = 'upper_arm.' + s, 'forearm.' + s, 'hand.' + s
        a = self.at(up); d = wrist - a; l1, l2 = length[up], length[fo]
        dist = min(d.length, (l1 + l2) * .995); d.normalize()
        c = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
        out = Vector((1 if s == 'R' else -1, -.2, -.9)); out = (out - d * out.dot(d)).normalized()
        elbow = a + d * l1 * c + out * l1 * math.sqrt(max(0, 1 - c * c)); w = a + d * dist
        for n, v in ((up, elbow - a), (fo, w - elbow)):
            q = self.r(parent[n]); self.R[n] = (q @ axis[n]).rotation_difference(v.normalized()) @ q
        f = fingers.normalized(); n = (normal - f * normal.dot(f)).normalized()
        self.R[ha] = (basis(f, n) @ basis(axis[ha], palm[s]).inverted()).to_quaternion()
        self.R[fo] = self.twist(fo, self.R[fo], self.R[ha])
        self.R['fingers.' + s] = rot(f.cross(n), curl) @ self.R[ha]
        return (w - wrist).length
    def twist(self, n, q, target):
        """Share half of the hand's roll with the forearm so the wrist never candy-wraps."""
        ax = q @ axis[n]; d = target @ q.inverted(); a = 2 * math.atan2(Vector((d.x, d.y, d.z)).dot(ax), d.w)
        return Quaternion(ax, (a + math.pi) % (2 * math.pi) / 2 - math.pi / 2) @ q
    def local(self):
        return {n: rest[n].inverted() @ ((self.r(parent[n]) if parent[n] else Quaternion()).inverted() @ self.r(n)) @ rest[n] for n in order}
def seated(t, lean, look=0, nod=0, reach=0):
    p = Pose(); breath = math.sin(t * 2 * math.pi / 3.3)
    p.R['hips'] = rot(X, -lean * .3); p.R['spine'] = rot(X, -lean * .7); p.R['chest'] = rot(X, -lean + breath * .8)
    p.R['neck'] = rot(X, -lean * .6); p.R['head'] = rot(Z, look) @ rot(X, -nod)
    p.R['sash.1'] = rot(X, 70); p.R['sash.2'] = rot(X, 22 + 1.5 * breath)
    for s, k in (('L', 1), ('R', -1)):
        p.R['shoulder.' + s] = p.R['chest'] @ rot(Z, -reach * k)
        kick = 5 * math.sin(t * 2 * math.pi / 3.3 + (0 if s == 'L' else 1.6))
        p.R['thigh.' + s] = rot(Z, 9 * k) @ rot(X, 80); p.R['shin.' + s] = rot(Z, 7 * k) @ rot(X, 14 + kick); p.R['foot.' + s] = rot(Z, 7 * k) @ rot(X, 8 + kick)
    return p
DESK = .85
errors = []
def typing(f):
    t = (f - 1) / 24
    mouse = max(1 - smooth(52, 66, f), smooth(216, 230, f) * (1 - smooth(290, 304, f)), smooth(372, 386, f))  # same schedule as the original clip
    glance = smooth(120, 130, f) * (1 - smooth(168, 180, f))
    p = seated(t, 14, look=14 * glance + 3 * math.sin(t * 2 * math.pi / 16.5 * 3) - 7 * mouse, nod=9 + 2.5 * math.sin(t * 2 * math.pi / 16.5 * 10), reach=18)
    beat = t * 2 * math.pi * (75 / 16.5)  # whole number of taps, so the clip loops
    for s, k, ph in (('L', -1, 0), ('R', 1, math.pi)):
        tap = max(0, math.sin(beat + ph)); drift = .018 * math.sin(t * 2 * math.pi / 16.5 * 7 + ph)
        x = -1.365 if s == 'L' else -1.195
        key = Vector((x + drift, 1.0 + .01 * math.sin(t * 2 * math.pi / 16.5 * 11 + ph), DESK + .055 + .014 * tap))
        aim = Vector((-.10 * k, 1, -.16 + .14 * tap)); curl = 20 - 16 * tap
        if s == 'R' and mouse:
            grip = Vector((-.97 + .022 * math.sin(t * 5.1), 1.01 + .012 * math.sin(t * 3.7 + 1), DESK + .025))
            hop = Vector((0, 0, .035 * math.sin(math.pi * mouse)))
            key = key.lerp(grip, mouse) + hop; aim = aim.lerp(Vector((.08, 1, -.22)), mouse); curl += (12 - curl) * mouse
        errors.append(p.arm(s, key, aim, Vector((0, 0, -1)), curl))
    return p

# ---------- bake ----------
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
rig.animation_data.action = greeting; hello = {}
for f in range(1, 74):
    S.frame_set(f); hello[f] = {n: rig.pose.bones[n].rotation_quaternion.copy() for n in ('shoulder.R', 'upper_arm.R', 'forearm.R', 'hand.R', 'upper_arm.L', 'head', 'chest', 'spine')}
# The site drives the mouse from Mixamo's right-hand bone; using its names also keeps Mixamo clips usable.
MIXAMO = {'hips': 'Hips', 'spine': 'Spine', 'chest': 'Spine1', 'neck': 'Neck', 'head': 'Head'}
for s, side in (('L', 'Left'), ('R', 'Right')):
    MIXAMO.update({f'{a}.{s}': side + b for a, b in (('shoulder', 'Shoulder'), ('upper_arm', 'Arm'), ('forearm', 'ForeArm'), ('hand', 'Hand'), ('fingers', 'HandMiddle1'), ('thigh', 'UpLeg'), ('shin', 'Leg'), ('foot', 'Foot'), ('toe', 'ToeBase'))})
for a, b in MIXAMO.items(): rig.data.bones[a].name = 'mixamorig:' + b
BONE = {n: rig.pose.bones['mixamorig:' + MIXAMO[n] if n in MIXAMO else n] for n in rest}
lift = rest['hips'].inverted() @ (HIPS - head['hips'])
def bake(name, last, pose):
    action = bpy.data.actions.new(name); action.use_fake_user = True; rig.animation_data.action = action; prev = {}
    for f in range(1, last + 1):
        for n, q in pose(f).items():
            pb = BONE[n]
            if n in prev and prev[n].dot(q) < 0: q = -q
            prev[n] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
        for n in ('hips', 'PROP_Mouse'):  # MouseFollower overrides the mouse position, so its track must exist
            pb = BONE[n]; pb.location = lift if n == 'hips' else (0, 0, 0); pb.keyframe_insert('location', frame=f)
desk_pose = typing(1).local()
hover = seated(0, 8, nod=5, reach=10)
for s, k in (('L', -1), ('R', 1)): hover.arm(s, Vector((-1.224 + .2 * k, .97, DESK + .16)), Vector((0, 1, .1)), Vector((0, 0, -1)), 5)
hover = hover.local()
lap = seated(0, 0)
for s, k in (('L', -1), ('R', 1)): lap.arm(s, Vector((-1.224 + .175 * k, .87, .90)), Vector((-.2 * k, 1, -.35)), Vector((0, 0, -1)), 8)
lap = lap.local()
ARMS = [a + s for a in ('upper_arm.', 'forearm.', 'hand.', 'fingers.') for s in 'LR']
mix = lambda a, b, k: a.slerp(b if a.dot(b) >= 0 else -b, k)
def wave(f):
    q = seated((f - 1) / 24, 0, nod=-2).local()
    q.update({n: lap[n] for n in ARMS})
    up = smooth(4, 14, f) * (1 - smooth(66, 78, f))
    for n, h in hello[max(1, min(73, f - 5))].items():
        if n in ('head', 'chest', 'spine'): q[n] = q[n] @ h
        elif n.endswith('.R'): q[n] = mix(q[n], h, up)
    q['fingers.R'] = mix(q['fingers.R'], Quaternion(), up)
    for a, b, to in ((88, 122, hover), (126, 146, desk_pose)):
        k = smooth(a, b, f); q = {n: mix(v, to[n], k) for n, v in q.items()}
    q['PROP_ChairSwivel'] = rest['PROP_ChairSwivel'].inverted() @ rot(Z, 135 * (1 - smooth(82, 126, f))) @ rest['PROP_ChairSwivel']
    return q
bake('typing', 396, lambda f: typing(f).local())
bake('wave', 156, wave)
print('max unreachable wrist (m):', round(max(errors), 4), 'frame', errors.index(max(errors)) // 2)
assert max(errors) < .03, 'hands cannot reach the desk'
bpy.data.actions.remove(greeting)
# MouseFollower only grabs when the palm probe is within 5 mm below / 35 mm above the mouse.
rig.animation_data.action = bpy.data.actions['typing']; hand = BONE['hand.R']; palms = []
for f in (1, 20, 40, 240, 260, 280):
    S.frame_set(f); palms.append(hand.matrix @ Vector((0, .065, 0)))
print('palm on mouse:', [tuple(round(c, 3) for c in p) for p in palms])
assert all(.835 < p.z < .875 and p.y > 1.05 for p in palms), 'hand misses the mouse'
S.frame_start, S.frame_end = 1, 156; S.frame_set(20)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'src/model/bom_workspace.blend'), compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in S.objects:
    if o.type in {'MESH', 'ARMATURE', 'LIGHT', 'EMPTY'} and not o.hide_render: o.hide_set(False); o.select_set(True)
glb = ROOT / 'public/models/bom-workspace.glb'
bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS',
    export_merge_animation='ACTION', export_frame_range=False, export_force_sampling=True, export_skins=True, export_cameras=False, export_lights=True,
    export_import_convert_lighting_mode='RAW', export_yup=True, export_apply=False, export_extras=False, export_optimize_animation_size=True,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)
print('Exported', glb, os.path.getsize(glb), 'bytes')
