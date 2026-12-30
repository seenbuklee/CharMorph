"""Agent control surface for CharMorph (no UI dependencies).

Plain functions, JSON-able dicts in / out. Works headless (Blender -b) and in the UI.
The MCP server (host side) and the in-Blender bridge call these functions; the UI keeps
working exactly as before.

Errors raise AgentError with a human-readable message; unknown control names raise
AgentError with the nearest known names.
"""

import difflib
import os

import bpy  # pylint: disable=import-error

from . import bl_info
from . import finalize as cm_finalize  # noqa: F401 (module import registers operator via addon __init__)
from .common import manager
from .lib import charlib, morphs as cm_morphs
from .global_logger import logger


class AgentError(Exception):
    """Agent-facing error (message is for the model, not a traceback)."""


# --------------------------------------------------------------------------- helpers

def _ui():
    wm = bpy.context.window_manager
    if wm is None:
        raise AgentError("No window_manager in this context")
    return wm.charmorph_ui


def _morpher():
    m = manager.morpher
    if not m or not m.core or m.core.obj is None:
        raise AgentError("No CharMorph character is active. Call new_character first (or select a CharMorph mesh in the UI).")
    return m


def _obj():
    return _morpher().core.obj


def _char():
    return _morpher().core.char


def _catalog_disk(char_name):
    """Catalog from disk (no Blender import needed)."""
    c = charlib.library.chars[char_name]
    st = cm_morphs.MorphStorage(c)

    def enum(level):
        res = []
        for m in st.enum(level):
            nm = getattr(m, "name", "")
            if not nm:
                continue
            res.append({"name": nm, "min": float(getattr(m, "min", 0)), "max": float(getattr(m, "max", 1))})
        return res

    l1 = [x["name"] for x in enum(1)]
    cat = {
        "char": char_name,
        "title": str(getattr(c, "title", char_name)),
        "description": str(getattr(c, "description", "")),
        "author": str(getattr(c, "author", "")),
        "license": str(getattr(c, "license", getattr(c, "licence", ""))),
        "L1": l1,
        "L2": enum(2),
        "L3": enum(3),
        "presets": sorted(getattr(c, "presets", {}).keys()),
        "hairstyles": list(c.hairstyles),
        "hair_curve_objects": list(c.hair_curve_objects.keys()),
        "texture_sets": list(c.texture_sets),
        "assets": sorted(c.assets.keys()),
        "default_assets": list(c.default_assets),
        "armatures": list(c.armature.keys()),
        "default_armature": c.default_armature,
    }
    return cat


def _check_control_names(core, values):
    known = [x.name for x in core.morphs_l2 if x.name]
    known_set = set(known)
    unknown = [k for k in values if k not in known_set]
    if unknown:
        sugg = {k: difflib.get_close_matches(k, known, n=5, cutoff=0.45) for k in unknown}
        raise AgentError("Unknown morph control(s): %s. Nearest: %s" % (unknown, sugg))


# --------------------------------------------------------------------------- read side

def status():
    wm = bpy.context.window_manager
    enabled = "CharMorph" in [a for a in bpy.context.preferences.addons.keys()] if wm else None
    m = manager.morpher
    active = None
    if m and m.core and m.core.obj is not None:
        active = {"char": m.core.char.name if m.core.char else None, "object": m.core.obj.name}
    return {
        "addon": "CharMorph",
        "version": list(bl_info["version"]),
        "blender": bpy.app.version_string,
        "background": bool(bpy.app.background),
        "enabled": enabled,
        "active": active,
        "characters_on_disk": sorted(charlib.library.chars.keys()),
    }


def list_characters():
    out = []
    for name in sorted(charlib.library.chars):
        c = charlib.library.chars[name]
        out.append({
            "name": name,
            "title": str(getattr(c, "title", name)),
            "license": str(getattr(c, "license", getattr(c, "licence", ""))),
            "morphs_l2": None,  # counts filled by catalog() to stay fast
            "hairstyles": len(c.hairstyles),
            "presets": len(getattr(c, "presets", {})),
            "assets": sorted(c.assets.keys()),
        })
    return out


def catalog(char=None, include_l3=False):
    """Full control catalog for a character (from disk). Default: the active char or Vitruvian."""
    if char is None:
        m = manager.morpher
        if m and m.core and m.core.char:
            char = m.core.char.name
        else:
            char = "Vitruvian" if "Vitruvian" in charlib.library.chars else sorted(charlib.library.chars)[0]
    if char not in charlib.library.chars:
        raise AgentError("Unknown character %r. Available: %s" % (char, sorted(charlib.library.chars)))
    cat = _catalog_disk(char)
    if not include_l3:
        cat["L3_count"] = len(cat.pop("L3"))
    return cat


def inspect():
    """State of the active character."""
    m = _morpher()
    core = m.core
    obj = core.obj
    c = core.char

    keys = obj.data.shape_keys.key_blocks if obj.data.shape_keys else []

    nonzero = {}
    for x in core.morphs_l2:
        if not x.name:
            continue
        v = float(core.prop_get(x.name))
        if abs(v) > 1e-6:
            nonzero[x.name] = round(v, 5)

    try:
        mats = {k: (list(v) if isinstance(v, (list, tuple)) or hasattr(v, "__len__") else float(v))
                for k, v in m.materials.as_dict().items()}
    except Exception:
        mats = {}

    hair_objs = []
    for ch in obj.children:
        if ch.type == "CURVES" and ch.data.get("charmorph_hairstyle"):
            hair_objs.append(ch.name)
    psys = [ps.name for ps in obj.particle_systems]

    assets = []
    try:
        for afd in m.fitter.get_assets():
            assets.append(afd.obj.name if afd and afd.obj else None)
    except Exception:
        pass

    return {
        "char": c.name if c else None,
        "object": obj.name,
        "verts": len(obj.data.vertices),
        "shape_keys": len(keys),
        "morphs_l2": len([x for x in core.morphs_l2 if x.name]),
        "controls_nonzero": nonzero,
        "categories": list(m.categories),
        "materials": mats,
        "fitted_assets": [a for a in assets if a],
        "hair_objects": hair_objs,
        "hair_particle_systems": psys,
        "rig_type": None if not m.rig else m.rig.data.get("charmorph_rig_type"),
        "has_rig": m.rig is not None,
        "l1": core.L1,
    }


def measure():
    """World-space bounding box and height of the evaluated character mesh."""
    import numpy as _np
    m = _morpher()
    obj = m.core.obj
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    mn = co.min(axis=0)
    mx = co.max(axis=0)
    ev.to_mesh_clear()
    return {
        "verts": n,
        "bbox_min": [round(float(x), 4) for x in mn],
        "bbox_max": [round(float(x), 4) for x in mx],
        "dimensions_m": [round(float(mx[i] - mn[i]), 4) for i in range(3)],
        "height_cm": round(float(mx[2] - mn[2]) * 100.0, 2),
        "coord_sum": round(float(co.sum()), 3),
    }


def _hull_perimeter(xy):
    """Convex-hull perimeter of a 2-D point set (monotone chain, numpy only)."""
    import numpy as _np
    pts = _np.unique(_np.round(xy, 5), axis=0)
    if len(pts) < 3:
        return 0.0
    P = pts[_np.lexsort((pts[:, 1], pts[:, 0]))]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in P:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in P[::-1]:
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = _np.array(lower[:-1] + upper[:-1])
    d = _np.diff(_np.vstack([hull, hull[0]]), axis=0)
    return float(_np.sqrt((d * d).sum(axis=1)).sum())


def measure_body(xlim=None, slab=0.012):
    """Anthropometric-style measures from the evaluated mesh (metres -> cm).

    height      vertical extent of the evaluated mesh
    bust/waist/hip  convex-hull girth of horizontal slabs, max in the bust window,
                min in the waist window, max in the hip window (fractions of height);
                vertices with |x| > xlim are ignored so the A-pose arms stay out
    inseam      crotch height (highest slab where the two legs are separated) minus
                the lowest z
    Windows (of height): bust 0.66-0.79, waist 0.55-0.65, hip 0.44-0.57.
    Approximate by construction; consistent across morph settings of one mesh.
    """
    import numpy as _np
    m = _morpher()
    obj = m.core.obj
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    ev.to_mesh_clear()

    zmin = float(co[:, 2].min())
    zmax = float(co[:, 2].max())
    H = zmax - zmin
    if xlim is None:
        xlim = 0.096 * H  # torso half-width cut; excludes A-pose upper arms

    def girth(z):
        sel = (abs(co[:, 2] - z) <= slab) & (abs(co[:, 0]) <= xlim)
        pts = co[sel][:, :2]
        if len(pts) < 8:
            return 0.0
        # keep only the x-cluster around x=0 (the torso); A-pose arms are a separate
        # cluster beyond a gap at the armpit
        xs = pts[:, 0]
        order = _np.argsort(xs)
        sx = xs[order]
        cuts = _np.where(_np.diff(sx) > 0.02)[0] + 1
        start = 0
        keep = None
        for end in list(cuts) + [len(sx)]:
            if sx[start] <= 0.0 <= sx[end - 1] and (end - start) >= 8:
                keep = (start, end)
                break
            start = end
        if keep is None:
            return 0.0
        pts = pts[order[keep[0]:keep[1]]]
        return _hull_perimeter(pts)

    def scan(f0, f1, step=0.004):
        out = []
        for f in _np.arange(f0, f1, step):
            z = zmin + H * float(f)
            out.append((z, girth(z)))
        return [(z, g) for z, g in out if g > 0.0]

    bust_scan = scan(0.66, 0.79)
    waist_scan = scan(0.55, 0.65)
    hip_scan = scan(0.44, 0.57)

    bz, bust = max(bust_scan, key=lambda p: p[1]) if bust_scan else (0.0, 0.0)
    wz, waist = min(waist_scan, key=lambda p: p[1]) if waist_scan else (0.0, 0.0)
    hz, hip = max(hip_scan, key=lambda p: p[1]) if hip_scan else (0.0, 0.0)

    # crotch: highest z where left/right leg points exist and the centre band is empty
    crotch = None
    for f in _np.arange(0.30, 0.60, 0.002):
        z = zmin + H * float(f)
        xs = co[abs(co[:, 2] - z) <= slab * 0.8][:, 0]
        if len(xs) < 4:
            continue
        if (xs < -0.006).any() and (xs > 0.006).any() and not (abs(xs) <= 0.006).any():
            crotch = float(z)

    return {
        "height_cm": round(H * 100.0, 1),
        "bust_cm": round(bust * 100.0, 1),
        "waist_cm": round(waist * 100.0, 1),
        "hip_cm": round(hip * 100.0, 1),
        "inseam_cm": round((crotch - zmin) * 100.0, 1) if crotch is not None else None,
        "bust_z": round(bz, 3),
        "waist_z": round(wz, 3),
        "hip_z": round(hz, 3),
        "scale": [round(float(s), 4) for s in obj.scale],
    }


# --------------------------------------------------------------------------- write side

def new_character(char="Vitruvian", preset=None, morphs=True, expressions=False, use_sk=True, name=None):
    """Create a CharMorph character in the current scene (uses the add-on's own import op)."""
    if char not in charlib.library.chars:
        raise AgentError("Unknown character %r. Available: %s" % (char, sorted(charlib.library.chars)))
    ui = _ui()
    ui.base_model = char
    ui.use_sk = bool(use_sk)
    ui.import_morphs = bool(morphs)
    ui.import_expressions = bool(expressions)

    res = bpy.ops.charmorph.import_char()
    if "FINISHED" not in res:
        raise AgentError("import_char returned %s (see console for the add-on report)" % (res,))

    obj = _morpher().core.obj
    if name:
        obj.name = name

    applied = None
    if preset:
        applied = apply_preset(preset)

    out = {"created": obj.name, "char": char, "preset": applied}
    out.update({"verts": len(obj.data.vertices)})
    return out


def apply_preset(name, mix=False):
    m = _morpher()
    presets = m.get_presets()
    if name not in presets:
        raise AgentError("Unknown preset %r. Available: %s" % (name, sorted(presets.keys())))
    m.apply_morph_data(presets[name], bool(mix))
    return {"preset": name, "version": m.version}


def set_controls(values, clamp=True):
    """Batch-set L2 morph values. One mesh update for the whole batch."""
    if not isinstance(values, dict) or not values:
        raise AgentError("values must be a non-empty {name: value} dict")
    m = _morpher()
    core = m.core
    if not core.has_morphs():
        raise AgentError("This character has no morph shape keys. Recreate it with morphs=True.")
    _check_control_names(core, values)

    res = {}
    bounds = {x.name: (float(x.min), float(x.max)) for x in core.morphs_l2 if x.name}
    for name, value in values.items():
        v = float(value)
        if clamp and name in bounds:
            lo, hi = bounds[name]
            v = max(lo, min(hi, v))
        core.prop_set(name, v)
        res[name] = round(float(core.prop_get(name)), 5)
    m.version += 1
    m.update()
    return {"set": res, "version": m.version}


def reset_controls(names=None):
    m = _morpher()
    core = m.core
    live = [x.name for x in core.morphs_l2 if x.name]
    if names is None:
        names = live
    else:
        _check_control_names(core, {k: 0 for k in names})
    for name in names:
        core.prop_set(name, 0.0)
    m.version += 1
    m.update()
    return {"reset": len(names), "version": m.version}


def set_skin(values):
    """Set material-node output values (the add-on's material slider surface)."""
    if not isinstance(values, dict) or not values:
        raise AgentError("values must be a non-empty {name: value} dict")
    m = _morpher()
    props = m.materials.props
    if not props:
        raise AgentError("No material slider outputs found on the active character (materials not loaded?)")
    unknown = [k for k in values if k not in props]
    if unknown:
        raise AgentError("Unknown material control(s): %s. Nearest: %s" % (
            unknown, {k: difflib.get_close_matches(k, list(props), n=5, cutoff=0.45) for k in unknown}))
    m.materials.apply(values)
    return {"set": list(values.keys())}


def reload_library():
    """Re-read the CharMorph data dir (character list, hair_colors.yaml, aliases)."""
    charlib.library.load()
    return {"characters": len(charlib.library.chars),
            "hair_colors": sorted(charlib.library.hair_colors.keys())}


def set_particle_hair(show=True, names=None):
    """Show/hide the character's particle-system hair modifiers (e.g. EyeBrow, Eyelashes)."""
    obj = _obj()
    out = {}
    for m in obj.modifiers:
        if m.type == "PARTICLE_SYSTEM" and (names is None or m.name in names):
            m.show_render = bool(show)
            m.show_viewport = bool(show)
            out[m.name] = bool(show)
    return out


def remove_hair():
    """Remove the active character's CharMorph hair curve objects (before a style swap)."""
    obj = _obj()
    removed = []
    for o in list(bpy.data.objects):
        if o is obj:
            continue
        if o.get("charmorph_hairstyle") is not None or o.name.startswith(obj.name + "_hair_"):
            removed.append(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
    return {"removed": removed}


def apply_look(look):
    """Apply a whole character look dict in one call (see looks/*.json).

    Keys: char, preset, controls (L2 dict), scale (float), skin (material dict),
    hair {"style":.., "color":..}.  Missing keys are left untouched.
    """
    if not isinstance(look, dict) or not look:
        raise AgentError("look must be a non-empty dict")
    out = {}
    if look.get("char") or look.get("preset"):
        r = new_character(char=look.get("char", "Vitruvian"), preset=look.get("preset"), morphs=True)
        out["character"] = look.get("char", "Vitruvian")
    if look.get("controls"):
        r = set_controls(values={k: float(v) for k, v in look["controls"].items()})
        out["controls"] = len(look["controls"])
    if look.get("scale"):
        r = set_scale(s=float(look["scale"]))
        out["height_cm"] = r.get("height_cm")
    if look.get("skin"):
        r = set_skin(values=look["skin"])
        out["skin"] = len(look["skin"])
    hair = look.get("hair")
    if hair:
        remove_hair()
        r = set_hair(style=hair["style"], color=hair.get("color"))
        out["hair"] = hair["style"]
    return out


def set_hair(style, color=None):
    """Create/assign a hairstyle on the active character (curve or particle, per the pack)."""
    c = _char()
    m = _morpher()
    ui = _ui()
    valid = ["default"] + list(c.hairstyles)
    if style not in valid:
        raise AgentError("Unknown hairstyle %r. Available: %s" % (style, valid))
    bpy.context.view_layer.objects.active = m.core.obj
    ui.hair_style = style
    if color is not None:
        ui.hair_color = color
    res = bpy.ops.charmorph.hair_create()
    if "FINISHED" not in res:
        raise AgentError("hair_create returned %s (see console; a previous hair may exist)" % (res,))
    created = [ch.name for ch in m.core.obj.children if ch.type == "CURVES"]
    psys = [ps.name for ps in m.core.obj.particle_systems]
    return {"style": style, "hair_objects": created, "particle_systems": psys}


def scale_hair_radius(factor=1.0, match=None):
    """Scale the per-point radius of curve hair objects (e.g. thin the curve eyebrows)."""
    import numpy as _np
    obj = _obj()
    out = {}
    for ch in obj.children:
        if ch.type != "CURVES":
            continue
        if match and match not in ch.name:
            continue
        cur = ch.data
        n = len(cur.points)
        radii = _np.empty(n, dtype=_np.float32)
        cur.points.foreach_get("radius", radii)
        cur.points.foreach_set("radius", radii * float(factor))
        cur.update_tag()
        n_mod = 0
        for mod in ch.modifiers:
            if mod.type == "NODES" and mod.node_group is not None:
                for item in mod.node_group.interface.items_tree:
                    if (item.item_type == "SOCKET" and item.in_out == "INPUT"
                            and item.name == "Radius"):
                        try:
                            key = item.identifier
                            if key in mod.keys():
                                mod[key] = float(mod[key]) * float(factor)
                                n_mod += 1
                        except Exception:
                            pass
        out[ch.name] = {"mean_radius": round(float(radii.mean()) * float(factor), 6),
                        "mod_radius_scaled": n_mod}
    return out


def _hair_asset_groups(names):
    import os
    missing = [n for n in names if n not in bpy.data.node_groups]
    if missing:
        path = os.path.join(bpy.utils.system_resource("DATAFILES"), "assets", "nodes",
                            "procedural_hair_node_assets.blend")
        with bpy.data.libraries.load(path) as (df, dt):
            dt.node_groups = [n for n in missing if n in df.node_groups]
    return [bpy.data.node_groups.get(n) for n in names]


def hair_roots_from(style="Back1"):
    """Root positions (char local space) of a fitted CharMorph curve hairstyle object."""
    import numpy as _np
    from mathutils import Vector
    obj = _obj()
    target = None
    for ch in obj.children:
        if ch.type == "CURVES" and ch.name.endswith("_hair_" + style):
            target = ch
            break
    if target is None:
        raise AgentError("no curve hair object for style %r (call set_hair first)" % style)
    d = target.data
    mw_inv = obj.matrix_world.inverted()
    hmw = target.matrix_world
    out = []
    for c in d.curves:
        p = d.points[c.first_point_index].position
        q = mw_inv @ (hmw @ Vector(p))
        out.append([float(q.x), float(q.y), float(q.z)])
    return out


def hair_mod_info():
    """List child curve objects with their GN modifier groups and exposed input keys."""
    obj = _obj()
    out = {}
    for ch in obj.children:
        if ch.type != "CURVES":
            continue
        mods = []
        for m in ch.modifiers:
            ng = getattr(m, "node_group", None)
            keys = [k for k in m.keys() if k not in ("_RNA_UI",)] if m.type == "NODES" else []
            mods.append({"name": m.name, "group": ng.name if ng else None, "inputs": keys[:10]})
        out[ch.name] = mods
    return out


def make_hair_clumps(n_front=15, n_strands=6, radius_mid=0.006, radius_root=0.004,
                     radius_tie=0.006, seg=10, name="cm_clumps", tail_len=0.0, seed=7,
                     a0_front=6.0, a0_side=2.0, steps_front=44, bun_radius=0.034, n_side=8,
                     use_hairline_bins=False):
    """Clump-as-primitive blockout: each spine becomes a bundle of spindle ('ice-cream') strands.

    Strands: offset around the spine, tapered r(t) = r_spine * (0.25 + 0.75*sin(pi*t)^0.8),
    per-clump random colour in the colour attribute 'cm_clump_col' (preview material
    cm_clump_preview reads it, so every clump is distinguishable).
    """
    import numpy as _np
    import random
    from mathutils import Vector

    rng = random.Random(seed)
    obj = _obj()
    for nm in (name, name + "_curves", name + "_mesh", name + "_guides", "cm_blockout_curves", "cm_blockout_mesh", "cm_guides"):
        o = bpy.data.objects.get(nm)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)

    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    nv = len(me.vertices)
    co = _np.empty(nv * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    nrm = _np.array([v.normal[:] for v in me.vertices])
    eidx = _np.empty(len(me.edges) * 2, dtype=_np.int32)
    me.edges.foreach_get("vertices", eidx)
    eidx = eidx.reshape(-1, 2)
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    cx = float(top[:, 0].mean())
    cy = float(top[:, 1].mean())
    C = Vector((cx, cy, zmax - 0.095))

    def ray_len(d):
        d = Vector(d).normalized()
        # cast inward from outside so the outermost surface (scalp) is hit, never the ear from inside
        res, loc, nrm_, idx = obj.ray_cast(C + d * 0.30, -d)
        if not res:
            return None
        return (Vector(loc) - C).length

    rb = ray_len((0.0, 1.0, -0.05))
    back = Vector((cx, cy, zmax - 0.095)) + Vector((0.0, 1.0, -0.05)).normalized() * rb
    T = _np.array([cx, back.y + 0.016, zmax - 0.150])
    _dT = T - _np.array([cx, cy, C.z])
    alT = float(_np.degrees(_np.arcsin(_dT[2] / (float(_np.linalg.norm(_dT)) + 1e-9))))
    theta_T = float(_np.degrees(_np.arctan2(_dT[0], -_dT[1])))
    # hairline boundary from mesh normals: boundary vertices of the scalp mask (normal up)
    _hd = _np.linalg.norm(co - _np.array([cx, cy, C.z]), axis=1)
    _ov = _np.einsum("ij,ij->i", nrm, (co - _np.array([cx, cy, C.z])) / (_hd[:, None] + 1e-12))
    mask = (nrm[:, 2] > 0.22) & (co[:, 2] > zmax - 0.16)
    lab = _np.where(mask, _np.arange(nv, dtype=_np.int64), -1)
    _ea = eidx[mask[eidx[:, 0]] & mask[eidx[:, 1]]]
    for _ in range(400):
        if len(_ea) == 0:
            break
        m1 = _np.minimum(lab[_ea[:, 0]], lab[_ea[:, 1]])
        changed = (m1 != lab[_ea[:, 0]]) | (m1 != lab[_ea[:, 1]])
        if not changed.any():
            break
        lab[_ea[:, 0]] = _np.minimum(lab[_ea[:, 0]], m1)
        lab[_ea[:, 1]] = _np.minimum(lab[_ea[:, 1]], m1)
    _u, _c = _np.unique(lab[mask], return_counts=True)
    tid = int(_u[_np.argmax(_c)])
    comp = mask & (lab == tid)
    cross_e = comp[eidx[:, 0]] != comp[eidx[:, 1]]
    bverts = _np.unique(eidx[cross_e].reshape(-1))
    a0_bins = {}
    for vi in bverts:
        p = co[vi]
        th = _np.degrees(_np.arctan2(p[0] - cx, -(p[1] - cy)))
        rv = p - _np.array([cx, cy, C.z])
        al = _np.degrees(_np.arcsin(rv[2] / (float(_np.linalg.norm(rv)) + 1e-9)))
        b = int(_np.floor((th + 180.0) / 10.0))
        if b not in a0_bins or al < a0_bins[b]:
            a0_bins[b] = float(al)

    def sph(th, al):
        th = _np.radians(th); al = _np.radians(al)
        return _np.array([_np.sin(th) * _np.cos(al), -_np.cos(th) * _np.cos(al), _np.sin(al)])

    def arc(theta, a0, a1, steps=9):
        """Great-circle comb: every strand travels along the scalp surface from its root
        (theta, a0) to the bun direction (_dT), like hair combed back. No fixed crown pole,
        no azimuth hold at the front. Lift only where the strand is on the front/top."""
        pts, rr = [], []
        v0 = sph(theta, a0)
        v1 = _np.asarray(_dT, dtype=_np.float64)
        v1 = v1 / (float(_np.linalg.norm(v1)) + 1e-12)
        cosw = float(_np.clip(_np.dot(v0, v1), -1.0, 1.0))
        omega = float(_np.arccos(cosw))
        for i in range(steps):
            t = i / (steps - 1)
            if omega < 1e-4:
                v = v0
            else:
                v = (float(_np.sin((1.0 - t) * omega)) * v0 + float(_np.sin(t * omega)) * v1) / float(_np.sin(omega))
            v = v / (float(_np.linalg.norm(v)) + 1e-12)
            # part swirl: near-centre strands sweep sideways while passing over the crown (centre part
            # opens left and right instead of a radial fan of spikes at the vertex)
            if abs(theta) < 30.0:
                _sg = 1.0 if theta >= 0 else -1.0
                _amp = 24.0 if abs(theta) >= 4.0 else -14.0  # centre pair crosses the part to close the crown cleft
                _sw = _np.radians(_amp) * float(_np.sin(_np.pi * t)) * max(0.0, 1.0 - abs(theta) / 30.0) * _sg
                _c, _s = float(_np.cos(_sw)), float(_np.sin(_sw))
                v = _np.array([v[0] * _c - v[1] * _s, v[0] * _s + v[1] * _c, v[2]])
            th_i = float(_np.degrees(_np.arctan2(v[0], -v[1])))
            r = ray_len(v)
            if r is None:
                continue
            rad = radius_root + (radius_mid - radius_root) * float(_np.sin(_np.pi * min(t * 1.2, 1.0))) \
                if t < 0.8 else radius_mid + (radius_tie - radius_mid) * (t - 0.8) / 0.2
            lf = max(0.0, float(_np.cos(_np.radians(th_i)))) * max(0.0, float(v[2]))
            lift = 0.0045 * lf * (float(_np.sin(_np.pi * t)) ** 0.9)
            pts.append(_np.array([cx, cy, C.z]) + v * (r + rad * 0.85 + lift))
            rr.append(rad)
        return pts, rr

    def ear_arc(th, steps=48):
        """Side clump: root in front of/below the ear, vertically up and over the ear rim, down behind it, back to T."""
        s = 1.0 if th >= 0 else -1.0
        off = 0.0 if abs(th) < 90.0 else 5.0
        kt = [0.0, 0.18, 0.34, 0.46, 0.58, 0.70, 0.86, 1.0]
        ka = [30.0, 33.0, 30.0, 16.0, 6.0, -8.0, -18.0, alT + 6.0]
        kth = [78.0 + off, 82.0 + off, 86.0 + off, 90.0 + off, 94.0 + off, 100.0 + off, 132.0 + off, 180.0]
        pts, rr = [], []
        for i in range(steps):
            t = i / (steps - 1)
            ang = float(_np.interp(t, kt, ka))
            thz = s * float(_np.interp(t, kt, kth))
            r = ray_len(sph(thz, ang))
            if r is None:
                continue
            rad = radius_root + (radius_mid - radius_root) * float(_np.sin(_np.pi * min(t * 1.2, 1.0))) \
                if t < 0.8 else radius_mid + (radius_tie - radius_mid) * (t - 0.8) / 0.2
            pts.append(_np.array([cx, cy, C.z]) + sph(thz, ang) * (r + rad * 0.85))
            rr.append(rad)
        return pts, rr

    def finish(p, rr, k):
        p.append(T.copy()); rr.append(radius_tie)
        if tail_len > 0:
            for j in (1, 2, 3):
                p.append(T + _np.array([0.0, 0.010 * j, -tail_len * j / 3.0]))
                rr.append(radius_tie * (1 - 0.25 * j / 3.0))
        else:
            for j in (1, 2, 3):
                a = 2 * _np.pi * (k / 5.0) + j * 2.1
                p.append(T + bun_radius * _np.array([_np.cos(a), 0.35 + 0.25 * j, _np.sin(a)]))
                rr.append(radius_tie * 0.9)
        return p, rr

    spines = []
    for k in range(n_front):
        th = -80.0 + 160.0 * k / max(n_front - 1, 1)
        if abs(th) < 1.0:
            th = 1.6 if th >= 0 else -1.6
        # hairline contour: peak at the centre part, curving down toward the temples, small jitter
        a0k = a0_front + 6.0 - 16.0 * (abs(th) / 80.0) ** 1.3 + rng.uniform(-1.2, 1.2)
        p, rr = arc(th, a0k, 122.0, steps=steps_front)
        if p:
            spines.append(finish(p, rr, k))
    for sgn in (1.0, -1.0):
        for j in range(n_side):
            th = sgn * (74.0 + 40.0 * j / max(n_side - 1, 1))
            a0s = 32.0 - 20.0 * j / max(n_side - 1, 1)
            p, rr = arc(th, a0s, 122.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, j))
    # crown meridians: fill the wedge between the front fan (|az|<=80) and the side ear arcs
    for sgn in (1.0, -1.0):
        for j, thc in enumerate((84.0, 92.0, 100.0, 108.0, 116.0, 124.0, 132.0)):
            for a0c in (18.0, 34.0, 50.0, 66.0):
                p, rr = arc(sgn * thc, a0c, 122.0, steps=steps_front)
                if p:
                    spines.append(finish(p, rr, j))
    # bridge guides: radial-start in the side/behind-ear band measured bare by hair_coverage_probe
    for sgn in (1.0, -1.0):
        for j, (thb, e0b) in enumerate(((86.0, 12.0), (104.0, 12.0), (112.0, 13.0), (122.0, 13.0), (132.0, 12.0))):
            p, rr = arc(sgn * thb, e0b, 122.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, j))
    # ear-top crescent fillers: short guides rooted just above the ear top (az 92-100, el 12-13)
    for sgn in (1.0, -1.0):
        for j, (thb, e0b) in enumerate(((88.0, 12.0), (90.0, 12.0), (92.0, 12.0), (94.0, 12.0), (96.0, 13.0), (98.0, 12.0), (100.0, 12.0))):
            p, rr = arc(sgn * thb, e0b, 122.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, j))
    # temple transition: bridge front hairline (el 34) down to the side roots (el 12) at az 72-80
    for sgn in (1.0, -1.0):
        for j, (thb, e0b) in enumerate(((72.0, 26.0), (76.0, 22.0), (80.0, 18.0))):
            p, rr = arc(sgn * thb, e0b, 122.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, j))
    # temple roots: raised above the ear (el 15-22) so they sweep back instead of puffing out sideways
    for sgn in (1.0, -1.0):
        for j, (thb, e0b) in enumerate(((68.0, 22.0), (73.0, 18.0), (78.0, 15.0))):
            p, rr = arc(sgn * thb, e0b, 122.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, j))
    # low-band fillers: behind the ear only. No roots at ear or sideburn level in front of the ear:
    # those vertical strands rooted at el 0.5-2 were the temple curtain over the ear root.
    for sgn in (1.0, -1.0):
        for j, (thb, e0b) in enumerate(((112.0, 6.0), (118.0, 6.0), (124.0, 6.0))):
            p, rr = arc(sgn * thb, e0b, 122.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, j))
    # back hemisphere: rear hairline roots sweeping up over the occiput to T
    # back hemisphere: rows of roots from nape hairline up the occiput so the great-circle comb
    # covers the whole back of the skull down to the bun (was a bare upper-back gap with one row)
    for el0 in (4.0, 18.0, 32.0, 46.0, 60.0):
        _row = [112.0 + 68.0 * j / 14.0 for j in range(15)]
        _row = _row + [-x for x in _row[:-1]]
        for k, th in enumerate(_row):
            p, rr = arc(th, el0, 112.0, steps=steps_front)
            if p:
                spines.append(finish(p, rr, k))
    # face-frame S-tendril each side: temple root, falls in front of the ear along the cheek in an S
    for sgn in (1.0, -1.0):
        p_t, rr_t = [], []
        for i in range(18):
            t = i / 17.0
            el = 14.0 - 46.0 * t
            az_w = sgn * (64.0 + 5.0 * float(_np.sin(2 * _np.pi * 1.25 * t)))
            v = sph(az_w, el)
            r = ray_len(v)
            if r is None:
                continue
            off = 0.002 + 0.002 * float(_np.sin(_np.pi * min(t * 1.6, 1.0)))
            p_t.append(_np.array([cx, cy, C.z]) + v * (r + off))
            rr_t.append(radius_mid * 0.08)  # PASS-30: tendril guide thinned (was 0.35) so copy spread is a wisp, not a slab
        if p_t:
            spines.append((p_t, rr_t))
    # nape loops: small S-curls behind the ear and under the bun
    for sgn in (1.0, -1.0):
        for j, (az0, el0, dl) in enumerate(((138.0, -14.0, 10.0), (152.0, -20.0, 12.0))):
            p_n, rr_n = [], []
            for i in range(14):
                t = i / 13.0
                el = el0 - 26.0 * t
                az_w = sgn * (az0 + dl * float(_np.sin(2 * _np.pi * 1.1 * t)))
                v = sph(az_w, el)
                r = ray_len(v)
                if r is None:
                    continue
                off = 0.002 + 0.003 * float(_np.sin(_np.pi * t))
                p_n.append(_np.array([cx, cy, C.z]) + v * (r + off))
                rr_n.append(radius_mid * 0.55)
            if p_n:
                spines.append((p_n, rr_n))
    # bun: soft coiled ring around T (3 wraps at decreasing radius) plus centre fill
    for c in range(3):
        p_b, rr_b = [], []
        rad_c = bun_radius * (0.78 - 0.12 * c)
        yoff = -0.010 + 0.012 * c
        for i in range(36):
            a = 2 * _np.pi * 2.2 * i / 35.0
            p_b.append(T + _np.array([rad_c * _np.cos(a), yoff + 0.004 * _np.sin(a * 1.5), rad_c * _np.sin(a)]))
            rr_b.append(0.012)
        spines.append((p_b, rr_b))
    for c in range(8):
        a0 = 2 * _np.pi * c / 8
        p_b, rr_b = [], []
        for i in range(14):
            t = i / 13.0
            ang = a0 + 0.9 * t
            rad_c = bun_radius * (0.62 * float(_np.sin(_np.pi * t)) + 0.10)
            yoff = -0.006 + (bun_radius * 0.95) * (float(_np.sin(_np.pi * t)) ** 0.8)
            p_b.append(T + _np.array([rad_c * _np.cos(ang), yoff, rad_c * _np.sin(ang)]))
            rr_b.append(0.011)
        spines.append((p_b, rr_b))
    # bun plug: 6 spiral clumps around the bun axis filling the outer centre face of the bun
    for c in range(10):
        a0 = 2 * _np.pi * c / 10
        p_c, rr_c = [], []
        for i in range(14):
            t = i / 13.0
            ang = a0 + 2 * _np.pi * t
            rad_c = bun_radius * 0.42 * (1.0 - 0.45 * t)
            yoff = 0.004 + bun_radius * 0.90 * t
            p_c.append(T + _np.array([rad_c * _np.cos(ang), yoff, rad_c * _np.sin(ang)]))
            rr_c.append(0.014)
        spines.append((p_c, rr_c))

    # guide hairs: one Hair Curve per clump spine (Bezier-ready control points + radius)
    gcur = bpy.data.hair_curves.new(name + "_guides")
    gcur.add_curves([len(p) for p, r in spines])
    _pos = _np.concatenate([_np.asarray(p, dtype=_np.float64) for p, r in spines]).astype(_np.float32)
    _rad = _np.concatenate([_np.asarray(r, dtype=_np.float64) for p, r in spines]).astype(_np.float32)
    gcur.points.foreach_set("position", _pos.reshape(-1))
    gcur.points.foreach_set("radius", _rad)
    gob = bpy.data.objects.new(name + "_guides", gcur)
    obj.users_collection[0].objects.link(gob)
    gob.parent = obj

    def frame(t):
        t = t / (float(_np.linalg.norm(t)) + 1e-12)
        up = _np.array([0.0, 0.0, 1.0]) if abs(t[2]) < 0.9 else _np.array([1.0, 0.0, 0.0])
        b = _np.cross(t, up); b /= (float(_np.linalg.norm(b)) + 1e-12)
        return _np.cross(b, t), b

    verts, faces, cols = [], [], []
    for sp, sr in spines:
        ns = len(sp)
        hue = (rng.random(), rng.random(), rng.random())
        for j in range(n_strands):
            v = rng.uniform(0.55, 1.0)
            base_col = (hue[0] * v, hue[1] * v, hue[2] * v, 1.0)
            phi = 2 * _np.pi * j / n_strands + rng.uniform(-0.35, 0.35)
            gap = rng.uniform(0.35, 0.75)
            taper = rng.uniform(0.75, 1.0)
            base = len(verts)
            pb = None
            for i in range(ns):
                a = _np.array(sp[max(i - 1, 0)]); b = _np.array(sp[min(i + 1, ns - 1)])
                t0 = b - a
                t0 = t0 / (float(_np.linalg.norm(t0)) + 1e-12)
                if pb is None:
                    up0 = _np.array([0.0, 0.0, 1.0]) if abs(t0[2]) < 0.9 else _np.array([1.0, 0.0, 0.0])
                    pb = _np.cross(t0, up0)
                else:
                    pb = pb - t0 * float(_np.dot(pb, t0))
                pb = pb / (float(_np.linalg.norm(pb)) + 1e-12)
                bv = pb
                n = _np.cross(bv, t0)
                tt = i / (ns - 1)
                shape = 0.25 + 0.75 * float(_np.sin(_np.pi * tt) ** 0.8) if tt < 0.85 else 0.25 - 0.1 * (tt - 0.85) / 0.15
                off = (sr[i] * gap) * (_np.cos(phi + 0.6 * tt) * n + _np.sin(phi + 0.6 * tt) * bv)
                p = _np.array(sp[i]) + off
                r = max(float(sr[i]) * shape * taper * (0.85 if j else 1.0), 0.0015)
                for k in range(seg):
                    ang = 2 * _np.pi * k / seg
                    verts.append(p + r * (_np.cos(ang) * n + _np.sin(ang) * bv))
                    cols.append(base_col)
            for i in range(ns - 1):
                for k in range(seg):
                    k2 = (k + 1) % seg
                    faces.append((base + i * seg + k, base + i * seg + k2,
                                  base + (i + 1) * seg + k2, base + (i + 1) * seg + k))
            faces.append(tuple(base + k for k in range(seg)))
            faces.append(tuple(base + (ns - 1) * seg + k for k in reversed(range(seg))))

    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for v in verts], [], faces)
    m.update()
    ca = m.color_attributes.new("cm_clump_col", "FLOAT_COLOR", "POINT")
    flat = _np.array(cols, dtype=_np.float32).reshape(-1)
    ca.data.foreach_set("color", flat)
    ob = bpy.data.objects.new(name, m)
    obj.users_collection[0].objects.link(ob)
    ob.parent = obj

    mat = bpy.data.materials.get("cm_clump_preview")
    if mat is None:
        mat = bpy.data.materials.new("cm_clump_preview")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        att = nt.nodes.new("ShaderNodeAttribute")
        att.attribute_name = "cm_clump_col"
        nt.links.new(att.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.55
    m.materials.append(mat)
    return {"clumps": len(spines), "strands_per_clump": n_strands,
            "verts": len(verts), "faces": len(faces), "guides": len(spines), "guide_points": len(gcur.points),
            "hairline_boundary_verts": int(len(bverts)), "hairline_bins": len(a0_bins),
            "a0_range_deg": [round(min(a0_bins.values()), 1), round(max(a0_bins.values()), 1)] if a0_bins else None}


def make_hair_blockout(n_front=9, radius_root=0.012, radius_mid=0.028, radius_tie=0.018,
                       voxel=0.004, name="cm_blockout", tail_len=0.16):
    """Blockout stage: thick swept-back block curves (variable radius) fused to one SDF-like mesh.

    Curves: front hairline arc -> crown -> occiput tie + hanging tail tube + temple sweeps.
    Points follow the evaluated scalp surface by ray casting from a head centre, offset by
    radius so the tube sits ON the scalp (clearance measured against the skin).
    Fused: Curve to Mesh (round profile, caps) -> voxel Remesh.
    """
    import numpy as _np
    from mathutils import Vector

    obj = _obj()
    old = bpy.data.objects.get(name + "_mesh")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    oldc = bpy.data.objects.get(name + "_curves")
    if oldc:
        bpy.data.objects.remove(oldc, do_unlink=True)
    oldg = bpy.data.objects.get("cm_guides")
    if oldg:
        bpy.data.objects.remove(oldg, do_unlink=True)

    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    nv = len(me.vertices)
    co = _np.empty(nv * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    cx = float(top[:, 0].mean())
    cy = float(top[:, 1].mean())
    C = Vector((cx, cy, zmax - 0.095))

    def ray_len(d):
        d = Vector(d).normalized()
        res, loc, nrm, idx = obj.ray_cast(C, d)
        if not res:
            return None, None
        return (Vector(loc) - C).length, Vector(loc)

    # tie point behind the head
    r_back, back_loc = ray_len((0.0, 1.0, -0.05))
    T = _np.array([cx, back_loc.y + 0.016, zmax - 0.150])

    def sph(theta_deg, alpha_deg):
        th = _np.radians(theta_deg)
        al = _np.radians(alpha_deg)
        return _np.array([_np.sin(th) * _np.cos(al), -_np.cos(th) * _np.cos(al), _np.sin(al)])

    def arc(theta, a0, a1, steps=9):
        pts, rads = [], []
        for i in range(steps):
            t = i / (steps - 1)
            d = sph(theta, a0 + (a1 - a0) * t)
            r, loc = ray_len(d)
            if r is None:
                continue
            rad = radius_root + (radius_mid - radius_root) * _np.sin(_np.pi * min(t * 1.2, 1.0)) \
                if t < 0.8 else radius_mid + (radius_tie - radius_mid) * (t - 0.8) / 0.2
            off = r + rad * 0.85
            pts.append(_np.array([cx, cy, C.z]) + d * off)
            rads.append(rad)
        return pts, rads

    curves, radii = [], []
    # front-to-back sweeps over the crown: start above the forehead hairline, end toward occiput
    for k in range(n_front):
        th = -68.0 + 136.0 * k / max(n_front - 1, 1)
        p, rr = arc(th, 34.0, 120.0, steps=9)
        # append toward the tie and tail
        if p:
            p.append(T.copy()); rr.append(radius_tie)
            for j in (1, 2, 3):
                p.append(T + _np.array([0.0, 0.010 * j, -tail_len * j / 3.0])); rr.append(radius_tie * (1 - 0.25 * j / 3.0))
            curves.append(p); radii.append(rr)
    # temple sweeps
    for th in (-84.0, 84.0):
        p, rr = arc(th, 8.0, 110.0, steps=8)
        if p:
            p.append(T.copy()); rr.append(radius_tie)
            for j in (1, 2, 3):
                p.append(T + _np.array([0.0, 0.010 * j, -tail_len * j / 3.0])); rr.append(radius_tie)
            curves.append(p); radii.append(rr)

    # clearance check and push out if a centre is below the skin
    min_clear = 1.0
    for p, rr in zip(curves, radii):
        for i, pt in enumerate(p):
            res, loc, nrm, idx = obj.closest_point_on_mesh(Vector(pt))
            if res:
                d = (Vector(pt) - loc).length
                clr = d - rr[i]
                if clr < min_clear:
                    min_clear = clr
                if d < rr[i] + 0.002:
                    outdir = (Vector(pt) - loc)
                    outdir = outdir.normalized() if outdir.length > 1e-6 else Vector(nrm)
                    p[i] = _np.array(Vector(loc) + outdir * (rr[i] + 0.003))
    # enforce equal point counts (pad with last)
    m = max(len(p) for p in curves)
    for p, rr in zip(curves, radii):
        while len(p) < m:
            p.append(p[-1].copy()); rr.append(rr[-1])

    cur = bpy.data.hair_curves.new(name + "_curves")
    cur.add_curves([len(p) for p in curves])
    cur.points.foreach_set("position", _np.array(curves, dtype=_np.float32).reshape(-1))
    cur.points.foreach_set("radius", _np.array(radii, dtype=_np.float32).reshape(-1))
    cobj = bpy.data.objects.new(name + "_curves", cur)
    obj.users_collection[0].objects.link(cobj)
    cobj.parent = obj

    # swept round tubes as a plain mesh (numpy) — fused later by voxel remesh
    def frame(t):
        t = t / (float(_np.linalg.norm(t)) + 1e-12)
        up = _np.array([0.0, 0.0, 1.0]) if abs(t[2]) < 0.9 else _np.array([1.0, 0.0, 0.0])
        b = _np.cross(t, up); b /= (float(_np.linalg.norm(b)) + 1e-12)
        n = _np.cross(b, t)
        return n, b

    seg = 8
    tverts, tfaces = [], []
    for pts, rr in zip(curves, radii):
        base = len(tverts)
        npt = len(pts)
        for i in range(npt):
            a = _np.array(pts[max(i - 1, 0)], dtype=_np.float64)
            b = _np.array(pts[min(i + 1, npt - 1)], dtype=_np.float64)
            t = b - a
            if float(_np.linalg.norm(t)) < 1e-9:
                t = _np.array([0.0, 1.0, 0.0]) if i + 1 < npt else _np.array([0.0, 0.0, -1.0])
            n, bv = frame(t)
            p = _np.array(pts[i], dtype=_np.float64)
            for k in range(seg):
                ang = 2 * _np.pi * k / seg
                tverts.append(p + float(rr[i]) * (_np.cos(ang) * n + _np.sin(ang) * bv))
        for i in range(npt - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                tfaces.append((base + i * seg + k, base + i * seg + k2,
                               base + (i + 1) * seg + k2, base + (i + 1) * seg + k))
        tfaces.append(tuple(base + k for k in range(seg)))
        tfaces.append(tuple(base + (npt - 1) * seg + k for k in reversed(range(seg))))
    tm = bpy.data.meshes.new(name + "_tubes")
    tm.from_pydata([tuple(v) for v in tverts], [], tfaces)
    tm.update()
    mobj = bpy.data.objects.new(name + "_mesh", tm)
    obj.users_collection[0].objects.link(mobj)
    mobj.parent = obj
    mat = None
    for m0 in bpy.data.materials:
        if m0.name.startswith("hair_"):
            mat = m0
            break
    if mat:
        mobj.data.materials.append(mat)
    rm = mobj.modifiers.new("SDF_fuse", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = float(voxel)
    rm.use_smooth_shade = True
    dg = bpy.context.evaluated_depsgraph_get()
    evm = mobj.evaluated_get(dg)
    mm = evm.to_mesh()
    faces = len(mm.polygons)
    verts = len(mm.vertices)
    evm.to_mesh_clear()
    return {"curves": len(curves), "points": m, "min_clearance_mm": round(min_clear * 1000, 1),
            "voxel_mesh_verts": verts, "voxel_mesh_faces": faces, "tie": [round(float(v), 3) for v in T]}


def make_guide_hair(n_guides=48, density=30000.0, radius=0.00012, tail=0.13, clump=0.4,
                    name="cm_guides", roots=None):
    """Curve hairstyle from ~n_guides authored guide curves swept to a low back tie + tail.

    Geometry Nodes stack (Blender's bundled hair assets): Set Attachment Surface ->
    Redistribute Curve Points -> Interpolate Hair Curves (children, Density) -> Clump ->
    Set Hair Curve Profile -> Set Material.
    """
    import numpy as _np
    from mathutils import Vector

    obj = _obj()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    no = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("normal", no)
    no = no.reshape(-1, 3)
    ev.to_mesh_clear()

    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    cx = float(top[:, 0].mean())
    cy = float(top[:, 1].mean())
    back = co[(co[:, 2] > zmax - 0.21) & (co[:, 2] < zmax - 0.09)
              & (_np.abs(co[:, 0] - cx) < 0.085)]
    ty = (float(back[:, 1].max()) if len(back) else cy + 0.10) + 0.012
    T = _np.array([cx, ty, zmax - 0.150])

    if roots:
        root_pts = _np.array(roots, dtype=_np.float64)
        picks = [root_pts[int((i + 0.5) * len(root_pts) / n_guides)] for i in range(n_guides)]
    else:
        m = (co[:, 2] > zmax - 0.185) & (_np.abs(co[:, 0] - cx) < 0.105) & (_np.abs(co[:, 1] - cy) < 0.13)
        m &= (no[:, 2] > 0.05) & ((co[:, 1] > cy - 0.02) | (co[:, 2] > zmax - 0.115))
        cand = co[m]
        if len(cand) < n_guides:
            raise AgentError("not enough scalp vertices: %d" % len(cand))
        th = _np.arctan2(cand[:, 0] - cx, cand[:, 1] - cy)
        order = _np.argsort(th)
        picks = [cand[order[int((i + 0.5) * len(order) / n_guides)]] for i in range(n_guides)]

    def flow_path(r0):
        from mathutils import Vector
        p = Vector([float(v) for v in r0])
        pts = [_np.array(p, dtype=_np.float64)]
        for _ in range(14):
            res, loc, nrm, idx = obj.closest_point_on_mesh(p)
            nv = Vector(nrm).normalized()
            p = Vector(loc) + nv * 0.0025
            to = Vector(T.tolist()) - p
            if to.length < 0.018:
                break
            d = to - nv * to.dot(nv)
            if d.length < 1e-6:
                break
            p = p + d.normalized() * 0.012
            pts.append(_np.array(p, dtype=_np.float64))
        for k in (0.33, 0.66, 1.0):
            pts.append(T + _np.array([0.0, 0.010 * k, -tail * k]))
        target = 18
        while len(pts) < target:
            pts.append(pts[-1].copy())
        return pts[:target]

    paths = [flow_path(r0) for r0 in picks]

    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cur = bpy.data.hair_curves.new(name)
    cur.add_curves([len(p) for p in paths])
    cur.points.foreach_set("position", _np.array(paths, dtype=_np.float32).reshape(-1))
    cur.points.foreach_set("radius", _np.full(len(paths) * len(paths[0]), float(radius),
                                              dtype=_np.float32))
    gobj = bpy.data.objects.new(name, cur)
    obj.users_collection[0].objects.link(gobj)
    gobj.parent = obj

    groups = _hair_asset_groups(["Set Attachment Surface", "Redistribute Curve Points",
                                 "Interpolate Hair Curves", "Clump Hair Curves",
                                 "Set Hair Curve Profile"])
    ng = bpy.data.node_groups.get("CM_GuideHair")
    if ng is None:
        ng = bpy.data.node_groups.new("CM_GuideHair", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi = ng.nodes.new("NodeGroupInput")
        go = ng.nodes.new("NodeGroupOutput")
        n_att = ng.nodes.new("GeometryNodeGroup"); n_att.node_tree = groups[0]
        n_red = ng.nodes.new("GeometryNodeGroup"); n_red.node_tree = groups[1]
        n_int = ng.nodes.new("GeometryNodeGroup"); n_int.node_tree = groups[2]
        n_clu = ng.nodes.new("GeometryNodeGroup"); n_clu.node_tree = groups[3]
        n_pro = ng.nodes.new("GeometryNodeGroup"); n_pro.node_tree = groups[4]
        n_set = ng.nodes.new("GeometryNodeSetMaterial")
        n_att.inputs["Surface Object"].default_value = obj
        n_red.inputs["Factor"].default_value = 1.0
        n_int.inputs["Density"].default_value = float(density)
        n_int.inputs["Resting Surface"].default_value = False
        n_int.inputs["Interpolation Guides"].default_value = 2
        n_int.inputs["Distance to Guides"].default_value = 0.01
        n_clu.inputs["Factor"].default_value = float(clump)
        n_pro.inputs["Radius"].default_value = float(radius)
        n_pro.inputs["Replace Radius"].default_value = True
        mat = None
        for m0 in bpy.data.materials:
            if m0.name.startswith("hair_"):
                mat = m0
                break
        if mat is None:
            from .hair import create_hair_material
            mat = create_hair_material("hair_guides", "Black")
        n_set.inputs["Material"].default_value = mat
        ng.links.new(gi.outputs[0], n_att.inputs[0])
        ng.links.new(n_att.outputs[0], n_red.inputs[0])
        ng.links.new(n_red.outputs[0], n_int.inputs[0])
        ng.links.new(n_int.outputs[0], n_clu.inputs[0])
        ng.links.new(n_clu.outputs[0], n_pro.inputs[0])
        ng.links.new(n_pro.outputs[0], n_set.inputs[0])
        ng.links.new(n_set.outputs[0], go.inputs[0])
    mod = gobj.modifiers.new("CM_GuideHair", "NODES")
    mod.node_group = ng

    dg = bpy.context.evaluated_depsgraph_get()
    evg = gobj.evaluated_get(dg)
    count = len(evg.data.curves) if hasattr(evg.data, "curves") else -1
    return {"object": gobj.name, "guides": n_guides, "curves": int(count),
            "tie": [round(float(v), 3) for v in T]}


def make_children_from_guides(density=30000.0, radius=0.00012, clump=0.4,
                              guide_name="cm_clumps_guides", name="cm_children"):
    """Children hair from the clump guide set: Interpolate Hair Curves -> Clump -> Profile -> Material.

    Houdini analogue: Copy to Points of the profile circle on the guide points, plus the
    width/orient attributes; here Blender's bundled hair node groups do the same job.
    """
    obj = _obj()
    import numpy as _np
    src = bpy.data.objects.get(guide_name)
    if src is None or src.type != "CURVES":
        return {"error": "guide object not found", "guide": guide_name}
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cur = bpy.data.hair_curves.new(name)
    cs = [len(c.points) for c in src.data.curves]
    cur.add_curves(cs)
    n = len(src.data.points)
    pos = _np.empty(n * 3, dtype=_np.float32)
    rad = _np.empty(n, dtype=_np.float32)
    src.data.points.foreach_get("position", pos)
    src.data.points.foreach_get("radius", rad)
    cur.points.foreach_set("position", pos)
    cur.points.foreach_set("radius", rad)
    cobj = bpy.data.objects.new(name, cur)
    obj.users_collection[0].objects.link(cobj)
    cobj.parent = obj
    for hn in ("cm_clumps", "cm_clumps_guides"):
        ho = bpy.data.objects.get(hn)
        if ho is not None:
            ho.hide_render = True
            ho.hide_viewport = True
    groups = _hair_asset_groups(["Set Attachment Surface", "Redistribute Curve Points",
                                 "Interpolate Hair Curves", "Clump Hair Curves",
                                 "Set Hair Curve Profile"])
    ng = bpy.data.node_groups.get("CM_Children_v5")
    if ng is None:
        ng = bpy.data.node_groups.new("CM_Children_v5", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi = ng.nodes.new("NodeGroupInput")
        go = ng.nodes.new("NodeGroupOutput")
        n_att = ng.nodes.new("GeometryNodeGroup"); n_att.node_tree = groups[0]
        n_red = ng.nodes.new("GeometryNodeGroup"); n_red.node_tree = groups[1]
        n_int = ng.nodes.new("GeometryNodeGroup"); n_int.node_tree = groups[2]
        n_clu = ng.nodes.new("GeometryNodeGroup"); n_clu.node_tree = groups[3]
        n_pro = ng.nodes.new("GeometryNodeGroup"); n_pro.node_tree = groups[4]
        n_set = ng.nodes.new("GeometryNodeSetMaterial")
        n_att.inputs["Surface Object"].default_value = obj
        n_red.inputs["Factor"].default_value = 1.0
        n_int.inputs["Density"].default_value = float(density)
        n_int.inputs["Resting Surface"].default_value = False
        n_int.inputs["Interpolation Guides"].default_value = 2
        n_int.inputs["Distance to Guides"].default_value = 0.01
        n_clu.inputs["Factor"].default_value = float(clump)
        n_pro.inputs["Radius"].default_value = float(radius)
        n_pro.inputs["Replace Radius"].default_value = True
        mat = None
        for m0 in bpy.data.materials:
            if m0.name.startswith("hair_"):
                mat = m0
                break
        if mat is None:
            from .hair import create_hair_material
            mat = create_hair_material("hair_children", "Black")
        n_set.inputs["Material"].default_value = mat
        for a, b in ((gi, n_att), (n_att, n_red), (n_red, n_int), (n_int, n_clu),
                     (n_clu, n_pro), (n_pro, n_set), (n_set, go)):
            ng.links.new(a.outputs[0], b.inputs[0])
    mod = cobj.modifiers.new("CM_Children", "NODES")
    mod.node_group = ng
    dg = bpy.context.evaluated_depsgraph_get()
    evg = cobj.evaluated_get(dg)
    count = len(evg.data.curves) if hasattr(evg.data, "curves") else -1
    return {"object": cobj.name, "guide_curves": len(cs), "child_curves": int(count),
            "density": density, "radius": radius, "clump": clump}


def make_hair_copies(k_per_guide=600, seed=11, name="cm_children_py",
                     guide_name="cm_clumps_guides", radius_root=0.00015, radius_tip=0.00005,
                     spread=1.6, twist_deg=60.0, root_hug=0.0, wave_spine=0.0, wave_cycles=1.6,
                     keep_every=1, length_var=0.0, sub_clumps=0, az_keep=None, az_exclude=None,
                     min_clear=0.0022):
    """Guide-copy children (Houdini Copy-to-Points analogue): K copies of each guide spine with
    carried frame offsets, per-copy phi/scale, twist ramp and tip pull to the guide.
    az_keep: root-azimuth whitelist ranges; az_exclude: root-azimuth blacklist ranges (applied after az_keep)."""
    import numpy as _np
    obj = _obj()
    src = bpy.data.objects.get(guide_name)
    if src is None or src.type != "CURVES":
        return {"error": "guide object not found", "guide": guide_name}
    dg = src.data
    cs = [len(c.points) for c in dg.curves]
    npts = len(dg.points)
    pos = _np.empty(npts * 3, dtype=_np.float32)
    rad = _np.empty(npts, dtype=_np.float32)
    dg.points.foreach_get("position", pos)
    dg.points.foreach_get("radius", rad)
    pos = pos.reshape(-1, 3).astype(_np.float64)
    zc = float(pos[:, 2].max())
    tp = pos[pos[:, 2] > zc - 0.05]
    Cest = _np.array([tp[:, 0].mean(), tp[:, 1].mean(), zc - 0.095])
    rng = _np.random.default_rng(seed)
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    out_pts, sizes = [], []
    off = 0
    for gi, ns in enumerate(cs):
        P = pos[off:off + ns]
        rr = rad[off:off + ns].astype(_np.float64)
        off += ns
        if keep_every > 1 and (gi % keep_every):
            continue
        if az_keep:
            _az0 = float(_np.degrees(_np.arctan2(P[0][0] - Cest[0], -(P[0][1] - Cest[1]))))
            if not any(lo <= _az0 <= hi for lo, hi in az_keep):
                continue
        if az_exclude:
            _az1 = float(_np.degrees(_np.arctan2(P[0][0] - Cest[0], -(P[0][1] - Cest[1]))))
            if any(lo <= _az1 <= hi for lo, hi in az_exclude):
                continue
        T = _np.zeros_like(P)
        T[1:-1] = P[2:] - P[:-2]; T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
        T = T / (_np.linalg.norm(T, axis=1, keepdims=True) + 1e-12)
        N = _np.zeros_like(P); B = _np.zeros_like(P)
        b = _np.cross(T[0], _np.array([0.0, 0.0, 1.0]) if abs(T[0][2]) < 0.9 else _np.array([1.0, 0.0, 0.0]))
        b = b / (_np.linalg.norm(b) + 1e-12)
        for i in range(ns):
            if i > 0:
                b = b - T[i] * float(_np.dot(b, T[i]))
                b = b / (_np.linalg.norm(b) + 1e-12)
            B[i] = b
            N[i] = _np.cross(b, T[i])
        t = _np.linspace(0.0, 1.0, ns)
        shape = 0.25 + 0.75 * _np.sin(_np.pi * t) ** 0.8
        if wave_spine > 0:
            phg = rng.uniform(0.0, 1.0)
            P = P + (wave_spine * _np.sin(2 * _np.pi * (wave_cycles * t + phg)))[:, None] * N
        K = int(k_per_guide)
        hug = (rng.random(K) < root_hug).astype(_np.float64)
        if sub_clumps and sub_clumps > 0:
            ci = _np.arange(K) % int(sub_clumps)
            cphi = rng.uniform(0, 2 * _np.pi, size=int(sub_clumps))
            cs = rng.uniform(0.35, 1.0, size=int(sub_clumps))
            phi = (cphi[ci] + rng.normal(0.0, 0.12, size=K))[:, None]
            sc = (cs[ci] * rng.uniform(0.85, 1.0, size=K))[:, None]
        else:
            phi = rng.uniform(0, 2 * _np.pi, size=K)[:, None]
            sc = rng.uniform(0.15, 1.0, size=K)[:, None]
        amp = (rr * spread)[None, :] * shape[None, :] * sc
        ang = phi + (_np.radians(twist_deg) * t)[None, :]
        disp = (amp * _np.cos(ang))[..., None] * N[None, :, :] + (amp * _np.sin(ang))[..., None] * B[None, :, :]
        disp += rng.uniform(-0.0006, 0.0006, size=(K, ns, 3))
        # per-copy waviness so clumps do not fuse into a smooth dome
        wavamp = rng.uniform(0.5, 1.5, size=(K, 1)) * float(min(_np.mean(rr), 0.006))  # PASS-31: waviness capped at guide radius 6mm (thin guides stay thin)
        wavph = rng.uniform(0.0, 1.0, size=(K, 1))
        disp += (wavamp * _np.sin(2 * _np.pi * (1.4 * t[None, :] + wavph)))[..., None] * N[None, :, :]
        pull = (1.0 - 0.6 * t ** 2)[None, :, None]
        Pk = P[None, :, :] + disp * pull
        rel = P - Cest
        ru = rel / (_np.linalg.norm(rel, axis=1, keepdims=True) + 1e-12)
        Pk = Pk - hug[:, None, None] * ru[None, :, :] * ((rr * 0.9)[None, :] * shape[None, :])[:, :, None]
        if length_var > 0:
            L = 1.0 - rng.uniform(0.0, length_var, size=(K, 1, 1))
            root = Pk[:, :1, :]
            Pk = root + (Pk - root) * L
        out_pts.append(Pk.reshape(-1, 3))
        sizes.extend([ns] * K)
    allp = _np.concatenate(out_pts).astype(_np.float32)
    if min_clear > 0:
        from mathutils.bvhtree import BVHTree as _BVH
        from mathutils import Vector as _V
        _bvh = _BVH.FromObject(obj, bpy.context.evaluated_depsgraph_get())
        _out = allp.copy()
        _c0 = _V([float(x) for x in _out.mean(axis=0)])
        for _i in range(len(_out)):
            _p = _V((float(_out[_i, 0]), float(_out[_i, 1]), float(_out[_i, 2])))
            _loc, _nrm, _idx, _d = _bvh.find_nearest(_p, 0.05)
            if _loc is None:
                continue
            _dir = _loc - _c0
            if _dir.length < 1e-6:
                continue
            _dir = _dir / _dir.length
            if (_p - _loc).dot(_dir) < min_clear:
                _q = _loc + _dir * min_clear
                _out[_i, 0], _out[_i, 1], _out[_i, 2] = _q.x, _q.y, _q.z
        allp = _out
    cur = bpy.data.hair_curves.new(name)
    cur.add_curves(sizes)
    cur.points.foreach_set("position", allp.reshape(-1))
    tt = _np.concatenate([_np.linspace(0, 1, s) for s in sizes])
    # root taper: strands emerge hair-fine at the hairline and thicken to full radius over 12% of the path
    _ramp = _np.clip(tt / 0.12, 0.0, 1.0)
    _rr = (radius_root + (radius_tip - radius_root) * tt) * (_ramp * _ramp * (3.0 - 2.0 * _ramp))
    cur.points.foreach_set("radius", _rr.astype(_np.float32))
    cobj = bpy.data.objects.new(name, cur)
    obj.users_collection[0].objects.link(cobj)
    cobj.parent = obj
    mat = None
    for m0 in bpy.data.materials:
        if m0.name.startswith("hair_"):
            mat = m0
            break
    if mat is not None:
        cur.materials.append(mat)
    for hn in ("cm_clumps", "cm_clumps_guides"):
        ho = bpy.data.objects.get(hn)
        if ho is not None:
            ho.hide_render = True
            ho.hide_viewport = True
    return {"object": name, "curves": len(sizes), "points": int(len(allp)),
            "k_per_guide": int(k_per_guide)}


def hair_coverage_probe(guide_name="cm_clumps_guides", bin_deg=5.0,
                        az_range=(40.0, 150.0), el_range=(-10.0, 60.0), max_gap=0.008):
    """Numeric coverage probe: for each 5x5 deg cell on the head sphere, is there a guide point
    within max_gap of the skin along that direction? Prints/returns uncovered cells."""
    import numpy as _np
    obj = _obj()
    src = bpy.data.objects.get(guide_name)
    if src is None or src.type != "CURVES":
        return {"error": "guide object not found"}
    dg = src.data
    n = len(dg.points)
    pos = _np.empty(n * 3, dtype=_np.float32)
    dg.points.foreach_get("position", pos)
    pos = pos.reshape(-1, 3).astype(_np.float64)
    me = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    cx, cy = float(top[:, 0].mean()), float(top[:, 1].mean())
    Cz = zmax - 0.095
    C = _np.array([cx, cy, Cz])
    # guide points -> (az, el, dist above surface along ray)
    rel = pos - C
    r = _np.linalg.norm(rel, axis=1) + 1e-12
    az = _np.degrees(_np.arctan2(rel[:, 0], -rel[:, 1]))
    el = _np.degrees(_np.arcsin(rel[:, 2] / r))
    uncovered = []
    holes = []
    covered_by_az = {}
    for e0 in _np.arange(el_range[0], el_range[1], bin_deg):
        for a0 in _np.arange(az_range[0], az_range[1], bin_deg):
            am = a0 + bin_deg * 0.5
            em = e0 + bin_deg * 0.5
            d = _np.array([_np.sin(_np.radians(am)) * _np.cos(_np.radians(em)),
                           -_np.cos(_np.radians(am)) * _np.cos(_np.radians(em)),
                           _np.sin(_np.radians(em))])
            hit, loc, _nrm, _idx = obj.ray_cast(tuple(C + d * 0.30), tuple(-d))
            if not hit:
                continue
            skin_r = float(_np.linalg.norm(_np.array(loc) - C))
            # guide points in the cell
            sel = (az >= a0) & (az < a0 + bin_deg) & (el >= e0) & (el < e0 + bin_deg)
            if not sel.any():
                uncovered.append((round(float(am), 1), round(float(em), 1), None))
                holes.append((round(float(am), 1), round(float(em), 1)))
                continue
            gap = _np.abs(r[sel] - skin_r).min()
            if gap > max_gap:
                uncovered.append((round(float(am), 1), round(float(em), 1), round(float(gap) * 1000, 1)))
            else:
                covered_by_az.setdefault(int(a0), []).append(round(float(em), 1))
    return {"cells": len(uncovered), "uncovered_az_el_gap_mm": uncovered[:20],
            "hole_count": len(holes), "holes": holes[:40],
            "min_covered_el_by_az": {int(k): [min(v), len(v)] for k, v in sorted(covered_by_az.items())},
            "note": "gap None = no guide point in cell; gap mm = nearest guide above skin"}


def ray_grid_probe(az_list=(86.0, 90.0, 94.0, 98.0, 102.0, 106.0, 110.0, 120.0, 130.0),
                   el_list=(4.0, 8.0, 12.0, 16.0, 20.0, 24.0)):
    """Skin radius (mm from head centre) on an (az, el) grid — shows where rays hit the ear
    (radius larger than the scalp reference at az 130)."""
    import numpy as _np
    obj = _obj()
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    cx, cy = float(top[:, 0].mean()), float(top[:, 1].mean())
    C = _np.array([cx, cy, zmax - 0.095])
    out = {"az": list(az_list), "r_mm_by_el": {}}
    for el in el_list:
        row = []
        for az in az_list:
            a = _np.radians(az); e = _np.radians(el)
            d = _np.array([_np.sin(a) * _np.cos(e), -_np.cos(a) * _np.cos(e), _np.sin(e)])
            hit, loc, _n, _i = obj.ray_cast(tuple(C + d * 0.30), tuple(-d))
            row.append(round(float(_np.linalg.norm(_np.array(loc) - C)) * 1000, 1) if hit else None)
        out["r_mm_by_el"][str(el)] = row
    return out


def guide_points_probe(az_range=(88.0, 112.0), el_range=(-4.0, 26.0),
                       guide_name="cm_clumps_guides"):
    """List guide-curve points whose (az, el) falls in the given window, per curve index —
    shows whether any guide actually has points in a region."""
    import numpy as _np
    g = bpy.data.objects.get(guide_name)
    if g is None:
        return {"error": "guides missing"}
    me = _obj().evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    _obj().evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    C = _np.array([float(top[:, 0].mean()), float(top[:, 1].mean()), zmax - 0.095])
    d = g.data
    n = len(d.points)
    pos = _np.empty(n * 3, dtype=_np.float32)
    d.points.foreach_get("position", pos)
    pos = pos.reshape(-1, 3).astype(_np.float64)
    sizes = [len(c.points) for c in d.curves]
    rel = pos - C
    r = _np.linalg.norm(rel, axis=1) + 1e-12
    az = _np.degrees(_np.arctan2(rel[:, 0], -rel[:, 1]))
    el = _np.degrees(_np.arcsin(rel[:, 2] / r))
    idx = _np.concatenate([_np.full(s, i, dtype=_np.int32) for i, s in enumerate(sizes)])
    sel = (az >= az_range[0]) & (az <= az_range[1]) & (el >= el_range[0]) & (el <= el_range[1])
    rows = []
    for i in _np.unique(idx[sel])[:40]:
        m = sel & (idx == i)
        rows.append([int(i), int(m.sum()),
                     [round(float(x), 1) for x in az[m][:4]],
                     [round(float(x), 1) for x in el[m][:4]]])
    return {"curves_hit": len(_np.unique(idx[sel])), "points_hit": int(sel.sum()),
            "sample": rows}


def hair_debug_guides(path=None, size=0.20, res=1024, samples=12):
    """Debug view: hide children, show the clump guide curves in emissive red (thickened) and
    render the ear crop — tells whether a guide actually crosses the bare band."""
    import numpy as _np
    g = bpy.data.objects.get("cm_clumps_guides")
    if g is None:
        return {"error": "cm_clumps_guides missing"}
    for nm, hid in (("cm_children", True), ("cm_children_py", True), ("cm_clumps", True),
                    ("cm_clumps_guides", False)):
        o = bpy.data.objects.get(nm)
        if o is not None:
            o.hide_render = hid
            o.hide_viewport = hid
    mat = bpy.data.materials.get("cm_guide_debug")
    if mat is None:
        mat = bpy.data.materials.new("cm_guide_debug")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (1.0, 0.05, 0.05, 1.0)
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.05, 0.05, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 4.0
    g.data.materials.clear()
    g.data.materials.append(mat)
    rad = _np.full(len(g.data.points), 0.0012, dtype=_np.float32)
    g.data.points.foreach_set("radius", rad)
    return render_portrait(path=path, size=size, res=res, samples=samples,
                           engine="CYCLES", yaw_deg=90.0)


def hair_areal_coverage(target="cm_children_py", az_range=(70.0, 130.0), el_range=(-5.0, 40.0),
                        step=1.0, tol=0.004):
    """Areal coverage: sample skin points on a (az, el) grid, measure the distance from each to the
    nearest child-curve point (voxel-hashed), and report % of skin points with a child within tol,
    per 5-degree azimuth bin — a number that agrees with what the render shows."""
    import numpy as _np
    obj = _obj()
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    top = co[co[:, 2] > zmax - 0.05]
    C = _np.array([float(top[:, 0].mean()), float(top[:, 1].mean()), zmax - 0.095])
    g = bpy.data.objects.get(target)
    if g is None or g.type != "CURVES":
        return {"error": "target curves not found: " + str(target)}
    n = len(g.data.points)
    pos = _np.empty(n * 3, dtype=_np.float32)
    g.data.points.foreach_get("position", pos)
    pos = pos.reshape(-1, 3).astype(_np.float64)
    cell = float(tol)
    kp = _np.floor(pos / cell).astype(_np.int64)
    zmin = kp.min(0); zspan = kp.max(0) - zmin + 1
    kid = ((kp[:, 0] - zmin[0]) * zspan[1] + (kp[:, 1] - zmin[1])) * zspan[2] + (kp[:, 2] - zmin[2])
    order = _np.argsort(kid)
    ks = kid[order]; ps = pos[order]
    azs = _np.arange(az_range[0], az_range[1], step)
    els = _np.arange(el_range[0], el_range[1], step)
    bins = {}
    cells = {}
    total = 0; hit_n = 0
    for el in els:
        e = _np.radians(el)
        for az in azs:
            a = _np.radians(az)
            d = _np.array([_np.sin(a) * _np.cos(e), -_np.cos(a) * _np.cos(e), _np.sin(e)])
            hit, loc, _nn, _ii = obj.ray_cast(tuple(C + d * 0.30), tuple(-d))
            if not hit:
                continue
            p = _np.array(loc)
            nrm = _np.array(_nn)
            k = _np.floor(p / cell).astype(_np.int64)
            ok = False
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        q = k + _np.array([dx, dy, dz])
                        nid = ((q[0] - zmin[0]) * zspan[1] + (q[1] - zmin[1])) * zspan[2] + (q[2] - zmin[2])
                        l = int(_np.searchsorted(ks, nid, side="left"))
                        r = int(_np.searchsorted(ks, nid, side="right"))
                        if r > l:
                            dd = _np.linalg.norm(ps[l:r] - p, axis=1)
                            if float(dd.min()) <= cell:
                                ok = True
                                break
                    if ok:
                        break
                if ok:
                    break
            total += 1
            b = int(_np.floor(az / 5.0) * 5.0)
            bb = bins.setdefault(b, [0, 0])
            bb[1] += 1
            ck = (b, int(_np.floor(el / 5.0) * 5.0))
            cc = cells.setdefault(ck, [0, 0])
            cc[1] += 1
            if ok:
                hit_n += 1
                bb[0] += 1
                cc[0] += 1
    worst = sorted([[list(k), round(100.0 * v[0] / max(v[1], 1), 1), v[1]]
                    for k, v in cells.items() if v[1] >= 10], key=lambda x: x[1])
    out = {"skin_points": total, "covered": hit_n, "covered_pct": round(100.0 * hit_n / max(total, 1), 1),
           "by_az_bin": {str(k): round(100.0 * v[0] / max(v[1], 1), 1) for k, v in sorted(bins.items())},
           "worst_cells_az_el_pct": worst[:20]}
    return out


def hair_white_test(path=None, size=0.20, res=1024, samples=16):
    """Discriminating render: child curves get an emissive white material (skin untouched),
    so any skin-coloured band that survives is truly uncovered geometry."""
    m = bpy.data.materials.get("cm_hair_white_probe")
    if m is None:
        m = bpy.data.materials.new("cm_hair_white_probe")
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
                bsdf.inputs["Emission Strength"].default_value = 2.5
    out = {}
    for nm in ("cm_children_py", "cm_children"):
        o = bpy.data.objects.get(nm)
        if o is not None and o.type == "CURVES":
            prev = [mm.name for mm in o.data.materials]
            o.data.materials.clear()
            o.data.materials.append(m)
            out[nm] = prev
    r = render_portrait(path=path, size=size, res=res, samples=samples, engine="CYCLES", yaw_deg=90.0)
    for nm, prev in out.items():
        o = bpy.data.objects.get(nm)
        if o is not None:
            o.data.materials.clear()
            for pn in prev:
                pm = bpy.data.materials.get(pn)
                if pm is not None:
                    o.data.materials.append(pm)
    return r


def hair_pbr_material(targets=("cm_children_py",), name="cm_hair_pbr", melanin=0.82,
                      redness=0.22, roughness=0.32, radial=0.55, coat=0.15, rand_c=0.18,
                      rand_r=0.2, ior=1.55, aspect=0.85, model="HUANG"):
    """Principled Hair BSDF (Cycles manual): melanin parametrization, roughness along the strand,
    radial roughness across it, coat, per-strand random colour and roughness."""
    m = bpy.data.materials.get(name)
    h = None
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
        nt.links.new(h.outputs[0], out.inputs["Surface"])
    else:
        for n in m.node_tree.nodes:
            if n.bl_idname == "ShaderNodeBsdfHairPrincipled":
                h = n
    if h is not None:
        for attr, val in (("model", model), ("parametrization", "MELANIN")):
            try:
                setattr(h, attr, val)
            except Exception:
                pass
        vals = {"Melanin": melanin, "Melanin Redness": redness, "Roughness": roughness,
                "Radial Roughness": radial, "Coat": coat, "Random Color": rand_c,
                "Random Roughness": rand_r, "IOR": ior, "Aspect Ratio": aspect}
        for k, v in vals.items():
            if k in h.inputs:
                try:
                    h.inputs[k].default_value = v
                except Exception:
                    pass
    done = []
    for nm in targets:
        o = bpy.data.objects.get(nm)
        if o is not None and o.type == "CURVES":
            o.data.materials.clear()
            o.data.materials.append(m)
            done.append(nm)
    return {"material": m.name, "assigned": done}


def skin_audit():
    """Read-only audit: mesh colour attributes, vertex groups, modifiers and skin-material attribute
    nodes on every mesh — answers whether anything vertex-painted/burned could exist."""
    out = {"meshes": [], "skin_materials": {}}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        me = o.data
        cols = []
        for a in getattr(me, "color_attributes", []):
            try:
                n = len(a.data)
                mn = min((d.color[0] + d.color[1] + d.color[2]) / 3.0 for d in a.data[:200]) if n else None
                mx = max((d.color[0] + d.color[1] + d.color[2]) / 3.0 for d in a.data[:200]) if n else None
            except Exception:
                mn = mx = None
            cols.append([a.name, a.domain, a.data_type, n,
                         None if mn is None else round(mn, 3), None if mx is None else round(mx, 3)])
        out["meshes"].append({"name": o.name, "verts": len(me.vertices), "color_attrs": cols,
                              "vgroups": len(o.vertex_groups),
                              "vg_sample": [g.name for g in o.vertex_groups][:12],
                              "mods": [m.type for m in o.modifiers]})
    for m in bpy.data.materials:
        if "skin" not in m.name.lower() or not m.use_nodes:
            continue
        an = []
        imgs = []
        for n in m.node_tree.nodes:
            if n.bl_idname in ("ShaderNodeVertexColor", "ShaderNodeAttribute"):
                an.append([n.bl_idname, getattr(n, "layer_name", ""), getattr(n, "attribute_name", "")])
            if n.bl_idname == "ShaderNodeTexImage" and n.image is not None:
                imgs.append(n.image.name)
            if n.bl_idname == "ShaderNodeGroup" and getattr(n, "node_tree", None) is not None:
                an.append(["Group:" + n.node_tree.name, "", ""])
        out["skin_materials"][m.name] = {"attr_or_vcol_nodes": an[:20], "images": sorted(set(imgs))[:15]}
    return out


def hide_objects(prefixes=("cm_hair", "cm_children", "cm_clumps"), hide=True):
    """Hide/show all objects whose name starts with any given prefix (hair layer isolation test)."""
    changed = []
    for o in bpy.data.objects:
        if any(o.name.startswith(p) for p in prefixes):
            o.hide_render = hide
            o.hide_viewport = hide
            changed.append(o.name)
    return {"count": len(changed), "objects": changed}


def hair_penetration_probe(step=4, objects=None, depth=0.0015):
    """Count curve points more than `depth` metres inside the body mesh.
    Outward direction is radial from the centroid of the sampled hair points (immune to flipped
    face normals); nearest surface located with a BVH."""
    import numpy as _np
    from mathutils import Vector as _V
    from mathutils.bvhtree import BVHTree as _BVH
    obj = _obj()
    names = objects or [o.name for o in bpy.data.objects
                        if o.type == "CURVES" and o.name.startswith(("cm_children", "cm_hair"))]
    bvh = _BVH.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    allp = []
    per = {}
    for nm in names:
        o = bpy.data.objects.get(nm)
        if o is None:
            continue
        n = len(o.data.points)
        pos = _np.empty(n * 3, dtype=_np.float32)
        o.data.points.foreach_get("position", pos)
        pts = pos.reshape(-1, 3)[::int(step)]
        per[nm] = pts
        allp.append(pts)
    out = {"objects": {}, "inside_total": 0}
    if not allp:
        return out
    c0 = _V([float(x) for x in _np.concatenate(allp).mean(axis=0)])
    for nm, pts in per.items():
        inside, samples = 0, []
        for p in pts:
            pv = _V((float(p[0]), float(p[1]), float(p[2])))
            loc, nrm, idx, dist = bvh.find_nearest(pv, 0.05)
            if loc is None:
                continue
            d = loc - c0
            if d.length < 1e-6:
                continue
            d = d / d.length
            if (pv - loc).dot(d) < -float(depth):
                inside += 1
                if len(samples) < 5:
                    samples.append([round(float(x), 4) for x in p])
        out["objects"][nm] = {"sampled": int(len(pts)), "inside": inside, "samples": samples}
        out["inside_total"] += inside
    return out


def wear_asset(name, fit=True):
    """Fit an asset from the character's asset list (e.g. 'Shirt', 'Tearline')."""
    c = _char()
    m = _morpher()
    if name not in c.assets:
        raise AgentError("Unknown asset %r. Available: %s" % (name, sorted(c.assets.keys())))
    ok = m.fitter.fit_import([c.assets[name]])
    return {"asset": name, "ok": bool(ok)}


def finalize(rig=True, expressions="NO", morph="NO", subdivision="RO", copy_drivers=True, vg_cleanup=False):
    """Run the add-on's finalize (apply morphs/expressions, add rig, modifiers, cleanup)."""
    if expressions not in ("NO", "CH", "CA"):
        raise AgentError("expressions must be NO, CH or CA")
    if morph not in ("NO", "SK", "AL"):
        raise AgentError("morph must be NO, SK or AL")
    if subdivision not in ("NO", "RO", "RV"):
        raise AgentError("subdivision must be NO, RO or RV")
    ui = _ui()
    ui.fin_rig = bool(rig)
    ui.fin_expressions = expressions
    ui.fin_morph = morph
    ui.fin_subdivision = subdivision
    ui.fin_copy_drivers = bool(copy_drivers)
    ui.fin_vg_cleanup = bool(vg_cleanup)
    res = bpy.ops.charmorph.finalize()
    if "FINISHED" not in res:
        raise AgentError("finalize returned %s (see console for the add-on report)" % (res,))
    m = _morpher()
    return {
        "result": "FINISHED",
        "has_rig": m.rig is not None,
        "rig_type": None if m.rig is None else m.rig.data.get("charmorph_rig_type"),
    }


def save(path):
    """Save the current .blend."""
    if not path:
        raise AgentError("path required")
    path = os.path.abspath(os.path.expanduser(path))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = bpy.ops.wm.save_as_mainfile(filepath=path)
    return {"saved": path, "result": sorted(r)}


# --------------------------------------------------------------------------- readback / preview

def eval_coords(indices=None, path=None):
    """World-space coordinates of the evaluated (morphed) mesh.

    indices: optional vertex indices -> {"coords": [[x, y, z], ...]} (rounded, 5 dp)
    path:    optional .npy path -> full (n, 3) float32 array written there
    """
    import numpy as _np
    obj = _obj()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    ev.to_mesh_clear()
    out = {}
    if path:
        p = os.path.abspath(os.path.expanduser(path))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        _np.save(p, co.astype(_np.float32))
        out["path"] = p
        out["n"] = int(n)
    if indices is not None:
        idx = _np.asarray(indices, dtype=_np.int64)
        out["coords"] = _np.round(co[idx], 5).tolist()
    return out


def dump_mesh(path):
    """Evaluated mesh (world coords + triangle indices) to an .npz file."""
    import numpy as _np
    obj = _obj()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tri = _np.empty(nt * 3, dtype=_np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    ev.to_mesh_clear()
    p = os.path.abspath(os.path.expanduser(path))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    _np.savez_compressed(p, v=co.astype(_np.float32), tri=tri)
    return {"path": p, "verts": int(n), "tris": int(nt)}


def render_clay(path, cx=None, z_hi=None, size=0.30, res=1024):
    """Front orthographic clay preview of the head.

    Cycles CPU, 1 sample, emission shader shaded by N.L (no lights, no GPU, deterministic).
    Square window of `size` metres centred on cx (default: mid-x of the top 0.15 m slice),
    top edge at z_hi (default: mesh max z + 0.01).  Restores the previous scene settings.
    """
    import math
    import numpy as _np
    obj = _obj()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = _np.empty(n * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    if z_hi is None:
        z_hi = zmax + 0.01
    if cx is None:
        sel = co[co[:, 2] >= zmax - 0.15]
        cx = float((sel[:, 0].min() + sel[:, 0].max()) * 0.5)
    zc = z_hi - size * 0.5

    scn = bpy.context.scene
    vl = bpy.context.view_layer
    saved = {"engine": scn.render.engine, "resx": scn.render.resolution_x,
             "resy": scn.render.resolution_y, "moverride": vl.material_override,
             "filepath": scn.render.filepath, "samples": getattr(scn.cycles, "samples", None),
             "device": getattr(scn.cycles, "device", None),
             "vt": scn.view_settings.view_transform}

    cam = bpy.data.objects.get("cm_clay_cam")
    if cam is None:
        cd = bpy.data.cameras.new("cm_clay_cam")
        cam = bpy.data.objects.new("cm_clay_cam", cd)
        scn.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = size
    cam.data.clip_start = 0.05
    cam.data.clip_end = 10.0
    cam.location = (cx, -2.0, zc)
    cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    scn.camera = cam

    mat = bpy.data.materials.get("cm_clay_emission")
    if mat is None:
        mat = bpy.data.materials.new("cm_clay_emission")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[0].default_value = (0.2, -0.6, 0.75)  # light dir: front-left-top
        nt.links.new(geo.outputs["Normal"], dot.inputs[1])
        m1 = nt.nodes.new("ShaderNodeMath")
        m1.operation = "MULTIPLY_ADD"
        m1.inputs[1].default_value = 0.5
        m1.inputs[2].default_value = 0.5
        nt.links.new(dot.outputs["Value"], m1.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY_ADD"
        m2.inputs[1].default_value = 0.85
        m2.inputs[2].default_value = 0.08
        nt.links.new(m1.outputs[0], m2.inputs[0])
        comb = nt.nodes.new("ShaderNodeCombineColor")
        comb.mode = "RGB"
        for k in range(3):
            nt.links.new(m2.outputs[0], comb.inputs[k])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.0
        nt.links.new(comb.outputs["Color"], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    vl.material_override = mat

    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 1
    scn.cycles.use_denoising = False
    scn.render.resolution_x = res
    scn.render.resolution_y = res
    scn.render.resolution_percentage = 100
    scn.render.film_transparent = False
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGB"
    scn.view_settings.view_transform = "Standard"
    p = os.path.abspath(os.path.expanduser(path))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    scn.render.filepath = p
    bpy.ops.render.render(write_still=True)

    scn.render.engine = saved["engine"]
    scn.render.resolution_x = saved["resx"]
    scn.render.resolution_y = saved["resy"]
    vl.material_override = saved["moverride"]
    scn.render.filepath = saved["filepath"]
    if saved["samples"] is not None:
        scn.cycles.samples = saved["samples"]
    if saved["device"] is not None:
        scn.cycles.device = saved["device"]
    scn.view_settings.view_transform = saved["vt"]
    return {"path": p, "cx": round(cx, 4), "z_hi": round(z_hi, 4), "size": size, "res": res,
            "pixel_size_m": size / res}


def set_scale(s=1.0):
    """Uniform object scale.  Morphs cannot change a character's height, so a
    body fitted by girths is brought to the target height by scaling the
    object: s = target_height / measured_height (unscaled)."""
    obj = _obj()
    s = float(s)
    if not 0.5 <= s <= 1.5:
        raise ValueError("scale %r out of range 0.5..1.5" % s)
    obj.scale = (s, s, s)
    bpy.context.view_layer.update()
    return {"scale": [s, s, s], "height_cm": round(float(obj.dimensions.z) * 100.0, 1)}


def render_portrait(path, cx=None, z_hi=None, size=0.55, res=900, samples=48,
                    yaw_deg=0.0, denoise=True, engine="CYCLES"):
    """Studio portrait with the character's real materials (skin, eyes), Cycles CPU or EEVEE.

    Three area lights (key / fill / rim) + flat grey world; front orthographic camera,
    optionally orbited by yaw_deg around the vertical axis.  Restores the scene settings.
    """
    import math
    import numpy as _np
    obj = _obj()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    if z_hi is None:
        z_hi = zmax + 0.03
    if cx is None:
        sel = co[co[:, 2] >= zmax - 0.20]
        cx = float((sel[:, 0].min() + sel[:, 0].max()) * 0.5)
    zc = z_hi - size * 0.5

    scn = bpy.context.scene
    saved = {"engine": scn.render.engine, "resx": scn.render.resolution_x,
             "resy": scn.render.resolution_y, "filepath": scn.render.filepath,
             "samples": getattr(scn.cycles, "samples", None),
             "device": getattr(scn.cycles, "device", None), "vt": scn.view_settings.view_transform,
             "world": scn.world, "fmt": scn.render.image_settings.file_format}

    cam = bpy.data.objects.get("cm_portrait_cam")
    if cam is None:
        cd = bpy.data.cameras.new("cm_portrait_cam")
        cam = bpy.data.objects.new("cm_portrait_cam", cd)
        scn.collection.objects.link(cam)
    ang = math.radians(yaw_deg)
    R = 2.0
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = size
    cam.data.clip_start = 0.05
    cam.data.clip_end = 10.0
    cam.location = (cx + math.sin(ang) * R, -math.cos(ang) * R, zc)
    cam.rotation_euler = (math.radians(90.0), 0.0, ang)
    scn.camera = cam

    from mathutils import Vector

    def light(name, loc, energy, size_l, color):
        lo = bpy.data.objects.get(name)
        if lo is None:
            ld = bpy.data.lights.new(name, "AREA")
            lo = bpy.data.objects.new(name, ld)
            scn.collection.objects.link(lo)
        ld = lo.data
        ld.shape = "SQUARE"
        ld.size = size_l
        ld.energy = energy
        ld.color = color
        lo.location = (cx + loc[0], loc[1], zc + loc[2])
        d = Vector((cx, 0.0, zc + 0.02)) - lo.location
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return lo

    light("cm_key", (-1.45, -0.95, 0.20), 46.0, 0.90, (1.0, 0.96, 0.92))
    light("cm_fill", (1.15, -0.85, 0.00), 22.0, 1.40, (0.90, 0.94, 1.0))
    light("cm_rim", (0.50, 1.10, 0.60), 40.0, 0.60, (1.0, 0.97, 0.93))
    # low front bounce: keeps neck/jaw (in the hair's shadow) the same tone as the lit face
    light("cm_bounce", (0.0, -1.35, -0.22), 16.0, 1.3, (1.0, 0.95, 0.90))

    w = bpy.data.worlds.get("cm_studio_world")
    if w is None:
        w = bpy.data.worlds.new("cm_studio_world")
        w.use_nodes = True
        bg = w.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = (0.38, 0.38, 0.38, 1.0)
        bg.inputs[1].default_value = 0.45
    scn.world = w

    if str(engine).upper().startswith("EEVEE"):
        scn.render.engine = "BLENDER_EEVEE"
        scn.eevee.taa_render_samples = int(samples)
        try:
            scn.eevee.use_raytracing = True
        except Exception:
            pass
    else:
        scn.render.engine = "CYCLES"
        scn.cycles.device = "CPU"
        scn.cycles.samples = int(samples)
        scn.cycles.use_denoising = bool(denoise)
        try:
            scn.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
    scn.render.resolution_x = int(res)
    scn.render.resolution_y = int(res)
    scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = "PNG"
    try:
        scn.view_settings.view_transform = "AgX"
        scn.view_settings.look = "None"
    except Exception:
        pass
    scn.render.filepath = path
    bpy.ops.render.render(write_still=True)

    scn.render.engine = saved["engine"]
    scn.render.resolution_x = saved["resx"]
    scn.render.resolution_y = saved["resy"]
    scn.render.filepath = saved["filepath"]
    if saved["samples"] is not None:
        scn.cycles.samples = saved["samples"]
    if saved["device"] is not None:
        scn.cycles.device = saved["device"]
    scn.world = saved["world"]
    scn.view_settings.view_transform = saved["vt"]
    scn.render.image_settings.file_format = saved["fmt"]
    return {"path": path, "cx": round(cx, 4), "z_hi": round(z_hi, 4), "size": size,
            "res": int(res), "samples": int(samples), "yaw": yaw_deg,
            "engine": str(engine).upper()}


def render_compare(path, yaw_deg=0.0, pitch_deg=0.0, size=0.30, res=1024, samples=32,
                   cx=None, z_hi=None, denoise=True):
    """Matched-view comparison render on the neutral grey studio (V3 PROC-01).

    Orthographic camera aimed at the head centre, orbited by yaw (0 front, +90 character left
    profile, -90 right profile, 180 back) and pitch (positive looks down from above, use 89
    for a top view). Flat grey world, large soft key at camera-left above and large soft fill
    at camera-right below, no coloured rim. Restores scene settings."""
    import math
    import numpy as _np
    from mathutils import Vector
    obj = _obj()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mw = _np.array(obj.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    ev.to_mesh_clear()
    zmax = float(co[:, 2].max())
    if z_hi is None:
        z_hi = zmax + 0.03
    if cx is None:
        sel = co[co[:, 2] >= zmax - 0.20]
        cx = float((sel[:, 0].min() + sel[:, 0].max()) * 0.5)
    zc = z_hi - size * 0.42

    scn = bpy.context.scene
    saved = {"engine": scn.render.engine, "resx": scn.render.resolution_x,
             "resy": scn.render.resolution_y, "filepath": scn.render.filepath,
             "samples": getattr(scn.cycles, "samples", None),
             "device": getattr(scn.cycles, "device", None), "vt": scn.view_settings.view_transform,
             "world": scn.world, "fmt": scn.render.image_settings.file_format}

    cam = bpy.data.objects.get("cm_portrait_cam")
    if cam is None:
        cam = bpy.data.objects.new("cm_portrait_cam", bpy.data.cameras.new("cm_portrait_cam"))
        scn.collection.objects.link(cam)
    ya = math.radians(yaw_deg)
    pa = math.radians(pitch_deg)
    d = Vector((math.sin(ya) * math.cos(pa), -math.cos(ya) * math.cos(pa), math.sin(pa)))
    target = Vector((cx, 0.0, zc))
    cam.location = target + d * 2.0
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = size
    cam.data.clip_start = 0.05
    cam.data.clip_end = 10.0
    scn.camera = cam

    # neutral lights placed relative to the front of the character (world fixed, not yawed):
    # soft white key camera-left above, large soft fill camera-right, no rim.
    def light(name, loc, energy, size_l):
        lo = bpy.data.objects.get(name)
        if lo is None:
            lo = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
            scn.collection.objects.link(lo)
        ld = lo.data
        ld.shape = "DISK"
        ld.size = size_l
        ld.energy = energy
        ld.color = (1.0, 1.0, 1.0)
        lo.location = (cx + loc[0], loc[1], zc + loc[2])
        lo.rotation_euler = (Vector((cx, 0.0, zc)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    light("cm_cmp_key", (-0.9, -1.2, 1.0), 70.0, 1.4)
    light("cm_cmp_fill", (1.1, -1.1, 0.1), 40.0, 1.8)

    w = bpy.data.worlds.get("cm_compare_world")
    if w is None:
        w = bpy.data.worlds.new("cm_compare_world")
        w.use_nodes = True
        bg = w.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = (0.50, 0.50, 0.50, 1.0)
        bg.inputs[1].default_value = 1.0
    scn.world = w

    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = int(samples)
    scn.cycles.use_denoising = bool(denoise)
    try:
        scn.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scn.render.resolution_x = int(res)
    scn.render.resolution_y = int(res)
    scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = "PNG"
    try:
        scn.view_settings.view_transform = "Standard"
        scn.view_settings.look = "None"
    except Exception:
        pass
    scn.render.filepath = path
    bpy.ops.render.render(write_still=True)

    scn.render.engine = saved["engine"]
    scn.render.resolution_x = saved["resx"]
    scn.render.resolution_y = saved["resy"]
    scn.render.filepath = saved["filepath"]
    if saved["samples"] is not None:
        scn.cycles.samples = saved["samples"]
    if saved["device"] is not None:
        scn.cycles.device = saved["device"]
    scn.world = saved["world"]
    scn.view_settings.view_transform = saved["vt"]
    scn.render.image_settings.file_format = saved["fmt"]
    return {"path": path, "cx": round(cx, 4), "z_hi": round(z_hi, 4), "size": size,
            "res": int(res), "samples": int(samples), "yaw": yaw_deg, "pitch": pitch_deg}

