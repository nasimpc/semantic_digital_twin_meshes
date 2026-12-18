# AICOR sofa room

## Assemble the environment

From the repository root, run the following commands with the seven
portable objects already present under `objects/sofa_room/`. The room
assembly and inspection have been verified with Blender 3.6.23.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/build_room.py
python3 -m unittest discover -s tests -p test_aicor_sofa_room.py
python3 scripts/validate_resources.py
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/verify_room.py
```

`build_room.py` sets the starting poses and copies the seven models
with their documentation, previews, loaders, semantics and notices into
[the bundle](../../environments/aicor_sofa_room/README.md). It copies
the repository notice and licence to `_repository/` and updates the
bundled chair notice to point there. The scene uses the shelving
divider's loader.

`room_fixtures.py` generates the architectural meshes, screens and
collision shapes without source photographs. The build preserves the
hand-maintained environment README, provenance, measurements and previews.

`verify_room.py` loads a temporary standalone copy, moves each loose
object in turn and checks its visuals and collision shapes. It checks
the initial placements and each moving link against the rest of the
room using world-axis bounding boxes for each collider. Door and flap
samples are 1° apart and drawer samples are 10 mm apart. Internal
clearances within each storage unit belong to its standalone checks.

## Rebuild the sofas

Run from the repository root in Blender 5.3. The build replaces the GLB,
`model.urdf`, `semantics.json` and `load_in_blender.py` for each
selected model under `objects/sofa_room/`. It uses procedural materials
and requires no reference photos. Omit either name to rebuild one sofa.

The render command loads each saved model through its inspection script,
checks the dimensions and seat surfaces, then replaces
the front and rear previews.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/build.py -- large_sofa small_sofa
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- large_sofa small_sofa
python3 -m unittest discover -s tests -p test_sofa_room.py
python3 scripts/validate_resources.py
```

Edit the loader in this directory. The build copies it into the portable
model folder. Maintain `README.md`, `NOTICE.md` and `rights.json` by hand
in the model folder. Keep all three with the model when copying it.

The floor lamp uses the same loader for its boxes and cylinders. Its model
is maintained separately. After editing the loader, refresh the standalone
copy with `cp scripts/sofa_room/load_in_blender.py objects/sofa_room/floor_lamp/`.
