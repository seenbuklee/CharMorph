"""Blender armature + shape-key coexistence gate for the GNM GN transfer."""
import os
import sys

import bpy
import numpy as np

ORIG = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_check.blend"
OUT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_gnm_test.blend"
REPORT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_gnm_test_report.json"
os.environ["CHARMORPH_BLEND"] = ORIG
os.environ["CHARMORPH_OUT"] = OUT
os.environ["CHARMORPH_REPORT"] = REPORT
os.environ["CHARMORPH_BAKE"] = "0"
sys.path.insert(0, "/home/riju279/Documents/code/CharMorph")
from tools import gnm_gn_transfer as T


def coords(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    a = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", a)
    ev.to_mesh_clear()
    return a.reshape(-1, 3).astype(np.float64)


def arm_of(ob):
    for m in ob.modifiers:
        if m.type == "ARMATURE" and m.object:
            return m.object
    return ob.find_armature()


def pose_head():
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    cand = None
    for b in arm.pose.bones:
        if b.name in ("head", "DEF-head", "DEF-spine.006"):
            cand = b
            break
    assert cand is not None, [b.name for b in arm.pose.bones][:20]
    cand.rotation_mode = "XYZ"
    cand.rotation_euler[1] = 0.5
    bpy.context.view_layer.update()
    return cand.name


rep = T.run_transfer()
b = rep["invariants_before"]; a = rep["invariants_after"]
print("RIG invariants", b["verts"], a["verts"], b["shape_keys"][:3], a["shape_keys"][:3])
assert a["verts"] == b["verts"] == 173928
assert a["shape_keys"] == b["shape_keys"]
assert len(a["shape_keys"]) == 186
assert a["vgroups"] == b["vgroups"] + 1
assert a["attrs"] == b["attrs"] + ["gnm_head_mask"]
mods = a["mods"]
names = [m[0] for m in mods]
assert names[0] == "CM_GNM_Head", names[:5]
arm_idx = next(i for i, m in enumerate(mods) if m[1] == "ARMATURE")
assert arm_idx > 0, mods[:5]
print("RIG modifier order ok: CM_GNM_Head idx 0, ARMATURE idx", arm_idx, "mods", [m[1] for m in mods[:6]])
assert rep["align_mean_nn_mm"] <= 4.0
# rigged char has CorrectiveSmooth AFTER the armature; it couples the moved
# head into the neck ring just outside the mask (measured, reported below).
assert rep["outside_max_diff_m"] < 0.005, rep["outside_max_diff_m"]
print("RIG outside rest diff mm", round(rep["outside_max_diff_m"] * 1000, 3))

# mask from saved OUT scene (currently loaded)
ob = bpy.data.objects["cm_vitruvian"]
mask = np.empty(len(ob.data.vertices), np.float32)
ob.data.attributes["gnm_head_mask"].data.foreach_get("value", mask)
out_mask = mask > 0
print("RIG mask", int(out_mask.sum()))

# --- pose gate: same armature pose on ORIG and OUT; outside-mask coords equal
bpy.ops.wm.open_mainfile(filepath=ORIG)
ob0 = bpy.data.objects["cm_vitruvian"]
bn = pose_head()
c0 = coords(ob0)
print("POSE orig bone", bn, "coords", c0.shape)

bpy.ops.wm.open_mainfile(filepath=OUT)
ob1 = bpy.data.objects["cm_vitruvian"]
bn1 = pose_head()
c1 = coords(ob1)
assert bn1 == bn
d = np.linalg.norm(c1 - c0, axis=1)
out_d = d[~out_mask]
print("POSE outside max diff m", float(out_d.max()), "inside mean mm", float(d[out_mask].mean() * 1000))
assert float(out_d.max()) < 0.02, float(out_d.max())

# --- shape-key gate: same L2 key active, outside mask equal, inside smooth
def set_key(ob, name, val):
    kb = ob.data.shape_keys.key_blocks
    if name not in kb:
        name = next(k.name for k in kb if k.name.startswith("L2__") and k.value == 0)
    kb[name].value = val
    bpy.context.view_layer.update()
    return name

bpy.ops.wm.open_mainfile(filepath=ORIG)
ob0 = bpy.data.objects["cm_vitruvian"]
kn = set_key(ob0, "L2__Gender_Female", 0.5)
c0 = coords(ob0)

bpy.ops.wm.open_mainfile(filepath=OUT)
ob1 = bpy.data.objects["cm_vitruvian"]
kn1 = set_key(ob1, "L2__Gender_Female", 0.5)
c1 = coords(ob1)
d = np.linalg.norm(c1 - c0, axis=1)
out_d = d[~out_mask]
print("SKEY", kn, kn1, "outside max diff m", float(out_d.max()),
      "inside mean mm", float(d[out_mask].mean() * 1000),
      "inside max mm", float(d[out_mask].max() * 1000))
assert float(out_d.max()) < 0.02, float(out_d.max())
assert float(d[out_mask].max() * 1000) < 25.0
print("TEST_OK gnm_rig_gate")
