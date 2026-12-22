"""Export public/models/bom.glb: Bom standing with a breathing idle, for the About pedestal.

blender -b src/model/bom_character.blend --python scripts/export_bom_about.py   (use absolute paths with Flatpak)
"""
import bpy, ctypes, math, os
from pathlib import Path
from mathutils import Matrix, Quaternion, Vector
try:
    ctypes.CDLL('/run/host/usr/lib64/libdraco.so.9', mode=ctypes.RTLD_GLOBAL)  # Flatpak Blender needs the host Draco
except OSError:
    pass
ROOT = Path(__file__).resolve().parents[1]
S = bpy.context.scene; body = bpy.data.objects['Bom_Body']; rig = bpy.data.objects['Bom_Rig']
# The About camera looks from -Z in glTF, i.e. +Y here; 2 m matches the pedestal.
place = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(2, 4)
body.data.transform(place); rig.data.transform(place)
mat = body.data.materials[0]; bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for link in list(mat.node_tree.links):  # colour map only: the site shades it as clay
    if link.to_node == bsdf and link.to_socket.name != 'Base Color': mat.node_tree.links.remove(link)

for a in list(bpy.data.actions): bpy.data.actions.remove(a)
rig.animation_data_create().action = bpy.data.actions.new('breathing-idle')
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
rot = lambda axis, deg: Quaternion(axis, math.radians(deg))
LAST = 145  # 6 s: two breaths, one slow sway; first and last frames match
for f in range(1, LAST + 1, 4):
    p = (f - 1) / (LAST - 1) * 2 * math.pi; b, s = math.sin(2 * p), math.sin(p)
    pose = {'spine': rot(Y, .8 * s), 'chest': rot(X, 1.4 * b), 'head': rot(Z, 5 * s) @ rot(X, -1.2 * b) @ rot(Y, -1.5 * s)}
    for side, k in (('R', 1), ('L', -1)):
        pose['shoulder.' + side] = rot(Y, -1.5 * b * k)
        pose['upper_arm.' + side] = rot(Y, (9 - 2 * b) * k)  # relax the A-pose
        pose['forearm.' + side] = rot(Y, 4 * k) @ rot(Z, 8 * k)
    for n, q in pose.items():
        pb = rig.pose.bones[n]; m = pb.bone.matrix_local.to_quaternion()
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = m.inverted() @ q @ m; pb.keyframe_insert('rotation_quaternion', frame=f)
S.frame_start, S.frame_end = 1, LAST; S.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for o in (body, rig): o.hide_set(False); o.select_set(True)
glb = ROOT / 'public/models/bom.glb'
bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS',
    export_force_sampling=True, export_skins=True, export_yup=True, export_optimize_animation_size=True,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)
print('Exported', glb, os.path.getsize(glb), 'bytes')
