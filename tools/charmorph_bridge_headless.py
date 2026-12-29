"""Run CharMorph as a headless TCP bridge (for MCP / agent use).

    flatpak run org.blender.Blender -b --python tools/charmorph_bridge_headless.py -- \
        [--port 9765] [--token TOKEN] [--ready-file PATH]

Blocks in a socket accept loop on Blender's main thread; each request is dispatched
directly to CharMorph.agent_api. The host-side MCP server (mcp_server/charmorph_mcp.py)
connects to this port.
"""

import argparse
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=int(os.environ.get("CHARMORPH_BRIDGE_PORT", "9765")))
ap.add_argument("--token", default=os.environ.get("CHARMORPH_BRIDGE_TOKEN", ""))
ap.add_argument("--ready-file", default="")
args = ap.parse_args(argv)

if "CharMorph" not in bpy.context.preferences.addons:
    print("enabling CharMorph addon...", flush=True)
    bpy.ops.preferences.addon_enable(module="CharMorph")

from CharMorph import agent_bridge  # noqa: E402

agent_bridge.serve(port=args.port, token=args.token, ready_path=args.ready_file or None)
