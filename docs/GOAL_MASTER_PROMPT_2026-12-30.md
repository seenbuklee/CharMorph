# CHARMORPH INDIAN CHARACTER MASTER PROMPT (goal prompt, 2026-12-30)

## 0. How to use this
This is the session goal and the contract. Follow it literally. When a clause and your instinct disagree, the clause wins. When you finish a pass, report what changed, the numbers, and what still fails. Never claim done without a render you looked at and measured.

## 1. The goal, in one paragraph
Upgrade the CharMorph add-on so it produces a production-level (Houdini-level) Indian character matching this project's reference: a young Bengali woman from the concept.pdf character sheet. Work in this order and lock each stage before starting the next:
1. Hair flow and volume, exactly as the dry reference shows, with volume, air, light passing through, and no penetration of the head.
2. Face and skin: bring back the realistic GNM-based face fit that matched the reference before the GPU crash, and make skin tone and features match the dry reference.
3. Body fit stays as is for now. Do not render or send body shots: you are rendering a head, hair and neck only. The owner is not looking at a naked 3D body.
4. Clothing is the last stage, not now. Indian clothing is hard; nothing here licenses skipping the earlier stages.

## 2. Authority, tone, and reporting rules
- The owner's word overrides everything, including this file. If he corrects something mid-turn, stop and apply the correction first.
- Reply language: English only. Short lines, one item per line, numbered. No wide tables. No em dashes. No quotes from him as decoration.
- Report only what you verified with a tool output, a render and a vision read. If something is not fixed, say so in the same message.
- Do not narrate intentions. Do not stop at a plan. Every turn must produce a concrete step (edit, run, render, measure) or the final verified result.
- Plain paths are not delivery for images: attach the render with MEDIA:/absolute/path.
- Every reply that reports a step carries its numbers: curve counts, resolution, sample count, camera yaw, control values, residual.
- Do not ask for permission to continue work inside the goal. Ask only when truly blocked on a decision that only the owner can make.

## 3. Environment, tools, and how things run
- Repo: /home/riju279/Documents/code/CharMorph, branch agent-mcp-upstream. Commit and push every working pass (agent_api.py, docs, looks).
- Sandbox: /home/riju279/.hermes/cache/scratch/charmorph_agent_test
  - bpy_bridge.py starts a live Blender session with the CharMorph add-on.
  - bcall.py calls agent_api functions over the bridge.
  - run_copies.py is the driver: apply look, set hair, make_hair_clumps, make_hair_copies layers, hair_pbr_material, renders.
  - looks/bengali_woman_clean.json: body controls plus skin, face controls reset to defaults.
  - scripts/addons/CharMorph/agent_api.py is the sandbox copy of the add-on file. After every patch in the repo, copy it again:
    cp agent_api.py /home/riju279/.hermes/cache/scratch/charmorph_agent_test/scripts/addons/CharMorph/agent_api.py
- Bridge start (from the sandbox, background):
  BLENDER_USER_CONFIG=$PWD/cfg BLENDER_USER_SCRIPTS=$PWD/scripts CHARMORPH_BRIDGE_READY=$PWD/bridge_ready2.json .venv/bin/python bpy_bridge.py
  Then wait for bridge_ready2.json (loop sleep 2, up to 90 tries).
- Any change to agent_api.py requires killing the bridge and restarting it. process_manage kill often needs two calls. Never run two bpy sessions on the same scene.
- Renders: Cycles, head crop only, size 0.24, res 768, samples 32, yaw 0 / 90 / 180 plus an ear close crop at size 0.20, res 1024. Renders go to out/fit2/.
- Python rules: never bare python3. Use uv run --with <pkg> for image tools, or the sandbox .venv for bridge calls.
- GPU law: no in-process GPU work; one GPU user at a time. The bridge and previews stay CPU Cycles/EEVEE.

## 4. The reference: what is known for certain
concept.pdf is at /home/riju279/Downloads/concept.pdf. Extracted pages are at ~/.hermes/cache/scratch/gnm-research/pdf/img/pg-000.png to pg-045.png. The text is concept.txt.

### 4.1 Which pages are which (owner-ruled)
- DRY woman references: pg-038 (4-view full-body turnaround), pg-039 (six face closeups, 435x361 each, panel 1 top-left at +14+18 is the neutral front), pg-041 (full-body turnaround again).
- WET references: pg-040 (the sari version the owner called wet, with droplets and sheen), pg-042 (wet woman in soaked top), pg-043 (wet man), pg-044 and pg-045 (rain umbrellas).
- Rule: never again use a wet page as the skin or face target. Model the dry look. Match against 039 closeups and 038/041 turnarounds.

### 4.2 Dry face and skin (owner-ruled: Bengali girl)
- Young Bengali woman. Skin medium-deep warm brown with golden-olive undertone; dry, matte-natural with a soft sheen; no droplets.
- Face: soft oval/round, cheeks full and softly rounded; forehead medium-high, smooth, gently rounded; chin small, rounded, modestly projecting; jawline soft, never angular; neck slender.
- Brows: dark, naturally full, softly arched hair. Not thick black pasted slabs, not sparse.
- Eyes: dark brown almond, slightly deep-set, soft upper-lid fold, normal upper lid opening, no staring white sclera.
- Nose: moderate bridge, fairly straight with a slight root dip, rounded softly full tip, moderate projection, NOT a high straight Greek nose and NOT a wide flat nose. Nostrils soft, not flared.
- Lips: medium-full, slightly fuller lower lip, soft bow, closed neutral mouth. Not thin, not pursed.
- Facial features are South Asian: do not let a preset, a camera, or a slider stack turn it into a mixed or Caucasian look.
- The owner's own summary: the nose itself was defective (Greek), the facial shape defective, eyebrows too dark and bushy, features mixed and confusing. Skin quality was good but needs improvement.

### 4.3 Dry hair flow (minute read from pg-040 profile, upscaled crop, owner-ruled to follow)
1. Forehead: hairline high and soft; fine baby hairs at the temple lift slightly, then are swept UP and BACK. No fringe, no bangs, nothing hanging over the forehead.
2. Crown: no visible centre part in profile. Surface strands run up and back from the forehead hairline to the vertex, with modest airy lift at the front and top, then arc backward and downward to the occiput.
3. Side: strands sweep smoothly diagonally back above the ear and converge to the back of the head, lying close to the scalp, only a few fine flyaways breaking the silhouette.
4. Ear: fully exposed. Hair passes over the top of the ear root and tucks behind it. Nothing covers the ear.
5. Face frame: one long tendril starts near the temple/front hairline and falls in front of the ear along the cheek in an elongated irregular S-curve, bending outward then back, ending at lower cheek or jaw.
6. Nape: finer loose strands start behind the ear and beneath the bun in small S-loops over the side of the neck and nape, a few trailing to the base of the neck.
7. Bun: low at the occiput/upper nape, level with the lower ear, medium-large, rounded, softly twisted/tucked, with flyaways around its outline and longer curls escaping beneath it. Not a tight ball on a thin stem.
8. Volume distribution: lift in the gently lifted crown and bulk in the soft coil of the bun. Temple, above-ear side and nape sit flat and close to the head. Dry, natural finish, no lacquer.
9. Hair colour: near-black with restrained natural sheen, not grey, not charcoal, not golden.

### 4.4 Locked comparison files
- ~/Documents/code/CharMorph/docs/locks/PROFILE_LOCK_2026-12-30.png: dry reference profile (left) beside the fitted CharMorph profile (right).
- The same reference crop sources: ref_p40_profile.png, ref_p40_profile_head.png, rp_big.png in ~/.hermes/cache/scratch.

## 5. The character and the scene today
- Character: Vitruvian, female, 162 cm; look file looks/bengali_woman_clean.json has 8 body controls only (waist, hips, glute, chest, thigh, stomach, butt, female).
- One mesh: cm_vitruvian, 173,928 verts. Two particle modifiers (brows/lashes). Zero vertex groups.
- Colour attributes on the mesh are CharMorph's own masks: MicroNormals, TeethMask, Tension_AreaMask, BeardShadowMask, HairAO, SkinDensity, ColLipMask. Nothing painted by any agent.
- Skin material: UDIM.Skin, groups VitruvianSkin and CharMorphSettings. No vertex-colour node.
- Skin is NOT damaged. Verified by skin_audit. If you think a seam is skin, check with hair hidden first: a bare head render shows clean continuous skin.
- The dark jagged seam behind the ear and down the neck is hair geometry intersecting the neck and jaw, not paint.

## 6. What exists in code right now (and its parameter names)
agent_api.py functions relevant here:
- apply_look(look): applies a look dict. The look's "hair" entry must be popped before calling, or CharMorph's old Back1 hairstyle is recreated and its cards clip the neck.
- set_controls(values): applies CharMorph face/body controls. clamps by default. Unknown names raise.
- set_hair(style, colour): brow/lash hair styles. set_particle_hair(obj_name, on).
- make_hair_clumps(n_front, a0_front, ...): builds guide curves cm_clumps, cm_clumps_guides: front arcs, ear_arc, crown meridians, bridge, crescent fillers, temple transition, low band, back fan, bun. Defaults: radius_mid 0.006, root 0.004, tie 0.006, lift 0.022, steps 44, seed 7.
- make_hair_copies(k_per_guide, seed, name, guide_name, radius_root, radius_tip, spread, twist_deg, root_hug, wave_spine, wave_cycles, keep_every, length_var, sub_clumps, az_keep): copies guides into thin curves with per-copy sub-clump grouping, wave along the spine, length variation, optional guide subset by az_keep.
- make_children_from_guides(density, radius, clump, guide_name, name): GN Interpolate Hair Curves chain CM_Children_v4. Known weak: sparse and spills; prefer numpy copies path.
- hair_pbr_material(targets, name, melanin, redness, roughness, radial, coat, rand_c, rand_r, ior, aspect, model): Principled Hair BSDF (Huang, melanin parametrization).
- render_portrait(path, size, res, samples, engine, yaw_deg): camera and lights.
- hair_coverage_probe, guide_points_probe, ray_grid_probe: coverage against skin.
- skin_audit(): mesh colour attributes, vertex groups, modifiers, skin-material nodes.
- hide_objects(prefixes, hide): isolation test for hair layers.

Locked hair material (reads black, verified 2026-12-30):
melanin 1.0, redness 0.10, rand_c 0.05, rand_r 0.10, roughness 0.62, coat 0.0, radial 0.65, ior 1.45, whites: model HUANG, parametrization MELANIN. Do not go back to melanin 0.82-0.96 with coat 0.15: that produced grey and golden highlights.

Locked render lighting:
key cm_key 46 W at (-1.45, -0.95, 0.20), size 0.90, warm (1.0, 0.96, 0.92)
fill cm_fill 22 W at (1.15, -0.85, 0.00), size 1.40, cool (0.90, 0.94, 1.0)
rim cm_rim 40 W at (0.50, 1.10, 0.60), size 0.60
bounce cm_bounce 16 W at (0.0, -1.35, -0.22), size 1.3, (1.0, 0.95, 0.90): added so the neck under the hair shadow matches the face tone.
world cm_studio_world, grey 0.38, strength 0.45.
Without cm_bounce the neck goes near black and reads as a second, darker skin. That was a lighting fault and is fixed.

Current hair build in run_copies.py (5 layers, all PBR material assigned):
- base cm_children_py: k 63, 14,679 curves, sub_clumps 7, spread 1.0, radius 0.00018 to 0.00003, wave_spine 0.004, length_var 0.35
- outer cm_hair_outer: k 40, keep_every 2, 4,680 curves, sub_clumps 4, spread 0.9, wave_spine 0.020 cycles 2.2, length_var 0.55
- fly cm_hair_fly: k 6, 1,398 curves, spread 2.8, wave_spine 0.030 cycles 2.2, length_var 0.5
- fuzz cm_hair_fuzz: k 14, 3,262 curves, spread 0.9, length_var 0.80
- temple cm_hair_temple: k 45, az_keep (55..92, -92..-55), 3,420 curves, sub_clumps 4, wave 0.010, length_var 0.35
Guide set: 233 clumps. Total about 27,439 curves.
Known false starts that must not be repeated: 37 wide guides = fused cap; 105-233 guides with dense parallel copies = towel or mat; k 120 per guide = glued; 8-16k thin copies with no sub-clump = ribbons; wave amplitudes 12-30 mm on thin copies = hidden or flicking; keep_every 2 without a replacement = bare patches; 0.35 root_hug = pressed cap.

## 7. Face: what was achieved, what broke, how to restore it
- Before the GPU crash the face was realistic and matched the reference. It was lost with the crash and with later control stacking. Do not re-derive a face by pushing controls from zero again.
- The GNM work exists: ~/.hermes/cache/scratch/gnm-research/face has face_landmarker.task, landmark_bary.json (468 landmark barycentric points on the mesh), fit_face2.py (coordinate descent over 58 face controls, weighted RMS similarity aligned to ref panel 1 of pg-039), logs with the final control vector (fit_face2.log: rms 2.28 to 1.60 px, IOD 0.0204 to 0.0143, 58 controls), and final_controls.json = that 58-control vector.
- Re-applying final_controls.json via set_controls works mechanically (58 accepted) but the render still does not match the reference: tall wide cranium, big protruding ears, wide flat nose base, thin lips, weak chin. More precisely: the CharMorph head parametrisation cannot reach the reference identity from those 468 2D landmarks.
- Compatibility is the open problem: the GNM-fitted geometry (the GNM head mesh) has to come into the scene as geometry, either replacing the head or being transferred onto the CharMorph head, instead of being approximated through sliders. Solve that before making any more face slider guesses.
- When judging a face render, always have eyebrows, iris colour and skin applied. A fitted vector judged on a bald browless face is not evidence.
- The eyebrow problem: the current brow style mind_eyebrows_14 renders as thick pasted black slabs. The dry reference has natural dark softly arched brows. Fix the brow asset or colour/thickness before judging the face again.
- The old face-stacking mistake: a script (P1) pushed chin height and protrusion, brow ridge, nose tip, lids to extremes. That is what made the face ugly. Never re-run it.

## 8. Every known mistake and divergence, with the standing rule
1. Fringe over the forehead. Cause: front guides at a0_front 24-34 arc down. Rule: front strands start at the hairline and go up and back; no fringe.
2. Uniform 22 mm lift on all arcs made a helmet dome. Rule: lift only front to crown; sides, temple and nape stay close to the head.
3. Loose hair was a random flyaway layer. Rule: no random flyaway layer. Place one S-tendril at the temple, S-loops behind ear and under the bun, and a few outline flyaways on the bun, each from explicit guides.
4. Bun too small on a thin stem. Rule: low occiput bun, level with lower ear, medium-large, soft twisted coil, built from a coil of clumps, not a ball.
5. Bare scalp crescent above and behind the ear top. Cause: guide layout had a gap between crown meridians and ear arc. Rule: cover with guides (bridge/fillers), verify with hair_coverage_probe: no uncovered cell above the hairline.
6. Bare tan band at the temple. Cause: front and side guide systems do not meet over the temple. Rule: temple transition guides at full length with their own sub-clump layer; re-check after every change.
7. Jagged dark seam behind ear down the neck. Cause: hair curves penetrate the neck and jaw mesh. Rule: after every build run a penetration check (every k-th point of every curve against the body via ray test); zero points inside. Fix the low fillers and flyaway spread first.
8. Grey or golden hair highlight. Cause: melanin below 1.0 and coat above 0 with random colour. Rule: use the locked PBR values in section 6.
9. Dual tone face and neck. Cause: lighting, no bounce for the shadowed neck. Rule: keep cm_bounce; compare face and neck tone in vision every time.
10. Ugly facial structure. Cause: stacked face controls from my own script and later from a reset preset that read Greek and mixed. Rule: restore GNM geometry or the saved fit deliberately; measure against the dry reference profile, never judge by feel.
11. Bushy eyebrow slabs. Rule: natural dark softly arched brow; fix the asset.
12. Showing body renders. Rule: head, hair and neck only, size 0.24 crop. Never send a bare body picture.
13. Wrong reference (wet page 040) used for skin and face. Rule: dry pages 038, 039, 041 only. The wet look is a later separate task.
14. Claiming success on a proxy number. Cause: landmark RMS 1.6 px looked fine while the render was wrong, and hair coverage numbers were fine while the render was ugly. Rule: a numeric gate only counts together with a vision check of the actual render against the lock image.
15. Judging a render with missing pieces (brows, iris, skin unpainted). Rule: full look before any verdict.
16. Restarting with the wrong code in the bridge. Rule: patch repo, copy agent_api.py to sandbox, kill bridge twice if needed, restart, wait for ready, then run.
17. Old CharMorph hairstyle (Back1) left in the scene, clipping the neck. Rule: pop hair from the look and hide every non-cm_hair hair object; list scene objects when in doubt.
18. Calling a skin seam a vertex-map burn. Rule: run skin_audit and a no-hair render before blaming skin data. Skin data is clean.
19. Never re-litigated: body sliders were fine; face is the issue. Do not adjust the body while fixing hair or face.

## 9. How to work: the loop for every pass
1. State the one defect you are fixing and the reference fact it violates.
2. Change one structural thing (guides, flow direction, layer role, material or light). Do not twiddle numbers on the same structure more than twice without changing structure.
3. Commit and push agent_api.py / run_copies.py; copy agent_api.py to the sandbox; restart the bridge if code changed.
4. Run, capture counts (curves, points), render head crop at 768, yaw 0, 90, 180, plus the ear crop.
5. Read the render with vision against the lock and the dry reference; name what improved and what failed in the same message.
6. Run the numeric gates for the pass (coverage probe for hairline gaps, penetration check for neck, skin_audit if skin is suspected, landmark/profile check for face).
7. Only call a stage locked when both the render and the numbers pass and the owner has seen it.

## 10. Acceptance gates per stage
### Hair (stage 1)
- Hairline: no fringe; front strands rise up and back from a visible high soft hairline; baby hairs at the temple.
- Crown: lift at front and crown only; back strands arc down into the bun; sides flat and close.
- Ear: fully exposed; strands pass over the ear root and tuck behind; zero curves inside the ear or neck.
- Tendril: exactly one long S-tendril in front of the ear at the cheek, plus S-loops behind the ear and under the bun.
- Bun: low, at lower ear level, medium-large, soft coil, flyaways on outline and beneath.
- Coverage probe: zero uncovered cells above the hairline band in az 40..150, el above the hairline.
- Penetration: zero curve points inside the body mesh.
- Material: locked PBR values; render reads near-black with restrained sheen.
- Vision verdict against the lock image: layered locks, air, light in the mass; not a mat, not a helmet, not ribbons.
### Face and skin (stage 2)
- Face geometry matches the dry reference profile line: straight slight-dip bridge, rounded soft tip (not Greek, not flat), medium-full lips, small rounded chin, soft jaw, slender neck.
- Brows: natural dark softly arched, not slabs.
- Eyes: dark brown iris, normal lids, no staring sclera.
- Skin: medium-deep warm brown golden-olive; dry matte-soft sheen; cheek to neck same tone family; measured Lab difference against the dry closeup must be small and reported.
- A full-look render (skin, brows, iris) compared side by side with the dry reference, not with a bare head.
### Body and clothing (later)
- Body stays as fitted. Do not change it during hair or face work.
- Clothing only after face and skin are locked. Indian clothing is hard; treat it as its own project with its own reference study.

## 11. Forbidden shortcuts
- No parameter sweeps on the same broken structure.
- No random scatter layers standing in for designed flow.
- No face control stacking from zero.
- No claiming a stage done from a number alone.
- No bare body renders, no wet reference as target.
- No unverified claims in reports.
- No new files where the existing driver and add-in functions fit; extend agent_api.py with tests or a documented parameter, not one-off scripts.

## 12. First actions in a fresh session
1. Read this file and section 4 fully before touching anything.
2. Open the lock image at docs/locks/PROFILE_LOCK_2026-12-30.png and the dry reference pages 038, 039, 041.
3. Check the bridge state and the last commit; copy agent_api.py to the sandbox; restart the bridge cleanly if unsure.
4. Run the hair isolation test (hide hair, bare head render) to confirm skin clean and lighting correct; list the hair objects present.
5. Then start stage 1: rebuild the guide layout to the dry hair flow (no fringe, up and back, ear exposed, temple covered, nape loops, low coil bun), one structural change per pass, with gates from section 10 after each pass.
