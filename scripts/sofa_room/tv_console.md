# TV console

Rebuild from the repository root with Blender 3.6.23. The first command
needs the [console URDF](../../environments/aicor_sofa_room/objects/sofa_room/tv_console/model.urdf),
`tv_console.py`, `cabinet.py` and `oak.py`. Each of two clean exports
without photos, previous GLBs or caches produced six byte-identical GLBs.

```sh
blender -b -t 1 --factory-startup --python-exit-code 1 -P scripts/sofa_room/tv_console.py
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- tv_console
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/verify_storage.py -- tv_console
python3 -m unittest discover -s tests -p test_tv_console.py
```

Set `BLENDER` to the executable if it is outside your PATH. The render
command checks the closed envelope, top and extended tray heights before
saving the previews. [Assemble and verify the room](README.md#assemble-the-environment)
after updating the master.

## What moves

The outer slide boxes overlap the end panels by 3 mm in the collision
model. Their visible channels stop at the panel. The tray carries the
folded tongue and screws. The guide sections, fasteners, hinge barrels
and internal springs are estimates from the available clearances.
The drawer backs have two banks of 4.2 mm through-holes on a 10 mm pitch.

Each 1.12 mm wire runs from a door plate to a fixed cassette. Its GLB
node stores the outlet in metres relative to the cabinet as `stay_outlet`.
After Blender imports the GLB, the wire runs along local +Y. A Stretch To
constraint keeps the tip in the outlet without changing the diameter.
The door pivots, limits, collision geometry and annotations stay unchanged.

The standalone sweep checked visual triangles at 33 positions per drawer
and 91 per door, then 91 positions with all five joints moving. The
room verifier checks both wire endpoints at each degree, the rigid
motion of the remaining fittings, the stationary screen and the two
collision overlays. The standalone loader test also probes the wire
itself and the barrel from below while the door rotates.

The clean room build with the revised television and divider reproduced
the console bundle and environment URDF byte for byte. Four downward
probes at the centres of the rubber foot pads met the top at Z 600 mm.

## Matched views

The pairs start from `10531c2` and isolate the console change. The
freestanding screen in these pairs predates its separate update. Both
runs used an isolated room copy, Blender 3.6.23, the lights in `review.py`,
world colour (0.32, 0.34, 0.38), Filmic, no contrast look, exposure 0,
gamma 1 and four denoised Cycles samples at 800 × 600 with seed 13.
Use a 36 mm sensor, zero shift and a 5 mm near clip. All coordinates
are room metres. Open the listed joints fully and leave the rest closed.

| View | Open joints | Camera | Target | Lens in mm |
| --- | --- | --- | --- | --- |
| Front | None | 5.99, 2.72, 1.21 | 7.63, 2.81, 0.69 | 23 |
| Window end | Drawers | 5.96, 2.26, 1.19 | 7.54, 2.96, 0.79 | 22 |
| Compartments | Doors | 5.96, 2.74, 1.27 | 7.58, 2.83, 0.56 | 22 |
| Panel gap | None | 7.397, 2.561, 0.505 | 7.58, 2.41, 0.405 | 34 |
| Oak and pull | None | 7.33, 2.90, 0.61 | 7.57, 2.81, 0.497 | 30 |
| Inset top | None | 7.42, 2.25, 0.737 | 7.606, 2.41, 0.595 | 29 |
| Runner | Centre drawer | 7.32, 2.235, 0.565 | 7.433, 2.433, 0.472 | 32 |
| Drawer back | Drawers | 7.37, 2.69, 0.548 | 7.60, 2.56, 0.54 | 29 |
| Door from above | Doors | 7.415, 1.885, 0.201 | 7.578, 1.67, 0.062 | 32 |
| Hinge from below | Doors | 7.46, 1.817, 0.015 | 7.573, 1.66, 0.055 | 35 |
| Door plate | Doors | 7.31, 1.80, 0.184 | 7.437, 1.625, 0.078 | 32 |
| Cassette | Doors | 7.49, 1.80, 0.237 | 7.637, 1.623, 0.218 | 30 |

## Findings

The first pass looked almost black beside the closed reference.
Lighter graphite and a paler veneer separated the front panels from
the black rails. The open views showed a lighter finish inside the
doors and white drawer boxes. The view along the drawer back reveals
the holes even where the high room camera loses them behind the rail.

The close views use details from wider photographs. The side view of
the extended runner and the camera below the hinge have no matching
photographs. The centre rays reached the nine details at 19.1–28.4 cm.
The preserved drawer width leaves less visible black trim
at the outer ends than in the reference. The wires are easiest to see
up close and largely disappear at room scale after denoising.
