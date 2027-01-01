# GNM head -> CharMorph Vitruvian: live Geometry Nodes transfer (2026-12-30)

Non-destructive transfer of the fitted Google GNM Head identity into the CharMorph
Vitruvian character as a live Geometry Nodes modifier. Original topology, UVs, masks,
materials, 186 shape keys, vertex groups and rig are preserved.

## What was built

- `tools/gnm_transfer_math.py`: pure-numpy maths (Umeyama, PCA init, landmark init,
  point-to-surface ICP, exact closest-triangle barycentric projection). Uses scipy
  cKDTree when available, mathutils.kdtree inside Blender.
- `tools/gnm_head_probe.py`: read-only probe; measured head UV tile on `VitruvianUV_UDIM`
  = 1001 (26,560 faces, bbox z 1.448..1.740 local, material `UDIM.Skin`).
- `tools/gnm_head_mask.py`: writes point attribute `gnm_head_mask` (FLOAT) and vertex
  group `gnm_head_region`: 26,656 verts, tile 1001 + `UDIM.Skin`, zero outside.
- `tools/gnm_gn_nodes.py`: node group `CM_GNM_HeadTransfer`
  (Object Info -> Sample Nearest Surface of `gnm_delta` * `gnm_head_mask` -> Set Position)
  and helper `make_source_object` (hidden `GNM_HEAD_SRC` carrying `gnm_delta`) and
  `attach_transfer_modifier` (modifier `CM_GNM_Head`, placed before ARMATURE).
- `tools/gnm_gn_transfer.py`: integration builder. Aligns GNM neutral to the char head
  (anatomical landmarks + surface ICP), transforms GNM neutral/fitted into char local
  space, builds source + modifier, verifies outside-mask identity, saves copy, writes
  JSON report. `--bake` via `CHARMORPH_BAKE=1` adds shape key `GNM_head` and disables
  the modifier (optional export path).
- Tests: `tests/test_gnm_transfer_math.py`, `tests/test_gnm_head_mask.py`,
  `tests/test_gnm_gn_nodes.py`, `tests/test_gnm_gn_transfer.py`,
  `tests/test_gnm_rig_gate.py`; runner `tests/blender_test_driver.py`.
  Helpers: `tests/make_rigged_char.py`, `tests/export_visual.py`.

## Measured results (fitted_character_skinhair_v4.blend and rigged Rigify copy)

- Alignment GNM neutral -> char head: scale 1.0246, mean point-to-surface 2.76 mm.
- Mask: 26,656 / 173,928 verts; zmin 1.4461 m; only tile 1001 `UDIM.Skin`.
- GNM delta max 14.99 mm; evaluated move max 14.93 mm, mean over mask 5.79 mm.
- Non-rigged char: outside-mask max change 0.0 m (bit-identical), moved verts = 26,656.
- Invariants unchanged: 173,928 verts, 173,610 polys, 4 UV layers, 24 attributes
  (+ `gnm_head_mask`), 186 shape keys, materials, vertex groups (+ `gnm_head_region`).
- Rigged Rigify char (NorthIndian preset): modifier order `CM_GNM_Head` idx 0, then
  `charmorph_rig`/`charmorph_rig_pv` armature modifiers, `charmorph_corrective_smooth`
  after. Pose (head bone 0.5 rad) and L2 shape key tests pass; outside-mask change
  measured 2.78 mm rest (corrective smooth couples the moved head into the neck ring
  just outside the mask), 3.53 mm with L2 shape key, inside mean 5.75 mm max 14.7 mm.
- Clay check (front + left profile, before vs after vs reference): clean, no spikes or
  tears; subtle shape shift toward reference.

## Commands

- Pure test: `cd /home/riju279/Documents/code/CharMorph && uv run --no-project --with numpy --with scipy python tests/test_gnm_transfer_math.py`
- Blender tests:
  `/home/riju279/.local/share/uv/tools/cli-anything-blender/bin/python tests/blender_test_driver.py tests/test_gnm_gn_transfer.py`
  (and `test_gnm_head_mask.py`, `test_gnm_gn_nodes.py`, `test_gnm_rig_gate.py`)
- Run transfer on a char copy:
  `CHARMORPH_BLEND=<in.blend> CHARMORPH_OUT=<out.blend> CHARMORPH_REPORT=<report.json>`
  + `tests/blender_test_driver.py tools/gnm_gn_transfer.py`
- Bake optional: add `CHARMORPH_BAKE=1`; adds relative shape key `GNM_head` (Basis),
  modifier viewport off.

## Artifacts

- `~/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_gn_out.blend` (non-rigged char + live GN)
- `~/.hermes/cache/scratch/charmorph_agent_test/out/fit2/rigged_gnm_test.blend` (Rigify char + live GN)
- `~/.hermes/cache/scratch/charmorph_agent_test/out/fit2/gnm_gn_report.json`,
  `rigged_gnm_test_report.json`
- `~/.hermes/cache/scratch/gnm-research/gnm_vis_front_montage.png`,
  `gnm_vis_side_montage.png`

## Notes / limits

- Source object `GNM_HEAD_SRC` must stay in the file; it is hidden in viewport and render.
  Re-running `gnm_gn_transfer.py` replaces it and the node group.
- The head UV region is the `VitruvianUV_UDIM` tile 1001 only; eyes/mouth/teeth tiles
  (1005-1007) are not moved. Eye sockets are GNM-shaped only at the skin level.
- Rigid alignment scale 1.0246 is a similarity fit of the two different template heads;
  delta is scaled by it.
- Corrective smooth after the armature couples the transfer into the neck ring slightly
  outside the mask (measured above); strict outside-mask identity holds on the
  evaluated mesh immediately after the GN modifier (non-rigged char test: 0.0 m).
- Body transfer (GNM Body -> CharMorph body) is the same pipeline with a bigger mask and
  is not done yet.
