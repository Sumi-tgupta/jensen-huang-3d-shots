"""SHOT 1 - THE WORK SHIFT. 60 work cubes hop from the CPU to the GPU in six groups."""
import random

import common as C

SHOT_NAME = "shot01_workshift"
FRAME_END = 420
LENS = 50.0


def _arc(p0, p1, u):
    """Quadratic Bezier whose peak sits 1.5 m above the midpoint of p0->p1."""
    mid = tuple((a + b) / 2.0 for a, b in zip(p0, p1))
    ctl = (mid[0], mid[1], mid[2] + 3.0)          # control = 2x peak height
    s = 1.0 - u
    return tuple(s * s * a + 2 * s * u * c + u * u * b for a, c, b in zip(p0, ctl, p1))


def build(exit_variant=False, shot_name=SHOT_NAME):
    C.base_scene(FRAME_END)
    glass = C.mat_glass()
    green = C.mat_green_work()

    C.make_box("CPU", (2.4, 2.4, 2.4), (-3, 0, 1.5), glass)
    C.make_box("GPU", (2.0, 2.0, 0.6), (3, 0, 0.3), glass)

    glow = C.mat_emission("GPU_GLOW", C.GREEN_HEX, 0.2)
    C.make_plane("GPU_Glow", (1.8, 1.8), (3, 0, 0.04), glow)
    s = C.emission_strength(glow)
    C.key(s, "default_value", 1, 0.2)
    C.key(s, "default_value", 330, 3.0)
    if exit_variant:
        C.key(s, "default_value", 420, 1.0)

    cube_mesh = C.box_mesh("work_cube_mesh", (0.15, 0.15, 0.15))
    rng = random.Random(7)
    cubes = []
    for i in range(60):
        p0 = (rng.uniform(-3.9, -2.1), rng.uniform(-0.9, 0.9), rng.uniform(0.6, 2.4))
        p1 = (rng.uniform(2.3, 3.7), rng.uniform(-0.8, 0.8), rng.uniform(0.15, 0.5))
        off = rng.randint(0, 2)
        cubes.append((p0, p1, off))

    for i, (p0, p1, off) in enumerate(cubes):
        ob = C.make_obj("Work_%03d" % (i + 1), cube_mesh, p0, green)
        group = i // 10
        leave = 30 + 45 * group + off
        frames, pos = [1], [p0]
        for f in range(leave, leave + 61):
            u = C.smoothstep((f - leave) / 60.0)
            frames.append(f)
            pos.append(_arc(p0, p1, u))
        if exit_variant:
            e0 = 300 + i                       # staggered 1 frame each
            frames.append(e0)
            pos.append(p1)
            for f in range(e0 + 1, e0 + 121):
                u = C.smoothstep((f - e0) / 120.0)
                frames.append(f)
                pos.append(C.lerp3(p1, (9, 0, 2), u))
        C.bake(ob, "location", frames, pos, "LINEAR")

    cam, look = C.add_camera(LENS, (0, -20, 4.5), (0, 0, 1.5))
    C.key(cam, "location", 1, (0, -20, 4.5), "LINEAR")
    C.key(cam, "location", 420, (0, -14, 3.5), "LINEAR")
    return shot_name
