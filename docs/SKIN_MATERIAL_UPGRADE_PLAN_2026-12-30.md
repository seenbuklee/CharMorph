# Skin realism upgrade for CharMorph materials — implementation plan (30 Dec 2026)

Status: PLAN, nothing implemented yet. Based on: CharMorph repo (lib/materials.py, library.py),
Vitruvian char.blend (probed with bpy 5.3.1), Blender 5.3 manual (EEVEE limits, displacement),
Nobody (EddizEge/nobody) code study and Universal Human docs (see UNIVERSAL_HUMAN_COMPARISON).

## 1. What the Vitruvian asset actually contains (probed, not guessed)

Object cm_vitruvian: 173,928 verts / 173,610 polys, 0 vertex groups, 4 UV layers
(VitruvianUV_UDIM, Game_Pack, 3DScanStore, TexturingXYZ), no shape keys in the .blend (morphs
are applied by the add-on).

Materials in char.blend: UDIM.Skin, Iris, Pupil, Sclera_Cornea, Mouth, EyeHair, AqueosLayer,
charmorph_censor.
UDIM.Skin is a 2-node material: group node "Group" (node tree = VitruvianSkin) + group
"charmorph_settings" (sliders). All settings flow through group inputs of VitruvianSkin.

VitruvianSkin (33 input sockets): BSDF, Displacement, Linear Melanin Texture Blend, Tone,
Age (Eldery), Age (Baby), Five O Clock Shadow, Hair AO Factor, ScalpTanLines, Lip Strength,
Global Displacement Strength, Micro Normal Strength, Subsurface Scale Multiplier, East Asian,
Roughness Multiplier, Physical Melanin Blend, Hemoglobin Fraction, Melanin Blend,
Melanin Fraction, Hue, Saturation, Value, Sebum Roughness, Age Height Multiplier.
Nodes: Principled BSDF (RANDOM_WALK_SKIN, aniso 0.8, Subsurface Scale 0.005, Roughness 0.43,
Specular IOR Level 0.5, Coat 0, Sheen 0), Displacement node, 6 image textures
(skin_light_col, skin_dark_col, skin_disp, age_skin_disp, skin_cavity_rough_coat,
tileable_skin_disp), groups BaseInput, HeadShadow, EastAsianColor, AgingOld, AgingBaby,
SpecularRoughnessCoat., HairAO, 2 Vertex Color nodes (ColLipMask, SkinDensity), 7 Math nodes,
3 Mix nodes.

Vertex colour attributes on the mesh (7): ColLipMask (corner, used), SkinDensity (used),
HairAO (used), BeardShadowMask (used), TeethMask (used), MicroNormals (POINT, mean 0.87
std 0.32 — NOT read by any node), Tension_AreaMask (POINT, mean RGB 0.107/0.012/0.21 — NOT
read by any node). The last two are baked detail waiting to be wired: micro-normal strength
and area-tension mask.

Textures: 4K EXR UDIM 4 tiles (skin_light_col, skin_dark_col, skin_cavity_rough_coat,
skin_disp 233 MB/tile, age_skin_disp), tileable_skin_disp, mouth/iris/sclera tiles; 30 files.
settings.yaml: all skin maps Linear; tileable_skin_disp Non-Color.
No pore-normal map, no roughness map, no SSS map, no wrinkle maps, no tension map.

CharMorph add-on hooks that any patch must respect:
- lib/materials.py load_materials(): copies material + copies charmorph_settings group once;
  loads materials from char.material_lib.
- load_textures(): walks TEX_IMAGE nodes, resolves by node.name / label starting with "tex_".
  New groups must not contain TEX_IMAGE nodes with such names.
- get_props()/Materials.apply(): scans the charmorph_settings group tree for nodes with a
  non-empty label, type RGB or VALUE; those become CharMorph material sliders. New sliders =
  new labelled VALUE/RGB nodes there + matching input socket in VitruvianSkin.

## 2. Blender 5.3 engine facts (from docs, checked 30 Dec)

Cycles: Principled full feature set (RANDOM_WALK_SKIN, anisotropy, coat, sheen, IOR);
Displacement and Bump; adaptive subdivision for true displacement.
EEVEE (Next, 5.x):
- Displacement: Bump Only or Displacement and Bump (true vertex displacement; not precomputed,
  cost multiplied by render sample count; Displacement Only unsupported); Max Distance setting.
- Principled BSDF supported with limits: SSS is an approximation (Random Walk sampling, IOR
  and anisotropic NOT supported in EEVEE); Sheen layer is "a crude approximation"; anisotropy
  ignored; Coat supported as a glossy layer.
- Geometry Pointiness is always 0.5 in EEVEE, Bevel returns unchanged -> cannot use Pointiness
  for region masks.
- Only 14 Geometry Nodes attributes are readable in a material in EEVEE.
- Principled Hair BSDF / Hair BSDF / Sheen BSDF not supported (fall back to diffuse) — hair
  realism is a separate topic; do not touch hair in this PR.
- Attribute (vertex colour) nodes: supported (existing shaders rely on them).

## 3. Goal and non-goals

Goal: upgrade the Vitruvian skin material so it renders like a living person, in BOTH Cycles and
EEVEE, with zero new image textures, using switchable procedural layers, submitted as a PR on
top of the existing `agent-mcp-upstream` branch (PRs #4/#5 already open upstream).

Non-goals: hair (separate PR), eye shader (separate PR), other characters (Reom, Antonia) get
the same generic layer group later; no new texture files; no mesh subdivision by default.

## 4. Layer design (each layer has a slider, default = on/off level set)

Implemented as a new node group family built by code (lib/skin_layers.py), then wired into
VitruvianSkin's Principled BSDF. Each layer exposes a labelled VALUE node in charmorph_settings
so it appears in the CharMorph UI and can be driven by agent_api.

L1 Pores (procedural bump, works in both engines)
- Texture Coordinate (Object) -> Vector Math (scale 1/0.0007 m) -> Voronoi F1 (1 cell) ->
  Map Range -> Height; add Noise (scale 3, detail 2) for irregularity; Bump node (distance
  ~0.0008, strength 0.25) -> Normal.
- Multiplier from existing SkinDensity vertex colour (region pore density); optional
  MicroNormals vertex colour as a second fine bump source.
- Slider: "Pore Strength" (0..1, default 0.3). No TEX_IMAGE nodes inside.
- Both engines: EEVEE supports Bump node; Cycles too. Cost: per-pixel, no geometry.

L2 Two-lobe specular via Coat (Nobody's narrow/wide lobe trick)
- Principled Coat Weight 0.1 (slider "Coat Weight"), Coat Roughness 0.18 ("Coat Roughness"),
  Coat IOR 1.45; Coat Normal <- L1 pore bump; base Normal stays the existing big-form normal
  (do not feed pores into base normal).
- EEVEE: Coat is supported; verify in A/B render. Cycles: full.
- Optional region bias: multiply Coat Weight by (1 + 0.5*ColLipMask) — lips glossier.

L3 Vellus fuzz via Sheen
- Sheen Weight 0.15 (slider "Fuzz Weight"), Sheen Roughness 0.45, Sheen Tint warm grey
  (0.9,0.85,0.8); optional Noise texture (scale ~200) modulating weight to avoid a uniform
  veil. EEVEE sheen is crude but visible in grazing light; Cycles full. Documented difference.

L4 Tissue variation (melanin / blood / oxygen)
- Start from existing chromophore inputs (Melanin Fraction, Hemoglobin Fraction) and add
  spatial variation: low-frequency Noise -> Math -> add to Melanin Blend input (+/-0.05) and
  a red-shift via existing Hue/Saturation? Cleaner: add extra Math nodes before the melanin
  blend and before the SSS radius Mix that VitruvianSkin already has ("Mixes SSS Radius
  based on Melanin Input").
- Region anchors available today: ColLipMask (lips: more blood), SkinDensity. A full
  per-region blood/oxygen table needs region masks we do not have; phase 2 adds a
  tools/make_tissue_map.py that paints a vertex colour CM_Tissue (R blood, G oxygen, B melanin)
  from anatomical landmarks/UV and TEN-like constants (lips 9%, inside mouth 12%,
  nose wing 4.8, cheek 2.3, under-eye oxygen 0.45, ear 4.4). Material reads it with an
  Attribute node.
- Sliders: "Tissue Variation" (0..1, default 0.5).

L5 Tension map (deformation-driven wrinkles + blanching)
- GN modifier "CM_TensionMap" on the mesh (after armature, before anything else): compares
  Deformed and Rest (rest_position attribute / duplicate mesh in rest) to output two float
  attributes on points: cm_stretch, cm_compress (studio.blender.org "Procedural Wrinkles":
  area ratio 1 - 2^(-Adef/Abase); directional stretch via edge vectors in doubled-angle
  space, two triangulations averaged; quad-only requirement — check Vitruvian topology).
- Material: Attribute nodes read cm_stretch / cm_compress; drive (a) wrinkle bump = Noise
  with stretched coordinates along UV + cell squash, strength * cm_compress; (b) blood
  blanching = mix Hemoglobin toward lower value * cm_compress (pressure pushes blood out).
- Existing Tension_AreaMask vertex colour is the natural region weight (currently unused).
- 2 attributes only -> within EEVEE's 14-attribute limit.
- Sliders: "Tension Strength" (0..1, default 0.5), "Blanch" (0..1).

L6 (optional, later) micro-displacement for silhouette — NOT in first PR (see performance).

## 5. Modularity / switches

- Every layer's slider defaults to 0 or 1; setting 0 must be bit-identical to today's render
  (all layer outputs multiplied by 0 / Mix factor 0).
- Presets in Python: apply_skin_realism(level) with 'off', 'light', 'full' setting the labels
  group (via agent_api.set_skin_realism).
- Keep the old graph untouched: new nodes are inserted between existing outputs and the
  Principled inputs only through Mix nodes whose factor comes from the sliders.
- All new VALUE nodes get labels ("Pore Strength", "Coat Weight", ...) inside the
  charmorph_settings group so they show up in CharMorph's material settings list.
- Node groups named CM_Skin_Pores, CM_Skin_Tension (no new TEX_IMAGE nodes).

## 6. Performance budget and subdivision policy

Facts: body is 173,928 verts / 173,610 polys; scene-cost ceiling from the owner is 1,000,000
faces. One Catmull-Clark level = ~694k polys (4x) -> already at 69% of ceiling before any
other object. So:
- Default: NO subdivision, NO geometry displacement. Pores/fuzz/tension are bump-only.
- Cycles true displacement ("Displacement and Bump" + adaptive subdivision) only behind an
  explicit "Hero Closeup" preset; at render time only; never saved into scene by default.
- EEVEE true displacement costs samples x vertices; not used by default.
- Layer cost targets: EEVEE 1080p, 64 samples: baseline vs +all layers <= +20% time; Cycles
  128 samples: <= +10%. Measure and record both numbers in the PR.
- GN tension modifier: 2 evaluations per frame of 174k verts — measure modifier time; if
  > 50 ms/frame at 24 fps, provide "Cache" bake (store attributes on a keyed copy) as fallback.

## 7. Files, commits, PR shape

Branch: skin-realism-layers off agent-mcp-upstream.
1. lib/skin_layers.py — build node groups (Pores, Tissue, Tension shader side), helpers
   apply_skin_layers(obj, char, level), measure hooks.
2. tools/patch_vitruvian_skin.py — one-off asset script: edits char.blend VitruvianSkin
   (adds inputs, wires Principled Coat/Sheen, adds labelled VALUE nodes to charmorph_settings
   group), writes backup char.blend.bak; prints a diff summary (nodes/links counts).
3. library.py — new UI props: skin_realism enum ('OFF','LIGHT','FULL') + 5 sliders in the
   material panel; shown only when materials loaded.
4. lib/materials.py — call apply_skin_layers after load_textures when skin_realism != OFF.
5. agent_api.py — set_skin_realism(level, **weights) bridge call; docs in docs/AGENT_MCP.md.
6. tests/ — test_skin_layers.py: build groups in a fresh scene, assert no TEX_IMAGE nodes,
   assert Principled Coat Weight linked when level != OFF, assert level OFF leaves the
   original links untouched (hash compare of links).
7. docs/SKIN_REALISM.md + docs/renders/before_after/*.png.
PR body: what/why, before-after sheets (Cycles and EEVEE), measured timings, how to switch
off, limitations (EEVEE SSS/sheen approximations, no hair changes).

## 8. Verification protocol (A/B)

One camera (portrait 600x600 at 1.5 m, and 1:1 cheek macro), one light rig (the current
off-axis key/fill/rim in agent_api.render_portrait), both engines. Variants:
A baseline (all sliders 0) / B +pores / C +coat / D +fuzz / E +tissue / F +tension / G all.
For each: render time, peak memory, and a vision read of the same five questions (pore
visibility, oil highlight, fuzz rim, lip/blood warmth, wrinkle at compression). Record in a
table; numbers go in the PR. A render must also be done after switching level OFF to prove
bit-comparable output.

## 9. Risks / open points

- Editing char.blend (asset) vs building at runtime: plan uses the one-off script + committed
  .blend so the PR is self-contained; runtime-only alternative kept as fallback.
- EEVEE coat/sheen behaviour must be verified visually before promising EEVEE parity.
- Tension map needs quad topology; must check Vitruvian face/edge types (173,610 polys — count
  tris vs quads) before promising L5.
- Region tissue table (L4 phase 2) needs mask source; without it, only global chromophore
  mixing + lips.
- GPL-3.0 repo: new code under GPL-3.0, keep headers.
