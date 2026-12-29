# AICOR sofa room

See [delivery and visual review](delivery.md) for the public preview
command, measured camera distances, verification results and limitations.

For repeated edits, see [incremental builds and matched reviews](iteration.md).

For the [wooden stool](wooden_stool.md), rebuild the oak mesh and both
standalone previews before assembling the room.

See the [shelving divider](shelving_divider.md) for the open side bays,
cabinet finishes, preview commands and door clearance sweep.

The [TV console](tv_console.md) covers the drawer runners, retracting
door stays and the camera settings for inspecting the assembled cabinet.

## Assemble the environment

From the repository root, run the following commands with the seven
portable objects under `environments/aicor_sofa_room/objects/sofa_room/`. The room
assembly and inspection have been verified with Blender 3.6.23.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/build_room.py
python3 -m unittest discover -s tests -p test_aicor_sofa_room.py
python3 scripts/validate_resources.py
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/verify_room.py
```

The [room bundle](../../environments/aicor_sofa_room/README.md) holds
the only copy of each furniture model. The generators write directly to
those folders. `build_room.py` sets the starting poses, incorporates the
two storage URDFs into `environment.urdf` and copies the shelving divider's
loader to the room root. It also refreshes the repository notice and
licence in `_repository/`.

`room_fixtures.py` generates the architectural meshes and collision shapes.
The [displays](displays.md) and [window pairs](windows.md) have separate
generators. These builds require no source photographs and preserve
the environment README, provenance, measurements and existing previews.
Run `preview.py` after assembly to refresh the environment images.

`verify_room.py` loads a temporary standalone copy, moves each loose
object in turn and checks its visuals and collision shapes. For each
repeated furniture type it changes each viewport material in turn, checks
that only placements of that type change and restores the colour. It checks
the initial placements and each moving link against the rest of the
room using world-axis bounding boxes for each collider. Door and flap
samples are 1° apart and drawer samples are 10 mm apart. Internal
clearances within each storage unit belong to its standalone checks.

## Compare the open room with the private references

Start a pair **before** editing any visuals. Run from the repository root.
The capture script copies only `environments/aicor_sofa_room/` to a temporary
directory and runs that copy's published loader. Neither capture needs the
photo library. Leave the portable models and their public previews untouched.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/review.py -- before
```

Only the offline comparison step needs the original files in `heic_images/`
and Python with Pillow and pillow-heif. For example, run

```sh
uv run --no-project --with pillow-heif python scripts/sofa_room/compare.py
```

Open `.sofa-room-review/full/index.html` locally. Click each image for native
pixels and scroll the panels independently. Each view names its closest photo
and explains framing differences. The three details use wider photos because
there are no matching macro shots. Keep both ignored directories private,
including decoded images, captures, comparison sheets and archived pairs.

After updating the delivered assets, render the second half and refresh the sheet.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/review.py -- after
uv run --no-project --with pillow-heif python scripts/sofa_room/compare.py
```

`after` replays `full/before/settings.json` with the same Blender version.
It preserves the camera positions and targets in metres, focal lengths,
shift, clipping, resolution, area lights, world colour, exposure, view transform,
sample count and seed. Both runs use a 36 mm sensor, no contrast look, gamma 1
and Cycles denoising. The rear camera clips past the window wall so the sofa
can stay in place. Each detail checks the centre ray against the loaded sofa.

Before starting another pair, rename `full/` in place, for example to
`.sofa-room-review/filmic-2ddee43/`. Keep it alongside `references/` so
the sheet's relative links still work. For a quick separate pair, append
`--draft` to each command. Run the same two-stage smoke test
without photos using `python3 -m unittest discover -s tests -p test_sofa_room_review.py`.
Set `BLENDER` to the executable if it is outside your PATH.

### Open-room baseline at `2ddee43`

Blender 3.6.23 with Filmic was exercised for all ten views at 1600 × 1200
(rotated for portraits) and for the 320 × 240 draft replay. Newer Blender
versions and AgX are untested. Where AgX is available, append
`--transform AgX` to `before` to start a separate pair.

At native resolution the large sofa has three distinct cushions, but the
joins are unusually straight, with little of the photographed compression,
grain or variation in highlights. The rear gap is regular across all three
backs. At 22.1 cm the seam lacks folds. At 26.1 cm the arm edge looks smooth
and its piping is hard to distinguish. At 24.8 cm the metal support has a
muted reflection. The window panels obscure the exterior and the carpet dots
have much lower contrast. The open top and absent door-side wall are intentional.
Use these captures as the baseline for visual changes. The public previews
now show the finished open room under a brighter world.

### Large sofa review at `4fae062`

Replayed the six sofa views through a standalone room copy in Blender
3.6.23. The 1600 × 1200 Filmic pairs used the baseline camera and lights.
The detail references are crops of wider photographs, so stitch spacing,
grain depth and blade finish are estimates.

| View | Difference from the baseline |
| --- | --- |
| Front and right angle | Softened seat edges, localised folds on all three seats and diagonal pulls near the arm ends replace the flat panels. |
| Rear | The lower back edges now dip slightly between joins. Light remains visible below the raised sofa. |
| Seam at 22.3 cm | Compression tapers toward the first join. Two stitch lines and the rounded edges flank the dark gap. |
| Arm at 26.3 cm | The grain follows the rolled edge. The cord turns the front corner and follows the crown. |
| Support at 24.8 cm | The bevel catches a narrower highlight. The blade reflects the floor above a lighter, square-edged glide. |

The second pass at 960 × 720 kept the lights fixed. From the left, the
seat folds catch more light. Looking back over the first join at 22.4 cm
and across the arm at 26.6 cm shows the stitch lines following the raised
edges. From the other side of the blade at 23.9 cm the bright reflection
shifts to the opposite edge. All 11,163 rays on a 61 × 61 grid per seat
landed within 2.38 mm of the semantic contact height.

The first textured trial showed repeated patches on the side panels.
Reducing the broad roughness variation and allowing local stretch made
them less conspicuous. The fixed lighting still gives a cooler, weaker
highlight than the daylight photographs. The front joins and individual
folds remain more regular than those on the used sofa.

### Small sofa review

Compared 12 before-and-after pairs in a standalone copy of the room using
Blender 3.6.23, Cycles and Filmic. Each pair kept the same cameras, area
lights, exposure, seed 13 and four samples at 960 × 720 or 720 × 960.
The four photographs show the front, rear, side and seat from above.
The detail comparisons use the nearest wider photograph.

| Views | What changed |
| --- | --- |
| Front and overhead | A shallow oval depression and short folds replace the smooth seat. The first trial inherited diagonal folds from the large sofa. Breaking up the front of the rim brought the creases closer to the overhead view. |
| Side, rear and oblique views | The arm tops roll into the piping. Both lower back corners gather at the arms. The lower rear edge curves away from the seat, revealing the gap between the blades. |
| Arm at 25.5 and 24.7 cm | The grain follows the rolled corner. The highlight moves from the top to the edge. |
| Seat seam at 22.2 and 22.8 cm | The stitching faces the first camera. The second looks along the piping toward the front corner. |
| Support at 23.9 and 23.2 cm | The chrome blade reflects the room differently from either side. Its pale glide meets the floor. |

The seat folds and back corners are more regular than in the photographs.
The simulated lighting gives softer, cooler reflections than the window
light in the references. The 101 × 101 grid of rays on the exported seat
fell within 2.48 mm of the 421 mm contact height. A clean one-thread build
reproduced both GLBs byte for byte, including the identical leather maps.

## Rebuild the sofas

Run from the repository root. Both sofa builds and previews have been
verified on Blender 3.6.23 with Filmic. The preview script selects AgX
on Blender 4 and later. The build replaces the GLB,
`model.urdf`, `semantics.json` and `load_in_blender.py` for each
selected model under `environments/aicor_sofa_room/objects/sofa_room/`. It uses procedural materials
and requires no reference photos. Omit either name to rebuild one sofa.

The render command loads each saved model through its inspection script,
checks the dimensions and seat surfaces, then replaces
the front and rear previews.

```sh
blender -b -t 1 --factory-startup --python-exit-code 1 -P scripts/sofa_room/build.py -- large_sofa small_sofa
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- large_sofa small_sofa
python3 -m unittest discover -s tests -p test_sofa_room.py
python3 scripts/validate_resources.py
```

Edit the loader in this directory. The build copies it into the portable
model folder. Maintain `README.md`, `NOTICE.md` and `rights.json` by hand
in the model folder. Keep all three with the model when copying it.

Use one thread for the GLB export when comparing bytes on the same Blender
installation. Multithreaded vertex normal calculations can round differently.
Rendering can still use all cores. Run the room assembly after changing
storage joints, placements or the divider loader.

### Sofa finishes

Both masters share the colours, roughness and physical texture scale in
`leather.py`. A 256 mm tile stores 1024 samples
per side. The radial and angular amplitudes came from a locally measured
512 × 300 pixel area of the large sofa arm. The strongest band was about
0.45 cycles/mm. The scale estimate uses the arm dimensions in perspective.
The generator assigns new phases with a fixed seed and synthesises colour,
normal and roughness maps. The published maps contain no lighting or photos.
Change the fit and creases in `panels.py` and keep placement surfaces in
`furniture.py`. Rebuild both masters and their previews for shared changes.

The [floor lamp](floor_lamp.md) uses the same loader for its boxes and
cylinders. After editing the loader, refresh the standalone copy with
`cp scripts/sofa_room/load_in_blender.py environments/aicor_sofa_room/objects/sofa_room/floor_lamp/`.
