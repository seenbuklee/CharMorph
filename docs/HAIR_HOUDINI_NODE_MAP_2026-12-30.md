# Houdini hair tutorial -> Blender equivalent (1080p frame read, 30 Dec 2026)

Video: https://youtu.be/mrLDm3azDJE (Free Tutorial: Hair Grooming In Houdini Using Guide Geometry | Inspired by Disney Research).
Source: 1080p copy v1_1080.mp4 (501 MB), frames every 10 s (f1080/g_0001..0460), network editor crops read at full resolution (c_0200_bot, c_0260_bot, c_0300_bot, c_0330_bot).

## Node inventory read from the network editor (obj/groom_main)
- Circle  (profile curve; later converted to a polygon with more sides, UV-mapped)
- PolyFrame  (tangent / normal / bitangent attributes along the curve: N, tangent, bitangent, uv)
- Attribute Wrangle "create_orient_attribute"  (quaternion `orient` from tangent+up, per point)
- Attribute Wrangle "create_twist"  (quaternion multiply on `orient`, driven by a parameter ramp along the curve)
- Attribute Wrangle "hair_width"  (width attribute per point, Run Over: Points)
- UV Texture "uvtexture3"  (UV along the curve drives colour/width)
- Delete  (remove points/primitives by rule)  and  Attribdelete  (remove attributes)
- Attribute Randomize  (per-strand random values)
- Group  (selection groups)  and  Visualize Attribute / visualize1 / visualize2  (viewport visualisation)
- Copy to Points  (profile circle instanced on the curve points -> child hair)
- Tab menu categories seen: Deform, Digital Assets, Dynamics, Export, Fur, File, Geometry, Group, Machine Learning, Managers, Scene Graph, Texturing, Utility, Volume.

## Mapping to Blender (Geometry Nodes / Python)
- Circle -> Curve Circle (GN), or bpy curve primitive circle.
- PolyFrame -> Curve Tangent + Normal (GN), or Curve to Points (gives tangent + normal per point); Python: tangent from neighbouring points, normal from surface.
- create_orient_attribute -> Store Named Attribute (Rotation) built with Align Rotation to Vector (tangent) and up = normal; Python: mathutils tangent.to_track_quat('X','Z').
- create_twist -> Rotate Rotation (GN) by an angle driven by Spline Parameter (factor/length) multiplied on the point rotation; Python: quaternion multiplication on the stored quaternion.
- hair_width / uvtexture3 -> Spline Parameter -> Map Range -> Store Named Attribute (radius), i.e. Set Hair Curve Profile in Blender.
- Attribute Randomize -> Random Value per spline (index seed) -> Store Named Attribute.
- Delete / Attribdelete -> Delete Geometry / Remove Named Attribute.
- Visualize Attribute -> Viewer node (GN) or a material Attribute node.
- Copy to Points -> Instance on Points with a realised circle, or Curve to Mesh with per-point radius (Blender hair curve profile).
- Group -> geometry selection by named attribute / vertex group.

## Pipeline in Blender terms (what to build next)
1. Guides: the blockout clump spines (Bezier control points) -> Hair Curves guide object, attached to the scalp (Set Attachment Surface).
2. Per-point frames: Curve to Points (tangent + normal) -> Align Rotation to Vector -> Store rotation (parallel transport, not an up-vector flip).
3. Children: Interpolate Hair Curves from the guides (density), then Set Hair Curve Profile (radius root->tip from Spline Parameter), clump and noise.
4. Styling: Rotate Rotation per point for twist (angle ramp along the spline), offset profile + rotation for curl, random per-strand variation, colour ramp + random for melanin.
