# Rebuild the large sofa

Run from the repository root in Blender 5.3. The build replaces the GLB,
`model.urdf`, `semantics.json` and `load_in_blender.py` under
`objects/sofa_room/large_sofa`. It uses procedural materials and requires
no reference photos.

The render command loads the saved model through its standalone inspection
script, checks the dimensions and all three seat surfaces, then replaces
the front and rear previews.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/build.py -- large_sofa
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- large_sofa
python3 -m unittest discover -s tests -p test_sofa_room.py
python3 scripts/validate_resources.py
```

Edit the loader in this directory. The build copies it into the portable
model folder. Maintain `README.md`, `NOTICE.md` and `rights.json` by hand
in the model folder. Keep all three with the model when copying it.
