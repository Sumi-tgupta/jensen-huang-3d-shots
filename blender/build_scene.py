import bpy, os, sys, importlib
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
SHOTS = {"01":"shot01_workshift","01b":"shot01b_workshift_exit","02":"shot02_curve_triangle","03":"shot03_board","04":"shot04_oneshot","05":"shot05_chain","06":"shot06_pipeline"}
shot = os.environ.get("SHOT", "")
if shot not in SHOTS:
    raise RuntimeError("Unknown shot ID: %r" % shot)
module = importlib.import_module(SHOTS[shot])
scene = module.build()
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//frames/"
scene.frame_set(scene.frame_start)
out_dir = os.path.abspath(os.path.join(ROOT, "..", "built"))
os.makedirs(out_dir, exist_ok=True)
blend_path = os.path.join(out_dir, "shot%s.blend" % shot)
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print("BLENDER_PROJECT_SAVED=" + blend_path)
