"""SHOT 5 - THE CHAIN. Packets flow down a supply chain; four pillars rise between Assembly and PC makers."""
import common as C

SHOT_NAME = "shot05_chain"
FRAME_END = 450
LENS = 35.0

NODES = [("N_Design", -9), ("N_Foundry", -6), ("N_Assembly", -3), ("N_PCMakers", 4), ("N_Buyers", 8)]
PILLARS = [("Pillar_STB", -3, 4.0), ("Pillar_Diamond", -1, 2.8), ("Pillar_Creative", 1, 1.2), ("Pillar_Other", 3, 2.0)]
Z = 0.4
LOOP = 300          # frames for one trip through the whole chain; 30 packets x 10-frame stagger


def _route(y):
    return [(-9, 0), (-6, 0), (-3, 0), (-1.4, 0), (-1.4, y), (1.4, y), (1.4, 0), (4, 0), (8, 0)]


def _at(route, frac):
    segs = [(a, b, ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5) for a, b in zip(route, route[1:])]
    d = frac * sum(s[2] for s in segs)
    for a, b, L in segs:
        if d <= L:
            t = d / L if L else 0
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        d -= L
    return route[-1]


def build():
    C.base_scene(FRAME_END)
    grey = C.mat_grey()
    green = C.mat_green_work()
    link_mat = C.mat_emission("LINK", C.SOFT_WHITE_HEX, 2.0)

    for name, x in NODES:
        C.make_box(name, (0.8, 0.8, 0.8), (x, 0, 0.4), grey)

    # links between consecutive nodes
    C.poly_curve("Link_Design_Foundry", [(-9, 0, Z), (-6, 0, Z)], 0.03, link_mat)
    C.poly_curve("Link_Foundry_Assembly", [(-6, 0, Z), (-3, 0, Z)], 0.03, link_mat)
    C.poly_curve("Link_PCMakers_Buyers", [(4, 0, Z), (8, 0, Z)], 0.03, link_mat)
    for name, y, _h in PILLARS:           # each pillar connects N_Assembly -> pillar -> N_PCMakers
        pts = [(x, yy, Z) for x, yy in _route(y)[2:8]]
        C.poly_curve("Link_Assembly_PCMakers_%s" % name.split("_", 1)[1], pts, 0.03, link_mat)

    # pillars (unit-height mesh, origin at the base; object scale Z = height)
    pmesh = C.box_mesh("pillar_mesh", (0.8, 0.8, 1.0), origin="BASE")
    for k, (name, y, h) in enumerate(PILLARS):
        if name == "Pillar_Other":
            mat = C.mat_principled("PILLAR_OTHER", "4A4E55", 0.3, 0.5)
        else:
            mat = C.mat_principled(name + "_MAT", C.GREY_HEX, 0.3, 0.4, emit_hex=C.GREEN_HEX, emit_strength=0.0)
        ob = C.make_obj(name, pmesh, (0, y, 0), mat, scale=(1, 1, 0.01))
        t0 = 200 + 15 * k
        C.key(ob, "scale", t0, (1, 1, 0.01), "QUAD", "EASE_OUT")
        C.key(ob, "scale", t0 + 40, (1, 1, h), "QUAD", "EASE_OUT")
        if name == "Pillar_STB":        # flicker only; height never changes
            s = C.emission_strength(mat)
            for f, v in ((290, 0.0), (300, 1.0), (320, 0.2), (340, 0.8), (360, 0.2)):
                C.key(s, "default_value", f, v, "LINEAR")

    # packets: 30 cubes, 10-frame stagger on a 300-frame loop, hidden while they wrap
    cube = C.box_mesh("packet_mesh", (0.15, 0.15, 0.15))
    frames = list(range(1, FRAME_END + 1))
    for i in range(30):
        ob = C.make_obj("Packet_%03d" % (i + 1), cube, (-9, 0, Z), green)
        route = _route(PILLARS[i % 4][1])
        locs, scs = [], []
        for f in frames:
            ph = (((f - 1) + 10 * i) % LOOP) / float(LOOP)
            x, y = _at(route, ph)
            locs.append((x, y, Z))
            hid = ph < 0.01 or ph > 0.99
            scs.append((0.0, 0.0, 0.0) if hid else (1.0, 1.0, 1.0))
        C.bake(ob, "location", frames, locs, "CONSTANT")
        C.bake(ob, "scale", frames, scs, "CONSTANT")

    cam, look = C.add_camera(LENS, (-12, -11, 4.5), (-9, 0, 0.5))
    for f, c, l in ((1, (-12, -11, 4.5), (-9, 0, 0.5)), (240, (-1, -12, 5), (0, 0, 1.5)), (450, (0, -9, 4), (0, 0, 1.8))):
        C.key(cam, "location", f, c)
        C.key(look, "location", f, l)
    return SHOT_NAME
