"""Quick pose smoke on the final whole character (rig intact after body fit)."""
import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath="/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_whole_character.blend")
ob = bpy.data.objects["cm_vitruvian"]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
b = next(pb for pb in arm.pose.bones if pb.name in ("head", "DEF-head", "DEF-spine.006"))
b.rotation_mode = "XYZ"
b.rotation_euler[1] = 0.5
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = ob.evaluated_get(dg); me = ev.to_mesh()
n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ev.to_mesh_clear()
print("POSE_OK bone", b.name, "verts", n, "bbox", co.min(0).round(3), co.max(0).round(3))
assert n == 173928
assert len(ob.data.shape_keys.key_blocks) == 186
assert ob.modifiers[0].name == "CM_GNM_Head"
print("TEST_OK final_pose_smoke")
