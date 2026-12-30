"""Blender test: head UV mask attribute on a copy of the CharMorph character."""
import sys

import bpy
import numpy as np

sys.path.insert(0, "/home/riju279/Documents/code/CharMorph")
from tools.gnm_head_mask import build_head_mask

BLEND = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/fitted_character_skinhair_v4.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
ob = bpy.data.objects["cm_vitruvian"]
me = ob.data
n0 = len(me.vertices)
sk0 = len(me.shape_keys.key_blocks) if me.shape_keys else 0
stats = build_head_mask(ob)
print("MASK_STATS", stats)
attr = me.attributes["gnm_head_mask"]
assert attr.data_type == "FLOAT" and attr.domain == "POINT"
vals = np.empty(n0, np.float32)
attr.data.foreach_get("value", vals)
assert vals.max() == 1.0 and vals.min() == 0.0
nz = int((vals > 0).sum())
assert 8000 <= nz <= 60000, nz
co = np.empty(n0 * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
zmin = float(co[vals > 0, 2].min())
print("MASK nonzero", nz, "zmin", round(zmin, 4))
assert zmin > 1.40, zmin
assert len(me.vertices) == n0
assert (len(me.shape_keys.key_blocks) if me.shape_keys else 0) == sk0 == 186
assert "gnm_head_region" in ob.vertex_groups
print("TEST_OK gnm_head_mask")
