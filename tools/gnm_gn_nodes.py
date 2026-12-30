"""Geometry Nodes side of the GNM -> CharMorph transfer (Blender only).

CM_GNM_HeadTransfer:
  Object Info(Source) -> Sample Nearest Surface(Value = source attribute
  'gnm_delta', Sample Position = self Position) * self attribute
  'gnm_head_mask' -> Set Position Offset.

Non-destructive: only a hidden source object, one attribute on the target
(gnm_head_mask), and a live modifier are added.
"""
import numpy as np

import bpy

GROUP_NAME = "CM_GNM_HeadTransfer"
MOD_NAME = "CM_GNM_Head"
SRC_NAME = "GNM_HEAD_SRC"


def build_node_group(group_name=GROUP_NAME, value_attr="gnm_delta",
                     mask_attr="gnm_head_mask"):
    ng = bpy.data.node_groups.get(group_name)
    if ng is not None:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(group_name, "GeometryNodeTree")
    itf = ng.interface
    itf.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    itf.new_socket(name="Source", in_out="INPUT", socket_type="NodeSocketObject")
    itf.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes
    L = ng.links
    gi = N.new("NodeGroupInput"); gi.location = (-800, 0)
    go = N.new("NodeGroupOutput"); go.location = (600, 0)
    oi = N.new("GeometryNodeObjectInfo"); oi.location = (-550, 100)
    oi.transform_space = "RELATIVE"
    sns = N.new("GeometryNodeSampleNearestSurface"); sns.location = (-100, 50)
    sns.data_type = "FLOAT_VECTOR"
    nv = N.new("GeometryNodeInputNamedAttribute"); nv.location = (-550, -150)
    nv.data_type = "FLOAT_VECTOR"
    nv.inputs["Name"].default_value = value_attr
    pos = N.new("GeometryNodeInputPosition"); pos.location = (-350, -60)
    nmask = N.new("GeometryNodeInputNamedAttribute"); nmask.location = (-550, -350)
    nmask.data_type = "FLOAT"
    nmask.inputs["Name"].default_value = mask_attr
    comb = N.new("ShaderNodeCombineXYZ"); comb.location = (-300, -350)
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; vm.location = (130, -100)
    sp = N.new("GeometryNodeSetPosition"); sp.location = (380, 0)
    L.new(gi.outputs["Source"], oi.inputs["Object"])
    L.new(oi.outputs["Geometry"], sns.inputs["Mesh"])
    L.new(nv.outputs["Attribute"], sns.inputs["Value"])
    L.new(pos.outputs["Position"], sns.inputs["Sample Position"])
    L.new(sns.outputs["Value"], vm.inputs[0])
    L.new(nmask.outputs["Attribute"], comb.inputs["X"])
    L.new(nmask.outputs["Attribute"], comb.inputs["Y"])
    L.new(nmask.outputs["Attribute"], comb.inputs["Z"])
    L.new(comb.outputs["Vector"], vm.inputs[1])
    L.new(vm.outputs["Vector"], sp.inputs["Offset"])
    L.new(gi.outputs["Geometry"], sp.inputs["Geometry"])
    L.new(sp.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def make_source_object(name, neutral_world, delta_world, tris, world_matrix,
                       delta_attr="gnm_delta"):
    """Create hidden source mesh in the target object's world placement.

    neutral_world, delta_world: (N,3) in world coordinates; tris (T,3).
    Mesh is stored in local space (inverse world_matrix) so Object Info with
    Transform Space RELATIVE gives matching coordinates.
    """
    old = bpy.data.objects.get(name)
    if old is not None:
        old_me = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if old_me.users == 0:
            bpy.data.meshes.remove(old_me)
    wm = np.array(world_matrix, dtype=np.float64)
    inv = np.linalg.inv(wm)
    Rinv = inv[:3, :3]
    tvec = inv[:3, 3]
    neutral_local = neutral_world.astype(np.float64) @ Rinv.T + tvec
    delta_local = delta_world.astype(np.float64) @ Rinv.T
    me = bpy.data.meshes.new(name)
    me.from_pydata(neutral_local.tolist(), [], tris.astype(int).tolist())
    me.update()
    attr = me.attributes.new(delta_attr, "FLOAT_VECTOR", "POINT")
    attr.data.foreach_set("vector", delta_local.astype(np.float32).reshape(-1))
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = world_matrix.copy()
    ob.hide_render = True
    ob.hide_viewport = True
    bpy.context.scene.collection.objects.link(ob)
    return ob


def attach_transfer_modifier(obj, source_obj, node_group=None, mod_name=MOD_NAME):
    node_group = node_group or build_node_group()
    old = obj.modifiers.get(mod_name)
    if old is not None:
        obj.modifiers.remove(old)
    mod = obj.modifiers.new(mod_name, "NODES")
    mod.node_group = node_group
    sock = None
    for it in node_group.interface.items_tree:
        if getattr(it, "in_out", None) == "INPUT" and it.name == "Source":
            sock = it
            break
    assert sock is not None, "Source socket missing"
    try:
        mod.properties.inputs[sock.identifier]["value"] = source_obj
    except Exception:
        mod[sock.identifier] = source_obj
    # put before first ARMATURE modifier (or first if none)
    names = [m.name for m in obj.modifiers]
    from_idx = names.index(mod.name)
    arm_idx = next((i for i, m in enumerate(obj.modifiers) if m.type == "ARMATURE"), 0)
    if from_idx != arm_idx:
        try:
            obj.modifiers.move(from_idx, arm_idx)
        except Exception:
            with bpy.context.temp_override(object=obj, active_object=obj):
                bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=arm_idx)
    return mod
