# TV Console

![Closed or resting pose](renders/rest.png)

Width × depth × height is **2400 × 430 × 600 mm**. 240 × 43 cm footprint includes the closed pulls. Estimated height 60 cm, drawer extension 32 cm and flap rotation 90 degrees from TV_self1–6.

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
The handle centre, grip axis and outward normal follow the moving link.
Check the URDF limits before commanding a robot. These are geometric
estimates and the model has no actuators.
