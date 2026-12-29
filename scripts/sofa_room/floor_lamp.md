# Floor lamp

Rebuild from the repository root with Blender 3.6.23. The first command
reads the [lamp URDF](../../environments/aicor_sofa_room/objects/sofa_room/floor_lamp/model.urdf) and
replaces only the visual GLB. It needs no previous GLB, photos or cache.
The render command checks the imported envelope and the gap between the
rods at three heights, then refreshes both standalone previews.

```sh
blender -b -t 1 --factory-startup --python-exit-code 1 -P scripts/sofa_room/floor_lamp.py
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- floor_lamp
python3 -m unittest discover -s tests -p test_floor_lamp.py
```

[Assemble and verify the room](README.md#assemble-the-environment)
after updating the master. Both room placements share the exported
metal and opal surfaces. Cycles uses the luminous surfaces themselves
to illuminate the walls. No extra light objects or loader hooks are needed.

## Comparison settings

The matched views use the area lights in `review.py`, world colour
(0.32, 0.34, 0.38), Filmic, no contrast look, exposure 0, gamma 1,
seed 13, six Cycles samples and denoising in Blender 3.6.23.
Use a 36 mm sensor and zero shift. The three overview frames are
720 × 960 pixels. The detail frames are 960 × 720 pixels.
Camera and target coordinates are in room metres.

| View | Camera | Target | Lens in mm |
| --- | --- | --- | --- |
| Side | 0.58, 2.40, 1.30 | 0.33, 4.40, 1.00 | 29 |
| Front | 2.35, 4.40, 1.23 | 0.33, 4.40, 1.00 | 29 |
| TV end | 6.46, 1.22, 1.40 | 6.68, 4.65, 1.13 | 24 |
| Lower strip | 0.54, 4.14, 1.744 | 0.399, 4.316, 1.891 | 31 |
| Rod socket | 0.52, 4.57, 1.724 | 0.33, 4.425, 1.838 | 30 |
| Top lens | 0.62, 4.08, 2.10 | 0.464, 4.19, 1.94 | 35 |
| Switch | 0.55, 4.29, 0.21 | 0.358, 4.40, 0.16 | 38 |
| Foot | 0.69, 4.28, 0.116 | 0.45, 4.40, 0.019 | 24 |

For the unlit pass, change only the two
[emission strengths](../../environments/aicor_sofa_room/objects/sofa_room/floor_lamp/README.md#light-and-materials).
The source photos show the lamps switched on. The unlit pass and the
view above the lens check the material response without a matching photo.

## Review of the bundled export

The first pass showed heavy streaks on the aluminium and the two bright
strips hid the reflectors. Reducing the grain contrast, rounding the top
profile and setting the narrower strips deeper into their wells brought
the outline closer to the side photograph. Each strip now sits behind
two thin reflective louvres.

In the matched room views, switching on both lamps brightened the end
walls. For example, the mean eight-bit greyscale value in the TV view
at pixels (624, 236) to (667, 294) rose from 230 to 251. The wall glow
is broader than in the photograph. The sofa hides the foot in the front
view at the preserved starting poses. The lower strip is more visible
from that angle than in the photo.

The camera rays reached the strip at 27.1 cm, ferrule at 25.6 cm,
upper lens at 26.3 cm, switch at 22.3 cm and foot at 28.2 cm. With
emission off, the near reflector changes from blue-grey to a warm
highlight between the two low angles. The lit upper lens clips to white
at this exposure.
