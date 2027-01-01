# Whole character completion (2026-12-31)

Final character blend: `~/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_whole_character.blend`
Report: `gnm_whole_character_report.json` (same folder)

## What was finished
- Head: GNM fitted head identity via live Geometry Nodes (`CM_GNM_Head`), see GNM_CHARMORPH_GN_TRANSFER_2026-12-30.md.
- Body: CharMorph body L2 controls fitted to PDF tape by vectorised Gauss-Newton on
  `measure_body`. v2 controls: Waist_Hips_Width 0.7294, Waist_GluteSize 0.9403,
  Chest_RibWidth 0.0, Chest_FemaleFlatChested 0.7529, Stomach_Bloating 0.6,
  Legs_Thigh_Gap 0.0, Legs_Thigh_Size 0.6; v1 controls at bounds retained:
  Waist_Width 1.0, Chest_Breast_Size 0.0, Fat_Hips 0.0. Uniform height scale 0.9273; GNM_HEAD_SRC synced.
  (v1 kept as `gnm_whole_character_v1.blend`; v2 is the canonical `gnm_whole_character.blend`.)
- Rig (Rigify), 186 shape keys, 4 UV layers, materials, vertex groups unchanged; CM_GNM_Head stays
  modifier 0 before armature.

## Measured (final blend, measure_body)
- height 162.0 cm (target 162, 0.0)
- bust 86.0 (target 86, 0.0)
- waist 70.4 (target 71, -0.6)
- hip 94.0 (target 94, 0.0)
- inseam 77.1 (target 74, +3.1; no CharMorph leg length or crotch control, gap/size at bounds)
- baseline before any fit at 162 scale: bust 88.6, waist 65.9, hip 87.7, inseam 75.8
- 26,656 head mask verts moved by GNM head delta; outside-mask 0.0 m on non-rigged char,
  corrective-smooth coupling 2.8 mm outside on rigged char.
- Phase 6 material integrity check PASS (`tests/check_skin_materials.py`): 8 materials, 18 images
  (4K Vitruvian UDIM EXR set present), 4 UV layers, 186 shape keys, UDIM.Skin on 105,144 polys;
  no material remap needed on this topology-preserving route.

## Rejected body route (finding)
GNM fitted body mesh (`body_fitted_v3.npz`, `body_fitted_final.npz`) contains a torso skin patch of
1,184 vertices displaced 0.2-0.4 m (max 398.9 mm), median displacement 103.5 mm, edge stretch ratios
up to 10.25x, 1,375 edges >2x and 1,199 edges <0.5x. Applying its delta through GN moved 81,939 verts
(mask 78,610) and changed waist to 38.8 cm at rest: rejected. CharMorph controls route keeps topology
and materials untouched; no Phase 6 material remap needed.

## Verifications
- `tests/test_gnm_head_mask.py` PASS after vectorised loop marking (26,656 verts).
- `tests/test_gnm_gn_nodes.py`, `test_gnm_gn_transfer.py`, `test_gnm_rig_gate.py` PASS.
- `tests/test_final_pose_smoke.py` PASS (head pose 0.5 rad, 173,928 verts, 186 keys, CM_GNM_Head idx 0).
- Clay whole-body grid: clean adult female, no spikes/tears; 4-view superimposition: head centred,
  torso height close; arms are A-pose vs reference arms-down; feet wider (A-pose) than reference.

## What plan V1 still has open (Phases 7-8)
- Phase 6 done: no material remap needed; skin/material integrity check passed.
- Phase 7: hair — paused list: front-of-ear patch, top bald, temple guide strands, S cheek lock source;
  then D-11..D-15 on the new head. Existing v4 hair groom is not yet re-attached to this GNM-head character.
- Phase 8: clothing/accessories — saree (Marvelous Designer UI/controls like AC9), blouse, bindi,
  earrings, bangle, bare feet; AC9 cloth simulation deferred to this phase.

## Artifacts / scripts
- `tools/finish_body_tape.py` (vectorised Gauss-Newton body fit), `tools/gnm_body_transfer.py`
  (rejected route, kept for record), `tools/gnm_gn_nodes.py` generic node group, `tools/gnm_head_mask.py`
  vectorised mask marking.
- Visual exports: `~/.hermes/cache/gnm-research/gnm_whole_clay_grid.png`,
  `gnm_whole_superimpose.png`, `whole_visual.npz`; copies in `~/.hermes/images/`.
