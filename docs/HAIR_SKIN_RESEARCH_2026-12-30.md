# Hair grooming and skin: primary research notes (30 Dec 2026)

Sources are Blender official docs/training for hair, rendering/physiology literature for skin,
and production write-ups for dynamic stretch/wrinkle maps. No experiments in this file.

## 1. Hair grooming (official Blender documentation and training)

### Objects and data model
- Developer blog "The Future of Hair Grooming" (2022-07-08): the new hair system is built on
  **Curves objects**. Workflow: select the scalp mesh, Add > Curve > **Empty Hair**; Blender
  creates a curves object, sets it as surface, parents it, and adds a **Deform Curves on
  Surface** geometry-nodes modifier. Two workflows named: **destructive** (hand groom, for hero
  characters: comb, pinch, puff, shrink, slide) and **procedural** (parameters: clumpiness,
  length, density, kink, roughness, twist).
  (code.blender.org/2022/07/the-future-of-hair-grooming/)
- Manual "Curves Sculpting" (Blender 5.3): Curves Sculpt Mode brushes: Add Curves, Delete Curves,
  Cut Curves, Density, Comb, Snake Hook, Grow/Shrink, Pinch, Puff, Smooth, Slide. Key facts:
  brushes need a **Surface object** set; "Curves Sculpt tools only use the original mesh of the
  surface object and don't take its modifiers into account"; `Use Sculpt Collision` prevents
  curve segments passing through the surface; **Cage Opacity** overlays the editable parent
  curves under procedural children. Curves menu: Snap to Deformed Surface, Snap to Nearest
  Surface, Convert to Particle System.
  (docs.blender.org/manual/en/latest/sculpt_paint/curves_sculpting/introduction.html)

### Geometry Nodes hair bundle (shipped with Blender since 3.5)
- Manual "Hair Nodes" index (5.3): Deformation (Blend, Displace, Frizz, Hair Curves Noise, Roll,
  Rotate, Shrinkwrap, Smooth, Straighten, Trim); Generation (Duplicate, Generate, Interpolate);
  Guides (Braid, Clump, Create Guide Index Map, Curl); Read (Attachment Info, Curve Info, Curve
  Root, Curve Segment, Curve Tip); Utility (Attach Hair Curves to Surface, Redistribute Curve
  Points, Restore Curve Segment Length); Write (Set Hair Curve Profile).
  (docs.blender.org/manual/en/latest/modeling/geometry_nodes/hair/index.html)
- Interpolate Hair Curves: guide curves -> dense children; Distribution Random or **Poisson
  Disk**; **Density** + **Density Mask** + **Mask Texture** (image over Surface UV); Resting
  Surface option for deform stacks; Part by Mesh Islands to keep parted regions separate;
  Interpolation Guides (nearest guide count) and Distance to Guides; Seed.
- Braid Hair Curves (new in 5.x): deforms existing curves into multi-strand braids around guide
  curves; inputs Factor, Subdivision, Braid Start, Radius, Shape, Frequency, strand thickness,
  flare, and a **Hair Tie** object/geometry to cap or bind the end; outputs Geometry, Flare
  Parameter, Strand Index, Guide Index. Good candidate for a tie/bun anchor.
- Clump Hair Curves / Create Guide Index Map: clumps are generated around guides; multiple clump
  layers should each generate their own guide map (not reuse one) - Simon Thommes, Blender
  Studio blog comments.
- Studio blog "Procedural Hair Nodes" (Simon Thommes, 2023-02-22): the bundled node-group assets
  implement parent-hair guides + procedural children, noise, clumping - and keep the guides
  editable (cage overlay); collaboration with Daniel Bystedt; first case of Blender shipping
  built-in node-group assets. Known gap at the time: simulation and surface-animation behaviour.
  (studio.blender.org/blog/procedural-hair-nodes/)
- Official training videos: "Hair Assets in Blender 3.5" and "Make Procedural Fur in Blender
  3.5" (Blender Studio, Geometry Nodes from Scratch, Simon Thommes).
  (studio.blender.org/training/geometry-nodes-from-scratch/...)

### Practical groom order implied by the docs
1. Empty Hair on the scalp (or a dedicated scalp mesh island).
2. Guide (parent) curves: sculpt with Comb/Pinch/Puff/Slide/Grow; add via Add Curves or
   Generate Hair Curves.
3. Children: Interpolate Hair Curves (guide count, Poisson disk, density mask, seed).
4. Layer deformation: Clump, Frizz, Hair Curves Noise, Curl, Trim, Shrinkwrap (collision),
   Smooth, Straighten.
5. Parting/regions: mesh islands or Group ID/guide map per part.
6. Tying: Braid Hair Curves' Hair Tie input; or split the grooms into scalp + bun objects
   (Blender Studio answer: separate hair objects per part is the easiest isolation).
7. Shader: Principled Hair BSDF (parameters: color/tint, roughness, radial roughness, coat,
   IOR, offset, random color/roughness - the same inputs CharMorph hair_colors.yaml sets).

## 2. Skin: anatomy, physiology, optics

From "An Introduction to Light Interaction with Human Skin" (RITA v11 n1) and GPU Gems 3 ch.14:
- Layers: **stratum corneum** 0.01-0.02 mm (dead corneocytes + lipid matrix, low absorption,
  ~5-7% Fresnel surface reflection over the spectrum); **epidermis** 0.027-0.15 mm, contains
  **melanin** in melanosomes (volume fraction about 1.3% light skin to 43% dark skin); two
  melanins: eumelanin (brown/black, dominates colour) and phaeomelanin (red/yellow, ratio
  0.049-0.36 across individuals); **dermis** 0.6-3 mm (papillary + reticular): collagen fibre
  scattering (Mie ~2.8 um fibres; Rayleigh for smaller), **blood** 0.2-7% volume fraction,
  hemoglobin 134-173 g/L, oxygenated ~90-95% in arteries, deoxygenated >47% in veins; also
  bilirubin and beta-carotene (yellow/olive tint); **hypodermis** fat, optically back-scattering,
  up to 3 cm thick, absent in eyelids.
- Optics: surface reflection Fresnel (rough oily top layer -> specular BRDF lobe), then
  subsurface scattering; epidermis mostly forward Mie scattering; dermis multiple scattering
  becomes diffuse quickly. Realistic skin needs at least two subsurface layers (Donner & Jensen
  2005: one layer insufficient, three-layer better; 2006 two-layer works).
- GPU Gems 3 ch.14: normal/albumen maps alone look "hard and dry" without correct specular
  (roughness ~ oily layer) and subsurface scattering; blending/diffusion blur approaches for
  real-time.
- CharMorph Vitruvian mapping: it has Melanin Fraction + Hemoglobin Fraction LUT (a chromophore
  approximation) but no separate layer stack, no oil/specular vs SSS separation beyond one
  Principled setup, no melanin/carotene spatial variation, no per-region SSS depth mask
  (Chris Jones uses a B&W SSS mask to curtail depth around eyelids, nose, ears).

## 3. Dynamic stretch maps / tension maps (what they are and how they were built)

- **Blender Studio, "Procedural Wrinkles"** (Simon Thommes, 2023-01-12, open movie Charge):
  - Tension maps computed in **Geometry Nodes** by comparing the deformed mesh with the
    undeformed (rest) mesh; passed to the shader as attributes.
  - Face compression: area ratio mapped to 0 (full compression) .. 1 (infinite stretch), 0.5 =
    equal area; formula 1 - 2^(-A_deformed / A_base).
  - Directional stretch map: compare edge length deformed vs undeformed, look up the edge
    direction in UV space, weight direction by length change; **average vectors**. Opposing
    directions cancel in Euclidean 2D, so they transform into a **doubled-angle polar space**
    (multiply polar angle by 2): opposite vectors map to the same vector. Edge length only
    misses pure shear: triangulate in two ways and average; requires quad-only mesh; has a
    noticeable performance cost.
  - In the shader: UV space split into cells; inside each cell squash a Perlin noise along the
    tension direction; repeat 4 times with randomised grid offsets to hide cell seams; use as
    bump. Limitation: cannot make wrinkles crossing multiple cells; manual sculpted maps still
    used for medium-scale detail (procedural only for micro detail).
  - (studio.blender.org/blog/procedural-wrinkles/)
- **Chris Oat, "Real-Time Wrinkles" (SIGGRAPH 2007)**: dynamic wrinkle weight from triangle
  area before/after skinning: w = clamp((A_object - A_world)/A_object, -1, 1); +1 compression,
  -1 stretch, 0 none; blends stretch/compress wrinkle maps; notes the approximation: a triangle
  can stretch in one direction and compress in another (delta area ~ 0 -> no wrinkle).
  (chrisoat.com/papers/Oat-Wrinkles(Siggraph07).pdf)
- **Disney Research, "Fast Dynamic Facial Wrinkles" (2024)**: wrinkles perpendicular to the
  stress axis widen/shallow under stretch and deepen/narrow under compression; modifies the
  displacement map construction per frame; fast path = precomputed displacement maps of wrinkle
  directions blended in the shader.
- **US Patent 8217955** ("Producing wrinkles ... based on surface stress"): per-pixel directional
  stress from comparing rest and current pose; gradient of a wrinkle texture mapped to both
  poses; normal perturbed by stress.
- **Blender implementation notes**: Geometry Nodes can read the rest position via the
  `rest_position` attribute (built-in, available since 4.1); a tension-map modifier must sit
  after Armature/shape keys and before Subdivision. Commercial "Folds Modifier" (Superhive) does
  exactly this: Tension map (FaceArea) modifier + Folds modifier.
  (blender.stackexchange.com/questions/318551; superhivemarket.com/products/folds-modifier/docs)

## 4. What this means for our pipeline (next actions, not done yet)

- Hair: create a fresh **Curves object** (Empty Hair) on the fitted head/scalp instead of any
  pack hairstyle; author guide curves procedurally (Generate + Interpolate with Poisson disk &
  density mask), add Clump/Frizz/Noise/Curl, Trim to length, Shrinkwrap for scalp collision,
  and use Braid Hair Curves' Hair Tie or a second groom object for the bun. Shader = Principled
  Hair BSDF via hair_colors.yaml.
- Skin: keep the chromophore LUT tuning; add (a) procedural pore/micro-wrinkle bump, (b)
  per-region SSS mask (eyelids/nose/ears reduced), (c) melanin/carotene variation noise.
- Stretch maps: once the rig exists, build the Studio tension-map node group (area compression
  + doubled-angle directional stretch) as a modifier after the armature, drive a procedural
  wrinkle bump in the skin shader.
