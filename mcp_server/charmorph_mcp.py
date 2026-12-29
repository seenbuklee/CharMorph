#!/usr/bin/env python3
"""Charmorph MCP server (stdio) — forwards to the CharMorph TCP bridge in Blender.

Env:
  CHARMORPH_BRIDGE_HOST  default 127.0.0.1
  CHARMORPH_BRIDGE_PORT  default 9765
  CHARMORPH_BRIDGE_TOKEN default "" (must match the bridge's --token if set)

Run:  uv run --with mcp python mcp_server/charmorph_mcp.py
Start the Blender side first:
  flatpak run org.blender.Blender -b --python tools/charmorph_bridge_headless.py -- --port 9765
"""

import json
import os
import socket
import threading
from typing import Any

from mcp.server.mcpserver import MCPServer

HOST = os.environ.get("CHARMORPH_BRIDGE_HOST", "127.0.0.1")
PORT = int(os.environ.get("CHARMORPH_BRIDGE_PORT", "9765"))
TOKEN = os.environ.get("CHARMORPH_BRIDGE_TOKEN", "")

_lock = threading.Lock()
_sock: socket.socket | None = None
_recv_buf = b""
_next_id = 0


class BridgeError(RuntimeError):
    pass


def _recv_line(s: socket.socket) -> bytes:
    global _recv_buf
    while b"\n" not in _recv_buf:
        chunk = s.recv(65536)
        if not chunk:
            raise ConnectionError("bridge closed the connection")
        _recv_buf += chunk
    line, _recv_buf = _recv_buf.split(b"\n", 1)
    return line


def _bridge(tool: str, **args: Any) -> Any:
    """Send one request to the Blender-side bridge and return the result."""
    global _sock, _next_id, _recv_buf
    with _lock:
        for attempt in (0, 1):
            try:
                if _sock is None:
                    _sock = socket.create_connection((HOST, PORT), timeout=120)
                    _recv_buf = b""
                _next_id += 1
                req = {"id": _next_id, "token": TOKEN, "tool": tool, "args": args}
                _sock.sendall((json.dumps(req) + "\n").encode("utf-8"))
                line = _recv_line(_sock)
                resp = json.loads(line.decode("utf-8"))
                if resp.get("ok"):
                    return resp.get("result")
                err = resp.get("error", "unknown bridge error")
                if attempt == 0 and ("closed" in err.lower() or "connection" in err.lower()):
                    _sock.close()
                    _sock = None
                    continue
                raise BridgeError(err)
            except (ConnectionError, OSError) as e:
                if _sock is not None:
                    try:
                        _sock.close()
                    except Exception:  # noqa: BLE001
                        pass
                    _sock = None
                if attempt == 0:
                    continue
                raise BridgeError(
                    "No CharMorph bridge at %s:%d (%s). Start Blender headless: "
                    "flatpak run org.blender.Blender -b --python tools/charmorph_bridge_headless.py"
                    % (HOST, PORT, e)
                ) from e
    raise BridgeError("unreachable")


mcp = MCPServer(
    "charmorph",
    instructions=(
        "Agent control of CharMorph characters in Blender (create, morph, skin, hair, assets, "
        "finalize, save). Call charmorph_status first; if it reports no active character, call "
        "charmorph_new_character. Control names come from charmorph_catalog; values are clamped "
        "to each control's range."
    ),
)


@mcp.tool()
def charmorph_status() -> dict:
    """Addon version, active character/object, characters installed on disk."""
    return _bridge("status")


@mcp.tool()
def charmorph_list_characters() -> list:
    """Characters available on disk with license, hairstyle/preset counts and assets."""
    return _bridge("list_characters")


@mcp.tool()
def charmorph_catalog(char: str | None = None, include_l3: bool = False) -> dict:
    """Full control catalog for a character: L1 types, L2 morphs with [min,max], presets,
    hairstyles, assets, armatures (L3 expression names only when include_l3=True)."""
    return _bridge("catalog", char=char, include_l3=include_l3)


@mcp.tool()
def charmorph_inspect() -> dict:
    """State of the active character: verts, shape keys, nonzero controls, materials,
    fitted assets, hair, rig."""
    return _bridge("inspect")


@mcp.tool()
def charmorph_measure() -> dict:
    """World-space bounding box, dimensions (m) and height (cm) of the evaluated mesh."""
    return _bridge("measure")


@mcp.tool()
def charmorph_measure_body() -> dict:
    """Anthropometric-style measures from the evaluated mesh (cm): height, bust, waist,
    hip (slab convex-hull girths), inseam (crotch height). Approximate, consistent."""
    return _bridge("measure_body")


@mcp.tool()
def charmorph_new_character(
    char: str = "Vitruvian",
    preset: str | None = None,
    morphs: bool = True,
    expressions: bool = False,
) -> dict:
    """Create a character at the 3D cursor. preset e.g. 'NorthIndian'/'SouthIndian';
    morphs=True imports L2 shape keys (needed for set_controls); expressions imports FACS."""
    return _bridge("new_character", char=char, preset=preset, morphs=morphs,
                   expressions=expressions)


@mcp.tool()
def charmorph_apply_preset(name: str, mix: bool = False) -> dict:
    """Apply a named preset (morphs + materials), e.g. 'NorthIndian'."""
    return _bridge("apply_preset", name=name, mix=mix)


@mcp.tool()
def charmorph_set_controls(values: dict[str, float], clamp: bool = True) -> dict:
    """Batch-set L2 morph values, e.g. {"Waist_Hips_Width": 0.3, "Chest_Breast_Size": 0.2}.
    Values are clamped to the control range unless clamp=False. One mesh update per call."""
    return _bridge("set_controls", values=values, clamp=clamp)


@mcp.tool()
def charmorph_reset_controls(names: list[str] | None = None) -> dict:
    """Zero the named L2 controls, or all of them when names is omitted."""
    return _bridge("reset_controls", names=names)


@mcp.tool()
def charmorph_set_skin(values: dict[str, Any]) -> dict:
    """Set material-node slider values, e.g. {"Melanin Fraction": 0.65,
    "Hemoglobin Fraction": 0.8}. Names from charmorph_inspect()['materials']."""
    return _bridge("set_skin", values=values)


@mcp.tool()
def charmorph_set_hair(style: str, color: str | None = None) -> dict:
    """Create/assign a hairstyle ('default' or a name from catalog()['hairstyles'])."""
    return _bridge("set_hair", style=style, color=color)


@mcp.tool()
def charmorph_wear_asset(name: str) -> dict:
    """Fit an asset from catalog()['assets'], e.g. 'Shirt', 'Pants', 'Eyeshadow'."""
    return _bridge("wear_asset", name=name)


@mcp.tool()
def charmorph_finalize(
    rig: bool = True,
    expressions: str = "NO",
    morph: str = "NO",
    subdivision: str = "RO",
    copy_drivers: bool = True,
    vg_cleanup: bool = False,
) -> dict:
    """Finalize the character: apply morphs (morph='NO'|'SK'|'AL'), import expressions
    ('NO'|'CH'|'CA'), add the armature rig, modifiers, cleanup."""
    return _bridge("finalize", rig=rig, expressions=expressions, morph=morph,
                   subdivision=subdivision, copy_drivers=copy_drivers, vg_cleanup=vg_cleanup)


@mcp.tool()
def charmorph_save(path: str) -> dict:
    """Save the current .blend to an absolute path."""
    return _bridge("save", path=path)


if __name__ == "__main__":
    mcp.run()
