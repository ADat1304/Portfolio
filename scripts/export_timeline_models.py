"""Export the building models for the timeline section (sources are never saved).

blender -b --factory-startup --python scripts/export_timeline_models.py
"""
from pathlib import Path
import bpy

MODELS = Path(__file__).resolve().parents[1] / "public" / "models"
JOBS = [
    ("ha-huy-tap-gate/Ha-Huy-Tap-Gate.blend", "ha-huy-tap-gate.glb"),
    ("haui-a1/HaUI-A1.blend", "haui-a1.glb"),
    ("../../src/model/technosoft.blend", "technosoft.glb"),
]

for source, target in JOBS:
    bpy.ops.wm.open_mainfile(filepath=str((MODELS / source).resolve()))
    chosen = [
        o for o in bpy.context.scene.objects
        # The two trees alone are 1.5M triangles: far too heavy for the web.
        if o.type in {"MESH", "FONT"} and not o.hide_render and not o.name.startswith("TREE_")
        and any(c.name.startswith(("CONG_HA_HUY_TAP", "TOA_A1", "TECHNOSOFT")) for c in o.users_collection)
    ]
    # Hidden objects can stay selected and leak into the export, so drop them (in memory only).
    for o in set(bpy.data.objects) - set(chosen):
        bpy.data.objects.remove(o)
    for o in chosen:
        o.hide_set(False)
        o.select_set(True)
        if o.type == "FONT":
            o.data.resolution_u = 3
    bpy.context.view_layer.objects.active = chosen[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    mesh = bpy.context.object.data
    mesh.calc_loop_triangles()
    assert 0 < len(mesh.loop_triangles) < 60_000, len(mesh.loop_triangles)
    print(target, "triangles:", len(mesh.loop_triangles), [(m.name, tuple(m.diffuse_color)) for m in mesh.materials])
    bpy.ops.export_scene.gltf(
        filepath=str(MODELS / target), export_format="GLB", use_selection=True, export_apply=True,
        export_animations=False, export_cameras=False, export_lights=False,
        export_draco_mesh_compression_enable=True,
    )
