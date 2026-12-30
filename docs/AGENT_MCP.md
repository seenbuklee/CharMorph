# Agent control: Python API, TCP bridge, MCP server

This branch adds a headless, UI-free control surface so agents (and scripts) can build,
morph, clothe, rig and save a CharMorph character.

```
MCP client (Claude/Cursor/Hermes/...)
   │ stdio MCP
   ▼
mcp_server/charmorph_mcp.py      # mcp 2.x MCPServer, 14 tools
   │ newline JSON over 127.0.0.1:9765
   ▼
Blender (5.3) + CharMorph
   agent_bridge.py → agent_api.py → CharMorph internals (manager, morpher, materials, fitter)
```

## Files

| file | role |
| :--- | :--- |
| `agent_api.py` | plain functions, JSON in/out: `status`, `list_characters`, `catalog`, `inspect`, `measure`, `new_character`, `apply_preset`, `set_controls`, `reset_controls`, `set_skin`, `set_hair`, `wear_asset`, `finalize`, `save` |
| `agent_bridge.py` | `serve()` blocking TCP loop for `blender -b` (dispatch on the main thread) and `start_bridge()`/`stop_bridge()` threaded mode with `bpy.app.timers` for GUI sessions |
| `tools/charmorph_bridge_headless.py` | CLI entry: `blender -b --python … -- --port 9765 [--token T] [--ready-file F]` |
| `tools/charmorph_probe.py` | dumps the control catalog of every installed character (L1/L2/L3, presets, materials, assets) |
| `tools/charmorph_agent_smoke.py` | headless end-to-end smoke test (≈8 s) |
| `mcp_server/charmorph_mcp.py` | stdio MCP server; run with `uv run --with mcp python mcp_server/charmorph_mcp.py` |

## Protocol

One JSON object per line, request then response:

```
-> {"id": 1, "token": "", "tool": "set_controls", "args": {"values": {"Waist_Hips_Width": 0.3}}}
<- {"id": 1, "ok": true, "result": {"set": {"Waist_Hips_Width": 0.3}, "version": 1}}
<- {"id": 1, "ok": false, "error": "Unknown morph control(s): …"}
```

`tool: "ping"` returns `{"pong": true}`. `--token` / `CHARMORPH_BRIDGE_TOKEN` guards access.

## MCP tools

`charmorph_status`, `charmorph_list_characters`, `charmorph_catalog`, `charmorph_inspect`,
`charmorph_measure`, `charmorph_new_character`, `charmorph_apply_preset`,
`charmorph_set_controls`, `charmorph_reset_controls`, `charmorph_measure_body`, `charmorph_set_skin`,
`charmorph_set_hair`, `charmorph_wear_asset`, `charmorph_finalize`, `charmorph_save`.

Example MCP client entry (stdio):

```json
{"mcpServers": {"charmorph": {"command": "uv", "args": ["run", "--with", "mcp", "python", "/path/to/mcp_server/charmorph_mcp.py"],
  "env": {"CHARMORPH_BRIDGE_PORT": "9765"}}}}
```

## Tested (Blender 5.3.0, Vitruvian 2.0.1, numpy 2.3.4)

- headless smoke: `new_character(Vitruvian, preset="NorthIndian", morphs=True)` → 183 L2
  controls live (22 set by presets) → `set_controls` changes the mesh (coord sum delta) →
  `set_skin` → `set_hair("Bob")` → `wear_asset("Eyeshadow")` → `save` → `finalize` (7.9 s).
- MCP stdio client: 14 tools listed; status / new_character / set_controls / measure /
  finalize(rig=True → `rig_type="rigify"`, `has_rig=true`) / save all succeed; unknown
  control returns a tool error with nearest names.
- Works with the `NumpyMorpher` path (Vitruvian's `char.blend` sets `cm_morpher='ext'`) and
  with `ShapeKeysMorpher`.

## Also fixes

`finalize.get_drivers_module()` did `from . import drivers` (no such module) → changed to
`from .lib import drivers`; removes the "Error copying drivers" failure.

## Notes

- `finalize(rig=True)` needs Blender's Rigify add-on enabled (same as the UI).
- The 4K UDIM skin stack renders correctly only in Cycles.
- `set_controls` requires `new_character(..., morphs=True)`.

## Body measurement and fitting (tools/charmorph_fit_body.py)

`measure_body()` returns height, bust, waist, hip (convex-hull girths of horizontal slabs;
torso cluster only, A-pose arms cut at x = 0.096 H) and inseam (crotch height), in cm.

`tools/charmorph_fit_body.py -- --out DIR` creates Vitruvian + preset + Gender_Female=1,
then coordinate-descends 9 clamped L2 body controls (Waist_Width, Waist_Hips_Width,
Waist_GluteSize, Chest_Breast_Size, Chest_RibWidth, Fat_Hips, Fat_Butt, Legs_Thigh_Size,
Fat_Stomach) against cm targets (default 162 / 86 / 71 / 94 / 74); height is fixed by a
global object scale s = target height / measured height. ~30 s, writes report.json and
fitted.blend.

Sample run (Vitruvian, NorthIndian, targets 162-86-71-94-74):

| measure | before (scaled) | after | target | error |
| :--- | ---: | ---: | ---: | ---: |
| height cm | 162.0 | 162.0 | 162 | 0 |
| bust cm | 88.2 | 88.4 | 86 | +2.4 |
| waist cm | 64.4 | 71.0 | 71 | 0.0 |
| hip cm | 89.2 | 94.2 | 94 | +0.2 |
| inseam cm | 77.4 | 77.1 | 74 | +3.1 |

loss 82.6 -> 15.4. Inseam has no morph control (leg length), so it stays long by ~3 cm.

## Face fit: readback + clay-preview helpers and the landmark fit

`agent_api` gains three CPU-only helpers (no GPU render, no lights):

- `eval_coords(indices=None, path=None)` - world coords of the evaluated mesh, subset or `.npy`.
- `dump_mesh(path)` - evaluated mesh world coords + triangle indices to `.npz`.
- `render_clay(path, cx=None, z_hi=None, size=0.30, res=1024)` - front orthographic clay
  render (Cycles CPU, 1 sample, emission shader shaded by N.L, no lights, restores the
  scene settings). ~1.4 s at 1024 px.
- `set_scale(s)` - uniform object scale; morphs cannot change height, so a girth-fitted
  body is brought to the target height with `s = target_h / measured_h` (0.9284 gives
  162.0 cm from the 174.5 cm unscaled fit).

Face fit pipeline (host scripts; MediaPipe Tasks FaceLandmarker, 468 landmarks):

1. landmarks on the reference face crop and on the base clay render;
2. landmark -> surface: per landmark pixel, 2D barycentric hit on the front-most triangle
   of the nearest vertices (468 triangle/bary pairs over 1321 vertices; mean reprojection
   error 0.21 px, 25 nearest-vertex fallbacks);
3. coordinate descent over face L2 controls: loss = weighted RMS of similarity-aligned
   2D residuals (contour weight 0.35, brows 0.7, rest 1.0), step ladder 0.40 -> 0.08;
4. gates: re-detect landmarks on the fitted clay render and re-measure against reference.

Result (Vitruvian + NorthIndian + Gender_Female=1 + body-fit controls):

| run | controls | box | aligned RMS px | RMS/IOD | re-detected px | notes |
| :--- | ---: | :---: | ---: | ---: | ---: | :--- |
| initial | - | - | 2.278 | 0.0204 | - | IOD 111.5 px |
| V1 | 78 (incl. Head_*) | 0.35 | 1.611 | 0.0145 | 1.567 | changed skull (head top -6 mm), 46 bound hits |
| V2 | 71 (no Head_*) | 0.25 | 1.599 | 0.0143 | 1.618 | 58 controls moved, 31 bound hits, 247 s |

V2 is the kept result: same accuracy without touching the cranium.
Artifacts: `out/fit2/fitted_face_v2.blend`, `report_face_v2.json`, `face_fitted_v2.png`.

G3 cross-panel stability (30 Dec): FAIL. Fitted landmark sets from panels 1, 2, 4
differ by 0.0321 / 0.0188 / 0.0320 * IOD (p1-p2, p1-p4, p2-p4) against a gate of 0.015.
The cause is in the reference: panel 2's own landmarks differ from panel 1 by
0.0443 * IOD (panel 1 vs 4 differ 0.0109 * IOD) - the AI-generated grid panels are not
one face at that tolerance. Panel 2's fit also stalled (5.953 -> 5.738 px, 38 bound
hits) while panel 4's fit closed to 2.194 px. G2 passes: 0.0143 * IOD.

Final combined character (30 Dec): body-fit controls + face V2 controls + scale 0.9284
-> height 162.0, bust 88.4, waist 71.0, hip 94.2, inseam 77.1 cm
(`out/fit2/fitted_character_v2.blend`).

## Skin, eyes, hair (30 Dec 2026)

`render_portrait(path, cx=None, z_hi=None, size=0.55, res=900, samples=48, yaw_deg=0.0)` -
Cycles CPU studio render with the character's real materials: grey world, 3 area lights
(key/fill/rim), AgX view, optional yaw orbit; restores scene settings. ~8 s at 600 px / 16 samples.

`reload_library()` - re-reads the data dir (character list and `hair_colors.yaml`).
`data/hair_colors.yaml` supplies the hair colour enum (Black / DarkBrown / Brown); without it
`library.hair_colors` is empty and hair materials render with default (white) colour.

Skin calibration used for the medium-brown Indian target (concept.pdf p39):
Melanin Fraction 1.0, Hemoglobin Fraction 1.0, Hue 0.54, Saturation 1.4, Value 1.0,
EastAsian 0, Tone 0, Melanin Blend 0 -> rendered cheek RGB ~ (172,132,105), R/G 1.295,
B/G 0.796 against the reference panel's R/G 1.327, B/G 0.812.
Primary Iris Color (0.10,0.05,0.025), Secondary (0.16,0.08,0.04), Sclera Yellowness 0.03,
Iris Color Blend 1.0; Roughness Multiplier 1.25.

Hair: `set_hair(style="Back1", color="Black")` (GN curve hair, no simulation) - the pack
hairstyles are Eve, Back1, Bob, Combover_zoro_d, SceneHair_1_O4saken, SlickedBack; none is
a centre-parted low bun. Back1 is dark, long, brushed back (no part, no bun).

Quality guard finding (vision review, 3 rounds): the stock CharMorph/Vitruvian skin after
calibration reads golden-tan but stays waxy (uniform gloss, no pore detail at this
resolution), eyebrows nearly invisible, irises remain pale even with Iris Color Blend 1.0,
and face and body gloss differ. It does not reach Chris Jones-level skin; treat it as a
base to refine, not a finished skin.

Bridge on the bpy Python module (30 Dec): the bridge also runs under `bpy` 5.3.1 in a venv
(`uv venv --python 3.13 .venv; uv pip install bpy==5.3.1 numpy`, ~1 GB) via `bpy_bridge.py`
(addon enable + `agent_bridge.serve`); no flatpak Blender start needed.
State saved: `out/fit2/fitted_character_skinhair_v1.blend`, renders
`final_skin_hair_v1.png`, `final_skin_hair_v2.png`.

Follow-up (30 Dec, "cavewoman" fix): portrait lights softened (key 110->45 W size 1.1 m, fill
35->20 W, rim 90->40 W, world 0.55->0.45); skin Hue 0.54->0.52, Saturation 1.4->1.3,
Roughness Multiplier 1.3; `remove_hair()` added so styles can be swapped in one session.
Hair contact sheet (out/fit2/hair_contact_sheet.png): Back1 = closest to the reference's
pulled-back style but its choppy fringe reads archaic; Eve = long centre-parted hair,
modern/ feminine (chosen); Bob centre-parted bob; Combover, SceneHair, SlickedBack rejected.
Vision says with softer light + Eve the face reads as a contemporary South Asian-coded
avatar, but eyes stay washed out (iris still pale despite dark Primary/Secondary iris
colours and Iris Color Blend 1.0 - unresolved in the shader), skin stays waxy, and
face/neck/shoulders read as different surfaces (lighting/texture continuity). Saved
out/fit2/fitted_character_skinhair_v3.blend; renders soft_light_back1.png, soft_light_eve.png.

Skin model follow-up (30 Dec): the Vitruvian skin has two colour engines behind
"Physical Melanin LUT Blend": 1.0 = chromophore LUT (SkinLUT_1/2/3 groups, driven by
Melanin Fraction and Hemoglobin Fraction), 0.0 = linear blend of the 4K light/dark skin
textures (Linear Melanin Texture Blend 0..1); the slider mixes the two. Measured:
Hemoglobin Fraction has an effect only up to ~0.8 (0.8/1.0/1.3 render identical), Melanin
Blend does nothing on this material (5 values identical), Tone and EastAsian are minor.
HSV (Hue/Saturation/Value) overdrive gave the "African" and "cavewoman" reads; do not use
it as the primary tone control. Reference-matched setting (side-by-side sheet with
face_panel1: best of MF 0.7/0.8/0.9/1.0 by vision): Physical Melanin LUT Blend 1.0,
Melanin Fraction 0.70, Hemoglobin Fraction 1.0, Hue 0.5, Saturation 1.0, Value 1.0,
Roughness Multiplier 1.25, iris colours dark brown (0.08,0.04,0.02)/(0.14,0.07,0.035).
Vision verdict at MF 0.70: "medium warm tan, plausibly South Asian/Bengali". Still off:
shoulders render paler than the face, eyes still read pale grey-green, skin plastic.
Saved out/fit2/fitted_character_skinhair_v4.blend, bengali_candidate_v2.png,
skin_ref_compare2.png (REF + MF sweep).

Looks as configuration (30 Dec): `agent_api.apply_look(look)` applies a whole look dict in one
call (char, preset, controls, scale, skin, hair). `looks/bengali_woman.json` holds the current
South Asian look (body fit + face V2 controls + scale 0.9284 + skin settings + hair). One
config file, applied through the bridge; no per-iteration .blend copies.
Lighting round (30 Dec): key moved off-axis (-1.45,-0.95,+0.20) 46 W 0.9 m, fill (1.15,-0.85,0)
22 W, rim unchanged -> vision: shoulder/face pale mismatch "largely gone" and the cornea
glare became a small off-centre catchlight instead of a white veil. Iris color path proven
(red test) and set to very dark brown (0.005/0.002/0.001 primary, 0.02/0.009/0.004
secondary, Iris Color Blend 1.0) - eyes read darker than before but still light hazel at
600 px; unresolved fully.
Research (web, 30 Dec): MetaHuman realism comes from scan-derived 4K/8K albedo+normal+
roughness, meso/micro pore+wrinkle normal maps, measured SSS profile with masks (ears,
eyelids), vellus hair/peach fuzz, strand grooms (brows, lashes) with noise, and an eye with
cornea refraction/tear meniscus/iris parallax. Chris Jones (Blender, cjonesblog) works by
hand: 8K bump/displacement, pore textures baked from sculpts, high-frequency procedural
bumps, separate painted melanin layer with alpha, B&W SSS mask to curtail depth at eyelids/
nose/ears, "keep the bumps crisp". CharMorph Vitruvian has 4K colour UDIMs only, no pore
normal, no SSS mask, no vellus hair, simple eyes. Next: tie-back hair via GN curves.

Skin realism layers L1-L3 (30 Dec, patched into Vitruvian char.blend by tools/patch_vitruvian_skin.py;
backup char.blend.bak-20261230): three new material sliders, default 0 = old look, all see-through:
  "Pore Strength"  object-space Voronoi F1 at 0.7 mm -> Bump (0.35 mm) -> base Normal + Coat Normal
  "Coat Weight"    second narrow specular lobe (Principled Coat, IOR 1.45, Coat Roughness = Sebum Roughness)
  "Fuzz Weight"    vellus fuzz (Principled Sheen, roughness 0.45, warm tint)
They are VALUE nodes in the CharMorphSettings group, so the artist sees them in the CharMorph
Materials panel and agents see them in inspect()['materials'] (36 entries) / set_skin().
A/B (Cycles CPU 512 px 24 sp, same camera): rms diff vs off: pores 1.34, coat 0.99, fuzz 6.75, all 7.18.
Vision: pores kill the airbrushed look; coat alone reads as lacquer on smooth plastic (use with pores);
fuzz gives grazing halo, alone slightly hazy; all three most coherent. EEVEE check pending.

Guide-hair path (30 Dec, experimental): agent_api.make_guide_hair(n_guides, density, radius, tail, clump) builds a Curves object from n_guides authored curves (scalp sampled on the evaluated mesh, swept back by closest_point marching, tail hanging) and a GN stack from Blender's bundled hair assets: Set Attachment Surface -> Redistribute Curve Points -> Interpolate Hair Curves -> Clump Hair Curves -> Set Hair Curve Profile -> Set Material. Verified: 48 guides -> ~25k curves. Still visually wrong (bald crown, loops at sides, no tie) — needs proper hairline mask + occiput tie. Also added: render_portrait(engine="EEVEE"|"CYCLES"), set_particle_hair(show, names), scale_hair_radius(factor, match) (point radius; modifier radius inputs not exposed on the mind_eyebrows asset), hair node groups are appended from bpy.utils.system_resource('DATAFILES')/assets/nodes/procedural_hair_node_assets.blend.

Blockout stage (30 Dec): agent_api.make_hair_blockout(n_front, radius_root, radius_mid, radius_tie, voxel, tail_len) authors 9 front + 2 temple swept-back block curves by ray casting from a head centre to the evaluated scalp (points offset by radius), sweeps round 8-gon tubes and fuses them with a voxel Remesh (SDF-like union). First run: 11 curves x 13 pts -> 13,916-face fused mesh in 7 s; min centre clearance -4.5 mm (push-out loop exists but needs re-measure after push); preview B1_eevee.png shows it sits above the hairline (arc starts at 34 deg elevation, too high), flares at temples, lumpy, no dark material, tail hidden front. Next: lower start to the hairline, tighten radii, more curves, smaller voxel, dark material, side/back check.
