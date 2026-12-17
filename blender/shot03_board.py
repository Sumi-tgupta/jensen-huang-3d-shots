"""SHOT 3 - ONE BOARD, MANY JOBS. Four trails grow from one chip; three nodes stay dark and unconnected."""
import common as C

SHOT_NAME = "shot03_board"
FRAME_END = 240
LENS = 50.0

Z = 0.08
# (name, emission strength, start frame, route) - right-angle routing from the chip.
TRAILS = [
    ("Trail_3D",         3.0, 20, [(-0.3, 0.3), (-1.5, 0.3), (-1.5, 1.4), (-3.0, 1.4)]),
    ("Trail_Video",      2.4, 35, [(0.3, 0.3), (1.5, 0.3), (1.5, 1.4), (3.0, 1.4)]),
    ("Trail_Audio",      1.8, 50, [(0.3, -0.3), (1.5, -0.3), (1.5, -1.4), (3.0, -1.4)]),
    ("Trail_Controller", 1.2, 65, [(-0.3, -0.3), (-1.5, -0.3), (-1.5, -1.4), (-3.0, -1.4)]),
]


def build():
    C.base_scene(FRAME_END)
    grey = C.mat_grey()

    C.make_box("Board", (6, 4, 0.12), (0, 0, 0), C.mat_principled("BOARD", C.BOARD_HEX, 0.0, 0.5))
    C.make_box("Chip", (1.2, 1.2, 0.15), (0, 0, 0.135), grey)

    for name, strength, start, route in TRAILS:
        mat = C.mat_emission(name + "_MAT", C.SOFT_WHITE_HEX, strength)
        ob = C.poly_curve(name, [(x, y, Z) for x, y in route], 0.03, mat)
        cu = ob.data
        cu.bevel_factor_mapping_end = "SPLINE"        # growth speed proportional to length
        C.key(cu, "bevel_factor_end", start, 0.0)
        C.key(cu, "bevel_factor_end", start + 90, 1.0)

    # three dark, never-connected nodes (emission stays 0 for the whole shot)
    sph = C.sphere_mesh("node_sphere_mesh", 0.5)
    for name, x in (("Node_Software", -4), ("Node_PCMakers", 0), ("Node_Buyers", 4)):
        m = C.mat_principled(name + "_MAT", C.GREY_HEX, 0.3, 0.4, emit_hex=C.GREEN_HEX, emit_strength=0.0)
        C.make_obj(name, sph, (x, 5, 0.5), m)

    cam, look = C.add_camera(LENS, (0, -3, 3.2), (0, 0, 0.1))
    C.key(look, "location", 1, (0, 0, 0.1))
    C.key(look, "location", 120, (0, 0, 0.1))
    C.key(look, "location", 240, (0, 3, 0.2))
    C.key(cam, "location", 1, (0, -3, 3.2))
    C.key(cam, "location", 120, (0, -2.4, 2.6))
    C.key(cam, "location", 240, (0, -12, 9))
    return SHOT_NAME
