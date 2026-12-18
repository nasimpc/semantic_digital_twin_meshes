# Wooden Stool

![Closed or resting pose](renders/rest.png)

Width × depth × height is **320 × 320 × 460 mm**. 32 cm square, 46 cm high. The hollow underside is open. Wall thickness and strap size estimated.

Load [model.urdf](model.urdf) with its local GLB files in metres, Z up.
The origin is at the floor centre with the front toward −Y. Use a unique
prefix for each instance. Collision shapes are separate from the visuals.
Mass and inertia use estimated bulk densities and the parallel axis theorem.
[semantics.json](semantics.json) gives coordinates relative to the named links.

Run [load_in_blender.py](load_in_blender.py) in an empty Blender scene.
Toggle **URDF Collisions** in the Outliner to inspect the wireframes.
Keep the [notice](NOTICE.md) with the model.
