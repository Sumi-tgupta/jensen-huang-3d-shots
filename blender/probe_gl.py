"""Exit 0 if Eevee Next can render on this machine (software GL), else exit 1 -> workflow falls back to Cycles."""
import os
import sys
import tempfile

import bpy

try:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 4
    sc.render.resolution_x = sc.render.resolution_y = 64
    sc.render.resolution_percentage = 100
    bpy.ops.mesh.primitive_cube_add()
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.location = (4, -4, 3)
    cam.rotation_euler = (1.0, 0, 0.8)
    sc.collection.objects.link(cam)
    sc.camera = cam
    out = os.path.join(tempfile.gettempdir(), "probe_gl.png")
    if os.path.exists(out):
        os.remove(out)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    ok = os.path.exists(out) and os.path.getsize(out) > 0
    print("PROBE_EEVEE", "OK" if ok else "FAIL")
    sys.exit(0 if ok else 1)
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    print("PROBE_EEVEE FAIL", e)
    sys.exit(1)
