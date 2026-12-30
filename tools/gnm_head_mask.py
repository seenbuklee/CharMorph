"""Build the head-region mask on a CharMorph Vitruvian mesh (Blender side).

Writes point attribute gnm_head_mask (FLOAT) and vertex group gnm_head_region.
Region = polygons of material UDIM.Skin whose mean UV lies in the given UDIM
tile(s) of VitruvianUV_UDIM (default 1001 = head, measured by gnm_head_probe).
"""
import numpy as np


def build_head_mask(ob, uv_layer_name="VitruvianUV_UDIM", head_tiles=(1001,),
                    material_name="UDIM.Skin", attr_name="gnm_head_mask",
                    vg_name="gnm_head_region"):
    me = ob.data
    npolys = len(me.polygons)
    nloops = np.empty(npolys, np.int32)
    me.polygons.foreach_get("loop_total", nloops)
    starts = np.empty(npolys, np.int32)
    me.polygons.foreach_get("loop_start", starts)
    end = starts + nloops
    uv = me.uv_layers[uv_layer_name]
    data = np.empty(len(me.loops) * 2, np.float32)
    uv.uv.foreach_get("vector", data)
    data = data.reshape(-1, 2)
    csum = np.vstack([[0.0, 0.0], np.cumsum(data, axis=0)])
    fu = (csum[end] - csum[starts]) / nloops[:, None]
    tile = 1001 + np.floor(fu[:, 0]).astype(int) + 10 * np.floor(fu[:, 1]).astype(int)
    mat_names = [m.name if m else "" for m in me.materials]
    mats = np.empty(npolys, np.int32)
    me.polygons.foreach_get("material_index", mats)
    mat_of_face = np.array([mat_names[i] if i < len(mat_names) else "" for i in mats])
    sel_face = np.isin(tile, np.asarray(head_tiles, int)) & (mat_of_face == material_name)
    nloops = len(me.loops)
    lverts = np.empty(nloops, np.int32)
    me.loops.foreach_get("vertex_index", lverts)
    # vectorised range marking: +1 at each selected loop_start, -1 at its end
    delta = np.zeros(nloops + 1, np.int32)
    np.add.at(delta, starts[sel_face], 1)
    np.add.at(delta, end[sel_face], -1)
    sel_loops = np.cumsum(delta[:-1]) > 0
    nv = len(me.vertices)
    vmask = np.zeros(nv, bool)
    vmask[lverts[sel_loops]] = True
    vals = vmask.astype(np.float32)

    if attr_name in me.attributes:
        me.attributes.remove(me.attributes[attr_name])
    attr = me.attributes.new(attr_name, "FLOAT", "POINT")
    attr.data.foreach_set("value", vals)
    if vg_name in ob.vertex_groups:
        ob.vertex_groups.remove(ob.vertex_groups[vg_name])
    vg = ob.vertex_groups.new(name=vg_name)
    idx = np.nonzero(vmask)[0].tolist()
    if idx:
        vg.add(idx, 1.0, "REPLACE")
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    stats = {"faces": int(sel_face.sum()), "verts": int(vmask.sum()),
             "verts_total": int(nv),
             "zmin": float(co[vmask, 2].min()) if vmask.any() else None,
             "zmax": float(co[vmask, 2].max()) if vmask.any() else None,
             "bbox_min": co[vmask].min(0).round(4).tolist() if vmask.any() else None,
             "bbox_max": co[vmask].max(0).round(4).tolist() if vmask.any() else None}
    return stats
