# jensen-huang-3d-shots

Headless Blender 4.2 LTS project for the Jensen Huang / NVIDIA documentary (Part 1): 7 shots
(01, 01b, 02, 03, 04, 05, 06). Everything is Python in `blender/`; no add-ons, assets, text or network.

| shot | file | frames |
|---|---|---|
| 01 | `shot01_workshift.py` | 420 |
| 01b | `shot01b_workshift_exit.py` | 420 |
| 02 | `shot02_curve_triangle.py` | 300 |
| 03 | `shot03_board.py` | 240 |
| 04 | `shot04_oneshot.py` | 360 |
| 05 | `shot05_chain.py` | 450 |
| 06 | `shot06_pipeline.py` | 540 |

## Render on GitHub Actions
Actions tab -> **render** -> *Run workflow*. Inputs: `shots` (`all` or `01,03`), `preview` (50 %, 24 spp, frames
1/middle/last + a timing benchmark; stills are committed to `previews/`), `percent`, `samples`, `upload_png`, `engine`.
MP4s are uploaded as workflow artifacts (7 days) and attached to the Release `renders-<date>`
(`renders-<date>-preview` for previews).

CLI: `gh workflow run render.yml -f shots=03 -f preview=false -f percent=100 -f samples=64`

## Download renders
`gh release download renders-YYYY-MM-DD` (or the Releases page). PNG zips are attached when `upload_png=true`.

## Re-render ONE shot locally
```
blender -b -P blender/render_shot.py -- --shot 01 --percent 100 --samples 64 [--frames 1,210,420]
```
Output: `render/<shot_name>/frame_####.png`. Encode:
```
ffmpeg -framerate 30 -i render/shot01_workshift/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 14 shot01.mp4
```
`blender -b -P blender/selfcheck.py` builds all shots and verifies names and frame counts.
If Eevee Next has no GL context, the workflow falls back to Cycles CPU (24 spp, OpenImageDenoise) with the same glow.
