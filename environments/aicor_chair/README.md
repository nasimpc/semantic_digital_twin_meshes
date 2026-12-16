# AICOR Chair

A movable backless stool with an oak seat, polished square tubing and four glides
on a grey carpeted floor. For the standalone URDF, renders and model details,
see the [chair object](../../objects/sofa_room/chair/README.md).

## Open in Blender

Open [aicor_chair.blend](aicor_chair.blend) to edit the model or press F12 to
render it. Select the **AICOR Chair** parent in the Outliner to move the stool as
one unit. Expand the parent to edit individual parts. The file includes packed
textures, cameras and studio lighting. Hide **02   Floor** to inspect the underside.

To inspect the exported visuals instead, run
[load_chair_in_blender.py](load_chair_in_blender.py) from Blender's Text Editor
in an empty scene. The script adds the floor and chair at the first recorded pose.
It preserves existing objects, so remove the default cube if it blocks the view.
Both workflows were checked with Blender 3.6.23.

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
