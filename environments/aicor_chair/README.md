# AICOR Chair

A movable backless stool with an oak seat, polished square tubing and four glides
on a grey carpeted floor. The model follows three reference photos. All dimensions,
materials and mass properties are estimates.

| Seat and frame | Underside and fittings |
| --- | --- |
| ![Oak seat on an open chrome frame](renders/chair.png) | ![Underside strip, mounting tabs and glides](renders/underside.png) |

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

## Load in a simulation

- For the complete scene, load [scene.json](scene.json). Treat
  [environment.urdf](environment.urdf) as fixed and [chair.urdf](chair.urdf) as
  a free rigid body. [trajectory.json](trajectory.json) holds one initial pose.
- For the chair alone, load [chair.urdf](chair.urdf) with
  [assets/chair.glb](assets/chair.glb) at the same relative path.
- Coordinates are in metres with Z up. Poses use `[x, y, z, qx, qy, qz, qw]`.
  The GLBs use the same Z-up basis as the URDFs, as in the medical lab.
  The Blender loader reverses the glTF importer's automatic axis conversion.

The chair origin is at floor level between the four glides.
[semantics.json](semantics.json) describes the seat surface in that local frame.
Transform it with the chair pose when the chair moves.

| Property | Estimate |
| --- | --- |
| Width × depth × height | 400 × 400 × 500 mm |
| Seat thickness | 20 mm |
| Frame width and depth | 394 mm |
| Tube cross section | 15 × 15 mm |
| Glide height | 4 mm |
| Mass | 4.39 kg |

The seat, underside strip, eight rails and four uprights have individual box
collisions. Four cylinders represent the glides. The open space inside the frame
remains accessible. Small mounting tabs and fasteners are visual details only.
The inertia estimate assumes oak at 700 kg/m³, steel tubing at 7,850 kg/m³
with 1 mm walls, a 20 g strip and four 2.5 g glides.

A Blender rigid-body check dropped the compound collision model 25 mm onto the
floor. It settled upright within 1 mm of the initial pose. Contact behaviour in
the consuming simulator still depends on its solver and material settings.

Keep the [provenance notice](NOTICE.md) with the model.
