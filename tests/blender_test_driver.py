"""Run a Blender-side test script through the cli-anything-blender backend.

Usage:
  /home/riju279/.local/share/uv/tools/cli-anything-blender/bin/python \
      tests/blender_test_driver.py tests/test_smoke.py
"""
import os
import sys

from cli_anything.blender.utils import blender_backend

if len(sys.argv) < 2:
    raise SystemExit("usage: blender_test_driver.py <test_script.py>")
script = os.path.abspath(sys.argv[1])
r = blender_backend.render_script(script, timeout=1200)
print(r["stdout"][-8000:])
if r["stderr"]:
    print(r["stderr"][-3000:], file=sys.stderr)
sys.exit(r["returncode"])
