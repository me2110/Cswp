# Roadmap pictures and the intro coilover

- `models.py` makes the 3D parts. Most come from the course's own models in `me2110/me1670`, which must be checked out beside this repo. Needs `pip install cadquery shapely`.
- `render.py` ray traces them with Blender (`pip install bpy`). About 15 seconds a picture, 2 seconds with `--draft`.
- `pack.py` saves the results as `/roadmap/<lesson id>.webp`.
- `coilover_mesh.py` packs the parts of the intro coilover. `src/coilover.js` draws it, and `build.py` joins the two into `/coilover.js`.

New lesson: add a function to `models.py` with the lesson id, then run `models.py work <id>`, `render.py work out <id>` and `pack.py out`. `build.py` stops if a lesson has no picture. White parts go in `DARK` so they stand on a blue ground. `cq.Solid.makeSphere(r)` makes only the upper half, so give it the full range: `makeSphere(r, V(0, 0, 0), V(0, 0, 1), -90, 90, 360)`.
