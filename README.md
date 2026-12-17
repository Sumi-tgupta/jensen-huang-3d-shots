# Jensen Huang / NVIDIA — Part 1 (7 shots)

Headless Blender 4.2 LTS project. No add-ons, external assets, fonts, textures or runtime network dependencies.

## Shots
01 Work Shift (420f), 01B Work Shift Exit (420f), 02 Curve vs Triangle (300f), 03 One Board Many Jobs (240f), 04 One Shot (360f), 05 The Chain (450f), 06 The Pipeline (540f).

## Render one shot
```bash
blender -b -P blender/render_shot.py -- --shot 03 --percent 100 --samples 64
```
Use --frames 1,120,240 for selected stills. Output: render/<shot_name>/frame_####.png.

## GitHub Actions
Actions > Render documentary shots > Run workflow. Inputs select shots, preview/full quality, percent, samples and PNG upload. MP4s are encoded H.264/yuv420p at 30 fps and attached to a dated Release. Workflow artifacts retain MP4s for 7 days.

## Notes
Blender 4.2 EEVEE Next transparency uses DITHERED material surface rendering. The scene source is Python; .blend files can be generated with the render script after scene build. The workflow records the actual render engine used.
