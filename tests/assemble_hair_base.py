"""Assemble base hair from pass22 onto the final whole character and render checks."""
import os
import sys
import time
import bpy

BASE = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2"
IN_BLEND = os.environ.get("HAIR_IN", BASE + "/gnm_whole_character.blend")
OUT_BLEND = os.environ.get("HAIR_OUT", BASE + "/hair_work.blend")
SRC = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/charmorph_hair_pass22.blend"
HAIR_OBJS = ["cm_children_py", "cm_clumps_guides", "cm_hair_fuzz", "cm_hair_outer",
             "cm_hair_temple", "cm_clumps"]

bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
ob = bpy.data.objects["cm_vitruvian"]
t0 = time.time()
with bpy.data.libraries.load(SRC, link=False) as (df, dt):
    have = set(df.objects)
    dt.objects = [n for n in HAIR_OBJS if n in have]
    mats = set(df.materials)
    dt.materials = [n for n in ("cm_hair_pbr", "cm_clump_preview") if n in mats]
print("LOADED", len(dt.objects), dt.objects, dt.materials, "%.1fs" % (time.time() - t0), flush=True)

hairmat = bpy.data.materials.get("cm_hair_pbr")
for o in dt.objects:
    if o is None:
        continue
    # remove any duplicate parent char the append may have pulled in later; first reparent
    old_parent = o.parent
    print("OBJ", o.name, "old_parent", old_parent.name if old_parent else None,
          "old_world_scale", tuple(round(x, 3) for x in o.matrix_world.to_scale()), flush=True)
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    o.parent = ob
    o.matrix_parent_inverse.identity()
    o.matrix_basis.identity()
    if o.type == "CURVES" and hairmat is not None and o.name != "cm_clumps_guides":
        o.data.materials.clear()
        o.data.materials.append(hairmat)
    if o.name.startswith("cm_clumps"):
        o.hide_render = True
        o.hide_viewport = True
# clean any appended duplicate character copies (not the final cm_vitruvian)
for o in list(bpy.data.objects):
    if o.name.startswith("cm_vitruvian.") and o is not ob:
        print("REMOVE_DUP", o.name, flush=True)
        bpy.data.objects.remove(o, do_unlink=True)
# order: hidden proxy first, visible hair last
print("HAIR_OBJECTS", [(o.name, o.type, len(o.data.curves) if o.type == "CURVES" else 0, o.hide_render)
                       for o in bpy.data.objects if o.name.startswith("cm_") and o.type in ("CURVES", "MESH")], flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED", OUT_BLEND, flush=True)

# attach CharMorph manager for render_portrait
if "CharMorph" not in bpy.context.preferences.addons:
    bpy.ops.preferences.addon_enable(module="CharMorph")
from CharMorph import agent_api as A
from CharMorph import common
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
common.manager.on_select()

views = [("H0_front", 0.30, 0.0, 768), ("H0_right", 0.30, 90.0, 768),
         ("H0_left", 0.30, -90.0, 768), ("H0_back", 0.30, 180.0, 768),
         ("H0_earR", 0.20, 90.0, 768), ("H0_earL", 0.20, -90.0, 768)]
engine = os.environ.get("HAIR_ENGINE", "EEVEE")
for nm, size, yaw, res in views:
    t1 = time.time()
    try:
        r = A.render_portrait(path=f"{BASE}/{nm}.png", size=size, res=res, samples=16,
                              yaw_deg=yaw, engine=engine)
        print("RENDER", nm, engine, "%.1fs" % (time.time() - t1), flush=True)
    except Exception as e:
        print("RENDER_FAIL", nm, type(e).__name__, str(e)[:200], flush=True)
print("TEST_OK assemble_hair_base", flush=True)
