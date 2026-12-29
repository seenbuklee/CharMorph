"""Fit a CharMorph character body to real-world measurements (cm).

    flatpak run org.blender.Blender -b --python tools/charmorph_fit_body.py -- \
        --out DIR [--preset NorthIndian] [--targets '{"height_cm": 162, ...}']

Pipeline: new_character(Vitruvian, preset, morphs) -> Gender_Female = 1 ->
coordinate descent over body L2 controls (clamped) against scaled measures
(height fixed by a global object scale s = target height / measured height).

Measures come from CharMorph.agent_api.measure_body (slab convex-hull girths,
crotch-based inseam; see its docstring for windows). Writes report.json and
fitted.blend to --out.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import traceback

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--char", default="Vitruvian")
ap.add_argument("--preset", default="NorthIndian")
ap.add_argument("--targets", default="")
args = ap.parse_args(argv)

DEFAULT_TARGETS = {"height_cm": 162.0, "bust_cm": 86.0, "waist_cm": 71.0,
                   "hip_cm": 94.0, "inseam_cm": 74.0}
T = dict(DEFAULT_TARGETS)
if args.targets:
    T.update(json.loads(args.targets))

os.makedirs(args.out, exist_ok=True)

if "CharMorph" not in bpy.context.preferences.addons:
    bpy.ops.preferences.addon_enable(module="CharMorph")
from CharMorph import agent_api as A  # noqa: E402

FIT_KEYS = ("bust_cm", "waist_cm", "hip_cm", "inseam_cm")
VARS = ["Waist_Width", "Waist_Hips_Width", "Waist_GluteSize", "Chest_Breast_Size",
        "Chest_RibWidth", "Fat_Hips", "Fat_Butt", "Legs_Thigh_Size", "Fat_Stomach"]

cat = A.catalog(args.char)
bounds = {m["name"]: (m["min"], m["max"]) for m in cat["L2"]}
VARS = [v for v in VARS if v in bounds]

t0 = time.time()
A.new_character(args.char, preset=args.preset, morphs=True)
core = A._morpher().core
core.prop_set("Gender_Female", 1.0)
A._morpher().version += 1
A._morpher().update()

cur = {v: round(float(core.prop_get(v)), 4) for v in VARS}


def evaluate():
    mb = A.measure_body()
    s = T["height_cm"] / mb["height_cm"]
    errs = {k: round(mb[k] * s - T[k], 2) for k in FIT_KEYS if mb.get(k) is not None}
    loss = sum(e * e for e in errs.values())
    return loss, mb, s, errs


loss0, mb0, s0, errs0 = evaluate()
print("FIT baseline scaled(s=%.4f): %s loss=%.2f" % (s0, errs0, loss0), flush=True)
best = dict(cur)
best_loss = loss0

t1 = time.time()
for step in (0.35, 0.25, 0.15, 0.08):
    improved_any = False
    for v in VARS:
        lo, hi = bounds[v]
        for dv in (-step, step):
            cand = max(lo, min(hi, best[v] + dv))
            if abs(cand - best[v]) < 1e-6:
                continue
            core.prop_set(v, cand)
            A._morpher().update()
            loss, mb, s, errs = evaluate()
            if loss + 1e-9 < best_loss:
                best_loss = loss
                best[v] = cand
                improved_any = True
                print("FIT step=%.2f %s %.3f -> loss %.2f %s" % (step, v, cand, loss, errs), flush=True)
            else:
                core.prop_set(v, best[v])
                A._morpher().update()
    if not improved_any:
        continue

# apply the final controls (they are already in core from the accepted moves)
loss_f, mb_f, s_f, errs_f = evaluate()

# global scale to hit the height target exactly
obj = A._morpher().core.obj
obj.scale = (s_f, s_f, s_f)
bpy.context.view_layer.update()

loss_s, mb_s, s_s, errs_s = evaluate()
final = {
    "targets": T,
    "preset": args.preset,
    "controls": best,
    "baseline": {"measure": mb0, "scale": round(s0, 4), "errors_cm": errs0, "loss": round(loss0, 3)},
    "fitted": {"measure": mb_s, "scale": round(s_s, 4), "errors_cm": errs_s, "loss": round(loss_s, 3)},
    "seconds": round(time.time() - t1, 1),
}
with open(os.path.join(args.out, "report.json"), "w") as f:
    json.dump(final, f, indent=1)

print("FIT controls", json.dumps(best), flush=True)
print("FIT after(no scale) errors", errs_f, flush=True)
print("FIT final measure", json.dumps(mb_s), flush=True)
print("FIT final errors", errs_s, "loss %.3f in %.1fs" % (loss_s, time.time() - t1), flush=True)

try:
    print("FIT saved", A.save(os.path.join(args.out, "fitted.blend")), flush=True)
except Exception:
    traceback.print_exc()
print("FIT DONE", flush=True)
