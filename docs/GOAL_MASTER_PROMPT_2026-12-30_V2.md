# CHARMORPH INDIAN CHARACTER MASTER PROMPT V2
# Revised 2026-12-30 after owner annotation screenshots and direct audit of the reference pages.
# Supersedes docs/GOAL_MASTER_PROMPT_2026-12-30.md. Where V1 and V2 disagree, V2 wins.

## 0. How to use this file
1. This is the session goal and the contract. Follow it literally.
2. When a clause and your instinct disagree, the clause wins.
3. When this text and a reference image disagree, the image wins. Report the conflict.
4. After every pass report: what changed, the numbers, what still fails, and the comparison montage.
5. Never claim a stage done without:
   a. a side-by-side montage of the render against the ACTUAL reference page at an absolute path in section 3,
   b. a vision read of that montage,
   c. the numeric gates of section 6 written in the report.
6. Before every pass, list ~/Desktop again. Any new annotated screenshot is an owner correction and outranks this file.

## 1. The goal
Upgrade the CharMorph add-on so it produces a production-level (Houdini-level) Indian character that matches the reference woman of concept.pdf: a young Bengali woman, dry look only. Every stage is locked only when it matches the reference images at absolute paths below, at matched camera angle, matched tone and matched shape. Order:
1. Hair (stage 1). Currently in progress and failing the owner's annotated regions.
2. Face and skin (stage 2), including nose shape, brows, dark brown iris, skin tone and skin texture, via GNM geometry compatibility.
3. Body and figure match (stage 3) against the front, left profile, right profile and back turnarounds.
4. Clothing and accessories (stage 4): sari, blouse, border, pallu, bindi, earrings, bangle, bare feet.
5. Final full-character match (stage 5) across every reference view and every owner annotation.

## 2. Authority, tone, reporting
1. The owner's word overrides this file. A mid-turn correction stops the current action and gets applied first.
2. Reply language English only. Short lines, one item per line, numbered. No wide tables. No em dashes. No quotes from him as decoration.
3. Report only what a tool output, a render and a vision read verified. Unfixed things are named in the same message.
4. Do not narrate intentions. Every turn produces a concrete step or the final verified result.
5. Plain paths are not image delivery: attach with MEDIA:/absolute/path in chat. In the Blender GUI, show only when he asks.
6. Every step report carries numbers: curve counts, resolution, sample count, camera yaw/pitch/lens, control values, residual.
7. Do not ask permission inside the goal. Ask only when a decision belongs to the owner alone.
8. No "close enough", no "reads as", no proxy victory. The reference is the ruler, not the old summary.

## 3. Master references (absolute paths, open them in every judgement)
### 3.1 The source
- /home/riju279/Downloads/concept.pdf
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/concept.txt (extracted text)
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-000.png ... pg-045.png (extracted pages)

### 3.2 Dry target pages (the only skin, face, hair, body and clothing targets)
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-038.png
  Four-view full-body turnaround: front, left profile, right profile, back. No top view. Dry.
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-039.png
  Six face closeups, all frontal / downcast three-quarter. Panel 1 top-left at +14+18 is the neutral front. Dry. No true 90 degree profile.
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-041.png
  Four-view full-body turnaround: front, left profile, right profile, back. No top view. Dry.

### 3.3 Never targets for skin, face or look (wet pages, later separate task)
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-040.png (wet sari version; not a target)
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-042.png (wet woman)
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-043.png (wet man)
- /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-044.png, pg-045.png (rain)

### 3.4 Supporting crops
- /home/riju279/Documents/code/CharMorph/docs/locks/PROFILE_LOCK_2026-12-30.png (old lock panel; superseded by this file's rules, keep for history)
- /home/riju279/.hermes/cache/scratch/ref_p40_profile.png (profile crop from pg-040; hair-flow study only, not a skin target)
- /home/riju279/.hermes/cache/scratch/ref_p40_profile_head.png (head crop of the same)
- /home/riju279/.hermes/cache/scratch/rp_big.png (3x enlarged pg-040 profile)

### 3.5 Owner annotated screenshots (owner corrections, must be solved and checked each pass)
- /home/riju279/Desktop/charmorph_hair_pass22.png
  Profile view. Cyan scribble over the crown/top hair: crown clumps and jagged tips. Cyan outline in front of the ear from temple down the cheek, with a small loop on the cheek: thick sideburn slab plus second heavy lock, bare strip flagged between.
- /home/riju279/Desktop/charmorph_hair_pass.png
  Top perspective view. Seven cyan loops over the hair marking long light troughs/partings and narrow gaps between locks, plus one jagged patch on the right. One stray small oval in empty grid right of the head (ignore as a mark).
- /home/riju279/Desktop/charmorph_hair_pass2.png
  Side/rear three-quarter closeup. Large anterior loop on the temple/cheek skin in front of the ear. Dense scribble over top hair above and behind the ear. Tall loop immediately behind the ear over skin and wisps at the mastoid. Small loop over loose strands at the upper nape. Lower nape loop over wisps on the neck.
- /home/riju279/Desktop/charmorph_hair_pass20.png
  Extreme profile closeup. Loop around the nose (bulbous heavy tip and projection). Tall loop beside the dark hanging sideburn lock on the cheek/temple. Small circle on the cheek right of the sideburn tip. Far-right elongated loop on rear cheek/temple skin (coarse pebbled bump and red blotchiness).

## 4. Reference facts read DIRECTLY from the pages (image verified)
Correction notice: V1 section 4.3 was written from the pg-040 profile (wet page), not from the dry pages. Facts below come from opening pg-038, pg-039 and pg-041. Use these.

### 4.1 Hair, from pg-039, pg-038, pg-041
1. Part: a single narrow pale part line. pg-039: central midline part at the front hairline, continuing back over the upper scalp as a narrow pale line. pg-038/041: narrow centre or barely off-centre part at the front hairline only. No second part, no channels, no troughs.
2. Hairline: rounded and high on the forehead, softly irregular baby hairs at the temples; no fringe, no widow's peak, no straight edge.
3. Crown: smooth, flat, glossy, combed back, close to the skull, rounded skull silhouette with no added height and no bouffant. Only gap: the narrow part line. No large thinning gaps.
4. Side / temple: hair drawn smoothly back above the ear and around the temporal area; ear fully exposed; hair passes above and behind the ear and is tucked behind it. In front of the ear: no thick or long sideburn; only sparse short fine baby hairs and a clean temple hairline.
5. Tendril: the pages differ. pg-038 text read: no long deliberate face-framing lock. pg-041 profile: a thin loose curved tendril in front of the ear on each side falling along the cheek toward the jaw, a delicate wisp, not a curtain. pg-039: thin wispy single strands or small groups at the temples, longer S-curve on one side, shorter curls near ear/cheek. Ruling until the owner says otherwise: a thick sideburn or heavy lock is FORBIDDEN in every view; at most one thin fine wisp per side; the wisp is a single fine group, thin, S-curved, ending at lower cheek or jaw.
6. Back: hair gathered smoothly down into the bun, no part visible from the back; crown and rear scalp covered, sleek.
7. Nape: tidy hairline, a few short curly flyaway strands beneath and around the bun; no bare patches at the mastoid.
8. Bun: low, compact, rounded to slightly ovoid chignon, at the lower occiput / upper nape, below ear-top level, small to medium (pg-038 calls it small-to-medium, modest), centred, softly coiled with a few loose loops and short wisps; not a large ball, not on a thin stem, not high. V1's "medium-large" was wrong.
9. Finish: dry, matte-natural with soft sheen, not lacquered, not wet. Hair near-black.

### 4.2 Face and skin, from pg-039 and pg-041
1. Face: young South Asian woman, soft oval/round face, full softly rounded cheeks, medium-high smooth forehead, small rounded chin with modest projection, soft jaw (never angular), slender neck.
2. Brows: natural, dark, softly arched, moderate thickness. Not thick solid black slabs, not sparse.
3. Eyes: dark brown almond, slightly deep-set, soft upper-lid fold, normal opening, no staring white sclera. Iris dark brown (current render shows pale grey-green/hazel: WRONG).
4. Nose: medium size, bridge mostly straight with at most a very slight dorsal convexity, moderate projection, softly rounded neutral or slightly down tip, soft nostril/alar contour. NOT bulbous, NOT heavy, NOT strongly projecting, NOT Greek, NOT wide flat.
5. Lips: medium-full, slightly fuller lower lip, soft bow, closed neutral. Not thin, not pursed.
6. Skin tone: warm medium-brown to medium-deep brown with golden-olive undertone; even across face, neck and body.
7. Skin texture: visible fine pores around inner cheeks and nose, mild uneven pigmentation, subtle redness around cheeks and nose, soft under-eye, few faint marks; matte-dry finish with natural soft T-zone sheen; pg-041 notes natural dewy satin highlights on forehead, shoulders, upper chest. Fine and natural, NOT coarse pebbled bump, NOT strong red-orange blotches.
8. Accessories on the face: small maroon/dark-red bindi centred between the brows; small silver dangling earrings (jhumka style) in both ears; no nose jewelry; no necklace.

### 4.3 Body and clothing, from pg-038 and pg-041
1. Adult woman, upright relaxed standing pose, arms at sides, barefoot, medium-brown South Asian skin, same tone as face.
2. Sari: dark navy / charcoal-blue, broad maroon/burgundy border with narrow gold/tan woven stripes; pallu over the LEFT shoulder, hanging down the left side of the back with the maroon-gold striped end.
3. Blouse: fitted maroon, short sleeves, soft V/scoop front neckline, deep scoop/U back neckline; a narrow strip of lower-back/midriff skin visible above the sari in the back view.
4. Accessories: thin gold bangle(s) on the LEFT wrist; small silver dangling earrings; maroon bindi; barefoot. No necklace, no nose jewelry.
5. Finish: dry fabric, soft sheen, not soaked. Never use the wet sari page pg-040 as a clothing target.

## 5. The iron verification law (applies to every pass and every stage)
1. Open the actual reference image file first. This text is an index, not a substitute. If the text and the image disagree, the image wins and the disagreement is written in the report.
2. Camera angle must match. For each judgement, name the reference view (front, left profile, right profile, back, frontal closeup, downcast three-quarter from pg-039), set the render camera to the same view with the same framing and lens, and render at the same head height in frame. A render from a different angle is not evidence and does not count.
3. Every verdict uses a montage: reference crop on the LEFT, our render on the RIGHT, same pixel height, same view label written on the montage. Save every montage under /home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/compare/ with the reference page name in the filename. No montage, no verdict.
4. Vision gate: read the montage itself (not the bare render), against the actual page, and state pass or the exact mismatches. A number alone never passes a stage.
5. Numeric gates that accompany the vision read (report all that apply):
   a. Hair coverage: 0 uncovered cells above the hairline band.
   b. Hair penetration: 0 curve points inside the body mesh.
   c. Hair silhouette per view: hair-mask silhouette IoU against the reference crop at matched view, target >= 0.92.
   d. Skin tone: Lab (CIE L*a*b*) difference against a cheek patch and a neck patch of the reference page; mean DeltaE2000 <= 5 and p95 <= 10 at matched lighting.
   e. Face geometry: landmark RMS in pixels against the pg-039 neutral front panel (already have fit_face2.py); and profile line overlay against the pg-038/041 profile crop.
   f. Body: height and silhouette IoU per turnaround view against pg-038/041, target >= 0.92 at matched view.
   g. Bun: bun width / head width ratio measured on the pg-038 or pg-041 back view, within 10 percent.
6. A pass is written only as: view, montage path, numbers, vision verdict. Anything else is not a pass.

## 6. Stage plan and acceptance gates
### Stage 1: Hair (in progress; fix the owner's annotations first)
1. Crown / top continuity (annotation: pass22, pass2, top loops in pass). Defect: long partings/troughs visible from the top and jagged upright clumps. Target: ONE narrow part line, smooth continuous crown close to the skull, low lift, rounded silhouette, no channels, no upright spikes. Remove or merge the sub-clump splits that open channels over the crown and back; part swirl and centre crossover must not create a second gap. Verify from top, front, both profiles and back against pg-038/041 (no top view exists; top passes by satisfying the one-part smooth-crown rule read from the three views).
2. Temple and sideburn (annotation: loops in front of the ear in pass22, pass2, pass20). Defect: thick dark sideburn slab plus a second heavy lock with a bare strip between. Target: hair smooth back above the ear, flat temple, short baby hairs only; at most one thin fine wisp per side (ruling in 4.1 item 5); ear fully exposed.
3. Behind ear and nape (annotation: three loops in pass2). Defect: bare skin at the mastoid, sparse clumped wisps. Target: behind-ear covered and tucked, tidy nape hairline with a few short wisps under the bun.
4. Bun (not annotated, found on re-reading): reduce from medium-large to compact small-to-medium low chignon; measure the ratio against pg-041 back view.
5. Keep: flow direction up and back, no fringe, sides flat, neck clean, penetration 0, coverage 0 holes above the hairline, locked PBR material (melanin 1.0, redness 0.10, rand_c 0.05, rand_r 0.10, roughness 0.62, coat 0.0, radial 0.65, ior 1.45, HUANG/MELANIN).
6. Lock only when the montages for front, left profile, right profile, back and top-rule pass AND the owner has seen them.

### Stage 2: Face and skin (do not touch hair unless a face fix requires it)
1. Open problem: the CharMorph slider head cannot reach the reference identity. The GNM-fitted head mesh must come in as geometry (replace the head or transfer the fit); no slider stacking from zero. Existing work: /home/riju279/.hermes/cache/scratch/gnm-research/face/ (face_landmarker.task, landmark_bary.json, fit_face2.py, final_controls.json, fit_face2.log). Recover the pre-crash realistic GNM face recipe from session history; do not re-derive by feel.
2. Nose: fix to reference profile (straight bridge, slight convexity only, moderate projection, soft rounded neutral/slightly down tip). Compare on a matched profile montage against pg-038 and pg-041 profile panels.
3. Eyes: dark brown iris, normal lids, no staring sclera. Current pale grey-green iris is wrong.
4. Brows: replace the thick pasted slab style with a natural dark softly arched brow; judge on a full-look montage against pg-039 panel 1.
5. Skin: match tone (DeltaE gate) and texture: fine pores, subtle redness inner cheeks/nose, matte-dry with soft T-zone sheen. Reduce the current coarse pebble bump and red-orange blotches.
6. Accessories on face: small maroon bindi centred between brows; silver dangling earrings. (May be modelled here or in stage 4, but must be present before the face stage is called locked.)
7. Judge on full-look renders only (skin, brows, dark iris applied) as montages against pg-039 and the profiles of pg-038/041.

### Stage 3: Body and figure
1. Do not change the body while hair or face is open. Once stages 1 and 2 are locked, check the body at matched views against pg-038/041: height, shoulder width, waist, hip, posture, arms at sides in the reference. Measure silhouette IoU and report.
2. Skin tone and texture continuity on arms, neck, feet.
3. Any body change is its own pass with montage and numbers.

### Stage 4: Clothing and accessories (after stage 2 lock; hard, own reference study)
1. Sari drape, blouse, border pattern, pallu placement over the left shoulder down the back, bare feet, bangle, earrings, bindi per section 4.3.
2. Dry fabric only. Wrinkle and drape study from pg-038/041; no wet look, pg-040 is forbidden as a target.
3. Verify front, both profiles and back with montages and silhouette IoU.

### Stage 5: Final match
1. Every owner annotated region cleared; every stage montage passes; the full character with hair, face, skin, body, clothing and accessories matches pg-038 and pg-041 at all four views and pg-039 at the face closeups.
2. Owner sees the final scene in his open Blender and the montages in chat before "done".

## 7. Environment, tools, how things run
1. Repo: /home/riju279/Documents/code/CharMorph, branch agent-mcp-upstream. Commit and push every working pass.
2. Sandbox: /home/riju279/.hermes/cache/scratch/charmorph_agent_test
   bpy_bridge.py starts the live Blender session with the add-on; bcall.py calls agent_api; run_copies.py is the driver; renders go to out/fit2/; montages go to out/compare/.
3. looks/bengali_woman_clean.json (body controls only).
4. scripts/addons/CharMorph/agent_api.py is the sandbox copy. After every repo patch: cp agent_api.py /home/riju279/.hermes/cache/scratch/charmorph_agent_test/scripts/addons/CharMorph/agent_api.py
5. Bridge: cd ~/.hermes/cache/scratch/charmorph_agent_test && rm -f bridge_ready2.json && BLENDER_USER_CONFIG=$PWD/cfg BLENDER_USER_SCRIPTS=$PWD/scripts CHARMORPH_BRIDGE_READY=$PWD/bridge_ready2.json .venv/bin/python bpy_bridge.py (background). Wait loop up to 90 times 2 s for bridge_ready2.json. Any agent_api change needs a bridge restart (process_manage kill may need two calls). Never two bpy sessions on one scene.
6. Renders: Cycles CPU, head crop size 0.24, 768 px, 32 spp, yaw 0/90/180; ear crop size 0.20 1024 px; for reference match add whatever camera the view requires and record yaw/pitch/lens.
7. Python: never bare python3. Use .venv for bridge calls; uv run --with for image tools.
8. GPU law: no in-process GPU work; one GPU user at a time; bridge and previews CPU Cycles/EEVEE.
9. Showing the owner: when he asks to see, save the scene and open it in his flatpak Blender with display env from a Firefox process; never headless-edit a .blend his window holds.

## 8. Current scene and code state (V2, 2026-12-30)
1. Character Vitruvian, female, 162 cm; look with 8 body controls; mesh cm_vitruvian 173,928 verts; skin UDIM.Skin, groups VitruvianSkin, CharMorphSettings; colour attrs are CharMorph's masks, untouched; skin verified clean by skin_audit.
2. Lighting locked: cm_key 46 W at (-1.45, -0.95, 0.20) size 0.90 warm; cm_fill 22 W at (1.15, -0.85, 0.00) size 1.40 cool; cm_rim 40 W at (0.50, 1.10, 0.60) size 0.60; cm_bounce 16 W at (0.0, -1.35, -0.22) size 1.3 warm; world cm_studio_world grey 0.38 strength 0.45.
3. Hair build at pass 22: 326 guide clumps, 14,804 guide points; base cm_children_py k63 20,538 curves; outer cm_hair_outer 6,520; fuzz cm_hair_fuzz 2,548; temple cm_hair_temple 3,360; total 32,966. Latest gates: penetration 0; coverage 82 holes, 0 above el 8.
4. agent_api.py carries make_hair_clumps (great-circle arc with part swirl, bridge/low-band raised roots, temple roots el 15-22, bun plug), make_hair_copies (min_clear clamp radial from hair centroid, sub_clumps, az_keep, wave, length_var), hair_pbr_material, hair_coverage_probe, hair_penetration_probe (radial test), render_portrait, skin_audit.
5. V1 facts now corrected: bun small-to-medium compact (was medium-large); one narrow pale part line (not open cleft); no thick sideburn (thin wisp at most); skin texture finer; iris must be dark brown; bindi and jhumka earrings exist on the reference.

## 9. Known mistakes and standing rules
1. Fringe over the forehead: forbidden; strands rise up and back.
2. Uniform lift helmet: lift only front/crown; sides flat and close.
3. Random flyaway layer standing in for designed flow: forbidden; place strands explicitly.
4. Oversized bun on a stem: forbidden; compact low chignon per 4.1 item 8.
5. Bare scalp crescent above/behind ear: cover; probe must show 0 holes above hairline.
6. Bare tan band at temple: cover with temple guides; re-check.
7. Hair penetrating neck/jaw: zero points inside after every build.
8. Grey or golden hair highlight: locked PBR values only.
9. Dual tone face/neck: keep cm_bounce; check in vision every pass.
10. Ugly facial structure from stacked sliders: never stack from zero; bring GNM geometry in.
11. Bushy brow slabs: replace the brow asset; natural arched brow.
12. Body shots: never send bare body renders; head, hair, neck only until stage 3 is asked.
13. Wet page used as target: forbidden; dry pages only.
14. Claiming success on a proxy number: only montage plus vision plus numbers passes.
15. Judging with missing pieces: full look (skin, brows, dark iris) before any face verdict.
16. Wrong code in bridge: patch repo, copy to sandbox, kill twice if needed, restart, wait ready, run.
17. Old CharMorph Back1 hairstyle in scene: pop hair from look; hide non-cm_hair hair objects.
18. Calling clean skin a burn: run skin_audit and a bare-head render first.
19. Changing body while hair/face open: forbidden.
20. NEW: comparing against the written V1 summary instead of the actual page images: forbidden; open the absolute path every time.
21. NEW: judging a view from a different camera angle: forbidden; match the reference view first.
22. NEW: treating the top view as reference-verified: no top view exists in the reference; top passes by the one-part smooth-crown rule from the three views.
23. NEW: leaving top-view troughs/channels in the crown: forbidden; the crown must read as one continuous mass from the top too.
24. NEW: heavy sideburn slab or double cheek lock: forbidden; short baby hairs, optional single thin wisp.
25. NEW: bare skin at the mastoid or clumped nape wisps: forbidden; covered behind ear, tidy nape hairline.
26. NEW: pale grey/hazel iris: wrong; dark brown.
27. NEW: coarse pebbled skin bump and red-orange blotches: wrong; fine pores, subtle redness, olive-golden brown.
28. NEW: reading annotations from an old script summary instead of the Desktop files: forbidden; re-list ~/Desktop before each pass.

## 10. Forbidden shortcuts
1. No parameter sweeps on the same broken structure.
2. No random scatter standing in for designed flow.
3. No face control stacking from zero.
4. No stage lock from a number alone or from a render without its reference montage.
5. No bare body renders; no wet reference as target.
6. No unverified claims; no intentions narrated as progress.
7. No new one-off scripts where the driver and agent_api fit; extend agent_api with a documented parameter.

## 11. Loop for every pass
1. Name the one defect and the reference fact (with the absolute page path) it violates.
2. Change one structural thing; do not twiddle numbers on the same structure more than twice.
3. Commit and push; copy agent_api.py to sandbox; restart bridge if code changed.
4. Run; capture counts; render the needed views at matched cameras; build montages in out/compare/.
5. Read the montage with vision against the actual page; name what improved and what failed.
6. Run the numeric gates; write every number in the report.
7. Lock a stage only when montage, vision, numbers and owner seeing it all pass.

## 12. First actions in a fresh session
1. Read this file fully, then open the actual pages at the absolute paths in section 3.
2. Re-list ~/Desktop for any newer annotated screenshots; open each and list its marks.
3. Check bridge state and last commit; copy agent_api.py to sandbox; restart cleanly if unsure.
4. Run one bare-head isolation render to confirm skin and lighting unchanged.
5. Build the first comparison montage (current profile vs pg-041 profile panel) to establish the measurement pipeline before touching hair.
6. Start stage 1: fix the crown channels first, then the sideburn/temple, then behind-ear/nape, then bun; one structural change per pass; every pass ends with a montage and the gates.
