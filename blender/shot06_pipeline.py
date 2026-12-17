"""SHOT 6 - THE PIPELINE. Fixed-function stages; the point-cloud 'Pts' is processed twice (CPU lane, then GPU lane)."""
import math
import random

import common as C

SHOT_NAME = "shot06_pipeline"
FRAME_END = 540
LENS = 35.0
GRID_C = (6.0, -1.5, 2.3)        # PixelGrid centre: floats above Station_Pixels (keeps it inside the frame)


def build():
    C.base_scene(FRAME_END)
    grey = C.mat_grey()
    green = C.mat_green_work()

    C.make_box("Lane_CPU", (22, 2.6, 0.1), (0, 1.5, 0), grey)
    C.make_box("Lane_GPU", (22, 2.6, 0.1), (0, -1.5, 0), grey)
    C.make_box("Lane_GPU_Edge", (22, 0.04, 0.02), (0, -2.78, 0.06), green)

    smesh = C.box_mesh("station_mesh", (1.6, 1.6, 1.2))
    st = {}
    for name, x, y in (("Station_Transform", -6, 1.5), ("Station_Lighting", -2, 1.5),
                       ("Station_Assembly", 2, -1.5), ("Station_Pixels", 6, -1.5)):
        ob = C.make_obj(name, smesh, (x, y, 0.7), grey)
        b = ob.modifiers.new("Chamfer", "BEVEL")
        b.width = 0.06
        b.segments = 1
        b.limit_method = "ANGLE"
        st[name] = ob
    # shift: stations slide to the GPU lane with a 0.4 m hop, 20-frame stagger
    for name, x, t0 in (("Station_Transform", -6, 240), ("Station_Lighting", -2, 260)):
        ob = st[name]
        C.key(ob, "location", t0, (x, 1.5, 0.7))
        C.key(ob, "location", t0 + 35, (x, 0.0, 1.1))
        C.key(ob, "location", t0 + 70, (x, -1.5, 0.7))

    # idle units in the CPU lane
    imesh = C.box_mesh("idle_mesh", (0.3, 0.3, 0.3))
    for n, x in enumerate((-6, -4, -2), start=1):
        ob = C.make_obj("Idle_%d" % n, imesh, (x, 1.5, 0.2), grey, scale=(0, 0, 0))
        C.key(ob, "scale", 329, (0, 0, 0), "LINEAR")
        C.key(ob, "scale", 340, (1, 1, 1))
        t = 340 + 10 * n
        k = 0
        while t + 30 <= 540:
            C.key(ob, "scale", t + 30, (1.12, 1.12, 1.12) if k % 2 == 0 else (1, 1, 1))
            t += 30
            k += 1

    # ---- Pts ---------------------------------------------------------------------------------
    solid = C.mat_principled("PTS_SOLID", C.GREEN_HEX, 0.0, 0.4, emit_hex=C.GREEN_HEX, emit_strength=0.25)
    pts = C.make_obj("Pts", C.icosphere_mesh("Pts_mesh", 0.5, 1, smooth=True), (-9, 1.5, 0.6), [solid, green])
    wire = pts.modifiers.new("Wire", "WIREFRAME")
    wire.thickness = 0.015
    wire.use_replace = True
    wire.material_offset = 1
    flat = pts.modifiers.new("Facets", "EDGE_SPLIT")
    flat.use_edge_angle = True
    flat.split_angle = math.radians(20)
    flat.show_render = False
    flat.show_viewport = False
    R = math.radians

    def P(f, loc, rz, interp="BEZIER"):
        C.key(pts, "location", f, loc, interp)
        C.key(pts, "rotation_euler", f, (0, 0, R(rz)), interp)

    # pass 1 (frames 20-230)
    for f, loc, rz in ((20, (-9, 1.5, .6), 0), (45, (-7.4, 1.5, .6), 0), (58, (-6, 1.5, .6), 0),
                       (66, (-6, 2.0, .6), 45), (78, (-4.7, 2.0, .6), 45), (100, (-2.9, 2.0, .6), 45),
                       (108, (-2, 2.0, .6), 45), (116, (-1.0, 2.0, .6), 45), (132, (-0.3, 0.25, 2.0), 45),
                       (150, (0.2, -1.5, .6), 45), (168, (1.4, -1.5, .6), 45), (178, (2, -1.5, .6), 45),
                       (190, (3.0, -1.5, .6), 45), (205, (5.0, -1.5, .6), 45), (214, (6, -1.5, .6), 45)):
        P(f, loc, rz)
    P(330, (6, -1.5, .6), 45, "CONSTANT")            # parked (hidden) until pass 2
    # pass 2 (frames 340-440): straight along the GPU lane at 2x speed
    P(339, (-9, -1.5, .6), 0, "LINEAR")
    P(340, (-9, -1.5, .6), 0, "LINEAR")
    P(432, (6, -1.5, .6), 0, "LINEAR")

    for f, v in ((1, True), (104, False), (336, True), (381, False)):
        C.key(wire, "show_render", f, v, "CONSTANT")
    for f, v in ((1, False), (172, True), (336, False), (405, True)):
        C.key(flat, "show_render", f, v, "CONSTANT")
    for f, v in ((1, 1.0), (214, 1.0), (218, 0.0), (339, 0.0), (342, 1.0), (432, 1.0), (436, 0.0)):
        C.key(pts, "scale", f, (v, v, v), "LINEAR")

    # ---- PixelGrid: 24 x 14 cubes of 0.06 m -------------------------------------------------
    grid = C.add_empty("PixelGrid", GRID_C, "PLAIN_AXES", 0.3)
    pmat = C.mat_emission("PIXEL", C.GREEN_HEX, 0.0)
    pm = C.box_mesh("pixel_mesh", (0.06, 0.06, 0.06))
    rng = random.Random(6)
    n = 0
    for r in range(14):
        for c in range(24):
            n += 1
            ob = C.make_obj("Pixel_%04d" % n, pm, ((c - 11.5) * 0.075, 0, (r - 6.5) * 0.075), pmat)
            ob.parent = grid
            s1, s2, s3 = 218 + rng.uniform(0, 10), 326 + rng.uniform(0, 4), 432 + rng.uniform(0, 4)
            fr = [1, s1, s1 + 4, s2, s2 + 4, s3, s3 + 4]
            sc = [(0, 0, 0), (0, 0, 0), (1, 1, 1), (1, 1, 1), (0, 0, 0), (0, 0, 0), (1, 1, 1)]
            C.bake(ob, "scale", fr, sc, "LINEAR")
    s = C.emission_strength(pmat)
    for f, v in ((1, 0.0), (222, 0.0), (232, 3.0), (326, 3.0), (334, 0.0), (432, 0.0), (440, 3.0)):
        C.key(s, "default_value", f, v, "LINEAR")

    cam, look = C.add_camera(LENS, (0, -18, 7), (0, 0, 0.5))
    C.key(cam, "location", 1, (0, -18, 7))
    C.key(cam, "location", 240, (0, -16, 6.5))
    C.key(cam, "location", 450, (0, -16, 6.5))
    C.key(cam, "location", 540, (0, -22, 9))
    return SHOT_NAME
