"""SHOT 1B - identical to shot 1, plus all 60 cubes exit to the right from frame 300."""
import shot01_workshift as s1

SHOT_NAME = "shot01b_workshift_exit"
FRAME_END = s1.FRAME_END


def build():
    return s1.build(exit_variant=True, shot_name=SHOT_NAME)
