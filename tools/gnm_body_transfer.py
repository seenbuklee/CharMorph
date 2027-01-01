"""GNM Body identity -> CharMorph body via live Geometry Nodes modifier.

Input: rigged character blend that already carries the head transfer
(default rigged_gnm_test.blend). Adds mask tiles 1002/1003/1004/1013 UDIM.Skin,
source GNM_BODY_SRC, modifier CM_GNM_Body after CM_GNM_Head and before armature.
Aligns GNM body to the CharMorph head (landmark + surface ICP), applies fitted
body delta, then scales the character to 162 cm and syncs both source objects.
"""
import json
import os
import sys
import traceback

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from tools.gnm_transfer_math import align_landmarks, anatomical_landmarks
from tools.gnm_head_mask import build_head_mask
from tools.gnm_gn_nodes import build_node_group, make_source_object, attach_transfer_modifier

BASE = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2"
IN_BLEND = os.environ.get("BODY_IN", BASE + "/rigged_gnm_test.blend")
OUT_BLEND = os.environ.get("BODY_OUT", BASE + "/gnm_whole_character.blend")
REPORT = os.environ.get("BODY_REPORT", BASE + "/gnm_whole_character_report.json")
GNM_DIR = os.environ.get("GNM_RES_DIR", "/home/riju279/.hermes/cache/scratch/gnm-research/weights")
OBJ = "cm_vitruvian"
BODY_TILES = (1002, 1003, 1004, 1013)
TARGETS = {"height_cm": 162.0, "bust_cm": 86.0, "waist_cm": 71.0, "hip_cm": 94.0, "inseam_cm": 74.0}


def coords(ob_, evaluated=False):
    if evaluated:
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        ev = ob_.evaluated_get(dg); me = ev.to_mesh()
    else:
        me = ob_.data
    n = len(me.vertices)
    a = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", a)
    if evaluated:
        ev.to_mesh_clear()
    return a.reshape(-1, 3).astype(np.float64)


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    ob = bpy.data.objects[OBJ]; me = ob.data
    assert "gnm_head_mask" in me.attributes and "CM_GNM_Head" in [m.name for m in ob.modifiers]
    inv0 = {"verts": len(me.vertices), "polys": len(me.polygons),
            "shape_keys": [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
            "uv": [u.name for u in me.uv_layers],
            "mats": [m.name if m else "" for m in me.materials],
            "mods": [(m.name, m.type) for m in ob.modifiers],
            "vgroups": [g.name for g in ob.vertex_groups]}
    if "gnm_body_mask" not in me.attributes:
        stats = build_head_mask(ob, head_tiles=BODY_TILES, material_name="UDIM.Skin",
                                attr_name="gnm_body_mask", vg_name="gnm_body_region")
        print("BODY_MASK", stats)
    mask = np.empty(len(me.vertices), np.float32)
    me.attributes["gnm_body_mask"].data.foreach_get("value", mask)
    hmask = np.empty(len(me.vertices), np.float32)
    me.attributes["gnm_head_mask"].data.foreach_get("value", hmask)
    print("BODY_MASK nonzero", int((mask > 0).sum()), "head", int((hmask > 0).sum()), flush=True)

    co_eval0 = coords(ob, evaluated=True)
    head_pts = co_eval0[hmask > 0]
    neutral = np.load(os.path.join(GNM_DIR, "body_neutral_armdown.npy")).astype(np.float64)
    fitted = np.load(os.path.join(GNM_DIR, "body_fitted_pose.npy")).astype(np.float64)
    tris = np.load(os.path.join(GNM_DIR, "body_tris.npy")).astype(np.int32)
    sidx = np.load(os.path.join(GNM_DIR, "body_skin_idx.npy")).astype(np.int64)
    hidx = np.load(os.path.join(GNM_DIR, "body_head_idx.npy")).astype(np.int64)
    hs = np.intersect1d(hidx, sidx)
    A = neutral[hs]
    sel = A[:, 1] > (A[:, 1].min() + 0.055)
    A = A[sel]
    me.calc_loop_triangles()
    lt = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", lt)
    ltri = lt.reshape(-1, 3)
    head_tris = ltri[np.all(hmask[ltri] > 0, axis=1)]
    print("ALIGN A", A.shape, "head_tris", head_tris.shape, flush=True)
    s, R, t, mean_s = align_landmarks(A, 1, 2, co_eval0, head_tris, 2, 1, pointsB=head_pts,
                                      frontB_sign=-1.0, iters=12)
    print(f"ALIGN scale={s:.4f} surface_mm={mean_s*1000:.3f}", flush=True)
    neutral_local = s * (neutral @ R.T) + t
    delta_local = s * ((fitted - neutral) @ R.T)
    dmag = np.linalg.norm(delta_local, axis=1) * 1000
    print(f"BODY_DELTA max_mm={dmag.max():.2f} mean_mm={dmag.mean():.2f}", flush=True)

    mw = np.array(ob.matrix_world)
    neutral_world = neutral_local @ mw[:3, :3].T + mw[:3, 3]
    delta_world = delta_local @ mw[:3, :3].T
    src = make_source_object("GNM_BODY_SRC", neutral_world, delta_world, tris, ob.matrix_world,
                             delta_attr="gnm_body_delta")
    grp = build_node_group("CM_GNM_BodyTransfer", "gnm_body_delta", "gnm_body_mask")
    attach_transfer_modifier(ob, src, grp, mod_name="CM_GNM_Body")
    print("MODS", [(m.name, m.type) for m in ob.modifiers][:6], flush=True)
    co_eval1 = coords(ob, evaluated=True)
    diff = co_eval1 - co_eval0
    mv = np.linalg.norm(diff, axis=1)
    out = mask == 0
    print(f"BODY outside_max_m={float(np.abs(diff[out]).max()):.3e} moved={int((mv>1e-8).sum())} "
          f"mask={int((mask>0).sum())} move_max_mm={float(mv.max()*1000):.2f} "
          f"move_mean_mask_mm={float(mv[mask>0].mean()*1000):.2f}", flush=True)

    # scale to 162 cm using CharMorph's own measure_body
    if "CharMorph" not in bpy.context.preferences.addons:
        bpy.ops.preferences.addon_enable(module="CharMorph")
    from CharMorph import agent_api as Aapi
    from CharMorph import common
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    common.manager.on_select()
    mb0 = Aapi.measure_body()
    print("MEASURE before scale", mb0, flush=True)
    factor = TARGETS["height_cm"] / mb0["height_cm"]
    ob.scale = tuple(x * factor for x in ob.scale)
    for nm in ("GNM_HEAD_SRC", "GNM_BODY_SRC"):
        so = bpy.data.objects.get(nm)
        if so is not None:
            so.matrix_world = ob.matrix_world.copy()
    bpy.context.view_layer.update()
    mb1 = Aapi.measure_body()
    errs = {k: round(mb1[k] - TARGETS[k], 2) for k in ("bust_cm", "waist_cm", "hip_cm", "inseam_cm") if mb1.get(k) is not None}
    errs["height_cm"] = round(mb1["height_cm"] - TARGETS["height_cm"], 2)
    print("MEASURE final", mb1, "errors", errs, "factor", round(factor, 5), flush=True)

    inv1 = {"verts": len(me.vertices), "polys": len(me.polygons),
            "shape_keys": [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
            "uv": [u.name for u in me.uv_layers],
            "mats": [m.name if m else "" for m in me.materials],
            "mods": [(m.name, m.type) for m in ob.modifiers],
            "vgroups": [g.name for g in ob.vertex_groups]}
    assert inv1["verts"] == inv0["verts"] and inv1["polys"] == inv0["polys"]
    assert inv1["shape_keys"] == inv0["shape_keys"] and len(inv1["shape_keys"]) == 186
    assert inv1["uv"] == inv0["uv"] and inv1["mats"] == inv0["mats"]
    assert inv1["mods"][:2] == [("CM_GNM_Head", "NODES"), ("CM_GNM_Body", "NODES")], inv1["mods"][:4]
    assert "gnm_body_region" in inv1["vgroups"]
    report = {"in": IN_BLEND, "out": OUT_BLEND, "targets": TARGETS,
              "align_scale": float(s), "align_surface_mm": float(mean_s * 1000),
              "delta_max_mm": float(dmag.max()), "delta_mean_mm": float(dmag.mean()),
              "mask_nonzero": int((mask > 0).sum()),
              "outside_max_m": float(np.abs(diff[out]).max()),
              "move_max_mm": float(mv.max() * 1000),
              "move_mean_mask_mm": float(mv[mask > 0].mean() * 1000),
              "measure_before_scale": mb0, "measure_final": mb1, "errors_cm": errs,
              "scale_factor": float(factor), "object_scale": [round(float(x), 5) for x in ob.scale],
              "modifiers": inv1["mods"], "shape_keys": len(inv1["shape_keys"])}
    json.dump(report, open(REPORT, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("REPORT", REPORT, flush=True)
    print("SAVED", OUT_BLEND, flush=True)
    print("TEST_OK gnm_body_transfer", flush=True)
    return report


try:
    main()
except Exception:
    traceback.print_exc()
    raise SystemExit(1)
