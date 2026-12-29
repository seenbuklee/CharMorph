"""End-to-end smoke test for CharMorph.agent_api (headless).

Run inside a sandboxed Blender config (see the harness command), or in any Blender with
CharMorph enabled:

    flatpak run org.blender.Blender -b --python tools/charmorph_agent_smoke.py -- --out DIR

Prints "SMOKE ..." lines and exits non-zero on the first failed assertion.
"""

import argparse
import json
import os
import sys
import time

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
args = ap.parse_args(argv)
os.makedirs(args.out, exist_ok=True)


def show(name, data):
    txt = json.dumps(data, default=str)
    print("SMOKE %s %s" % (name, txt[:600]))
    return data


if "CharMorph" not in bpy.context.preferences.addons:
    print("enabling CharMorph addon in this sandbox...")
    print(bpy.ops.preferences.addon_enable(module="CharMorph"))

from CharMorph import agent_api as A  # noqa: E402

t0 = time.time()
st = show("status", A.status())
assert st["active"] is None

cat = A.catalog("Vitruvian")
print("SMOKE catalog L2=%d L3=%d presets=%d assets=%s" % (
    len(cat["L2"]), cat["L3_count"], len(cat["presets"]), cat["assets"]))

r = show("new_character", A.new_character("Vitruvian", preset="NorthIndian", morphs=True))
ins = A.inspect()
print("SMOKE inspect verts=%d shape_keys=%d nonzero_controls=%d" % (
    ins["verts"], ins["shape_keys"], len(ins["controls_nonzero"])))
assert ins["morphs_l2"] == len(cat["L2"]), "catalog/live morph mismatch"
assert len(ins["controls_nonzero"]) > 0, "NorthIndian preset should set some controls"

m0 = show("measure_before", A.measure())

# batch set + check
r = show("set_controls", A.set_controls({"Waist_Hips_Width": 0.30, "Chest_Breast_Size": 0.20}))
ins2 = A.inspect()
assert abs(ins2["controls_nonzero"].get("Waist_Hips_Width", 0) - 0.30) < 1e-3, "Waist_Hips_Width not applied"
assert abs(ins2["controls_nonzero"].get("Chest_Breast_Size", 0) - 0.20) < 1e-3, "Chest_Breast_Size not applied"
m1 = show("measure_after", A.measure())
print("SMOKE delta_dimensions_m", [round(m1["dimensions_m"][i] - m0["dimensions_m"][i], 4) for i in range(3)])
print("SMOKE delta_coord_sum", round(m1["coord_sum"] - m0["coord_sum"], 4))
assert m1["coord_sum"] != m0["coord_sum"], "set_controls did not change the mesh"

# unknown control error path
try:
    A.set_controls({"Waist_Hips_Widht": 0.1})
    raise AssertionError("unknown control should have raised")
except A.AgentError as e:
    print("SMOKE unknown_control_error OK:", str(e)[:160])

# skin
show("set_skin", A.set_skin({"Melanin Fraction": 0.65, "Hemoglobin Fraction": 0.8}))
ins3 = A.inspect()
print("SMOKE material_Melanin=%s" % ins3["materials"].get("Melanin Fraction"))

# hair
show("set_hair", A.set_hair("Bob"))

# asset
show("wear_asset", A.wear_asset("Eyeshadow"))

# save
sp = os.path.join(args.out, "agent_smoke.blend")
show("save", A.save(sp))
assert os.path.isfile(sp) and os.path.getsize(sp) > 1_000_000, "blend not saved"

# finalize without rig (modifiers path)
show("finalize", A.finalize(rig=False, expressions="NO", morph="NO", subdivision="NO"))
show("inspect_final", {k: v for k, v in A.inspect().items() if k in (
    "object", "verts", "shape_keys", "has_rig", "rig_type", "fitted_assets", "hair_objects")})

print("SMOKE ALL PASS in %.1fs" % (time.time() - t0))
