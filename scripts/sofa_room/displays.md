# Wall display and television

[Assemble and verify the room](README.md#assemble-the-environment) after
editing `displays.py`. Use `-t 1` for repeatable GLB exports. The two
screen links use the same fixed joints and collision boxes as the starting
room. A full rebuild in Blender 3.6.23 reproduced the two GLBs byte for byte.

Both front covers use glTF transmission over a separate dark panel. The
wall display has wider highlights and a 3.5 mm cover. The television has
a 2 mm cover with a finer highlight. The front lips project beyond the
glass. Only the metalwork and the perforated grille use images, all
generated at 8 samples/mm with a 32 mm repeat. The reference photographs
show the split mounting channels, silver camera bar, lower controls and
squared ends of the TV feet. The screw heads, grille pitch and hidden
parts of the posts are estimates.

## Review

Compared 12 before-and-after pairs in a standalone copy starting at
`d3f76d6`. The two close-ups linked in the bundle were refreshed with
the final lens geometry and the updated stool. Use `review.capture`
with `review.LIGHTS`, world (0.32, 0.34, 0.38), Filmic, no contrast
look, exposure 0, gamma 1, seed 13 and four denoised Cycles samples at
960 × 720. The sensor is 36 mm, lens shift zero and near clip 5 mm.
Coordinates are in room metres.

| View | Position | Target | Lens (mm) |
| --- | --- | --- | --- |
| Wall | 2.51, 2.95, 1.58 | 0.12, 2.95, 1.32 | 38 |
| Wall from aisle | 1.86, 1.22, 1.39 | 0.16, 2.95, 1.36 | 35 |
| Camera | 0.439, 2.932, 1.757 | 0.19, 2.95, 1.704 | 34 |
| Camera from below, wall preview | 0.346, 2.756, 1.66 | 0.19, 2.95, 1.704 | 32 |
| Bracket | 0.262, 3.346, 1.986 | 0.059, 3.170, 1.819 | 27 |
| Wall bezel | 0.35, 3.874, 1.554 | 0.18, 3.689, 1.654 | 28 |
| Controls | 0.423, 2.577, 0.750 | 0.18, 2.466, 0.825 | 30 |
| TV | 6.142, 2.81, 1.24 | 7.76, 2.81, 0.839 | 27 |
| TV from window end | 6.867, 4.35, 1.308 | 7.76, 2.81, 0.971 | 30 |
| Foot | 7.50, 2.28, 0.701 | 7.742, 2.32, 0.627 | 27 |
| Foot from aisle, TV preview | 7.61, 2.103, 0.703 | 7.77, 2.32, 0.627 | 24 |
| TV rim | 7.62, 3.578, 1.461 | 7.76, 3.446, 1.353 | 33 |

- The first clear covers showed mottling at four samples. Smoke tint
  and lower transmission softened it. The divider reflection on the TV
  shifts out of view from the window end. The wall display picks up a
  cooler highlight from the aisle. Reflections are dimmer than in the
  photographs, particularly where the open side replaces the door.
- At 22–29 cm the silver edging, convex lens, glass seals and two-part
  frame are visible. The first TV runners looked broad compared with the
  photographed feet. Narrowing the tips to 20 mm kept the full 35 mm
  socket under each post. The detail views use crops of wider photographs.
- Contact probes through both wall channels reached the housing at 80 mm.
  All four rubber pads met the console at Z 600 mm. Both screens retained
  their original bounds. All visual parts stayed fixed through the three
  drawer and two flap sweeps. Minimum vertical clearance below the TV was
  19 mm for moving drawer parts and about 203 mm for the flaps.
