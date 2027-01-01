"""Dump evaluated head-region mesh from ORIG and OUT for clay rendering."""
import os
import sys
import bpy
import numpy as np

ORIG = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_check.blend"
OUT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_gnm_test.blend"
DEST = "/home/riju279/.hermes/cache/scratch/gnm-research"


def dump(path, tag):
    bpy.ops.wm.open_mainfile(filepath=path)
    ob = bpy.data.objects["cm_vitruvian"]
    me = ob.data
    if "gnm_head_mask" in me.attributes:
        mask = np.empty(len(me.vertices), np.float32)
        me.attributes["gnm_head_mask"].data.foreach_get("value", mask)
    else:
        # derive same head tile mask by importing builder without saving
        sys.path.insert(0, "/home/riju279/Documents/code/CharMorph")
        # build in memory only; do not save
        from tools.gnm_head_mask import build_head_mask
        build_head_mask(ob)
        mask = np.empty(len(me.vertices), np.float32)
        me.attributes["gnm_head_mask"].data.foreach_get("value", mask)
    me.calc_loop_triangles()
    lt = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", lt)
    ltri = lt.reshape(-1, 3)
    htris = ltri[np.all(mask[ltri] > 0, axis=1)]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = ob.evaluated_get(dg); eme = ev.to_mesh()
    n = len(eme.vertices)
    co = np.empty(n * 3, np.float32); eme.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    np.savez_compressed(f"{DEST}/gnm_visual_{tag}.npz", v=co.astype(np.float32), f=htris.astype(np.int32),
                        mask=mask.astype(np.float32))
    print("DUMP", tag, co.shape, htris.shape, "head bbox", co[mask > 0].min(0).round(3), co[mask > 0].max(0).round(3))


dump(ORIG, "before")
dump(OUT, "after")
print("TEST_OK export_visual")
