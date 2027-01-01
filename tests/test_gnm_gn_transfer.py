"""Blender integration test for the GNM -> CharMorph GN transfer."""
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, "/home/riju279/Documents/code/CharMorph")
OUT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_gn_test_out.blend"
REPORT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_gn_test_report.json"
os.environ["CHARMORPH_OUT"] = OUT
os.environ["CHARMORPH_REPORT"] = REPORT
os.environ["CHARMORPH_BAKE"] = "0"

from tools import gnm_gn_transfer as T

rep = T.run_transfer()
b = rep["invariants_before"]; a = rep["invariants_after"]
print("INVARIANTS verts", b["verts"], a["verts"], "polys", b["polys"], a["polys"])
assert a["verts"] == b["verts"] == 173928
assert a["polys"] == b["polys"] == 173610
assert a["uv"] == b["uv"] and len(a["uv"]) == 4
assert a["shape_keys"] == b["shape_keys"] and len(a["shape_keys"]) == 186
assert a["mats"] == b["mats"]
assert a["vgroups"] == b["vgroups"] + 1  # gnm_head_region added
assert a["attrs"] == b["attrs"] + ["gnm_head_mask"]
assert len(a["attrs"]) == len(b["attrs"]) + 1
assert 8000 <= rep["mask_nonzero"] <= 60000, rep["mask_nonzero"]
assert rep["outside_max_diff_m"] < 1e-7, rep["outside_max_diff_m"]
assert rep["moved_mask"] == rep["mask_nonzero"] if "moved_mask" in rep else True
assert rep["align_mean_nn_mm"] <= 4.0, rep["align_mean_nn_mm"]
assert rep["move_max_mm"] <= 15.0, rep["move_max_mm"]
assert rep["modifier_order"][0] == "CM_GNM_Head", rep["modifier_order"]
print("ALIGN mm", round(rep["align_mean_nn_mm"], 3), "move max mm", round(rep["move_max_mm"], 2),
      "mask", rep["mask_nonzero"], "outside", rep["outside_max_diff_m"])

# reopen saved blend and verify persistence
bpy.ops.wm.open_mainfile(filepath=OUT)
ob = bpy.data.objects["cm_vitruvian"]; me = ob.data
assert len(me.vertices) == 173928
assert len(me.shape_keys.key_blocks) == 186
assert [u.name for u in me.uv_layers] == ["VitruvianUV_UDIM", "Game_Pack", "3DScanStore", "TexturingXYZ"]
assert "gnm_head_mask" in me.attributes
mod = ob.modifiers["CM_GNM_Head"]
assert mod.type == "NODES" and mod.node_group.name == "CM_GNM_HeadTransfer"
assert ob.modifiers[0].name == "CM_GNM_Head"
src = bpy.data.objects["GNM_HEAD_SRC"]
assert src.hide_render and src.hide_viewport
assert "gnm_delta" in src.data.attributes
print("TEST_OK gnm_gn_transfer")
