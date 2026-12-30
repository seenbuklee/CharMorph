"""Phase 6 skin/material integrity check on the final whole character."""
import os
import sys
import bpy
import numpy as np

BLEND = os.environ.get("CHECK_BLEND",
    "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_whole_character.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
ob = bpy.data.objects["cm_vitruvian"]; me = ob.data
mats = [m for m in me.materials if m]
print("MATS", [m.name for m in mats])
# polygon material histogram
mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
hist = {mats[i].name: int((mi == i).sum()) for i in range(len(mats))}
print("MAT_HIST", hist)
# per-material image texture nodes and their images
for m in mats:
    if not m.use_nodes:
        continue
    nodes = m.node_tree.nodes
    imgs = []
    for n in nodes:
        if n.type == "TEX_IMAGE" and n.image:
            imgs.append((n.image.name, tuple(n.image.size), n.image.filepath, bool(n.image.packed_file)))
    if imgs:
        print("MAT_IMAGES", m.name, len(imgs), imgs[:4])
# images total
allimgs = [(im.name, tuple(im.size), os.path.basename(im.filepath), bool(im.packed_file)) for im in bpy.data.images]
print("IMAGES", len(allimgs), allimgs[:6])
# skin material node summary (linked inputs on principled)
skin = next(m for m in mats if m.name == "UDIM.Skin")
for n in skin.node_tree.nodes:
    if n.type == "BSDF_PRINCIPLED":
        linked = {i.name: (i.links[0].from_node.name + ":" + i.links[0].from_socket.name) for i in n.inputs if i.is_linked}
        print("SKIN_BSDF linked", linked)
# uv layers and shape keys
print("UV", [u.name for u in me.uv_layers], "KEYS", len(me.shape_keys.key_blocks) if me.shape_keys else 0)
assert len(mats) == 8 and len(me.uv_layers) == 4
assert len(me.shape_keys.key_blocks) == 186
assert len(allimgs) >= 10
# all per-poly material indices valid
assert mi.max() < len(mats)
print("TEST_OK skin_materials")
