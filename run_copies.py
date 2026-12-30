import json
import sys
import time

sys.path.insert(0, "/home/riju279/.hermes/cache/scratch/charmorph_agent_test")
import bcall

OUT = "/home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/fit2/"
t0 = time.time()
look = json.load(open("/home/riju279/.hermes/cache/scratch/charmorph_agent_test/looks/bengali_woman_clean.json"))
look.pop("hair", None)
print("apply:", bcall.call("apply_look", look=look), flush=True)
bcall.call("hide_objects", prefixes=["cm_hair_fly"], hide=True)
bcall.call("set_particle_hair", show=False, names=["EyeBrow", "Eyelashes"])
try:
    bcall.call("set_hair", style="mind_eyebrows_14", color="Black")
except Exception as e:
    print("brow fail", e)
print("clumps:", bcall.call("make_hair_clumps", n_front=40, a0_front=40.0), "%.1fs" % (time.time() - t0), flush=True)
try:
    # Layer 1 — base volume: dense, compact, short-length variation, hugging the guide tubes
    print("base:", bcall.call("make_hair_copies", k_per_guide=63, name="cm_children_py",
                              radius_root=0.00018, radius_tip=0.00003, spread=0.75,
                              wave_spine=0.004, length_var=0.12, sub_clumps=7,
                              az_exclude=((59.0, 69.0), (-69.0, -59.0))), "%.1fs" % (time.time() - t0), flush=True)
    # Layer 2 — outer locks: every 2nd guide, moderate wave, longer, separated from the base
    print("outer:", bcall.call("make_hair_copies", k_per_guide=40, name="cm_hair_outer",
                               seed=23, keep_every=2, radius_root=0.00025, radius_tip=0.00003,
                               spread=0.55, wave_spine=0.0, wave_cycles=1.5,
                               length_var=0.20, sub_clumps=4,
                               az_exclude=((59.0, 69.0), (-69.0, -59.0))), "%.1fs" % (time.time() - t0), flush=True)
    # Layer 3 removed: the random flyaway layer is replaced by placed guides
    # (S-tendril each side, nape S-loops, enlarged low bun coil) in make_hair_clumps.
    # Layer 3 — short hairline fuzz: only front/temple guides (az -86..86) so no spiky halo at the crown/back
    print("fuzz:", bcall.call("make_hair_copies", k_per_guide=14, name="cm_hair_fuzz",
                              seed=53, az_keep=((0.0, 60.0), (-60.0, 0.0)),
                              radius_root=0.00009, radius_tip=0.00002, spread=0.9,
                              wave_spine=0.006, wave_cycles=1.0, length_var=0.80),
          "%.1fs" % (time.time() - t0), flush=True)
    # Layer 5 — temple bridge: all guides whose root azimuth is in the temple band get a full-length rope layer
    print("temple:", bcall.call("make_hair_copies", k_per_guide=30, name="cm_hair_temple",
                                seed=71, az_keep=((70.0, 92.0), (-92.0, -70.0)),
                                radius_root=0.00022, radius_tip=0.00003, spread=0.45,
                                wave_spine=0.004, wave_cycles=1.4, length_var=0.35,
                                sub_clumps=4), "%.1fs" % (time.time() - t0), flush=True)
    # Layer 6 (PASS-29 test, reverted) — crown cover layer over |az|<30 was 576 thin single-rope
    # strands; top troughs unchanged (still two), front crown gained spiky loop tufts: negative.
    # Layer 6 (PASS-35) — dedicated thin tendril wisp: only the tendril guide band (root az 59-69),
    # few copies so it reads as one fine wisp instead of 63-copy ribbon; base excludes this band
    print("wisp:", bcall.call("make_hair_copies", k_per_guide=8, name="cm_hair_wisp",
                                seed=131, az_keep=((59.0, 69.0), (-69.0, -59.0)),
                                radius_root=0.00014, radius_tip=0.00003, spread=0.6,
                                wave_spine=0.002, wave_cycles=1.2, length_var=0.40), "%.1fs" % (time.time() - t0), flush=True)
    print("mat:", bcall.call("hair_pbr_material", melanin=1.0, redness=0.10, rand_c=0.05, rand_r=0.10, roughness=0.62, coat=0.0, radial=0.65, ior=1.45,
                             targets=("cm_children_py", "cm_hair_outer",
                                      "cm_hair_fuzz", "cm_hair_temple", "cm_hair_wisp")),
          "%.1fs" % (time.time() - t0), flush=True)
except Exception as e:
    print("copies FAILED:", str(e)[:300], flush=True)
for nm, yaw in (("C4_front", 0.0), ("C4_side", 90.0), ("C4_back", 180.0)):
    print(bcall.call("render_portrait", path=OUT + nm + ".png", size=0.24, res=768,
                     samples=32, engine="CYCLES", yaw_deg=yaw), "%.1fs" % (time.time() - t0), flush=True)
print(bcall.call("render_portrait", path=OUT + "C10_ear.png", size=0.20, res=1024,
                 samples=32, engine="CYCLES", yaw_deg=90.0), "%.1fs" % (time.time() - t0), flush=True)
