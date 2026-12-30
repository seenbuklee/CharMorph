"""Finish the CharMorph character: body controls to PDF tape on the rigged,
GNM-head-transferred character; keep 186 shape keys, rig, materials, GN live.

Run through tests/blender_test_driver.py. Env:
  FINAL_IN   base blend (default rigged_gnm_test.blend)
  FINAL_OUT  output blend
  FINAL_REPORT json
"""
import json
import os
import time
import traceback

import bpy

if "CharMorph" not in bpy.context.preferences.addons:
    bpy.ops.preferences.addon_enable(module="CharMorph")
from CharMorph import agent_api as A
from CharMorph import common

BASE = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2"
IN_BLEND = os.environ.get("FINAL_IN", BASE + "/rigged_gnm_test.blend")
OUT_BLEND = os.environ.get("FINAL_OUT", BASE + "/gnm_whole_character.blend")
REPORT = os.environ.get("FINAL_REPORT", BASE + "/gnm_whole_character_report.json")
TARGETS = {"height_cm": 162.0, "bust_cm": 86.0, "waist_cm": 71.0, "hip_cm": 94.0, "inseam_cm": 74.0}
FIT_KEYS = ["bust_cm", "waist_cm", "hip_cm", "inseam_cm"]
WANT_VARS = ["Waist_Width", "Waist_Hips_Width", "Waist_GluteSize", "Chest_Breast_Size",
             "Chest_RibWidth", "Fat_Hips", "Fat_Butt", "Legs_Thigh_Size", "Fat_Stomach",
             "Stomach_Size", "Waist_Size", "Chest_Breast_Distance"]


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    ob = bpy.data.objects["cm_vitruvian"]
    me = ob.data
    inv0 = {"verts": len(me.vertices), "polys": len(me.polygons),
            "shape_keys": [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
            "uv": [u.name for u in me.uv_layers],
            "mods": [(m.name, m.type) for m in ob.modifiers],
            "mats": [m.name if m else "" for m in me.materials],
            "vgroups": [g.name for g in ob.vertex_groups]}
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    common.manager.on_select()
    m = common.manager.morpher
    core = m.core
    print("CORE", type(core).__name__, "char", core.char.get("name") if isinstance(core.char, dict) else getattr(core.char, "name", core.char))

    def setp(k, v):
        core.prop_set(k, float(v)); m.update()

    try:
        core.prop_set("Gender_Female", 1.0); m.update()
    except Exception as e:
        print("gender skip", e)

    # widen female / body base if preset left slender; coordinate descent handles it
    cat = A.catalog("Vitruvian")
    bounds = {x["name"]: (x["min"], x["max"]) for x in cat["L2"]}
    VARS = [v for v in WANT_VARS if v in bounds][:10]
    print("VARS", VARS, flush=True)

    cur = {v: round(float(core.prop_get(v)), 4) for v in VARS}
    print("START controls", cur)

    def evaluate():
        mb = A.measure_body()
        s = TARGETS["height_cm"] / mb["height_cm"]
        errs = {k: round(mb[k] * s - TARGETS[k], 2) for k in FIT_KEYS if mb.get(k) is not None}
        loss = sum(e * e for e in errs.values())
        return loss, mb, s, errs

    loss, mb, s, errs = evaluate()
    mb_baseline, errs_baseline = dict(mb), dict(errs)
    print("FIT baseline", mb, "s", round(s, 4), errs, "loss", round(loss, 2))
    best = dict(cur); best_loss = loss
    t0 = time.time()
    for step in (0.35, 0.25, 0.15, 0.08, 0.04):
        for v in VARS:
            lo, hi = bounds[v]
            for dv in (-step, step):
                cand = max(lo, min(hi, best[v] + dv))
                if abs(cand - best[v]) < 1e-6:
                    continue
                core.prop_set(v, cand); m.update()
                l2, mb2, s2, e2 = evaluate()
                if l2 + 1e-9 < best_loss:
                    best_loss = l2; best[v] = cand; loss, mb, s, errs = l2, mb2, s2, e2
                    print(f"FIT step={step} {v} {cand:.3f} loss={l2:.2f} {errs}", flush=True)
                else:
                    core.prop_set(v, best[v]); m.update()
        print("STEP done", step, "loss", round(best_loss, 2), flush=True)

    # apply final controls (already in core) and global height scale
    for v in VARS:
        core.prop_set(v, best[v])
    m.update()
    loss, mb, s, errs = evaluate()
    ob.scale = tuple(x * s for x in ob.scale)
    src = bpy.data.objects.get("GNM_HEAD_SRC")
    if src is not None:
        src.matrix_world = ob.matrix_world.copy()
    bpy.context.view_layer.update()
    mb_final = A.measure_body()
    errs_final = {k: round(mb_final[k] - TARGETS[k], 2) for k in FIT_KEYS if mb_final.get(k) is not None}
    print("FIT final", mb_final, "errors_cm", errs_final, "seconds", round(time.time() - t0, 1))
    inv1 = {"verts": len(me.vertices), "polys": len(me.polygons),
            "shape_keys": [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
            "uv": [u.name for u in me.uv_layers],
            "mods": [(m.name, m.type) for m in ob.modifiers],
            "mats": [m.name if m else "" for m in me.materials],
            "vgroups": [g.name for g in ob.vertex_groups]}
    assert inv1["verts"] == inv0["verts"] and inv1["polys"] == inv0["polys"]
    assert inv1["shape_keys"] == inv0["shape_keys"] and len(inv1["shape_keys"]) == 186
    assert inv1["uv"] == inv0["uv"] and inv1["mats"] == inv0["mats"]
    assert inv1["mods"] == inv0["mods"] and inv1["vgroups"] == inv0["vgroups"]
    assert inv1["mods"][0][0] == "CM_GNM_Head"
    report = {"in": IN_BLEND, "out": OUT_BLEND, "targets": TARGETS,
              "controls": {k: round(float(v), 4) for k, v in best.items()},
              "measure_before": mb_baseline, "errors_before_cm": errs_baseline,
              "measure_final": mb_final, "errors_cm_final": errs_final,
              "object_scale": [round(float(x), 5) for x in ob.scale],
              "modifiers": inv1["mods"], "shape_keys": len(inv1["shape_keys"]),
              "invariants_ok": True}
    json.dump(report, open(REPORT, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SAVED", OUT_BLEND)
    print("TEST_OK finish_whole")
    return report


try:
    main()
except Exception:
    traceback.print_exc()
    raise SystemExit(1)
