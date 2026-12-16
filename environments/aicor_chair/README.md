# AICOR Chair

A movable backless stool with an oak seat, polished square tubing and four glides
on a grey carpeted floor. For the standalone URDF, renders and model details,
see the [chair object](../../objects/sofa_room/chair/README.md).

## Inspect in Blender

Start with an empty Blender scene. In the Text Editor, open
[load_chair_in_blender.py](load_chair_in_blender.py) from this folder and select
**Run Script**. The loader imports the floor and chair from the bundled assets
and places the chair at the first recorded pose. Use the viewport to check the
chair and its placement on the floor. The loader was checked with Blender 3.6.23.

In the Outliner, click the eye icon next to **URDF Collisions** to show the
wireframe overlay. The collection is hidden when the script finishes.
Expand it to select individual colliders, or hide the visual objects to inspect
the colliders on their own. The overlay uses the box and cylinder dimensions
and poses from the URDFs.

## Load in a simulation

- For the complete scene, load [scene.json](scene.json). Treat
  [environment.urdf](environment.urdf) as fixed and [chair.urdf](chair.urdf) as
  a free rigid body. [trajectory.json](trajectory.json) holds one initial pose.
- The scene bundles local copies of the chair URDF, mesh and semantics so the
  complete environment can be copied into another project.
- Coordinates are in metres with Z up. Poses use `[x, y, z, qx, qy, qz, qw]`.
  The GLBs use the same Z-up basis as the URDFs, as in the medical lab.
  The Blender loader reverses the glTF importer's automatic axis conversion.

A Blender rigid-body check dropped the compound collision model 25 mm onto the
floor. It settled upright within 1 mm of the initial pose. Contact behaviour in
the consuming simulator still depends on its solver and material settings.

Keep the [provenance notice](NOTICE.md) with the model.
