"""Probe CharMorph Vitruvian UV tiles and materials (read-only) to locate head UV region.

Run through tests/blender_test_driver.py (Blender with CharMorph backend).
Env CHARMORPH_BLEND overrides the blend path.
"""
import json
import os
import traceback

import bpy
import numpy as np

BLEND = os.environ.get("CHARMORPH_BLEND",
    "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/fitted_character_skinhair_v4.blend")
OUT = os.environ.get("CHARMORPH_PROBE_OUT",
    "/home/riju279/.hermes/cache/scratch/gnm-research/char_head_probe.json")
OBJNAME = "cm_vitruvian"


def main():
    if os.path.abspath(bpy.data.filepath) != os.path.abspath(BLEND):
        bpy.ops.wm.open_mainfile(filepath=BLEND)
    ob = bpy.data.objects[OBJNAME]
    me = ob.data
    mw = np.array(ob.matrix_world)
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    world = co @ mw[:3, :3].T + mw[:3, 3]
    mat_names = [m.name if m else None for m in me.materials]
    polys = me.polygons
    npolys = len(polys)
    mats = np.empty(npolys, np.int32)
    polys.foreach_get("material_index", mats)
    print("MESH", OBJNAME, "verts", n, "polys", npolys, "mats", len(mat_names))
    print("BBOX", np.round(world.min(0), 4).tolist(), np.round(world.max(0), 4).tolist())
    nloops = np.empty(npolys, np.int32)
    polys.foreach_get("loop_total", nloops)
    starts = np.empty(npolys, np.int32)
    polys.foreach_get("loop_start", starts)
    end = starts + nloops
    lverts = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lverts)
    res = {"blend": BLEND, "obj": OBJNAME, "verts": n, "polys": npolys,
           "bbox_min": world.min(0).round(5).tolist(), "bbox_max": world.max(0).round(5).tolist(),
           "uv_layers": {}, "materials": mat_names,
           "head_tiles": {}}
    vsum = np.vstack([np.zeros((1, 3)), np.cumsum(co[lverts], axis=0)])
    fv = (vsum[end] - vsum[starts]) / nloops[:, None]
    for uv in me.uv_layers:
        data = np.empty(len(me.loops) * 2, np.float32)
        uv.uv.foreach_get("vector", data)
        data = data.reshape(-1, 2)
        csum = np.vstack([[0.0, 0.0], np.cumsum(data, axis=0)])
        fu = (csum[end] - csum[starts]) / nloops[:, None]
        tile = 1001 + np.floor(fu[:, 0]).astype(int) + 10 * np.floor(fu[:, 1]).astype(int)
        tiles = {}
        for t in sorted(set(tile.tolist())):
            sel = tile == t
            fvv = fv[sel]
            ms = sorted(set(mat_names[i] for i in mats[sel].tolist() if i < len(mat_names)))
            tiles[str(int(t))] = {"faces": int(sel.sum()),
                                  "bbox_min": fvv.min(0).round(4).tolist(),
                                  "bbox_max": fvv.max(0).round(4).tolist(),
                                  "materials": ms}
            print(f"PROBE_TILE {uv.name} {t} faces={int(sel.sum())} "
                  f"x={fvv[:,0].min():.3f}..{fvv[:,0].max():.3f} "
                  f"y={fvv[:,1].min():.3f}..{fvv[:,1].max():.3f} "
                  f"z={fvv[:,2].min():.3f}..{fvv[:,2].max():.3f} mats={ms}")
        res["uv_layers"][uv.name] = tiles
    # candidate head tiles: on VitruvianUV_UDIM, face centre z in top 0.25 m of mesh
    zmax = float(world[:, 2].max())
    head_tiles = {}
    for lname, tiles in res["uv_layers"].items():
        for t, info in tiles.items():
            if info["bbox_min"][2] > 0.35 * zmax and info["bbox_max"][2] > 0.80 * zmax and \
               "UDIM.Skin" in info["materials"]:
                head_tiles.setdefault(lname, []).append(int(t))
    res["head_tiles"] = head_tiles
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    print("HEAD_TILES", head_tiles)
    print("WROTE", OUT)
    print("TEST_OK gnm_head_probe")


try:
    main()
except Exception:
    traceback.print_exc()
    raise SystemExit(1)
