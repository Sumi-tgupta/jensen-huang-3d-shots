"""SHOT 4 - ONE SHOT. One continuous camera move: down through five circuit layers to a wafer, then a beam lights the dies."""
import math
import random

import bpy
from mathutils import Euler, Vector

import common as C

SHOT_NAME = "shot04_oneshot"
FRAME_END = 360
LENS = 35.0

LAYER_Z = [1.6, 1.2, 0.8, 0.4, 0.0]
FADE = [(74, 86), (79, 91), (83, 95), (88, 100), (92, 104)]   # alpha 1 -> 0 per layer
WAFER_Z = -6.0
DIE_Z = -5.945
PITCH = 0.6


def _layer_mesh(n):
    """4x4 m plane (slot 0) + 150 random thin rectangles (slot 1), seed = layer number."""
    rng = random.Random(n)
    verts = [(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)]
    faces = [(0, 1, 2, 3)]
    mats = [0]
    for _ in range(150):
        L = rng.uniform(0.3, 1.2)
        w, h = (L, 0.05) if rng.random() < 0.5 else (0.05, L)
        cx = rng.uniform(-2 + w / 2, 2 - w / 2)
        cy = rng.uniform(-2 + h / 2, 2 - h / 2)
        b = len(verts)
        z = 0.003
        verts += [(cx - w / 2, cy - h / 2, z), (cx + w / 2, cy - h / 2, z),
                  (cx + w / 2, cy + h / 2, z), (cx - w / 2, cy + h / 2, z)]
        faces.append((b, b + 1, b + 2, b + 3))
        mats.append(1)
    me = bpy.data.meshes.new("Layer_%d_mesh" % n)
    me.from_pydata(verts, [], faces)
    me.update()
    me.polygons.foreach_set("material_index", mats)
    return me


def _die_centres():
    """Half-pitch offset grid, the 60 dies nearest the centre (4-fold symmetric, all fully on the wafer)."""
    pts = [(i * PITCH + 0.3, j * PITCH + 0.3) for i in range(-6, 6) for j in range(-6, 6)]
    pts.sort(key=lambda p: (round(math.hypot(*p), 6), p[1], p[0]))
    pts = pts[:60]
    pts.sort(key=lambda p: (round(-p[1], 6), p[0]))       # row by row, left to right
    return pts


def build():
    # The floor must not sit at z=0 here (it would block the whole dive), so it lies just under the wafer.
    C.base_scene(FRAME_END, floor_z=WAFER_Z - 0.045)

    for n, z in enumerate(LAYER_Z, start=1):
        base = C.mat_principled("Layer_%d_BASE" % n, "14171C", 0.0, 0.6)
        rect = C.mat_emission("Layer_%d_RECTS" % n, C.GREEN_HEX, 1.5, fade=True)
        C.make_obj("Layer_%d" % n, _layer_mesh(n), (0, 0, z), [base, rect])
        f0, f1 = FADE[n - 1]
        for mat_socket in (C.alpha_socket(base), C.alpha_socket(rect)):
            C.key(mat_socket, "default_value", f0, 1.0)
            C.key(mat_socket, "default_value", f1, 0.0)

    C.make_obj("Wafer", C.cylinder_mesh("Wafer_mesh", 3.0, 0.08), (0, 0, WAFER_Z),
               C.mat_principled("WAFER", C.GREY_HEX, 0.8, 0.25))

    die_mesh = C.box_mesh("die_mesh", (0.5, 0.5, 0.03))
    for i, (x, y) in enumerate(_die_centres()):
        m = C.mat_principled("Die_%03d_MAT" % (i + 1), "2A2F36", 0.4, 0.35, emit_hex=C.GREEN_HEX, emit_strength=0.0)
        C.make_obj("Die_%03d" % (i + 1), die_mesh, (x, y, DIE_Z), m)
        t0 = 240 + (x + 3.2) / 6.4 * 60.0
        s = C.emission_strength(m)
        C.key(s, "default_value", t0, 0.0)
        C.key(s, "default_value", t0 + 8, 3.0)

    beam = C.make_box("Beam", (0.1, 6, 0.02), (-3.2, 0, -5.9), C.mat_emission("BEAM", C.GREEN_HEX, 8.0))
    C.key(beam, "location", 240, (-3.2, 0, -5.9), "LINEAR")
    C.key(beam, "location", 300, (3.2, 0, -5.9), "LINEAR")

    # ---- ONE continuous camera move (no track constraint: explicit rotation) --------------
    cam, look = C.add_camera(LENS, (0, 0, 9), (0, 0, 0.8), track=False)
    R = math.radians
    fwd = Euler((R(73), 0, R(37.9)), "XYZ").to_matrix() @ Vector((0, 0, -1))
    end = (7, -9, -2.5)
    dolly = tuple(end[i] + 0.5 * fwd[i] for i in range(3))     # 0.5 m toward the wafer
    C.key(cam, "rotation_euler", 1, (0, 0, 0), "LINEAR")
    C.key(cam, "rotation_euler", 210, (0, 0, 0), "BEZIER")
    C.key(cam, "rotation_euler", 330, (R(73), 0, R(37.9)), "BEZIER")
    C.key(cam, "rotation_euler", 360, (R(73), 0, R(37.9)), "BEZIER")
    C.key(cam, "location", 1, (0, 0, 9), "LINEAR")
    C.key(cam, "location", 150, (0, 0, -4), "CONSTANT")   # hold 150 -> 210 (same value both ends)
    C.key(cam, "location", 210, (0, 0, -4), "BEZIER")
    C.key(cam, "location", 330, end, "BEZIER")
    C.key(cam, "location", 360, dolly, "BEZIER")

    # focus follows the story: layer stack first, then the wafer
    C.key(look, "location", 1, (0, 0, 0.8))
    C.key(look, "location", 100, (0, 0, 0.8))
    C.key(look, "location", 150, (0, 0, DIE_Z))
    return SHOT_NAME
