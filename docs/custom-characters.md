# A new face on the same walk

Give your agent front and three-quarter views you can use. Point out the silhouette, hairline, eye shape, clothing and one identifying detail. The agent interprets the images, chooses the closest style and writes a spec. The renderer takes Python scene data. It does not import photos as 3D meshes.

Start with a baseline and a candidate in the same scene.

```sh
python -m engine new stories/casting --from character-swap
```

In `stories/casting/scene.py`, keep the world, camera, light and walk. Replace the final `scene` assignment with this example.

```python
from dataclasses import replace

moss = replace(dew, name="Moss", style="knit", body="#36715a", hat="#f39c41")
scene = {"dew": make(dew), "moss": make(moss)}
```

Measure the head from chin to crown, excluding the hat, then divide the widest skull span by that height. Choose a target band from a straight-on reference before adjusting the mesh. See [presets](../engine/characters/presets.py) for styles and colours.

```sh
python -m engine still stories/casting --at 0.6 2.9 3.6
python -m engine check stories/casting
```

Open `out/grid.jpg` and `out/checks.json`.

1. **Feet first.** A planted heel and toe should move less than 2 pixels from the original point projected by the current camera at 1080 × 1920. Across the two variants, the contacts should match on the same frames. Check `out/moss/feet.json` before changing the walk.
2. **Head.** The frontal skull mask tests width divided by height against the chosen band. Inspect the expression and silhouette by eye as well.
3. **Light.** Aim for at least 20% more luminance at the shaded edge than the neighbouring cheek. The report uses paired pixel samples. A high score alone cannot tell you whether the face is too dark.
4. **Camera.** Inspect isolated changes in jerk and rotation inside each shot. An intentional cut starts a new track.

If those pass, render the variants and watch the motion. Compare the same frames with your references. The tests check the rig and rendered lighting. Likeness is your judgement.
