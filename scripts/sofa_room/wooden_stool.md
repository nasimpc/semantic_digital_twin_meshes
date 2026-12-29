# Wooden stool

From the repository root, rebuild the visual mesh, render it through
the standalone Blender loader, then [assemble and verify the room](README.md#assemble-the-environment).
Only the two generator scripts and the [stool URDF](../../environments/aicor_sofa_room/objects/sofa_room/wooden_stool/model.urdf)
are needed to regenerate the GLB. The URDF supplies dimensions and the
output path. The previews and tests also use the published portable model.

```sh
blender -b -t 1 --factory-startup --python-exit-code 1 -P scripts/sofa_room/wooden_stool.py
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- wooden_stool
python3 -m unittest discover -s tests -p test_wooden_stool.py
```

Set `BLENDER` to the executable if it is outside your PATH. Two independent
single-threaded exports in Blender 3.6.23 produced byte-identical GLBs.
The rest and underside previews use Filmic on that version.

## Oak

`oak.board` takes centre, size, edge radius and texture offsets in metres.
Set `grain_axis` to 0, 1 or 2 for X, Y or Z. Offsets run across and along
the grain. Keep the default for veneered edges. Set `crosscut=True` for
exposed end grain.

A clear area of the photographed side panel showed a peak in brightness
correlation around ten pixels across the grain, roughly 3 mm at that
distance. Its luminance standard deviation was about 9% of the mean.
The generator uses these estimates for a 512 × 1024 mm field of fibres
and pores. The 320 mm square cross section has off-centre rings, rays
and two drying checks. Both finishes embed 1024 × 1024 colour, normal
and roughness maps. The checks are surface detail so the seat stays
usable up to its rounded rim.

## Review of the bundled export

Compared eleven pairs through the standalone room loader in Blender
3.6.23. The starting room was `af57e7b`. Both sides used the lights in
`review.py`, world colour (0.32, 0.34, 0.38), Filmic, no contrast look,
exposure 0, gamma 1, seed 13 and six denoised Cycles samples at 960 × 720.
Use a 36 mm sensor with zero shift. Coordinates below are in room metres.
For the last three views only, lay the first stool on its side by rotating
it −90° about X and moving its origin up to Z 0.16 m.

| View | Camera | Target | Lens in mm |
| --- | --- | --- | --- |
| Seating | 5.02, 0.76, 1.48 | 2.05, 3.2, 1.04 | 25 |
| Row | 3.67, 3.74, 1.64 | 2.28, 3.04, 0.36 | 25 |
| Overhead | 1.12, 2.66, 1.27 | 1.5, 3.04, 0.37 | 39 |
| Side | 1.95, 2.12, 0.557 | 1.5, 3.04, 0.225 | 40 |
| Low | 1.09, 2.377, 0.075 | 1.5, 3.04, 0.21 | 33 |
| Corner | 1.775, 2.733, 0.46 | 1.625, 2.885, 0.35 | 23 |
| Corner from below | 1.795, 2.758, 0.195 | 1.655, 2.915, 0.35 | 23 |
| Pith | 1.335, 2.745, 0.65 | 1.46, 2.93, 0.46 | 35 |
| Underside | 1.5, 2.34, 0.61 | 1.5, 3.101, 0.16 | 38 |
| Glide | 1.245, 2.903, 0.34 | 1.351, 3.042, 0.309 | 22 |
| Inner rail | 1.56, 2.862, 0.15 | 1.635, 3.04, 0.028 | 22 |

The first trial showed pale rings and nearly parallel lines down the
sides. Warmer oak and wider changes in fibre direction brought the side
and overhead views closer to the photographs. At 29.3 cm, growth rings
and two checks replace the original straight grain on top. At 23.4 and
25.3 cm the continuous bent bands and pairs of raised fasteners catch
the light from different directions. At 17.7 and 24.1 cm the glides,
exposed ends, rail joints and fasteners are visible around the opening.

The photographs show more irregular grain and projecting inner rails.
Recessing the rails preserves the 278 mm square opening. The four stools
share the same markings, and distant rings soften in the wide view.
All 3,721 seat probes on a 61 × 61 grid reached the seat within 1.6 mm
of the 460 mm contact height.
