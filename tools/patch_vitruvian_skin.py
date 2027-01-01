"""Patch the Vitruvian skin material with modular realism sliders (L1-L3).

Adds three sliders to the CharMorph material settings (default 0 = today's render):
  Pore Strength : object-space procedural pore bump (0.7 mm Voronoi) on the Coat layer
  Coat Weight   : second (narrow) specular lobe via Principled Coat, IOR 1.45
  Fuzz Weight   : vellus fuzz via Principled Sheen (roughness 0.45)

Run:  <venv python> tools/patch_vitruvian_skin.py <path to char.blend>
Idempotent: does nothing when the sliders already exist. Backs up the .blend first.
"""
import os
import shutil
import sys

import bpy

SLIDERS = ("Pore Strength", "Coat Weight", "Fuzz Weight")
GROUP = "VitruvianSkin"
SETTINGS = "CharMorphSettings"
MAT = "UDIM.Skin"


def get_node(nt, ntype):
    for n in nt.nodes:
        if n.type == ntype:
            return n
    return None


def ensure_socket(tree, name):
    for s in tree.interface.items_tree:
        if s.item_type == "SOCKET" and s.name == name and s.in_out == "INPUT":
            return s
    return tree.interface.new_socket(name=name, in_out="INPUT", socket_type="NodeSocketFloat")


def ensure_out_socket(tree, name):
    for s in tree.interface.items_tree:
        if s.item_type == "SOCKET" and s.name == name and s.in_out == "OUTPUT":
            return s
    return tree.interface.new_socket(name=name, in_out="OUTPUT", socket_type="NodeSocketFloat")


def patch(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    g = bpy.data.node_groups.get(GROUP)
    cs = bpy.data.node_groups.get(SETTINGS)
    mat = bpy.data.materials.get(MAT)
    if g is None or cs is None or mat is None or mat.node_tree is None:
        raise SystemExit("required datablocks missing: %r %r %r" % (g, cs, mat))
    if any(s.name == "Pore Strength" for s in g.interface.items_tree if s.item_type == "SOCKET"):
        # already patched once: make sure pores also drive the base normal (pores visible without Coat)
        p0 = get_node(g, "BSDF_PRINCIPLED")
        b0 = g.nodes.get("CM Pore Bump")
        if p0 is not None and b0 is not None and not p0.inputs["Normal"].is_linked:
            g.links.new(b0.outputs["Normal"], p0.inputs["Normal"])
            bpy.ops.wm.save_mainfile(filepath=path)
            print("patched: linked pore bump into base Normal")
        else:
            print("already patched")
        return False

    bak = path + ".bak-20261230"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)

    # ---- interface: inputs on the skin group, outputs on the settings group
    for name in SLIDERS:
        s = ensure_socket(g, name)
        s.default_value = 0.0
        ensure_out_socket(cs, name)

    # ---- settings group: VALUE nodes (node name == label == slider key)
    for name in SLIDERS:
        n = cs.nodes.new("ShaderNodeValue")
        n.name = name
        n.label = name
        n.outputs[0].default_value = 0.0
        out = cs.nodes.get("Group Output")
        if out is None:
            out = get_node(cs, "GROUP_OUTPUT")
        cs.links.new(n.outputs[0], out.inputs[name])

    # ---- material: wire settings outputs to the skin group inputs
    nt = mat.node_tree
    gnode = None
    csnode = None
    for n in nt.nodes:
        if n.type == "GROUP" and n.name == "charmorph_settings":
            csnode = n
        elif n.type == "GROUP":
            gnode = n
    if gnode is None or csnode is None:
        raise SystemExit("material group nodes not found")
    for name in SLIDERS:
        nt.links.new(csnode.outputs[name], gnode.inputs[name])

    # ---- skin group: pores bump + coat + sheen
    p = get_node(g, "BSDF_PRINCIPLED")
    gi = g.nodes.new("NodeGroupInput")
    gi.name = "CM Realism Inputs"

    tc = g.nodes.new("ShaderNodeTexCoord")
    tc.name = "CM Object Coords"
    sc = g.nodes.new("ShaderNodeVectorMath")
    sc.name = "CM Pore Scale"
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 1428.5714  # 1 / 0.0007 m = 0.7 mm cells
    vor = g.nodes.new("ShaderNodeTexVoronoi")
    vor.name = "CM Pore Voronoi"
    vor.voronoi_dimensions = "3D"
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = 1.0
    vor.inputs["Randomness"].default_value = 1.0
    bump = g.nodes.new("ShaderNodeBump")
    bump.name = "CM Pore Bump"
    bump.inputs["Distance"].default_value = 0.00035

    g.links.new(tc.outputs["Object"], sc.inputs[0])
    g.links.new(sc.outputs["Vector"], vor.inputs["Vector"])
    g.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    g.links.new(gi.outputs["Pore Strength"], bump.inputs["Strength"])
    g.links.new(bump.outputs["Normal"], p.inputs["Coat Normal"])
    if not p.inputs["Normal"].is_linked:
        g.links.new(bump.outputs["Normal"], p.inputs["Normal"])

    g.links.new(gi.outputs["Coat Weight"], p.inputs["Coat Weight"])
    p.inputs["Coat Roughness"].default_value = 0.18
    p.inputs["Coat IOR"].default_value = 1.45
    g.links.new(gi.outputs["Fuzz Weight"], p.inputs["Sheen Weight"])
    p.inputs["Sheen Roughness"].default_value = 0.45
    p.inputs["Sheen Tint"].default_value = (0.9, 0.85, 0.8, 1.0)

    bpy.ops.wm.save_mainfile(filepath=path)
    print("patched: sliders", SLIDERS)
    return True


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    target = args[0] if args else (
        "/home/riju279/.var/app/org.blender.Blender/config/blender/5.3/scripts/addons/"
        "CharMorph/data/characters/Vitruvian/char.blend")
    patch(target)
