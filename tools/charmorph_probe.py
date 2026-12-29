"""T1 probe: dump the CharMorph control catalog, headless.

Run (Blender 5.3 flatpak, CharMorph enabled, packs installed):

    flatpak run org.blender.Blender -b --python tools/charmorph_probe.py -- \
        --out /path/to/catalog_dir [--char Vitruvian] [--no-import]

Writes:
  <out>/catalog_<char>.json   - control catalog (L1/L2/L3, materials, presets names,
                                assets, hairstyles, texture sets, armatures)
  <out>/presets_<char>.json   - full preset data (morphs/meta/materials per preset)
  <out>/probe_report.txt      - human-readable probe log (columns = probe, value)
"""

import argparse
import json
import os
import sys
import time

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--char", default="Vitruvian")
ap.add_argument("--no-import", action="store_true")
args = ap.parse_args(argv)

os.makedirs(args.out, exist_ok=True)
report = []


def log(*parts):
    line = " | ".join(str(p) for p in parts)
    report.append(line)
    print("PROBE:", line)


from CharMorph import bl_info
from CharMorph.lib import charlib, morphs as cm_morphs
from CharMorph import common

import numpy as _np

log("blender", bpy.app.version_string, "numpy", _np.__version__,
    "python", sys.version.split()[0], "charmorph", bl_info["version"])


def enum_list(c, level):
    st = cm_morphs.MorphStorage(c)
    items = []
    try:
        it = st.enum(level)
    except Exception as e:  # missing folder etc.
        log("enum", level, "error", repr(e))
        return items
    for m in it:
        name = getattr(m, "name", "")
        if not name:  # Separator
            continue
        mn = getattr(m, "min", 0)
        mx = getattr(m, "max", 1)
        items.append({"name": name, "min": mn, "max": mx})
    return items


def catalog(char_name):
    c = charlib.library.chars[char_name]
    cat = {
        "name": char_name,
        "title": str(getattr(c, "title", "")),
        "description": str(getattr(c, "description", "")),
        "author": str(getattr(c, "author", "")),
        "license": str(getattr(c, "license", getattr(c, "licence", ""))),
        "char_obj": c.char_obj,
        "default_type": c.default_type,
        "default_armature": c.default_armature,
        "default_texture_set": c.default_tex_set,
        "L1": [m.name for m in cm_morphs.MorphStorage(c).enum(1)],
        "L2": enum_list(c, 2),
        "L3": enum_list(c, 3),
        "morphs_meta": list(getattr(c, "morphs_meta", {}).keys()),
        "hairstyles": list(c.hairstyles),
        "hair_curve_objects": list(c.hair_curve_objects.keys()),
        "texture_sets": list(c.texture_sets),
        "assets": list(c.assets.keys()),
        "default_assets": list(c.default_assets),
        "armatures": list(c.armature.keys()),
        "poses": list(c.poses.keys()) if hasattr(c, "poses") else [],
    }
    presets = {}
    try:
        for k, v in c.presets.items():
            presets[k] = v
            cat.setdefault("presets", []).append(k)
    except Exception as e:
        log("presets", char_name, "error", repr(e))
    return cat, presets


cats = {}
presets_all = {}
for name in sorted(charlib.library.chars):
    try:
        cat, pre = catalog(name)
        cats[name] = cat
        presets_all[name] = pre
        log("catalog", name, "L1", len(cat["L1"]), "L2", len(cat["L2"]), "L3",
            len(cat["L3"]), "presets", len(cat.get("presets", [])),
            "assets", len(cat["assets"]), "hairstyles", len(cat["hairstyles"]),
            "tex", cat["texture_sets"], "arm", cat["armatures"])
    except Exception:
        import traceback
        traceback.print_exc()
        log("catalog", name, "FAILED")

with open(os.path.join(args.out, f"catalog_all.json"), "w") as f:
    json.dump(cats, f, indent=1)
with open(os.path.join(args.out, f"presets_all.json"), "w") as f:
    json.dump(presets_all, f)

if args.no_import:
    with open(os.path.join(args.out, "probe_report.txt"), "w") as f:
        f.write("\n".join(report) + "\n")
    sys.exit(0)

# ----- dynamic probe: import the char with L2 morphs (no expressions) -----
char_name = args.char
wm = bpy.context.window_manager
ui = wm.charmorph_ui
ui.base_model = char_name
ui.use_sk = True
ui.import_morphs = True
ui.import_expressions = False

t0 = time.time()
r = bpy.ops.charmorph.import_char()
log("import", char_name, r, "seconds", round(time.time() - t0, 2))

m = common.manager.morpher
core = m.core
obj = core.obj
log("obj", obj.name, "verts", len(obj.data.vertices),
    "shapekeys", len(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else 0,
    "morphs_l2", len([x for x in core.morphs_l2 if x.name]),
    "categories", len(m.categories))

cat_names = {x["name"] for x in cats[char_name]["L2"]}
live_names = {x.name for x in core.morphs_l2 if x.name}
log("L2 catalog vs live", len(cat_names), len(live_names),
    "missing_live", len(cat_names - live_names), "extra_live", len(live_names - cat_names))

# materials (node outputs described by the addon as the material slider surface)
mats = []
try:
    cur = m.materials.as_dict()
    for name, prop in m.materials.get_node_outputs():
        if prop is None:
            continue
        d = None
        try:
            dv = prop.default_value
            d = list(dv) if hasattr(dv, "__len__") else float(dv)
        except Exception:
            pass
        item = {
            "name": name,
            "type": prop.node.type,
            "label": prop.node.label or "",
            "default": d,
        }
        try:
            rna = prop.bl_rna.properties["default_value"]
            item["hard_min"] = rna.hard_min
            item["hard_max"] = rna.hard_max
        except Exception:
            pass
        mats.append(item)
except Exception:
    import traceback
    traceback.print_exc()
log("materials", len(mats), "first", [x["name"] for x in mats[:8]])

# preset application timing (Vitruvian has NorthIndian / SouthIndian)
pre_names = cats[char_name].get("presets", [])
if pre_names:
    pname = "NorthIndian" if "NorthIndian" in pre_names else pre_names[0]
    data = presets_all[char_name].get(pname)
    if data:
        t0 = time.time()
        try:
            m.apply_morph_data(data, False)
            dt = time.time() - t0
            nz = []
            for x in core.morphs_l2:
                if x.name:
                    v = core.prop_get(x.name)
                    if abs(v) > 1e-6:
                        nz.append((x.name, round(float(v), 4)))
            log("preset", pname, "seconds", round(dt, 2), "nonzero", len(nz), nz[:12])
        except Exception:
            import traceback
            traceback.print_exc()
            log("preset", pname, "FAILED")

# batch set through core.prop_set then one update (agent path candidate)
try:
    t0 = time.time()
    core.prop_set("Waist_Hips_Width", 0.25)
    core.prop_set("Chest_Breast_Size", 0.15)
    m.update()
    log("batch_set", "seconds", round(time.time() - t0, 3),
        "values", [round(float(core.prop_get(k)), 3) for k in
                   ("Waist_Hips_Width", "Chest_Breast_Size")])
except Exception:
    import traceback
    traceback.print_exc()

# height / bbox after changes (cheap vertex sample from object bbox)
try:
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    xs = [v.co.x for v in me.vertices[::500]]
    ys = [v.co.y for v in me.vertices[::500]]
    zs = [v.co.z for v in me.vertices[::500]]
    log("sample_bbox", round(min(xs), 3), round(max(xs), 3), round(min(ys), 3),
        round(max(ys), 3), round(min(zs), 3), round(max(zs), 3))
    ev.to_mesh_clear()
except Exception:
    import traceback
    traceback.print_exc()

# write expanded catalog for the imported character
cat = cats[char_name]
cat["materials"] = mats
cat["probe"] = {
    "import_seconds": None,
    "live_morphs_l2": len(live_names),
    "live_categories": list(m.categories),
    "shape_keys": len(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else 0,
}
with open(os.path.join(args.out, f"catalog_{char_name}.json"), "w") as f:
    json.dump(cat, f, indent=1)

with open(os.path.join(args.out, "probe_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")

print("PROBE DONE", args.out)
