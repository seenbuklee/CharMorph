# Hair pass: preauricular ear-wedge patches (2026-12-31)

Final hair character: `~/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_whole_character_hair.blend`
(= `hair_work_patch11.blend` bundled on top of `gnm_whole_character.blend`).

## What was done
- Base hair from the near-final pass22 groom re-attached to the GNM-head character:
  cm_children_py (20,538 curves), cm_hair_outer (6,520), cm_hair_temple (3,480),
  cm_hair_fuzz (1,344), hidden proxies cm_clumps / cm_clumps_guides; cm_hair_pbr material.
- New object `cm_hair_ear_wedge` (350 curves, 9,100 points) with two patches (one per ear):
  - fill: 135 fine strands per side rooted inside the temple hairline, sweeping down into
    the preauricular wedge, longest in the middle, shorter edges (wedge taper).
  - 2 sculpted S-locks per side following the owner flow: down from forehead/temple,
    outward curl, up around the ear front root, down again to a tapered tip in front
    of the ear lobe.
  - x coordinates from BVH raycast on the evaluated character surface (+0.4-3.4 mm lift);
    minimum clearance 0.118 mm, zero sampled points inside the skin.
- Both sides mirrored in local coordinates (x sign), hair parented to cm_vitruvian.

## Verification renders (Cycles CPU, 640 px, 28 samples)
- HB_front.png, HB_right.png, HB_left.png, HB_back.png, HB_earR.png, HB_earL.png
  in `~/.hermes/images/` (scratch copies in out/fit2).
- Face remains the GNM-head face (front/right read intact; earlier white/blue artifacts were
  EEVEE-only, Cycles is clean).
- Right profile read: ear hair naturally breaks into tapered tendrils; close ear view still
  has a narrow visible gap/slab-like edge on the deepest preauricular strip (open item if
  owner wants tighter).

## Scripts
- `tests/assemble_hair_base.py` (append pass22 hair objects/materials, save hair_work.blend)
- `tests/add_ear_wedge_hair.py` (v11 patch generator; output hair_work_patch11.blend)
- `tests/render_hair_views.py` (Cycles/EEVEE portrait views; HAIR_BLEND/PREFIX/VIEWS env)
