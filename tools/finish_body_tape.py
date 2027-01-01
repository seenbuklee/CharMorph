"""Body tape fit on the rigged GNM-head character, vectorised Gauss-Newton.

Controls x (5 CharMorph L2 body keys) -> measure vector f(x) = height-scaled
(bust, waist, hip, inseam) via CharMorph.measure_body. Forward-difference
Jacobian J (4 x 5) in numpy, damped Gauss-Newton step solved with numpy.linalg,
clip to catalog bounds, 4 iterations. No coordinate-descent nested loops.
"""
import json
import os
import time
import traceback

import bpy
import numpy as np

if "CharMorph" not in bpy.context.preferences.addons:
    bpy.ops.preferences.addon_enable(module="CharMorph")
from CharMorph import agent_api as A
from CharMorph import common

BASE = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2"
IN_BLEND = os.environ.get("FIT_IN", BASE + "/rigged_gnm_test.blend")
OUT_BLEND = os.environ.get("FIT_OUT", BASE + "/gnm_whole_character.blend")
REPORT = os.environ.get("FIT_REPORT", BASE + "/gnm_whole_character_report.json")
TARGETS = {"height_cm": 162.0, "bust_cm": 86.0, "waist_cm": 71.0, "hip_cm": 94.0, "inseam_cm": 74.0}
FIT_KEYS = ["bust_cm", "waist_cm", "hip_cm", "inseam_cm"]
WANT = ["Waist_Hips_Width", "Waist_GluteSize", "Chest_RibWidth", "Chest_FemaleFlatChested",
        "Stomach_Bloating", "Legs_Thigh_Gap", "Legs_Thigh_Size"]
T_VEC = np.array([TARGETS[k] for k in FIT_KEYS])
H_FD = 0.08
DAMP = 0.35
ITERS = 3


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    ob = bpy.data.objects["cm_vitruvian"]; me = ob.data
    inv0 = {"verts": len(me.vertices), "polys": len(me.polygons),
            "shape_keys": [k.name for k in me.shape_keys.key_blocks],
            "uv": [u.name for u in me.uv_layers],
            "mats": [m.name if m else "" for m in me.materials],
            "mods": [(m.name, m.type) for m in ob.modifiers],
            "vgroups": [g.name for g in ob.vertex_groups]}
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    common.manager.on_select()
    m = common.manager.morpher; core = m.core
    cat = A.catalog("Vitruvian")
    bounds = {x["name"]: (x["min"], x["max"]) for x in cat["L2"]}
    vars_ = [v for v in WANT if v in bounds]
    lo = np.array([bounds[v][0] for v in vars_], float)
    hi = np.array([bounds[v][1] for v in vars_], float)
    core.prop_set("Gender_Female", 1.0); m.update()

    def eval_x(x, want_mb=False):
        for v, val in zip(vars_, x):
            core.prop_set(v, float(val))
        m.update()
        mb = A.measure_body()
        s = TARGETS["height_cm"] / mb["height_cm"]
        f = np.array([mb[k] * s for k in FIT_KEYS])
        return (f, mb) if want_mb else f

    t0 = time.time()
    x = np.array([core.prop_get(v) for v in vars_], float)
    x = np.clip(x, lo, hi)
    f, mb0 = eval_x(x, want_mb=True)
    print("BASE", mb0, "resid", np.round(f - T_VEC, 2).tolist(), flush=True)
    for it in range(ITERS):
        f = eval_x(x)
        r = f - T_VEC
        J = np.empty((len(T_VEC), len(vars_)))
        for j in range(len(vars_)):
            xp = x.copy()
            xp[j] = min(hi[j], x[j] + H_FD)
            step = xp[j] - x[j]
            if step < 1e-6:
                xp[j] = max(lo[j], x[j] - H_FD); step = xp[j] - x[j]
            J[:, j] = (eval_x(xp) - f) / step
        A_ = np.vstack([J, DAMP * np.eye(len(vars_))])
        b_ = np.concatenate([-r, np.zeros(len(vars_))])
        dx, *_ = np.linalg.lstsq(A_, b_, rcond=None)
        dx = np.clip(dx, -0.6, 0.6)
        x = np.clip(x + dx, lo, hi)
        f_new = eval_x(x)
        print("IT", it, "resid", np.round(f_new - T_VEC, 2).tolist(),
              "loss", round(float(((f_new - T_VEC) ** 2).sum()), 3),
              "dx", np.round(dx, 3).tolist(), "t", round(time.time() - t0, 1), flush=True)

    for v, val in zip(vars_, x):
        core.prop_set(v, float(val))
    m.update()
    mb_pre = A.measure_body()
    s_final = TARGETS["height_cm"] / mb_pre["height_cm"]
    ob.scale = tuple(sz * s_final for sz in ob.scale)
    for nm in ("GNM_HEAD_SRC", "GNM_BODY_SRC"):
        so = bpy.data.objects.get(nm)
        if so is not None:
            so.matrix_world = ob.matrix_world.copy()
    bpy.context.view_layer.update()
    mb_final = A.measure_body()
    errs_final = {k: round(mb_final[k] - TARGETS[k], 2) for k in TARGETS}
    print("FINAL", mb_final, errs_final, "scale", round(float(ob.scale[0]), 5),
          "seconds", round(time.time() - t0, 1), flush=True)

    inv1 = {"verts": len(me.vertices), "polys": len(me.polygons),
            "shape_keys": [k.name for k in me.shape_keys.key_blocks],
            "uv": [u.name for u in me.uv_layers],
            "mats": [m.name if m else "" for m in me.materials],
            "mods": [(m.name, m.type) for m in ob.modifiers],
            "vgroups": [g.name for g in ob.vertex_groups]}
    assert inv1["verts"] == inv0["verts"] and inv1["polys"] == inv0["polys"]
    assert inv1["shape_keys"] == inv0["shape_keys"] and len(inv1["shape_keys"]) == 186
    assert inv1["uv"] == inv0["uv"] and inv1["mats"] == inv0["mats"] and inv1["mods"] == inv0["mods"]
    assert inv1["mods"][0][0] == "CM_GNM_Head"
    report = {"in": IN_BLEND, "out": OUT_BLEND, "targets": TARGETS,
              "controls": {k: round(float(v), 4) for k, v in zip(vars_, x)},
              "measure_before": mb0, "measure_final": mb_final,
              "errors_cm_final": errs_final, "scale_factor": round(float(ob.scale[0]), 5),
              "modifiers": inv1["mods"], "shape_keys": len(inv1["shape_keys"]),
              "seconds": round(time.time() - t0, 1)}
    json.dump(report, open(REPORT, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SAVED", OUT_BLEND, flush=True)
    print("TEST_OK finish_body_tape", flush=True)
    return report


try:
    main()
except Exception:
    traceback.print_exc()
    raise SystemExit(1)
