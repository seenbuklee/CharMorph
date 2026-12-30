# Universal Human (Chris Jones) vs CharMorph Vitruvian: what makes the difference

Research notes, 30 Dec 2026. Sources: Universal Human product/documentation pages
(sites.google.com/view/universalhuman, .../gallery, .../documentation/head-textures-docs,
.../documentation/skin-shader-docs), Gumroad product pages (cjones.gumroad.com Skin Shader,
Head Textures), Blender Artists "Human Progress" thread (blenderartists.org/t/human-progress/1143224),
cjonesblog.blogspot.com ("Skin", "Wrinkles & Skin Slide"), local CharMorph Vitruvian data.

## 1. What Universal Human actually ships (skin side)

Skin Shader (node group, standard Blender nodes, Cycles, Blender 4.2+):
- "Skin" node: inputs Compress, Stretch, Wrinkle Masks, Pre-Displacement, Displacement
  (wrinkle maps and tension-driven wrinkles); exposed sliders for skin tones.
  Named controls: Albedo Mix (albedo opacity over base), Pigmentation (paleness of palms,
  fingertips, lower lip), Subdermis (SSS radius, pickable colour), Subsurface (SSS depth:
  0.02 light skin, 0.01 darker skin; linked to the greyscale subsurface map), Roughness
  (uniform lighten/darken over the roughness map; also scales procedural micro displacement),
  Displacement.
- Makeup: six identical Makeup nodes with greyscale masks (eyebrow, eyelid, eyeliner, cheeks,
  lips, fingernails/toenails), modes matte / gloss / metallic / glitter.
- High-frequency procedural bump on top of the texture maps ("macro detail"); tear-line
  shader (tear meniscus); annotations in the node trees.
- Tension mapping inside the Skin node: a Geometry Nodes modifier outputs "Compress" and
  "Stretch" attributes (on the rigs configured for hands/arms; face uses a dedicated Wrinkles
  node); drives dynamic wrinkles, roughness and blood flow.

Head Textures (1 GB pack):
- Height: 1 x face + 1 x scalp/neck height maps, 8K, 16 bit PNG, pore-level detail plus subtle
  base-mesh facial definition; 4 + 4 separate height layers (baked displacement, pores, static
  wrinkles, blemishes) for independent editing.
- Wrinkle maps: 2 x face + 1 x neck, 8K 16 bit: stretched pore details and sculpted facial
  volume for expressions; separate layers per map.
- Albedo: 4K, 8 bit, with alpha channel: face + scalp/neck maps + 3 + 5 albedo layers
  (shading, mottling, bumps, static wrinkles, veins) + Base tone; layering order: Blemishes,
  Wrinkles, Veins, Mottling, Shading, Base.
- Roughness: 4K; Subsurface: 1K greyscale map.
- Displacement layer stack: Wrinkles 20% Overlay, Blemishes 20% Overlay, Pores 20% Overlay,
  Neck veins 25% Normal, Face sculpt/neck base 100% Normal.
- Geometry side: base meshes per gender (male/female), per race head (African/Asian/European),
  child, mixable via shape keys; musculoskeletal system (muscles/tendons/bones on the rig for
  dynamic subcutaneous deformation); UDIM 6 tiles; UV island/landmark templates for texture and
  hair placement; tear-line geometry on lids; teeth & tongue rig; separate Eye Shader
  (refraction) and Eye Textures.

## 2. What CharMorph Vitruvian ships (measured locally)

- Textures: 4K UDIM, 4 tiles (1001-1004). Files: skin_light_col, skin_dark_col (46 MB EXR
  each/tile), skin_disp (233 MB EXR/tile), skin_cavity_rough_coat (27 MB/tile), age_skin_disp;
  mouth_* (1006), sclera_* (1005), iris_* (1007). 30 files total.
- No pore/height normal maps beyond the 4K displacement; no wrinkle maps; no separate
  roughness map (roughness baked into cavity_rough_coat); no subsurface mask; no veins or
  mottling layers; no makeup masks; no tear line; no tension maps.
- Skin color model: procedural chromophore LUT (Melanin Fraction, Hemoglobin Fraction) mixed
  with a linear blend of the light/dark albedo textures; global HSV/Sat/Value sliders.
- Eyes: iris texture tile + Principled with a Glass cornea shell in the same material; no
  separate eye shader, no refraction/tear meniscus; iris colour via texture or two RGB stops.
- Geometry: 173,928 verts Vitruvian mesh with 186 shape keys / L2+L3 morph controls; rigify /
  game-rig / mixamo armatures; no muscle layer, no child/race base mixing (presets instead).

## 3. The gap, stated as mechanisms

1. Layer separation. Universal Human separates Base tone, albedo layers, roughness, SSS map,
   displacement and wrinkle maps into separate editable channels; CharMorph has one colour
   pair (light/dark), one 4K displacement and a combined cavity/roughness map. A single
   chromophore LUT gives tone but cannot give spatial variation (mottling, veins, blemishes,
   pigmentation variation) or regional SSS depth.
2. Resolution and provenance of micro-detail. 8K 16-bit height maps sculpted with pore-level
   detail (sculpted pores, stretched pores in wrinkle maps) vs 4K EXR displacement generated
   from a sculpted base - the pore-scale energy is what survives at close-up and reads as
   "real skin".
3. Dynamic microstructure. Tension maps (GN Compress/Stretch attributes) drive wrinkle maps,
   roughness and blood flow per frame; CharMorph has none.
4. Optical model. Universal Human has separate Subdermis (SSS radius colour) and Subsurface
   (depth, with a greyscale map to curtail it around eyes, nose, ears), plus roughness and a
   procedural micro-bump on top. CharMorph's Principled setup has one subsurface scale
   multiplier and HSV sliders.
5. Anatomy. Universal Human has musculoskeletal meshes (muscles, tendons, bones) for
   subcutaneous deformation and race/gender/age base meshes mixed by shape keys; CharMorph has
   morph presets on one base mesh, no muscle layer.
6. Eyes and tear line, makeup masks: present there, absent here.

## 4. How to look for the difference (repeatable checks)

- List texture channels per asset: resolution, bit depth, and whether wrinkle/SSS/makeup maps
  exist (local: `ls textures/4K | wc -l` = 30; no file name contains wrinkle/sss/normal).
- High-pass energy test on the height/displacement map: a real pore-level map has strong
  energy above the 1-2 mm scale; a smooth 4K map does not. (Compare spectra.)
- Render a 1:1 crop of the cheek and look for sub-mm bump breakup; if the surface is smooth,
  the map has no pores and no procedural bump will appear until added.
- Inspect the skin shader node tree for inputs: Compress/Stretch, Subsurface map,
  Subdermis colour, roughness map vs a single subsurface slider.
- Check geometry: presence of muscle objects (verts/names), number of base meshes, presence of
  tension-map Geometry Nodes groups.

## 5. How to close it inside our pipeline (procedural, no scans)

- Keep the chromophore LUT as the parametric base (Melanin Fraction / Hemoglobin Fraction) -
  this is our gradient-fitting handle: fit tone from reference pixels in LAB, not HSV.
- Add channels as procedural layers on top of the same material:
  a) high-frequency pore bump (Voronoi + multi-octave noise in object space, masked to face/
     body by UV or normal direction) and a medium wrinkle bump;
  b) spatial mottling: noise mixed into Melanin Fraction (+/-0.05) and a red channel
     variation (hemoglobin) - reproduces "blotchiness" of real skin;
  c) per-region SSS mask (paint or derive from landmarks: eyelids, nostrils, ears, lips) for
     Subsurface depth 0.01-0.02, Subdermis colour from our LUT;
  d) roughness variation map from existing cavity map multiplied by a noise layer;
  e) makeup masks (lips/eyelids/brows/nails) as vertex/UV masks + separate overlay layer.
- Dynamic wrinkles: once rigged, build the Studio tension-map GN group (rest_position vs
  deformed: area-compression and doubled-angle directional stretch attributes) and drive a
  procedural cell-based wrinkle bump in the shader - this is the CJ "Wrinkles node" analogue.
- Geometry: use our morph controls for race/gender/age blending (already the same idea as
  Universal Human base-mesh mixing); add a light muscle layer only if subcutaneous motion is
  needed for animation.
- For gradient-based fitting: split the objective - geometry (landmark/morph fit, already
  working) vs appearance (fit base tone + SSS depth + roughness to reference colour statistics;
  the rest are generated, not fitted).

## 6. Cross-check against two external reviews + Blender 5.3 Principled facts (30 Dec)

Verified locally with bpy 5.3.1:
- Principled BSDF inputs now include Subsurface Method (BURLEY / RANDOM_WALK / RANDOM_WALK_SKIN
  / RANDOM_WALK_LEGACY), Subsurface IOR, Subsurface Anisotropy, Coat Weight/Roughness/IOR/Tint/
  Normal, Sheen Weight/Roughness/Tint, Diffuse Roughness, Thin Wall, Thin Film.
- CharMorph Vitruvian skin (node group VitruvianSkin) already uses RANDOM_WALK_SKIN, aniso 0.8,
  Subsurface Scale 0.005, Roughness 0.43, Specular IOR Level 0.5, Coat 0, Sheen 0. Textures:
  4K EXR (skin_disp 233 MB/tile, skin_light/dark_col 46 MB/tile, cavity_rough_coat 27 MB/tile).
  So the "old skin model" numbers quoted from CharMorph-db (8-bit height, spec 0.025,
  roughness 0.3, sss 14/5/3 mm, Voronoi pores in UV) describe the MB-Lab characters, not
  Vitruvian.
- Missing on Vitruvian: pore-level high-frequency displacement, separate roughness/SSS maps,
  seam/coat (0), sheen/vellus (0), wrinkle maps, tension maps.
Procedural route (no image authoring): RWS_SKIN + aniso 0.8 (already), Subsurface Scale ~0.01,
Coat 0.1-0.25 / Coat Roughness 0.15-0.35 / IOR 1.45 (sebum film), Sheen 0.1-0.25 / rough 0.4
(vellus), Diffuse Roughness 0.3-0.5; procedural bump = object-space Voronoi pores (~0.3-0.7 mm)
+ fine Noise + stretched mid-frequency wrinkle noise via Bump node; roughness variation noise
around 0.35-0.45 times existing cavity map; SSS mask from Geometry Nodes curvature/region
attribute instead of image; tension-map GN group for dynamic wrinkle bump (no maps).
Honest limit: sculpted anatomical pore flow and per-expression stretched pore maps cannot be
matched exactly procedurally; if needed later, bake our own procedural stack to 4K maps.

## 7. GNM Head and photohuman (30 Dec)

GNM Head (google.github.io/GNM/head, arXiv 2607.23687): a generative anthropometric head
model: 17,821-vertex topology including skin, eyeballs, upper/lower teeth, tongue; disentangled
linear bases: identity 253 (170 head/skin + 80 teeth + 3 eyeballs), expression 383 (100 left
eye region + 100 right + 150 lower face + 32 tongue + 1 pupil dilation); LBS with neck/head/
two eyes. It is a shape + articulation prior, not an appearance model (no albedo).
photohuman (github.com/super3/photohuman, MIT): uses GNM head+body as base; GLR 729 dense
landmarks fit identity/expression/pose/lens; skin albedo (2048) + relief map + folds derived
from the photo with the fitted lighting removed; skin tone solved over 61 albedo values using
camera, lip redness, eye-white and shine clues; brows measured from photo and painted into
albedo; "rest face" concept: keep a mild friendly mouth (what people recognise), undo
squint/frown/laugh; hair worn detector (tied tail/bun/pulled back or loose); eyes with
refracting cornea; hair strand by strand; 52 ARKit face shapes, blinking/breathing/looking
around animation.

Our "ghost" diagnosis from ref vs render comparison (look_render3): fit-v2 controls include
Eyes_UpperLidOpenness 0.41, Eyes_LowerLidOpenness 0.36, Eyes_Size 0.20,
Eyes_Assymetry_Right 0.6 -> wide startled lid opening with exposed sclera (the fitter opened
lids and enlarged eyes to match 468 landmarks); iris pale; brows faint; no lash line; mouth
neutral->deadpan; lips desaturated; hair loose instead of tied; no bindi/earrings.
Fix candidates: reset lid openness/eye size/asymmetry to neutral; add mild smile (FACS);
dark brows/lash line; warm lips; then hair tied back.
