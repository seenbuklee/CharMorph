"""Preauricular ear-wedge hair patches (v9): sideburn fill + sculpted S-locks.

Per side:
 - fill: fine strands rooted along the temple hairline, sweeping down into the
   preauricular wedge, longest in the middle, shorter at edges (wedge taper).
 - 2 sculpted flow locks following the down -> outward -> up around the ear ->
   down flow drawn on the desktop markup, thin bundles so the S-wave is visible.
x coordinates come from a BVH raycast on the evaluated character so hair hugs skin.
"""
import os
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

BASE = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2"
IN_BLEND = os.environ.get("WEDGE_IN", BASE + "/hair_work.blend")
OUT_BLEND = os.environ.get("WEDGE_OUT", BASE + "/hair_work_patch11.blend")
OBJ_NAME = "cm_hair_ear_wedge"
NPTS = 26
N_FILL = 135
N_LOCK = 20

bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
ob = bpy.data.objects["cm_vitruvian"]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = ob.evaluated_get(dg); em = ev.to_mesh()
nv = len(em.vertices)
co = np.empty(nv * 3, np.float32); em.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
em.calc_loop_triangles()
ti = np.empty(len(em.loop_triangles) * 3, np.int32); em.loop_triangles.foreach_get("vertices", ti)
tris = ti.reshape(-1, 3)
ev.to_mesh_clear()
bvh = BVHTree.FromPolygons(co.tolist(), tris.tolist(), all_triangles=True)


def catmull(ctrl, n):
    P = np.asarray(ctrl, float)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    segs = len(P) - 3
    per = max(2, int(np.ceil(n / segs)))
    for i in range(segs):
        p0, p1, p2, p3 = P[i:i + 4]
        tt = np.linspace(0, 1, per, endpoint=False)
        tt2, tt3 = tt * tt, tt * tt * tt
        pt = 0.5 * ((2 * p1)[None, :] + (-p0 + p2)[None, :] * tt[:, None]
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3)[None, :] * tt2[:, None]
                    + (-p0 + 3 * p1 - 3 * p2 + p3)[None, :] * tt3[:, None])
        out.append(pt)
    out = np.vstack(out)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    return np.column_stack([np.interp(s, d, out[:, 0]), np.interp(s, d, out[:, 1])])


def spine_data(ctrl):
    SP = catmull(ctrl, 220)
    TG = np.gradient(SP, axis=0); TG /= np.linalg.norm(TG, axis=1, keepdims=True) + 1e-12
    NR = np.column_stack([-TG[:, 1], TG[:, 0]])
    return SP, NR


# Lock 1: down -> outward -> up around ear -> down again
LOCK1 = [
    (0.006, 1.662), (0.002, 1.636), (-0.005, 1.612), (-0.012, 1.588),
    (-0.016, 1.568), (-0.017, 1.551), (-0.011, 1.543), (-0.003, 1.550),
    (0.008, 1.566), (0.015, 1.588), (0.018, 1.608), (0.017, 1.624),
    (0.012, 1.627), (0.009, 1.612), (0.009, 1.590), (0.012, 1.565),
    (0.015, 1.542), (0.016, 1.523),
]
# Lock 2: shorter outer companion curl
LOCK2 = [
    (0.005, 1.660), (0.000, 1.635), (-0.006, 1.614), (-0.012, 1.595),
    (-0.018, 1.575), (-0.021, 1.558), (-0.018, 1.548), (-0.010, 1.550),
    (-0.004, 1.560), (0.000, 1.574),
]
SP1, NR1 = spine_data(LOCK1)
SP2, NR2 = spine_data(LOCK2)


def surf_x(y, z, sgn):
    hit = bvh.ray_cast((sgn * 0.30, float(y), float(z)), (-sgn, 0.0, 0.0))
    return float(hit[0][0]) if hit[0] is not None else sgn * 0.070


def sample_spine(SP, NR, tt):
    idx_f = np.clip(tt, 0, 1) * (len(SP) - 1)
    i0 = np.floor(idx_f).astype(int).clip(0, len(SP) - 2)
    f = (idx_f - i0)[:, None]
    C = SP[i0] * (1 - f) + SP[i0 + 1] * f
    N = NR[i0] * (1 - f) + NR[i0 + 1] * f
    return C, N


def make_side(sgn, rng):
    rows = []
    rads = []

    def add_curve(y, z, lift, r0, rt):
        x = np.empty(len(y), np.float64)
        for j in range(len(y)):
            x[j] = surf_x(y[j], z[j], sgn) + sgn * (lift[j] + 0.0004)
        rows.append(np.column_stack([x, y, z]).astype(np.float32))
        t = np.linspace(0, 1, len(y))
        prof = np.sin(np.pi * t) ** 0.55
        rads.append(rt + (r0 - rt) * (0.30 + 0.70 * prof))

    # ---- fill strands (wedge of sideburn hair below hairline) ----
    for i in range(N_FILL):
        u = rng.uniform(-1.0, 1.0)
        y_r = 0.008 + u * 0.0105
        z_r = 1.662 - 0.20 * max(0.0, (y_r - 0.002))
        Lf = (0.042 + 0.056 * (1 - abs(u) ** 1.25)) * rng.uniform(0.80, 1.0)
        t = np.linspace(0.0, 1.0, NPTS)
        ph = rng.uniform(0, 2 * np.pi)
        bend = (1 - 0.40 * abs(u))
        y = y_r - 0.0040 * np.sin(np.pi * t) * bend + 0.0075 * t \
            + 0.0012 * np.sin(2 * np.pi * (1.25 * t + ph))
        z = z_r - Lf * t + 0.0010 * np.cos(2 * np.pi * (1.1 * t + ph))
        y = np.minimum(y, 0.0260)
        layer = rng.uniform(0.0, 0.0012)
        lift = 0.0005 + 0.0022 * np.sin(np.pi * t) ** 0.6 + layer * np.sin(np.pi * t)
        add_curve(y, z, lift, rng.uniform(0.00010, 0.00017), rng.uniform(0.000015, 0.000035))

    # ---- sculpted S-locks ----
    for SP, NR, cw, Lbase in ((SP1, NR1, 0.0030, 0.92), (SP2, NR2, 0.0022, 0.80)):
        cph = rng.uniform(0, 2 * np.pi, 3)
        for i in range(N_LOCK):
            k = i % 3
            u = np.clip(rng.normal(0, 0.45), -1, 1)
            L = np.clip(Lbase + rng.normal(0, 0.05), 0.6, 1.0)
            t = np.linspace(0.0, L, NPTS)
            C, N = sample_spine(SP, NR, t)
            rootfade = 0.30 + 0.70 * np.clip(t / 0.12, 0, 1)
            w = (cw * (1 - t) ** 0.6 + 0.0005) * rootfade
            yz = C + N * (u * w)[:, None]
            yz += np.column_stack([np.sin(2 * np.pi * (1.4 * t + cph[k])) * 0.0012,
                                   np.cos(2 * np.pi * (1.1 * t + cph[k])) * 0.0008])
            yz[:, 0] = np.minimum(yz[:, 0], 0.022)
            y, z = yz[:, 0], yz[:, 1]
            lift = 0.0008 + 0.0030 * np.sin(np.pi * t) ** 0.6 + rng.uniform(0, 0.0008)
            add_curve(y, z, lift, rng.uniform(0.00011, 0.00018), rng.uniform(0.000015, 0.00004))
    return np.stack(rows).reshape(-1, 3), np.concatenate(rads)


rng = np.random.default_rng(20261231)
parts_p, parts_r = [], []
for sgn in (-1.0, 1.0):
    p, r = make_side(sgn, rng)
    parts_p.append(p); parts_r.append(r)
    print("SIDE", sgn, "pts", len(p), "curves", len(p) // NPTS, flush=True)
allp = np.concatenate(parts_p).astype(np.float32)
allr = np.concatenate(parts_r).astype(np.float32)
ncurves = len(allp) // NPTS

old = bpy.data.objects.get(OBJ_NAME)
if old:
    bpy.data.objects.remove(old, do_unlink=True)
cur = bpy.data.hair_curves.new(OBJ_NAME)
cur.add_curves([int(NPTS)] * int(ncurves))
cur.points.foreach_set("position", allp.reshape(-1))
cur.points.foreach_set("radius", allr)
mat = bpy.data.materials.get("cm_hair_pbr")
if mat is not None:
    cur.materials.append(mat)
obj = bpy.data.objects.new(OBJ_NAME, cur)
obj.parent = ob
obj.matrix_parent_inverse.identity()
bpy.context.scene.collection.objects.link(obj)

print("WEDGE object", obj.name, "curves", len(cur.curves), "points", len(cur.points), flush=True)
print("PATCH_BBOX", allp.min(0).round(4).tolist(), allp.max(0).round(4).tolist(), flush=True)
from mathutils import Vector
mind = 1e9; near = 0
for k in range(0, len(allp), 9):
    loc, nor, idx, dist = bvh.find_nearest(Vector(allp[k].tolist()))
    if loc is not None:
        mind = min(mind, dist)
        if dist < 0.00002:
            near += 1
print("CLEARANCE min_mm", round(mind * 1000, 3), "near_skin", near, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED", OUT_BLEND, flush=True)
print("TEST_OK add_ear_wedge_hair", flush=True)
