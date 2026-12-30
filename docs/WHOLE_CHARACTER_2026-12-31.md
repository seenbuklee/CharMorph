# Whole character completion (2026-12-31)

Final character blend: `~/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_whole_character.blend`
Report: `gnm_whole_character_report.json` (same folder)

## What was finished
- Head: GNM fitted head identity via live Geometry Nodes (`CM_GNM_Head`), see GNM_CHARMORPH_GN_TRANSFER_2026-12-30.md.
- Body: CharMorph body L2 controls fitted to PDF tape by vectorised Gauss-Newton on
  `measure_body` (controls: Waist_Width 1.0, Waist_Hips_Width 0.6933, Waist_GluteSize 0.8985,
  Fat_Hips 0.0, Chest_Breast_Size 0.0); uniform height scale 0.9273; GNM_HEAD_SRC matrix synced.
- Rig (Rigify), 186 shape keys, 4 UV layers, materials, vertex groups unchanged; CM_GNM_Head stays
  modifier 0 before armature.

## Measured (final blend, measure_body)
- height 162.0 cm (target 162, 0.0)
- bust 88.6 (target 86, +2.6)
- waist 69.7 (target 71, -1.3)
- hip 94.1 (target 94, +0.1)
- inseam 77.5 (target 74, +3.5)
- baseline before fit at 162 scale: bust 88.6, waist 65.9, hip 87.7, inseam 75.8
- 26,656 head mask verts moved by GNM head delta; outside-mask 0.0 m on non-rigged char,
  corrective-smooth coupling 2.8 mm outside on rigged char.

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

## What plan V1 still has open (Phases 6-8)
- Phase 6: no material remap needed (topology kept); only skin-look check after body fit.
- Phase 7: hair — paused list: front-of-ear patch, top bald, temple guide strands, S cheek lock source;
  then D-11..D-15 on the new head.
- Phase 8: clothing/accessories — sari, blouse, bindi, earrings, bangle, bare feet, cloth simulation (AC9).

## Artifacts / scripts
- `tools/finish_body_tape.py` (vectorised Gauss-Newton body fit), `tools/gnm_body_transfer.py`
  (rejected route, kept for record), `tools/gnm_gn_nodes.py` generic node group, `tools/gnm_head_mask.py`
  vectorised mask marking.
- Visual exports: `~/.hermes/cache/gnm-research/gnm_whole_clay_grid.png`,
  `gnm_whole_superimpose.png`, `whole_visual.npz`; copies in `~/.hermes/images/`.
