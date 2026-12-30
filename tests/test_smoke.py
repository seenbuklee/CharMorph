import bpy
import sys

print("bpy", bpy.app.version_string)
assert bpy.app.version_string.startswith("5.3"), bpy.app.version_string
print("TEST_OK")
