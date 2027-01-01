import os
import bpy

if "CharMorph" not in bpy.context.preferences.addons:
    print(bpy.ops.preferences.addon_enable(module="CharMorph"))
from CharMorph import agent_api as A

r = A.new_character("Vitruvian", preset="NorthIndian", morphs=True)
print("NEW", {k: r.get(k) for k in list(r)[:6]})
f = A.finalize(rig=True, expressions="NO", morph="NO", subdivision="NO")
print("FINALIZE", {k: f.get(k) for k in list(f)[:10]})
ins = A.inspect()
print("INSPECT", {k: ins.get(k) for k in ("verts", "shape_keys", "has_rig", "rig_type", "object")})
out = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_check.blend"
A.save(out)
print("SAVED", os.path.isfile(out), os.path.getsize(out))
print("TEST_OK make_rigged")
