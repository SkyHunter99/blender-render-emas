# blender-render-emas

A gold torus knot animation (8 s, 1920x1080, 60 fps) built entirely from a Python script and rendered with Blender Cycles on GitHub Actions.

- `scene.py` builds the scene and renders one frame for a given time: `blender -b -P scene.py -- --t 7 --out out/t7.png`
- `.github/workflows/render.yml` downloads Blender 4.2 LTS and renders test stills, uploaded as artifacts.

The world lighting uses the studio HDRI that ships with Blender.
