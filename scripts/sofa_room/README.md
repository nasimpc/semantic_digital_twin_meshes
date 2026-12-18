# Rebuild the sofas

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
