"""Standalone portrait renderer (same camera/lights as agent_api.render_portrait)."""
import math
import os
import sys
import time
import bpy
import numpy as np

BLEND = os.environ.get("HAIR_BLEND", "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/hair_work.blend")
BASE = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2"
PREFIX = os.environ.get("HAIR_PREFIX", "H0")
ENGINE = os.environ.get("HAIR_ENGINE", "CYCLES")
SAMPLES = int(os.environ.get("HAIR_SAMPLES", "16"))
RES = int(os.environ.get("HAIR_RES", "640"))
VIEWS = os.environ.get("HAIR_VIEWS", "front:0.30:0,right:0.30:90,left:0.30:-90,back:0.30:180,earR:0.20:90,earL:0.20:-90")

bpy.ops.wm.open_mainfile(filepath=BLEND)
ob = bpy.data.objects["cm_vitruvian"]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = ob.evaluated_get(dg); me = ev.to_mesh()
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ev.to_mesh_clear()
mw = np.array(ob.matrix_world)
co = co @ mw[:3, :3].T + mw[:3, 3]
zmax = float(co[:, 2].max())
z_hi = zmax + 0.03
sel = co[co[:, 2] >= zmax - 0.20]
cx = float((sel[:, 0].min() + sel[:, 0].max()) * 0.5)

scn = bpy.context.scene
cam = bpy.data.objects.get("cm_portrait_cam")
if cam is None:
    cd = bpy.data.cameras.new("cm_portrait_cam"); cam = bpy.data.objects.new("cm_portrait_cam", cd)
    scn.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.clip_start = 0.05; cam.data.clip_end = 10.0


def light(name, loc, energy, size_l, color):
    lo = bpy.data.objects.get(name)
    if lo is None:
        ld = bpy.data.lights.new(name, "AREA"); lo = bpy.data.objects.new(name, ld)
        scn.collection.objects.link(lo)
    ld = lo.data; ld.shape = "SQUARE"; ld.size = size_l; ld.energy = energy; ld.color = color
    return lo


lights = [("cm_key", (-1.45, -0.95, 0.20), 46.0, 0.90, (1.0, 0.96, 0.92)),
          ("cm_fill", (1.15, -0.85, 0.00), 22.0, 1.40, (0.90, 0.94, 1.0)),
          ("cm_rim", (0.50, 1.10, 0.60), 40.0, 0.60, (1.0, 0.97, 0.93)),
          ("cm_bounce", (0.0, -1.35, -0.22), 16.0, 1.3, (1.0, 0.95, 0.90))]
w = bpy.data.worlds.get("cm_studio_world")
if w is None:
    w = bpy.data.worlds.new("cm_studio_world"); w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.38, 0.38, 0.38, 1.0); bg.inputs[1].default_value = 0.45
scn.world = w
if ENGINE.upper().startswith("EEVEE"):
    scn.render.engine = "BLENDER_EEVEE"; scn.eevee.taa_render_samples = SAMPLES
else:
    scn.render.engine = "CYCLES"; scn.cycles.device = "CPU"; scn.cycles.samples = SAMPLES
    scn.cycles.use_denoising = True
scn.view_settings.view_transform = "AgX"
scn.render.image_settings.file_format = "PNG"
scn.render.resolution_percentage = 100

from mathutils import Vector
for spec in VIEWS.split(","):
    nm, size_s, yaw_s = spec.split(":")
    size = float(size_s); yaw = float(yaw_s)
    zc = z_hi - size * 0.5
    ang = math.radians(yaw)
    R = 2.0
    cam.data.ortho_scale = size
    cam.location = (cx + math.sin(ang) * R, -math.cos(ang) * R, zc)
    cam.rotation_euler = (math.radians(90.0), 0.0, ang)
    scn.camera = cam
    for name, loc, energy, size_l, color in lights:
        lo = light(name, loc, energy, size_l, color)
        lo.location = (cx + loc[0], loc[1], zc + loc[2])
        d = Vector((cx, 0.0, zc + 0.02)) - lo.location
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scn.render.resolution_x = RES; scn.render.resolution_y = RES
    path = f"{BASE}/{PREFIX}_{nm}.png"
    scn.render.filepath = path
    t0 = time.time()
    try:
        bpy.ops.render.render(write_still=True)
        print("RENDER", nm, ENGINE, RES, SAMPLES, "%.1fs" % (time.time() - t0), flush=True)
    except Exception as e:
        print("RENDER_FAIL", nm, type(e).__name__, str(e)[:300], flush=True)
print("TEST_OK render_hair_views")
