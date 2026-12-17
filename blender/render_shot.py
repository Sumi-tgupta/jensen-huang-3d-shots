"""Build one shot and render it.

  blender -b -P blender/render_shot.py -- --shot 01 --percent 100 --samples 64 [--frames 1,210,420]

Options (after the `--`):
  --shot     01 | 01b | 02 | 03 | 04 | 05 | 06
  --percent  resolution percentage (default 100 -> 1920x1080)
  --samples  Eevee TAA samples (or Cycles samples when --engine CYCLES)   (default 64)
  --frames   comma list of frames to render (default: whole animation)
  --range    a-b : render only this frame range (for splitting long shots)
  --engine   EEVEE | CYCLES | auto (auto = $RENDER_ENGINE or EEVEE)
  --out      output root (default: <repo>/render)
  --bench    after the main job also render the middle frame at 100% / --bench-samples and time it
Output: render/<shot_name>/frame_####.png (+ timings.json)
"""
import argparse
import importlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402

import common as C  # noqa: E402

SHOTS = {
    "01": "shot01_workshift",
    "01b": "shot01b_workshift_exit",
    "02": "shot02_curve_triangle",
    "03": "shot03_board",
    "04": "shot04_oneshot",
    "05": "shot05_chain",
    "06": "shot06_pipeline",
}
EXPECTED_FRAMES = {"01": 420, "01b": 420, "02": 300, "03": 240, "04": 360, "05": 450, "06": 540}


def norm_key(k):
    k = str(k).lower().strip()
    if k.startswith("shot"):
        k = k[4:]
    if k.isdigit():
        k = "%02d" % int(k)
    return k


def load_shot(key):
    return importlib.import_module(SHOTS[norm_key(key)])


def configure(sc, engine="EEVEE", percent=100, samples=64):
    C.apply_engine(sc, "CYCLES" if engine.upper().startswith("CYC") else "BLENDER_EEVEE_NEXT", samples)
    sc.render.resolution_percentage = int(percent)


def _parse(argv):
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--shot", required=True)
    p.add_argument("--percent", type=int, default=100)
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--frames", default="")
    p.add_argument("--range", dest="rng", default="")
    p.add_argument("--engine", default="auto")
    p.add_argument("--out", default=os.path.join(ROOT, "render"))
    p.add_argument("--bench", action="store_true")
    p.add_argument("--bench-samples", type=int, default=64)
    return p.parse_args(argv)


def main():
    a = _parse(sys.argv)
    key = norm_key(a.shot)
    mod = load_shot(key)
    mod.build()
    sc = bpy.context.scene
    assert sc.frame_end == EXPECTED_FRAMES[key], "frame count mismatch %s" % sc.frame_end

    engine = a.engine
    if engine.lower() == "auto":
        engine = os.environ.get("RENDER_ENGINE", "EEVEE")
    configure(sc, engine, a.percent, a.samples)
    print("[render_shot] shot=%s engine=%s %d%% samples=%d" % (mod.SHOT_NAME, sc.render.engine, a.percent, a.samples))

    out_dir = os.path.join(a.out, mod.SHOT_NAME)
    os.makedirs(out_dir, exist_ok=True)
    timings = {"shot": mod.SHOT_NAME, "engine": sc.render.engine, "percent": a.percent,
               "samples": a.samples, "frames": {}, "bench": None, "total_frames": sc.frame_end}
    t_all = time.time()

    if a.frames:
        frames = [int(x) for x in a.frames.split(",") if x.strip()]
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out_dir, "frame_%04d" % f)
            t = time.time()
            bpy.ops.render.render(write_still=True)
            timings["frames"][str(f)] = round(time.time() - t, 2)
            print("[render_shot] frame %d done in %.1fs" % (f, timings["frames"][str(f)]), flush=True)
    else:
        if a.rng:
            lo, hi = [int(x) for x in a.rng.split("-")]
            sc.frame_start, sc.frame_end = lo, hi
        state = {"t": time.time(), "n": 0}

        def _post(scene, *args):
            state["n"] += 1
            if state["n"] % 10 == 0 or state["n"] == 1:
                now = time.time()
                print("[render_shot] frame %d (%d rendered) %.1fs since last log" % (
                    scene.frame_current, state["n"], now - state["t"]), flush=True)
                state["t"] = now

        bpy.app.handlers.render_post.append(_post)
        sc.render.filepath = os.path.join(out_dir, "frame_")
        bpy.ops.render.render(animation=True)
        n = len([x for x in os.listdir(out_dir) if x.startswith("frame_") and x.endswith(".png")])
        want = sc.frame_end - sc.frame_start + 1
        timings["animation_seconds"] = round(time.time() - t_all, 1)
        print("[render_shot] rendered %d/%d frames in %.0fs" % (n, want, timings["animation_seconds"]))
        if n != want:
            print("[render_shot] ERROR frame count mismatch")
            sys.exit(2)

    if a.bench:
        mid = EXPECTED_FRAMES[key] // 2
        sc.frame_start, sc.frame_end = 1, EXPECTED_FRAMES[key]
        sc.render.resolution_percentage = 100
        C.apply_engine(sc, "CYCLES" if sc.render.engine == "CYCLES" else "BLENDER_EEVEE_NEXT", a.bench_samples)
        sc.frame_set(mid)
        sc.render.filepath = os.path.join(out_dir, "bench_%04d" % mid)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        timings["bench"] = {"frame": mid, "seconds": round(time.time() - t, 2), "percent": 100,
                            "samples": a.bench_samples, "engine": sc.render.engine}
        print("[render_shot] BENCH frame %d @100%% %d spp: %.1fs" % (mid, a.bench_samples, timings["bench"]["seconds"]), flush=True)

    timings["wall_seconds"] = round(time.time() - t_all, 1)
    with open(os.path.join(out_dir, "timings.json"), "w") as fh:
        json.dump(timings, fh, indent=1)


if __name__ == "__main__":
    main()
