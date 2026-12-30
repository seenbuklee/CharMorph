# ##### BEGIN GPL LICENSE BLOCK #####
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 3
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software Foundation,
#  Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
# ##### END GPL LICENSE BLOCK #####
#
# Copyright (C) 2020 Michael Vigovsky

import random
import bpy, bmesh # pylint: disable=import-error
import numpy

from .lib import utils
from .lib.charlib import library, empty_char
from . import common, assets
from .global_logger import logger

def create_hair_material(name, hair_color):
    mat = bpy.data.materials.new(name)
    apply_hair_color(mat, hair_color)
    return mat


def apply_hair_color(mat, hair_color):
    if not mat:
        return
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    output_node = tree.nodes.new("ShaderNodeOutputMaterial")
    hair_node = tree.nodes.new("ShaderNodeBsdfHairPrincipled")
    tree.links.new(hair_node.outputs[0], output_node.inputs[0])
    settings = library.hair_colors.get(hair_color)
    if settings and settings["type"] == "ShaderNodeBsdfHairPrincipled":
        hair_node.parametrization = settings.get("parametrization", "MELANIN")
        hair_node.inputs[0].default_value = utils.parse_color(settings.get("color", [0, 0, 0]))
        hair_node.inputs[1].default_value = settings.get("melanin", 0)
        hair_node.inputs[2].default_value = settings.get("melanin_redness", 0)
        hair_node.inputs[3].default_value = utils.parse_color(settings.get("tint", [1, 1, 1]))
        hair_node.inputs[4].default_value = settings.get("absorption_coeff", [0, 0, 0])
        hair_node.inputs[5].default_value = settings.get("roughness", 0)
        hair_node.inputs[6].default_value = settings.get("radial_roughness", 0)
        hair_node.inputs[7].default_value = settings.get("coat", 0)
        hair_node.inputs[8].default_value = settings.get("ior", 1)
        hair_node.inputs[9].default_value = settings.get("offset", 0)
        hair_node.inputs[10].default_value = settings.get("random_color", 0)
        hair_node.inputs[11].default_value = settings.get("random_roughness", 0)
        mat.diffuse_color = utils.parse_color(settings.get("viewport_color", [0.01, 0.01, 0.01]))
    else:
        mat.diffuse_color = (0.01, 0.01, 0.01, 1)


def get_material_slot(obj, name, hair_color):
    mats = obj.data.materials
    for i, mtl in enumerate(mats):
        if mtl.name == name or mtl.name.startswith(name + "."):
            return i + 1
    mats.append(create_hair_material(name, hair_color))
    return len(mats)


def attach_scalp(char, obj):
    obj.data["charmorph_fit_mask"] = "false"
    obj.show_instancer_for_viewport = False
    obj.show_instancer_for_render = False
    collections = char.users_collection
    active_collection = bpy.context.collection
    for c in collections:
        if c is active_collection:
            c.objects.link(obj)
            break
    else:
        for c in collections:
            c.objects.link(obj)


def create_scalp(name, char, vgi):
    vmap = {}
    verts = []
    for mv, bv in zip(char.data.vertices, common.manager.get_basis(char)):
        for g in mv.groups:
            if g.group == vgi:
                vmap[mv.index] = len(verts)
                verts.append(bv)
    edges = [(v1, v2) for v1, v2 in ((vmap.get(e.vertices[0]), vmap.get(e.vertices[1])) for e in char.data.edges) if v1 is not None and v2 is not None]
    faces = []
    for f in char.data.polygons:
        face = []
        for v in f.vertices:
            i = vmap.get(v)
            if i is None:
                break
            face.append(i)
        else:
            faces.append(face)

    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, edges, faces)
    obj = bpy.data.objects.new(name, m)
    attach_scalp(char, obj)
    assets.get_fitter(char).fit_new((obj,))
    return obj


def _create_hair_vgroup(obj):
    """Create a 'hair' vertex group masked to the scalp when the character data has none.

    Prefers the artist-authored 'HairAO' point mask (0/1 scalp mask present on modern
    characters like Vitruvian); falls back to a geometric scalp estimate (top/back of the
    head above the neck, face excluded).
    """
    me = obj.data
    n = len(me.vertices)
    weights = None

    attr = me.attributes.get("HairAO")
    if attr is not None and attr.domain == "POINT" and attr.data_type in ("FLOAT_COLOR", "BYTE_COLOR") and len(attr.data) == n:
        col = numpy.empty(n * 4, dtype=numpy.float32)
        attr.data.foreach_get("color", col)
        r = col[0::4]
        if int((r > 0.25).sum()) > 8:
            weights = numpy.clip(r, 0.0, 1.0)

    if weights is None:
        co = numpy.empty(n * 3, dtype=numpy.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        z = co[:, 2]
        zmin, zmax = float(z.min()), float(z.max())
        H = max(zmax - zmin, 1e-6)
        # neck height: narrowest central x-width slice between 78% and 93% of the
        # body height (ignore arms: only use verts near the centre axis for the width)
        z_neck = None
        best = None
        central = numpy.abs(co[:, 0]) < 0.22 * H
        for i in range(1, 31):
            zz = zmin + (0.78 + 0.15 * i / 30.0) * H
            band = co[central & (z > zz - 0.01 * H) & (z < zz + 0.01 * H)]
            if len(band) < 10:
                continue
            w = float(band[:, 0].max() - band[:, 0].min())
            if best is None or w < best:
                best = w
                z_neck = zz
        if z_neck is None:
            z_neck = zmin + 0.88 * H
        sel = z > z_neck
        head = co[sel]
        y_front = float(head[:, 1].min())
        y_back = float(head[:, 1].max())
        depth = y_back - y_front
        # Characters face -Y: scalp is the back/top of the skull, face is excluded; crown always kept
        mask = sel & ((co[:, 1] > y_front + 0.30 * depth) | (z > zmin + 0.95 * H))
        weights = mask.astype(numpy.float32)

    # Keep the front hairline (forehead/bangs area) free so short default hair
    # doesn't hang over the face: trim the frontmost strip of the scalp mask.
    co = numpy.empty(n * 3, dtype=numpy.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    sel = weights > 0.01
    if sel.any():
        ys = co[sel, 1]
        y_front = float(ys.min())
        y_back = float(ys.max())
        y_cut = y_front + 0.35 * (y_back - y_front)
        weights[(co[:, 1] <= y_cut)] = 0.0

    vg = obj.vertex_groups.new(name="hair")
    idx = numpy.nonzero(weights > 0.01)[0]
    for i in idx:
        vg.add([int(i)], float(weights[i]), "REPLACE")
    logger.info("Created 'hair' vertex group from scalp mask (%d vertices)", len(idx))
    return vg.name


def find_hair_vgroup(obj, l1=""):
    if "hair_" + l1 in obj.vertex_groups:
        return "hair_" + l1
    if "hair" in obj.vertex_groups:
        return "hair"
    for g in obj.vertex_groups:
        if g.name.startswith("hair_"):
            return g.name
    return _create_hair_vgroup(obj)


def create_default_hair(context, obj, char, scalp):
    l1 = ""
    wm = context.window_manager
    if hasattr(wm, "chartype"):
        l1 = wm.chartype
    vg = find_hair_vgroup(obj, l1)

    if scalp and vg:
        obj = create_scalp("hair_default", obj, obj.vertex_groups[vg].index)

    hair = obj.modifiers.new("hair_default", 'PARTICLE_SYSTEM').particle_system

    s = hair.settings
    # Short cropped default hair: cap the length so the radial hair growth doesn't
    # turn into a big ball, and add slight waviness so it doesn't look like a helmet.
    s.hair_length = min(char.default_hair_length, 0.05)
    s.type = 'HAIR'
    s.child_type = 'INTERPOLATED'
    s.create_long_hair_children = True
    s.root_radius = 0.006
    s.kink = 'WAVE'
    s.kink_amplitude = 0.005
    s.kink_frequency = 2.0
    s.material = get_material_slot(obj, "hair_default", wm.charmorph_ui.hair_color)
    if vg:
        hair.vertex_group_density = vg
        hair.vertex_group_length = vg
    return s


def fit_all_hair(char):
    t = utils.Timer()
    fitter = assets.get_fitter(char)
    has_fit = False
    has_fit |= fitter.fit_obj_hair(char)
    for asset in fitter.get_assets():
        has_fit |= fitter.fit_obj_hair(asset.obj)
    t.time("hair_fit")
    return has_fit


def make_scalp(obj, name):
    vg = obj.vertex_groups.get("scalp_" + name)
    if not vg:
        vg = obj.vertex_groups.get("scalp")
    if not vg:
        logger.error("Scalp vertex group is not found! Using full object as scalp mesh")
        return
    vgi = vg.index
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        d = bm.verts.layers.deform.active
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if vgi not in v[d]])
        bm.to_mesh(obj.data)
    finally:
        bm.free()


class OpRefitHair(bpy.types.Operator):
    bl_idname = "charmorph.hair_refit"
    bl_label = "Refit hair"
    bl_description = "Refit hair to match changed character geometry (discards manual combing, won't work if you added/removed particles)"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.object
        if not obj:
            return False
        return context.mode in ["OBJECT", "POSE"] and obj.type in ["MESH", "ARMATURE", "CURVES"]

    def execute(self, context):
        obj = context.object
        if obj.type == "ARMATURE":
            children = obj.children
            if len(children) == 1:
                obj = children[0]
        if obj.type == "CURVES":
            if not obj.parent or obj.parent.type != "MESH":
                self.report({"ERROR"}, "Character is not found")
                return {"CANCELLED"}
            has_fit = assets.get_fitter(obj.parent).fit_obj_hair(obj)
            if not has_fit:
                self.report({"ERROR"}, "No hair fitting data found")
                return {"CANCELLED"}
            return {"FINISHED"}
        if obj.type != "MESH":
            self.report({"ERROR"}, "Character is not found")
            return {"CANCELLED"}
        if "charmorph_fit_id" in obj.data and obj.parent and obj.parent.type == "MESH":
            has_fit = assets.get_fitter(obj.parent).fit_obj_hair(obj)
        else:
            has_fit = fit_all_hair(obj)
        if not has_fit:
            self.report({"ERROR"}, "No hair fitting data found")
            return {"CANCELLED"}
        return {"FINISHED"}


class OpCreateHair(bpy.types.Operator):
    bl_idname = "charmorph.hair_create"
    bl_label = "Create hair"
    bl_description = "Create hair"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and context.object and context.object.type == "MESH"

    def execute(self, context):
        ui = context.window_manager.charmorph_ui
        style = ui.hair_style
        char = context.object
        char_conf = library.obj_char(char)
        if style == "default":
            create_default_hair(context, char, char_conf, ui.hair_scalp)
            return {"FINISHED"}
        lib = char_conf.hair_library
        if not lib:
            self.report({"ERROR"}, "Hair library is not found")
            return {"CANCELLED"}

        curve_obj_name = char_conf.hair_curve_objects.get(style)
        if curve_obj_name:
            obj = utils.import_obj(char_conf.path(lib), curve_obj_name, "CURVES")
            if not obj:
                self.report({"ERROR"}, "Curve hairstyle is not found")
                return {"CANCELLED"}
            obj.data = obj.data.copy()
            obj.name = f"{char.name}_hair_{style}"
            obj.parent = char
            fitter = assets.get_fitter(char)
            if not fitter.fit_curves(obj, initialize=True):
                bpy.data.objects.remove(obj, do_unlink=True)
                self.report({"ERROR"}, "Failed to fit curve hairstyle")
                return {"CANCELLED"}
            obj.data["charmorph_hairstyle"] = style
            slot = get_material_slot(obj, "hair_" + style, ui.hair_color) - 1
            mat_attr = obj.data.attributes.get("material_index")
            if mat_attr and (mat_attr.domain != "CURVE" or mat_attr.data_type != "INT"):
                obj.data.attributes.remove(mat_attr)
                mat_attr = None
            if not mat_attr:
                mat_attr = obj.data.attributes.new("material_index", "INT", "CURVE")
            mat_attr.data.foreach_set("value", [slot] * len(obj.data.curves))
            obj.active_material_index = slot
            return {"FINISHED"}

        do_scalp = ui.hair_scalp or char_conf.force_hair_scalp
        do_shrinkwrap = ui.hair_shrinkwrap and char_conf.hair_shrinkwrap

        obj = utils.import_obj(char_conf.path(lib), char_conf.hair_obj, link=do_scalp)
        if not obj:
            self.report({"ERROR"}, "Failed to import hair")
            return {"CANCELLED"}
        idx = -1
        src_psys = None
        for idx, src_psys in enumerate(obj.particle_systems):
            if src_psys.name == style:
                break
        else:
            self.report({"ERROR"}, "Hairstyle is not found")
            return {"CANCELLED"}

        fitter = assets.get_fitter(char)
        restore_modifiers = []
        if do_scalp:
            obj.particle_systems.active_index = idx
            with context.temp_override(object=obj):
                bpy.ops.particle.disconnect_hair()
            make_scalp(obj, style)
            dst_obj = bpy.data.objects.new(f"{char.name}_hair_{style}", obj.data)
            attach_scalp(char, dst_obj)
        else:
            restore_modifiers = utils.disable_modifiers(char)
            dst_obj = char
            fitter.fit(obj)
            obj.parent = char
        restore_modifiers.extend(utils.disable_modifiers(dst_obj, lambda _: True))
        override = {
            "object": obj,
            "selected_editable_objects": [dst_obj],
            "particle_system": src_psys}
        with context.temp_override(**override):
            bpy.ops.particle.copy_particle_systems(remove_target_particles=False, use_active=True)
        override["object"] = dst_obj
        if do_scalp:
            with context.temp_override(**override):
                bpy.ops.particle.connect_hair()
            assets.get_fitter(char).fit_new((dst_obj,))
        dst_psys = dst_obj.particle_systems[len(dst_obj.particle_systems) - 1]
        for attr in dir(src_psys):
            if not attr.startswith("vertex_group_"):
                continue
            val = getattr(src_psys, attr)
            if val:
                if val not in dst_obj.vertex_groups:
                    val = ""
                setattr(dst_psys, attr, val)
        bpy.data.objects.remove(obj)
        s = dst_psys.settings
        s["charmorph_hairstyle"] = style
        s["charmorph_fit_id"] = f"{random.getrandbits(64):016x}"
        s.material = get_material_slot(dst_obj, "hair_" + style, ui.hair_color)

        cnt = len(dst_obj.modifiers)
        for m in list(dst_obj.modifiers):
            cnt -= 1
            if m.type in utils.generative_modifiers:
                with context.temp_override(object=dst_obj):
                    for _ in range(cnt):
                        if bpy.ops.object.modifier_move_down.poll():
                            bpy.ops.object.modifier_move_down(modifier=m.name)
                cnt += 1

        for m in restore_modifiers:
            m.show_viewport = True

        fitter.fit_hair(dst_obj, len(dst_obj.particle_systems) - 1)

        if do_shrinkwrap and dst_obj is not char:
            mod = dst_obj.modifiers.new("charmorph_shrinkwrap", "SHRINKWRAP")
            mod.wrap_method = "TARGET_PROJECT"
            mod.target = char
            mod.wrap_mode = "OUTSIDE_SURFACE"
            mod.offset = char_conf.hair_shrinkwrap_offset
            utils.reposition_modifier(dst_obj, 0)

        return {"FINISHED"}


class OpRecolorHair(bpy.types.Operator):
    bl_idname = "charmorph.hair_recolor"
    bl_label = "Change hair color"
    bl_description = "Change hair color to selected one"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return obj and (obj.type == "CURVES" or obj.particle_systems.active)

    def execute(self, context):  # pylint: disable=no-self-use
        obj = context.object
        if obj.type == "CURVES":
            if not obj.active_material:
                self.report({"ERROR"}, "Curve hairstyle has no active material")
                return {"CANCELLED"}
            apply_hair_color(obj.active_material, context.window_manager.charmorph_ui.hair_color)
            return {"FINISHED"}
        s = obj.particle_systems.active.settings
        slot = s.material
        if 0 <= slot <= len(obj.data.materials):
            apply_hair_color(obj.data.materials[slot - 1], context.window_manager.charmorph_ui.hair_color)
        else:
            s.material = get_material_slot(context, obj, "hair")
        return {"FINISHED"}


def get_hair_colors(_ui, _context):
    return [(k, k, "") for k in library.hair_colors.keys()]


def get_hairstyles(_, context):
    char = library.obj_char(context.object)
    result = [("default", "Default hair", "")]
    if not char.name:
        return result
    result.extend([(name, name, "") for name in char.hairstyles])
    return result


class UIProps:
    hair_scalp: bpy.props.BoolProperty(
        name="Use scalp mesh",
        description="Use scalp mesh as emitter instead of whole body")
    hair_shrinkwrap: bpy.props.BoolProperty(
        name="Use shrinkwrap",
        description="Use shrinkwrap modifier for scalp mesh",
        default=True)
    hair_deform: bpy.props.BoolProperty(
        name="Live deform",
        description="Refit hair in real time (slower than clothing)")
    hair_color: bpy.props.EnumProperty(
        name="Hair color",
        description="Hair color",
        items=get_hair_colors)
    hair_style: bpy.props.EnumProperty(
        name="Hairstyle",
        description="Hairstyle",
        items=get_hairstyles)


class CHARMORPH_PT_Hair(bpy.types.Panel):
    bl_label = "Hair"
    bl_parent_id = "VIEW3D_PT_CharMorph"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_options = {"DEFAULT_CLOSED"}
    bl_order = 8

    def draw(self, context):
        ui = context.window_manager.charmorph_ui
        char = common.manager.morpher.core.char
        if not char:
            char = empty_char
        l = self.layout
        curve_hair = ui.hair_style in char.hair_curve_objects
        for prop in UIProps.__annotations__:  # pylint: disable=no-member
            if (prop == "hair_shrinkwrap" and not char.hair_shrinkwrap) or (
                    prop == "hair_scalp" and char.force_hair_scalp):
                continue
            if curve_hair and prop in ("hair_scalp", "hair_shrinkwrap"):
                continue
            l.prop(ui, prop)
        l.operator("charmorph.hair_create")
        l.operator("charmorph.hair_refit")
        l.operator("charmorph.hair_recolor")


"""
Registers/Unregisters all classes from Blender. This will be called by the __init__ of this package.

This order is very important.
"""
register, unregister = bpy.utils.register_classes_factory([
    OpCreateHair, 
    OpRefitHair, 
    OpRecolorHair, 
    CHARMORPH_PT_Hair
])


if __name__ == "__main__":
    register()