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
