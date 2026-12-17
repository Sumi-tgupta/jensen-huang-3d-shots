"""Builds every shot from an empty file and verifies frame counts, required object names and that no text exists.
   blender -b -P blender/selfcheck.py      (also works from the `bpy` module)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bpy  # noqa: E402

import render_shot as R  # noqa: E402

COMMON = ["Cam", "Look", "Key", "Rim", "Floor"]
NEED = {
    "01": ["CPU", "GPU"] + ["Work_%03d" % i for i in range(1, 61)],
    "01b": ["CPU", "GPU"] + ["Work_%03d" % i for i in range(1, 61)],
    "02": ["Vase_Curved", "Vase_Tri", "Orbit"] + ["Meridian_%d" % i for i in range(1, 9)],
    "03": ["Board", "Chip", "Trail_3D", "Trail_Video", "Trail_Audio", "Trail_Controller",
           "Node_Software", "Node_PCMakers", "Node_Buyers"],
    "04": ["Layer_%d" % i for i in range(1, 6)] + ["Wafer", "Beam"] + ["Die_%03d" % i for i in range(1, 61)],
    "05": ["N_Design", "N_Foundry", "N_Assembly", "N_PCMakers", "N_Buyers", "Pillar_STB", "Pillar_Diamond",
           "Pillar_Creative", "Pillar_Other"] + ["Packet_%03d" % i for i in range(1, 31)],
    "06": ["Lane_CPU", "Lane_GPU", "Station_Transform", "Station_Lighting", "Station_Assembly", "Station_Pixels",
           "Pts", "Idle_1", "Idle_2", "Idle_3", "PixelGrid"],
}


def main():
    bad = 0
    for key, want in R.EXPECTED_FRAMES.items():
        mod = R.load_shot(key)
        mod.build()
        sc = bpy.context.scene
        names = {o.name for o in bpy.data.objects}
        missing = [n for n in COMMON + NEED[key] if n not in names]
        text = [o.name for o in bpy.data.objects if o.type == "FONT"]
        ok = sc.frame_end - sc.frame_start + 1 == want and not missing and not text
        extra = ""
        if key == "06":
            px = [n for n in names if n.startswith("Pixel_")]
            ok = ok and len(px) == 24 * 14
            extra = " pixels=%d" % len(px)
        print("%-4s %-24s frames=%d (want %d) objects=%d missing=%s text=%s %s%s" % (
            key, mod.SHOT_NAME, sc.frame_end, want, len(names), missing[:5], text, "OK" if ok else "FAIL", extra))
        bad += 0 if ok else 1
    print("SELFCHECK", "PASSED" if not bad else "FAILED")
    if bad:
        sys.exit(1)


main()
