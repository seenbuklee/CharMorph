# GNM SHAPE SOURCE, CHARMORPH RUNTIME — NEW PLAN V1 (2026-12-30)

Supersedes the V3 hair-pass loop as the working goal. V3 stays as the reference atlas
(fact register, annotation marks, procedures, measurement files under out/compare/).
The old standing goal was cleared in the session store (status cleared).

## 0. The answer to "both things at the same time?"

Yes.
- GNM (Head + Body, v4.0, Apache 2.0) can generate the full human shape, face and body.
- CharMorph can carry the character: materials, masks, rig, face rig, hair, clothes, poses.
- Both routes for moving GNM shape into CharMorph exist at once:
  A. displacement transfer on the CharMorph topology (keeps vertex order, UVs, materials, weights);
  B. alternative-topology character (GNM mesh inside CharMorph, with weight/armature transfer,
     materials rebuilt on GNM UDIMs).
- We do not run both as products. One is primary (A), one is fallback (B),
  decided by measured gates.

## 1. Ground facts verified on this box (2026-12-30)

### GNM Head v4.0 (gnm_head.npz, 53.8 MB, sha256 matches published checksum)
- 17,821 vertices, 253 identity dims (170 head, 3 eyeballs, 80 teeth), 383 expression dims, 4 joints.
- Groups: skin 12,466 verts, left/right eye 771 each, upper teeth/gums 1,440, tongue 933.
- UVs: UDIM tiles 1001-1007. No materials, textures, hair, clothing, armature, animation.
- First identity fit to pg-039 panel 1: weighted landmark RMS 1.53 px, ref IOD 111.48 px.
  Vision read: 2D alignment good, clay shape still longer, heavier, more masculine than reference.

### GNM Body v4.0 (gnm_body.npz, 78.7 MB, sha256 matches published checksum)
- 37,105 vertices, 37,000 quads, 74,000 triangles. One mesh: body, hands, head, eyeballs, teeth, tongue.
- Identity 352 dims: 61 skeletal scale + 100 body + 100 face + 80 teeth + 8 hand + 3 eye.
- Expression 383 dims (same space as Head).
- 64 control joints + 24 twist helpers (88-joint rig), skinning weights included, 195 DoF pose.
- Neutral state: ground-planted A-pose, 1.708 m tall.
- UVs: 7 UDIM tiles 1001-1007. Purely linear, no trained pose correctives, no materials/textures.

### CharMorph (the runtime)
- Character: 162 cm, mesh cm_vitruvian 173,928 verts, UDIM skin material, CharMorph masks,
  Rigify + face rig, hair curves, asset fitting, poses.
- Transfer machinery already in the repo:
  - lib/fit_calc.py: FitCalculator, SoftBinder, HardBinder, FitBinding (nearest-surface barycentric binding).
  - morphing.py OpBuildAltTopo: binds a mesh to the character surface and fits morph deltas onto it.
  - lib/fitting.py transfer_weights, _transfer_armature; lib/rigging.py transfer_new_armature.
- CharMorph alternative topology is a supported feature, not a hack.

### Local GNM workspace
- Repo: ~/.hermes/cache/scratch/gnm-research/gnm_repo (google/gnm clone).
- Env: ~/.hermes/cache/scratch/gnm-research/env (python 3.12, google-gnm installed).
- Weights: gnm-research/weights/v4_0/gnm_head.npz, gnm_body.npz; neutral npz saved for both.
- Fit script: gnm-research/fit_gnm_head.py; outputs weights/gnm_fitted_head.npz/.obj, gnm_fit_report.json.

## 2. Fixed rules for the new approach

1. Single runtime is CharMorph in Blender. GNM is an offline shape source only.
2. No CharMorph face slider fitting for identity. That path deformed the face and is closed.
3. No second character environment. No rebuilt material system on GNM unless alt-topo is chosen.
4. Each phase has a gate: number + vision montage + owner sees the state when the phase says so.
5. Shape keys never break a rig by themselves when vertex count and order are unchanged;
   the real risks are a bad displacement field (folds, eye/lip/ear smears) and mesh-swap
   without weight/UV transfer. Both risks are gated below.
6. GPU: one user at a time; renders Cycles CPU; no GPU while serving models run.
7. Commit docs and code after each working phase to branch agent-mcp-upstream.

## 3. Phases

### Phase 1 — GNM Head fit (in progress)
Goal: fitted GNM head that reads as the reference person (P39 panel 1 and P41 profiles).
Steps:
1. Keep the 468-landmark fit (weighted RMS 1.53 px) as baseline.
2. Add depth constraints: nose tip, chin, lips, forehead from the profile panels (P41/P38);
   add region weights (jaw width, cheeks, brow) and reduce ridge so the shape is not pulled generic.
3. Allow neutral expression terms for the downcast head tilt; separate pose from expression.
4. Re-render clay head and compare with panels; list exact mismatches each iteration.
Gate H1: clay front vs P39 panel 1 and clay profile vs P41 profile; vision says same person
shape (not longer/more masculine); landmark RMS <= 1.5 px; profile nose/chin/lip projections match.
Gate H2: owner sees the fitted GNM head in Blender (clay is fine, no material needed).

### Phase 2 — Show fitted GNM head in Blender
1. Import fitted GNM head (from gnm_fitted_head.npz) into a clean Blender scene.
2. Open it in the owner's Blender (flatpak launch with Firefox display env; packed, no edits to open files).
3. Owner verdict: shape accepted or back to Phase 1.

### Phase 3 — Head shape into CharMorph
Primary (A): displacement transfer, topology kept.
1. Map each CharMorph head vertex to the fitted GNM head surface (nearest triangle, barycentric).
2. Delta = GNM fitted minus GNM neutral at that point.
3. Restrict to the face/head region with smooth falloff at the neck seam; protect eye rims, lips, ears.
4. Bake one shape key (relative to the existing basis) or one CharMorph morph layer; vertex order,
   UVs, materials, masks and vertex groups unchanged.
5. Validate: vertex delta stats (mm), zero flipped normals, landmark RMS on render, pose stress
   (head turn left/right 30 deg and nod 15 deg, no weight smear), full-look montage vs P39.
Fallback (B): alt-topo.
1. Use GNM fitted head as CharMorph alt-topo (OpBuildAltTopo path) with weight and armature transfer.
2. Rebuild skin on GNM UDIM tiles (textures/masks transferred by UV or nearest surface).
3. Rebind hair scalp and re-check face rig.
Gate T1: primary passes the five validations above. If it smears eye/lips/ears, switch to B
and report the measured reason.

### Phase 4 — GNM Body fit
Goal: full body shape matching the reference four-view turnarounds (P38, P41).
Steps:
1. Targets from the panels: height, shoulder width, waist, hips, limb lengths, posture (A-pose match).
2. Fit 352 identity dims: 61 skeletal scale modes first (proportions), then 100 body surface modes;
   use 4-view silhouettes and measurement ratios; face identity from the Phase 1 head fit.
3. Check hands and feet (GNM includes fingers); verify ground contact and A-pose alignment.
Gate B1: silhouette IoU >= 0.90 per view; proportion ratios within 10 percent of reference
measurements; vision reads adult female shape matching the reference posture.

### Phase 5 — Body into CharMorph: choose transfer route by measurement
1. Try primary A (displacement transfer whole body onto CharMorph topology) with the same
   binding approach; gate hands/fingers/face.
2. If A fails gates (folds at fingers, seam, silhouette), switch to B (alt-topo character):
   GNM body mesh in CharMorph, weight/armature transfer via existing fitting code,
   materials rebuilt on GNM UDIMs.
Gate B2: pose stress (arms down/up, elbow/knee bend, head turn), no collapse; silhouette B1 holds
after transfer; rig drives correctly.

### Phase 6 — Materials and masks
- If route A: no material work (CharMorph UDIM skin and masks stay on the same vertices).
- If route B: transfer skin texture, masks (MicroNormals, LipsMask, etc.), eye/teeth/tongue materials
  onto GNM UDIM tiles; gate with full-look tone/skin checks from V3 (DeltaE, texture crop).

### Phase 7 — Hair (resume the paused list)
Owner's recorded items:
1. Missing hair patch in front of the ears (both sides).
2. Top of head still reads bald.
3. Originate guide strands from mid-temple to fill top and front-of-ear.
4. Find the layer(s) still drawing the S cheek lock (layer-hide test was inconclusive).
Then continue the V3 defect list D-11..D-15 on the new head; same gates (coverage, penetration,
top channels, bun ratio, wisp width).

### Phase 8 — Clothing and accessories
Sari (pallu left shoulder, border), blouse, bindi, silver earrings, gold bangle, bare feet;
dry look only (pg-040 forbidden); cloth simulation research (AC9) deferred until here.

## 4. Immediate next actions
1. Phase 1 step 2 and 3: add profile depth constraints and expression terms to the GNM head fit.
2. Re-render clay and write the mismatch list against P39 panel 1 and P41 profile.
3. When Gate H1 passes, run Phase 2 (show in Blender), then Phase 3 transfer test.

### Phase 1 log (2026-12-30)
- Scripts in gnm-research: tests/test_fitlib.py (5 tests OK), fitlib.py, fit_gnm_head.py (refactored, regression 1.53 px), fit_gnm_head_mv.py; panels 1-6 landmark JSONs extracted (all 478 pts).
- Multi-view fit (6 panels, shared 253 identity + 383 expression, lam_id 2.0, lam_expr 50.0, bounds 3.0): combined weighted RMS 1.637 px; per view 1.15, 1.65, 2.14, 1.17, 1.77, 1.72 px. Bounds still binding (|c|max 3.0, |e|max 1.0).
- Gate H1 NOT PASSED: per-view RMS fails on panels 2,3,5,6; vision on front and side clay reads longer/heavier/more masculine (long heavy nose, thin wide lips, heavy jaw/chin, tall cranium, thick neck).
- Stopped per plan stop condition. Gate file: gnm-research/weights/PHASE1_GATE.md. Options put to owner: profile silhouette constraints, or accept clay, or face-crop/head-height-equalised re-judge.
