# TV Console

![Closed or resting pose](renders/rest.png)

Width × depth × height is **2400 × 430 × 600 mm**, including the closed
pulls. Height, drawer extension (320 mm) and door rotation (90°) are estimates.
The three light grey top panels support the freestanding television at Z 600 mm.

Load [model.urdf](model.urdf) with its local GLB files in metres, Z up.
The origin is at the floor centre with the front toward −Y. Use a unique
prefix for each instance. Collision shapes are separate from the visuals.
Mass and inertia use estimated bulk densities and the parallel axis theorem.
[semantics.json](semantics.json) gives coordinates relative to the named links.

Run [load_in_blender.py](load_in_blender.py) in an empty Blender scene.
Hide **Visual Meshes** and show **URDF Collisions → Solid Colliders** in the
Outliner to inspect collision faces. Switch to **Wireframe Colliders** to
compare them with the visual meshes.
Keep the [notice](NOTICE.md) with the model.

## Motion

![Moving parts](renders/open.png)

All joints start at zero. Select a joint empty in Blender and adjust
**Object Properties → Custom Properties → Open** from 0 to 1.
Alternatively, open **Sofa Room → Pose Presets** in the viewport sidebar
and select one joint or **All**. The centre drawer alone gives the clearest
side view of a runner. Close the drawers before inspecting the stays.

Each drawer carries its perforated back, white tray and two slide profiles.
The guide channels stay on the cabinet. Each drop-down door carries the
moving hinge barrels, mounting plates and two wire stays. The Blender loader
keeps the other end of each stay in its fixed spring cassette. A plain URDF
viewer shows the correct wire length only with the doors closed.

The handle centre, grip axis and outward normal follow the moving link.
Check the URDF limits before commanding a robot. These are geometric
estimates and the model has no actuators.
