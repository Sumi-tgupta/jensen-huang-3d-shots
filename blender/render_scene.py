import bpy, os, sys, argparse
parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True)
parser.add_argument("--shot", required=True)
parser.add_argument("--samples", type=int, default=64)
parser.add_argument("--percent", type=int, default=100)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
if not os.path.isfile(args.blend):
    raise RuntimeError("Missing saved Blender project: " + args.blend)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(args.blend))
scene = bpy.context.scene
scene.render.resolution_percentage = args.percent
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.abspath("shot%s.mp4" % args.shot)
scene.render.image_settings.color_mode = "RGBA"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
scene.render.ffmpeg.gopsize = 30
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples = args.samples
elif hasattr(scene, "cycles"):
    scene.cycles.samples = args.samples
bpy.ops.render.render(animation=True)
print("MP4_RENDER_FINISHED=shot%s.mp4" % args.shot)
