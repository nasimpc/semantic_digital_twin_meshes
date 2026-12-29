# Deliver and inspect the open AICOR sofa room

Copy [the entire environment](../../environments/aicor_sofa_room/README.md)
to the recipient. Its README links the 20 public renders and lists the
measured distances to the 13 detail subjects. The room needs no authoring
checkout, photos, network or cache.

## Reproduce the delivery

Use a fresh checkout for a clean build. Keep the approved chair and the
source URDFs, documentation, notices and semantics of the seven models
in `environments/aicor_sofa_room/objects/sofa_room/`.
Set `BLENDER` to an executable on your system. Run from the repository root.

```sh
export BLENDER=blender
python3 scripts/sofa_room/iterate.py --skip-review --no-reuse
"$BLENDER" -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/preview.py
python3 scripts/validate_resources.py
python3 -m unittest discover -s tests
"$BLENDER" -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/verify_room.py
"$BLENDER" -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/verify_storage.py -- shelving_divider tv_console
```

For the public images alone run just the `preview.py` command. It loads a
temporary copy through the published loader, measures detail distances
along the camera axis, checks each hit against the expected part and
its parent, and uses the grouped Open preset for both divider
views and the console interior. It checks dependencies and PNG hashes on
repeat runs. Add `-- --draft` to write 320 × 240 one-sample trials to
`.sofa-room-review/public/`. Keep the entire review folder private.

The public cameras use a 36 mm sensor, zero shift and the poses and lenses
in [cameras.py](cameras.py). Cycles at 960 × 720
uses four samples, denoising, seed 13, Filmic, no contrast look, exposure
0 and gamma 1. World RGB (0.85, 0.96, 1.1) and the 235 W aisle light
leave the glazing bright while preserving the sash edges. The earlier
[matched comparisons](README.md#compare-the-open-room-with-the-private-references)
keep all three area lights and world RGB (0.32, 0.34, 0.38). Judge changes
within those pairs. The public images have different lighting.

## Visual review

The public seating and bench images replace the enclosed layout. The
bench view is wider than the portrait reference to include the console.
The 29 cm robot viewpoint puts the seat undersides and stool bases in
view. At standing height the scene has softer shadows than the photographs.
Daylight also enters from above and the aisle. The missing door wall and
exterior leave less detail in screen and window reflections.

- In the matched front and angled views the cushions now show compression.
  The close pair shows a raised edge and two stitch lines at the join.
  The single seats share the grain and show folds across the crown. The
  blades catch a thin highlight from the reverse angle. Grain is softer
  in denoised previews than in the full-size comparisons.
- The [stool](wooden_stool.md) has stronger oak figure on both sides
  of the corner. The [lamp](floor_lamp.md) has distinct bright strips
  and dark recesses below the shell. Both unchanged chairs show open
  frames against the dotted carpet. There is no dedicated chair photo.
- The [divider](shelving_divider.md) now shows fittings on the open
  leaves and visible gaps between upholstered pads. In the [console](tv_console.md)
  the extended drawers shade the lower compartments. The alternate low
  views show the runners and flap hardware. The runner profile is inferred.
- The second [display](displays.md) angles show the reflections moving
  over the dark panels. The [window](windows.md) pairs reveal rails
  beyond the handles. The background is the lit world. The [wall and
  carpet](room_shell.md) comparison shows pile and dots continuing up
  the skirting. The reverse angles show the binding highlight and
  recessed socket contacts. The square outlet location is estimated.
- The close views showed no obvious stretched grain, distracting texture
  seams, unsupported parts or clipping. Identical repeated meshes and
  the regular dot grid remain visible. Exact wear and hardware sections
  cannot be recovered from wide photographs. Plants and mugs are deferred.
  Cables and book groups are omitted.

## Verification record

Blender 3.6.23 (e467db79ca8c) on macOS with the OpenGL backend was used
for the isolated checks and Cycles previews. AgX, Metal and newer Blender
versions remain unverified.

- All 20 PNGs were distinct, 960 × 720 and linked from the portable
  README. A second preview run reused all 20. The 13 centre rays
  reached their subjects at 21.5–28.4 cm.
- A clean rebuild regenerated six masters and the fixtures. All 27 bundled
  GLBs reproduced byte for byte with single-thread exports. Default
  threading changed some vertex normals or triangle order. The bundle
  contains 100 embedded images and no external buffers. Local links,
  rights records, semantics, notices, metres and Z-up passed the portable
  checks. With one furniture copy per type, resource validation passed
  for 209 URDFs, 234 JSON files and 1,399 local references.
- The loader preserved the 8 × 4.95 × 3 m open envelope, three window
  pairs, both screens and the clear aisle. All 12 loose poses moved and
  restored independently with linked repeats, solid and wireframe
  colliders and 1 mm bounds checks. Seat probes used an 11 × 11 grid
  and 3 mm tolerance. The revised fixed divider base has 75 collision
  shapes in place of 67 to match the open bays. Mass properties, joint
  frames, contact annotations and both chair instances were retained.
- Grouped and individual presets and the opening slider passed. All
  11 divider doors and both flaps reached 90° in 1° steps. Three drawers
  reached 320 mm in 10 mm steps. Both storage anchors and screens stayed
  fixed. Room collider checks and standalone moving hardware and mesh
  checks passed at the sampled poses. Contacts between samples could
  still be missed.

## Iteration cost

The [separate comparison](iteration.md#measured-draft-comparison) records
the one-time setup and clean and incremental leather edits. Both edits
produced matching asset trees. Token telemetry was unavailable, so no
token reduction ratio can be claimed.
