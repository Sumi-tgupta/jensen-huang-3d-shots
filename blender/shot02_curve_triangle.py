"""SHOT 2 - CURVE VS TRIANGLE. Same vase profile, smooth (revolved curve) vs triangulated mesh."""
import math

import bpy

import common as C

SHOT_NAME = "shot02_curve_triangle"
FRAME_END = 300
LENS = 50.0

# Bezier profile in the XZ plane: (point, handle_left, handle_right) as (x=radius, z=height).
# Height 2.4 m, max radius 0.6 m (belly handles are vertical so the curve never overshoots 0.6).
PROFILE = [
    ((0.30, 0.00), (0.30, 0.00), (0.45, 0.10)),    # base rim
    ((0.60, 0.90), (0.60, 0.40), (0.60, 1.40)),    # belly (max radius)
    ((0.22, 1.95), (0.22, 1.65), (0.22, 2.15)),    # neck
    ((0.40, 2.40), (0.24, 2.28), (0.50, 2.50)),    # lip (height 2.4)
]


def _profile_curve(name, angle=0.0, bevel=0.0, res=24):
    """Bezier profile rotated by `angle` about Z (angle 0 = the XZ plane)."""
    ca, sa = math.cos(angle), math.sin(angle)

    def r(p):
        return (p[0] * ca, p[0] * sa, p[1])

    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(PROFILE) - 1)
    for bp, (p, hl, hr) in zip(sp.bezier_points, PROFILE):
        bp.handle_left_type = bp.handle_right_type = "FREE"
        bp.co = r(p)
        bp.handle_left = r(hl)
        bp.handle_right = r(hr)
    cu.bevel_depth = bevel
    return cu


def _profile_mesh(name):
    """Evaluate the Bezier profile and return an edge-chain mesh closed on the axis at z=0."""
    cu = _profile_curve("Vase_Profile", res=10)   # ~31 rings: readable wireframe
    ob = bpy.data.objects.new("Vase_Profile", cu)
    C.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    tmp = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    pts = [(v.co.x, 0.0, v.co.z) for v in tmp.vertices]
    bpy.data.meshes.remove(tmp)
    ob.hide_render = True
    ob.hide_viewport = True
    verts = [(0.0, 0.0, 0.0)] + pts          # axis point closes the base
    edges = [(i, i + 1) for i in range(len(verts) - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    me.update()
    return me


def _vase(name, loc, smooth):
    me = _profile_mesh(name + "_mesh")
    ob = C.make_obj(name, me, loc)
    s = ob.modifiers.new("Screw", "SCREW")
    s.axis = "Z"
    s.angle = math.radians(360)
    s.steps = 64
    s.render_steps = 64
    s.screw_offset = 0.0
    s.use_merge_vertices = True
    s.merge_threshold = 0.0005
    s.use_smooth_shade = smooth
    return ob


def build():
    C.base_scene(FRAME_END)
    grey = C.mat_grey()
    seam = C.mat_emission("SEAM", C.SEAM_HEX, 1.0)

    # --- smooth vase: revolved curve + 8 meridian seam lines ---------------------
    vc = _vase("Vase_Curved", (-2.2, 0, 0), smooth=True)
    vc.data.materials.append(grey)
    for k in range(8):
        cu = _profile_curve("Meridian_%d" % (k + 1), angle=math.radians(45.0 * k), bevel=0.008)
        cu.materials.append(seam)
        m = bpy.data.objects.new("Meridian_%d" % (k + 1), cu)
        C.link(m)
        m.parent = vc

    # --- triangulated vase: flat shading + wireframe overlay ---------------------
    vt = _vase("Vase_Tri", (2.2, 0, 0), smooth=False)
    vt.data.materials.append(grey)
    vt.data.materials.append(seam)
    vt.modifiers.new("Triangulate", "TRIANGULATE")
    w = vt.modifiers.new("Wireframe", "WIREFRAME")
    w.thickness = 0.01
    w.use_replace = False
    w.use_even_offset = True
    w.use_relative_offset = False
    w.material_offset = 1
    scr = vt.modifiers["Screw"]
    for f, n in ((1, 6), (60, 10), (120, 18), (180, 32), (240, 64)):
        for prop in ("steps", "render_steps"):
            C.key(scr, prop, f, n, "CONSTANT")

    # --- orbiting camera ---------------------------------------------------------------
    orbit = C.add_empty("Orbit", (0, 0, 1.2))
    cam, look = C.add_camera(LENS, (0, -9, 2.5), (0, 0, 1.2), parent=orbit)
    C.key(orbit, "rotation_euler", 1, (0, 0, math.radians(-20)), "LINEAR")
    C.key(orbit, "rotation_euler", 300, (0, 0, math.radians(20)), "LINEAR")
    return SHOT_NAME
