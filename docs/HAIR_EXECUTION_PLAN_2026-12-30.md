# Character / hair execution plan (30 Dec 2026)

## Reference facts (read off the concept sheet, pages 038-042)
- Hairstyle: black hair, straight centre (slightly off-centre) part, slicked BACK from the forehead;
  side sections sweep back and slightly DOWN around temples, behind the ears; all mass converges at the back.
- Bun: low-to-mid-low occipital/nape bun, centred at the back at lower-ear/upper-neck level in profile;
  medium-large, rounded, roughly half the width of the back of the head; loosely coiled chignon with visible coil.
- Loose: S-curved tendril in front of each ear (cheek to upper neck), fine baby hairs at temples,
  small flyaway loops around the bun and nape. No loose length over the shoulders.
- Hairline: high, softly rounded, slight centre dip, smooth sweep from forehead over temple to the ear;
  ears fully exposed; clean nape hairline.
- Face (for shape work): late 20s East Indian woman, oval/round face, dark brown eyes, defined brows,
  straight-to-rounded nose, full closed lips, small maroon bindi, silver jhumkas; calm slightly melancholic rest face.

## Houdini reference method (video mrLDm3azDJE) kept as pipeline
1. BLOCKOUT: UV-mapped hair blocks (tubes). We build blocks as clump primitives (bundles of tapered spindle
   strands around a spine, per-clump colour attribute cm_clump_col -> cm_clump_preview material).
2. GUIDES: slice each block along its length (UV V), scatter points per slice with a stable ID,
   connect equal IDs across slices -> guide curves that follow the block volume.
3. CHILDREN: copy profile points per guide point with orient attribute, ID per child strand, connect ->
   child hairs; resample for quality.
4. QUATERNARY: twist (quaternion multiply on orient), curl (off-centre profile + rotation), blend twist/curl
   with rest position, colour ramps, per-strand random.

## Current state (code)
- agent_api.make_hair_clumps: 13 clumps x 5 strands, 28 pts/spine (steps_front 24), a0_front 6 deg, a0_side -6,
  bun knot at T (tail_len 0), per-clump colour attr. Renders C1_eevee.png.
- make_hair_blockout (voxel tube union) = rejected. make_guide_hair (roots march to point) = rejected.
- render_portrait(engine=EEVEE|CYCLES); skin sliders Pore Strength .3 / Coat Weight .1 / Fuzz Weight .1 in place.
- Face controls still old/boyish: EyeBagsProminence .54, BuccalFat -.21, brow ridge .6, wide-open lids, jaw .6/.4.

## Execution order (interleave content generation with add-on work)

### P0 Reference extraction (1 pass)
- Crop each sheet view (front, profile L, profile R, back, expression grid) at full resolution; measure with
  pixel coordinates: hairline height above brow, part line, bun centre height, bun diameter / back-head width,
  tendril length. Keep these numbers as the fit targets (not eyeballed).

### P1 Face shape (controls only; content + check loop)
- Set young-female controls: EyeBagsProminence ~0.1, EyeBagsSize ~0, BuccalFat +0.25, brow ridge raise
  down (0.1-0.2), Jaw_Definition ~0.25, Jaw_Mandible ~0.1, Jaw_Width keep -0.43, Chin_Height -0.2,
  Lips volumes up, Eyes_UpperLidOpenness ~0, LowerLidOpenness ~0, Eyes_Size ~0.1.
- Render 1024 EEVEE front, compare with sheet crop (same vision check list), adjust 2 rounds max.

### P2 Blockout fitted to the sheet (content + add-on helper)
- Roots: derive hairline curve from head geometry + measured hairline height; place 12-16 clump roots along it.
- Flow: centre part -> two side groups (no centre clump): each spine ray-cast arc from hairline over the scalp,
  sweeping back and slightly down behind the ear, converging at T = low occiput bun centre.
- Bun: separate bun clump cluster (5-6 short spiral clumps around T, coil radius = measured bun radius ~half
  back-head width), so the mass reads from profile/back.
- Strands per clump 5-6; spine 28-36 points; radius spindle (root ~0.35, mid 1.0, bun 0.9), radius_mid ~0.014.
- Wisps: 2 temple tendrils + 4-6 nape flyaways as thin single strands (0.004 radius).
- Check: render EEVEE front + profile + back (yaw 0/90/180) with debug colours; compare to sheet;
  also collision check: minimum distance from every spine point to skin >= radius (report mm).

### P3 Guides on block (Houdini slice method, Geometry Nodes)
- Implement block -> guides: slice by ring parameter t (attribute on block strands), scatter points per ring
  with stable ID, connect same IDs -> guide Curves object parented to character with attachment surface.
- Output guides count ~ 60-120; verify guides stay on block surface (max deviation).

### P4 Children + styling
- Interpolate Hair Curves from guides (density), Redistribute points, Clump, Comb/Puff equivalents,
  Set Hair Curve Profile (taper), Frizz/Noise small, colour (melanin ramp).
- Wire to CharMorph look JSON: hair section = {"style": "cm_guides", ...} togglable; sliders exposed for
  density, clump factor, frizz, wisps, so artist (UI) and agent (MCP set_skin-style) both control.

### P5 PR
- Branch: hair-blockout-guides; files: agent_api (make_hair_clumps, block->guides, apply), lib/materials untouched;
  UI panel sliders; tests; docs; before/after renders in 3 views.

## Rules for every loop
- One variable per render; same camera/lights; record numbers (verts, faces, min clearance, check list hits).
- Content step must produce a comparison image (sheet crop vs render) before next code change.
