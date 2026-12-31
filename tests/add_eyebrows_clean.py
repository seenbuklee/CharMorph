import bpy
IN = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/hair_work_patch12.blend"
OUT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/hair_work_patch13.blend"
SRC = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/charmorph_hair_pass22.blend"
bpy.ops.wm.open_mainfile(filepath=IN)
ob = bpy.data.objects["cm_vitruvian"]
for m in ob.modifiers:
    if m.type == "PARTICLE_SYSTEM":
        m.show_render = False
        m.show_viewport = False
        print("PARTICLE_OFF", m.name)
with bpy.data.libraries.load(SRC, link=False) as (df, dt):
    names = [n for n in df.objects if "eyebrows_14" in n]
    mats = [n for n in df.materials if "eyebrows_14" in n]
    dt.objects = names
    dt.materials = mats
print("LOADED", names, mats)
for o in dt.objects:
    if o is None:
        continue
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    o.parent = ob
    o.matrix_parent_inverse.identity()
    o.matrix_basis.identity()
    print("BROW", o.name, o.type, len(o.data.curves) if o.type == "CURVES" else None,
          [s.material.name if s.material else None for s in o.material_slots])
for o in list(bpy.data.objects):
    if o.name.startswith("cm_vitruvian.") and o is not ob:
        print("RM_DUP", o.name); bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
print("TEST_OK add_eyebrows")
