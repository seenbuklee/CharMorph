"""GNM fitted head -> CharMorph Vitruvian via live Geometry Nodes modifier.

Run inside Blender through tests/blender_test_driver.py. Environment variables:
  CHARMORPH_BLEND  input blend (default fitted_character_skinhair_v4.blend)
  CHARMORPH_OUT    output blend (default .../gnm_gn_out.blend)
  GNM_RES_DIR      gnm-research weights dir
  CHARMORPH_REPORT output report json
  CHARMORPH_BAKE   "1" to also add shape key GNM_head from evaluated mesh
"""
import json
import os
import sys
import traceback

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from tools.gnm_transfer_math import (align_clouds, align_landmarks, align_to_surface,
                                     anatomical_landmarks, nearest_on_tris,
                                     transfer_surface_field)
from tools.gnm_head_mask import build_head_mask
from tools.gnm_gn_nodes import build_node_group, make_source_object, attach_transfer_modifier

BLEND = os.environ.get("CHARMORPH_BLEND",
    "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/fitted_character_skinhair_v4.blend")
OUT = os.environ.get("CHARMORPH_OUT",
    "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_gn_out.blend")
GNM_DIR = os.environ.get("GNM_RES_DIR", "/home/riju279/.hermes/cache/scratch/gnm-research/weights")
REPORT = os.environ.get("CHARMORPH_REPORT",
    "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_gn_report.json")
BAKE = os.environ.get("CHARMORPH_BAKE", "0") == "1"
OBJ = "cm_vitruvian"


def mesh_coords(me):
    n = len(me.vertices)
    a = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(np.float64)


def run_transfer():
    if os.path.abspath(bpy.data.filepath) != os.path.abspath(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    ob = bpy.data.objects[OBJ]
    me = ob.data
    inv_before = {"verts": len(me.vertices), "polys": len(me.polygons),
                  "uv": [u.name for u in me.uv_layers],
                  "attrs": [a.name for a in me.attributes],
                  "shape_keys": [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
                  "vgroups": len(ob.vertex_groups),
                  "mats": [m.name if m else "" for m in me.materials],
                  "mods": [(m.name, m.type) for m in ob.modifiers]}
    if "gnm_head_mask" not in me.attributes:
        print("MASK_STATS", build_head_mask(ob))
    mask = np.empty(len(me.vertices), np.float32)
    me.attributes["gnm_head_mask"].data.foreach_get("value", mask)
    print("MASK nonzero", int((mask > 0).sum()))
    co = mesh_coords(me)
    # baseline evaluated mesh (shape keys applied, before our modifier)
    bpy.context.view_layer.update()
    dg0 = bpy.context.evaluated_depsgraph_get()
    dg0.update()
    ev0 = ob.evaluated_get(dg0)
    eme0 = ev0.to_mesh()
    co_eval0 = mesh_coords(eme0)
    ev0.to_mesh_clear()
    print("BASE evalkeys diff max m", float(np.abs(co_eval0 - co).max()))
    if me.shape_keys:
        act = [(k.name, round(float(k.value), 3)) for k in me.shape_keys.key_blocks if abs(k.value) > 1e-6]
        print("ACTIVE KEYS", len(act), act[:12])
    head_pts = co_eval0[mask > 0]

    neutral = np.load(os.path.join(GNM_DIR, "gnm_head_neutral.npy")).astype(np.float64)
    fitted = np.load(os.path.join(GNM_DIR, "official_multi4_mesh.npz"))["v_canon"].astype(np.float64)
    tris = np.load(os.path.join(GNM_DIR, "gnm_head_tris.npy")).astype(np.int32)
    skin_idx = np.load(os.path.join(GNM_DIR, "gnm_head_skin_idx.npy")).astype(np.int64)
    nskin = neutral[skin_idx]
    sel = nskin[:, 1] > (nskin[:, 1].min() + 0.055)
    A = nskin[sel]
    me.calc_loop_triangles()
    lt = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", lt)
    ltri = lt.reshape(-1, 3)
    head_tris = ltri[np.all(mask[ltri] > 0, axis=1)]
    print("ALIGN clouds", A.shape, head_pts.shape, "head_tris", head_tris.shape)
    # GNM: up = +Y (axis 1), front = +Z (axis 2). Char local (Blender Z-up):
    # up = +Z (axis 2), front = -Y (axis 1, sign -1).
    print("LANDMARK A", np.round(anatomical_landmarks(A, 1, 2), 3).tolist())
    print("LANDMARK char", np.round(anatomical_landmarks(head_pts, 2, 1, front_sign=-1.0), 3).tolist())
    s, R, t, mean_nn = align_landmarks(A, 1, 2, co, head_tris, 2, 1, pointsB=head_pts,
                                       frontB_sign=-1.0, iters=15)
    print(f"ALIGN scale={s:.4f} mean_surface_mm={mean_nn*1000:.3f}")
    # transform full GNM neutral + delta into char local coords
    neutral_local = s * (neutral @ R.T) + t
    delta_local = s * ((fitted - neutral) @ R.T)
    nn_delta = float(np.linalg.norm(delta_local, axis=1).max() * 1000)
    print(f"DELTA max_mm={nn_delta:.2f} head_subset_max={float(np.linalg.norm(delta_local[skin_idx],axis=1).max()*1000):.2f}")

    mw = np.array(ob.matrix_world)
    neutral_world = neutral_local @ mw[:3, :3].T + mw[:3, 3]
    delta_world = delta_local @ mw[:3, :3].T
    src = make_source_object("GNM_HEAD_SRC", neutral_world, delta_world, tris, ob.matrix_world)
    grp = build_node_group()
    mod = attach_transfer_modifier(ob, src, grp)
    print("MODS after attach", [(m.name, m.type) for m in ob.modifiers])

    inv_after = {"verts": len(me.vertices), "polys": len(me.polygons),
                 "uv": [u.name for u in me.uv_layers],
                 "attrs": [a.name for a in me.attributes],
                 "shape_keys": [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
                 "vgroups": len(ob.vertex_groups),
                 "mats": [m.name if m else "" for m in me.materials],
                 "mods": [(m.name, m.type) for m in ob.modifiers]}
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    eme = ev.to_mesh()
    evco = mesh_coords(eme)
    ev.to_mesh_clear()
    diff = evco - co_eval0
    move = np.linalg.norm(diff, axis=1)
    outside = mask == 0
    print(f"OUTSIDE max_diff_m={float(np.abs(diff[outside]).max()):.3e} moved_mask={int((move>1e-9).sum())} "
          f"mask_moved={int((move[mask>0]>1e-9).sum())}")
    print(f"MOVE max_mm={float(move.max()*1000):.3f} mean_mask_mm={float(move[mask>0].mean()*1000):.3f}")

    baked = False
    if BAKE:
        if me.shape_keys is None:
            ob.shape_key_add(name="Basis", from_mix=False)
        sk = ob.shape_key_add(name="GNM_head", from_mix=False)
        sk.value = 1.0
        sk.data.foreach_set("co", evco.astype(np.float32).reshape(-1))
        mod.show_viewport = False
        baked = True
        print("BAKED shape key GNM_head, modifier disabled")

    report = {"blend": BLEND, "out": OUT, "invariants_before": inv_before, "invariants_after": inv_after,
              "mask_nonzero": int((mask > 0).sum()), "mask_total": int(len(mask)),
              "align_scale": float(s), "align_mean_nn_mm": float(mean_nn * 1000),
              "delta_max_mm": nn_delta, "move_max_mm": float(move.max() * 1000),
              "move_mean_mask_mm": float(move[mask > 0].mean() * 1000),
              "outside_max_diff_m": float(np.abs(diff[outside]).max()),
              "modifier_order": [m.name for m in ob.modifiers],
              "baked": baked, "source": src.name}
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    json.dump(report, open(REPORT, "w"), indent=1)
    print("REPORT", REPORT)
    if OUT:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=OUT)
        print("SAVED", OUT)
    print("TEST_OK gnm_gn_transfer")
    return report


def main():
    run_transfer()


try:
    main()
except Exception:
    traceback.print_exc()
    raise SystemExit(1)
