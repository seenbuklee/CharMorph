"""Blender test: synthesised geometry-nodes transfer modifier (non-destructive)."""
import sys

import bpy
import numpy as np

sys.path.insert(0, "/home/riju279/Documents/code/CharMorph")
from tools.gnm_gn_nodes import build_node_group, make_source_object, attach_transfer_modifier

# clean scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)


def grid_mesh(name, n=8):
    xs = np.linspace(-1, 1, n + 1)
    verts = np.array([[x, y, 0.0] for y in xs for x in xs], np.float32)
    faces = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + 1 + (n + 1), a + (n + 1)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces)
    me.update()
    return me


tme = grid_mesh("Target", 8)
tob = bpy.data.objects.new("Target", tme)
bpy.context.scene.collection.objects.link(tob)
# UV + keep attribute + shape keys
uv = tme.uv_layers.new(name="UVMap")
uv.data.foreach_set("uv", np.zeros(len(tme.loops) * 2, np.float32))
ca = tme.color_attributes.new("KeepMask", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", np.full(len(tme.vertices) * 4, 0.5, np.float32))
tob.shape_key_add(name="Basis", from_mix=False)
sk = tob.shape_key_add(name="L2_test", from_mix=False)
sk.value = 1.0
co = np.empty(len(tme.vertices) * 3, np.float32)
tme.shape_keys.key_blocks["Basis"].data.foreach_get("co", co)
co = co.reshape(-1, 3)
co[0] += np.array([0.0, 0.0, 0.25])
sk.data.foreach_set("co", co.reshape(-1))
mask = (np.empty(len(tme.vertices), np.float32))
mco = co
mask[:] = np.where(mco[:, 0] < 0, 1.0, 0.0)
am = tme.attributes.new("gnm_head_mask", "FLOAT", "POINT")
am.data.foreach_set("value", mask)
# shape key input to modifier: 0.25 on vertex 0; force recompute of Basis z
base_z = np.empty(len(tme.vertices) * 3, np.float32)
tme.shape_keys.key_blocks["Basis"].data.foreach_get("co", base_z)
base_z = base_z.reshape(-1, 3)
print("base zeros", float(base_z[:, 2].max()))

# source object
try:
    src = bpy.data.objects["GNM_HEAD_SRC"]
    bpy.data.objects.remove(src, do_unlink=True)
except KeyError:
    pass
neutral = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], np.float32)
delta = np.tile(np.array([0.0, 0.0, 0.1], np.float32), (4, 1))
src = make_source_object("GNM_HEAD_SRC", neutral, delta, np.array([[0, 1, 2], [0, 2, 3]]), np.eye(4))
grp = build_node_group()
mod = attach_transfer_modifier(tob, src, grp)
print("modifier", mod.name, mod.type, [m.name for m in tob.modifiers])

dg = bpy.context.evaluated_depsgraph_get()
dg.update()
ev = tob.evaluated_get(dg)
eme = ev.to_mesh()
n = len(eme.vertices)
assert n == len(tme.vertices), (n, len(tme.vertices))
evco = np.empty(n * 3, np.float32)
eme.vertices.foreach_get("co", evco)
evco = evco.reshape(-1, 3)
ev.to_mesh_clear()
# shape key: vertex 0 has z 0.25 (Basis + L2_test value 1). Others 0.
expect = np.zeros(n, np.float32)
for i in range(n):
    expect[i] = (0.25 if i == 0 else 0.0) + (0.1 if mask[i] > 0.5 else 0.0)
diff = np.abs(evco[:, 2] - expect)
print("max z diff", float(diff.max()))
assert diff.max() < 2e-5, diff.max()
# invariants
assert len(tme.uv_layers) == 1 and len(tme.shape_keys.key_blocks) == 2
assert tme.attributes["KeepMask"] is not None
assert len(tob.data.vertices) == 81
# disable modifier -> back to shape key state
mod.show_viewport = False
dg = bpy.context.evaluated_depsgraph_get()
dg.update()
ev = tob.evaluated_get(dg)
eme = ev.to_mesh()
evco2 = np.empty(n * 3, np.float32)
eme.vertices.foreach_get("co", evco2)
evco2 = evco2.reshape(-1, 3)
ev.to_mesh_clear()
assert abs(evco2[0, 2] - 0.25) < 1e-5, evco2[0]
assert abs(evco2[1, 2]) < 1e-5
assert src.hide_render is True
print("TEST_OK gnm_gn_nodes")
