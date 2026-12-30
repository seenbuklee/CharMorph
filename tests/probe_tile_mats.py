import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_gnm_test.blend")
ob = bpy.data.objects["cm_vitruvian"]; me = ob.data
npoly = len(me.polygons)
nl = np.empty(npoly, np.int32); me.polygons.foreach_get("loop_total", nl)
st = np.empty(npoly, np.int32); me.polygons.foreach_get("loop_start", st)
en = st + nl
uv = me.uv_layers["VitruvianUV_UDIM"]
data = np.empty(len(me.loops)*2, np.float32); uv.uv.foreach_get("vector", data); data = data.reshape(-1,2)
cs = np.vstack([[0,0], np.cumsum(data, axis=0)])
fu = (cs[en] - cs[st]) / nl[:,None]
tile = 1001 + np.floor(fu[:,0]).astype(int) + 10*np.floor(fu[:,1]).astype(int)
mats = np.empty(npoly, np.int32); me.polygons.foreach_get("material_index", mats)
names = [m.name if m else "" for m in me.materials]
from collections import Counter
c = Counter((int(tile[i]), names[mats[i]]) for i in range(npoly))
for (t, m), n in sorted(c.items()):
    print("TILE", int(t), m, n)
print("TEST_OK tile_mats")
