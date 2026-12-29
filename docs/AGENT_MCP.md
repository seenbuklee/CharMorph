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
