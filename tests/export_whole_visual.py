"""Export evaluated whole character mesh for clay render/superimposition."""
import os
import sys
import bpy
import numpy as np

OUT_BLEND = os.environ.get("WHOLE_BLEND",
    "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_whole_character.blend")
DEST = "/home/riju279/.hermes/cache/scratch/gnm-research/whole_visual.npz"
bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
ob = bpy.data.objects["cm_vitruvian"]; me = ob.data
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = ob.evaluated_get(dg); eme = ev.to_mesh()
n = len(eme.vertices)
co = np.empty(n * 3, np.float32); eme.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
eme.calc_loop_triangles()
t = np.empty(len(eme.loop_triangles) * 3, np.int32)
eme.loop_triangles.foreach_get("vertices", t); tris = t.reshape(-1, 3)
mw = np.array(ob.matrix_world)
co_w = co.astype(np.float64) @ mw[:3, :3].T + mw[:3, 3]
np.savez_compressed(DEST, v=co_w.astype(np.float32), tris=tris.astype(np.int32))
print("WHOLE_EXPORT", co_w.shape, tris.shape, "bbox", co_w.min(0).round(3), co_w.max(0).round(3),
      "mods", [m.name for m in ob.modifiers][:4])
ev.to_mesh_clear()
print("TEST_OK export_whole_visual")
