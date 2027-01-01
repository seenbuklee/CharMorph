import bpy, numpy as np
IN = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/hair_work_patch11.blend"
OUT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/hair_work_patch12.blend"
bpy.ops.wm.open_mainfile(filepath=IN)
ob = bpy.data.objects["cm_vitruvian"]; me = ob.data
npolys = len(me.polygons)
nl = np.empty(npolys, np.int32); me.polygons.foreach_get("loop_total", nl)
st = np.empty(npolys, np.int32); me.polygons.foreach_get("loop_start", st)
en = st + nl
uv = me.uv_layers["VitruvianUV_UDIM"]
data = np.empty(len(me.loops) * 2, np.float32); uv.uv.foreach_get("vector", data); data = data.reshape(-1, 2)
cs = np.vstack([[0.0, 0.0], np.cumsum(data, axis=0)])
fu = (cs[en] - cs[st]) / nl[:, None]
tile = 1001 + np.floor(fu[:, 0]).astype(int) + 10 * np.floor(fu[:, 1]).astype(int)
mi = np.empty(npolys, np.int32); me.polygons.foreach_get("material_index", mi)
mat_names = [m.name if m else "" for m in me.materials]
mat = np.array([mat_names[i] if i < len(mat_names) else "" for i in mi])
keep_mats = mat != "charmorph_censor"
head_tiles = np.array([1001, 1005, 1006, 1007, 1013, 1016, 1017])
sel = np.isin(tile, head_tiles) & keep_mats
# also drop UDIM.Skin faces in 1005? keep all non-censor in these tiles
delta = np.zeros(len(me.loops) + 1, np.int32)
np.add.at(delta, st[sel], 1); np.add.at(delta, en[sel], -1)
sel_loops = np.cumsum(delta[:-1]) > 0
lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
vmask = np.zeros(len(me.vertices), bool); vmask[lv[sel_loops]] = True
vals = vmask.astype(np.float32)
me.attributes["gnm_head_mask"].data.foreach_set("value", vals)
print("MASK_TOTAL", len(vals), "nonzero", int(vmask.sum()), "faces", int(sel.sum()))
from collections import Counter
print("SEL_COUNTS", Counter((int(tile[i]), mat[i]) for i in np.where(sel)[0]).most_common(20))
# vertex group update
vg = ob.vertex_groups.get("gnm_head_region")
if vg:
    vg.remove(range(len(vals)))
    vg.add(np.nonzero(vmask)[0].tolist(), 1.0, "REPLACE")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("TEST_OK fix_eyes_mask")
