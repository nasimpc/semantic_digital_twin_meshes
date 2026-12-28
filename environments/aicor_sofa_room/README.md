# AICOR sofa room

![Lounge facing the wall screen with four wooden stools between the sofas](renders/seating.png)

The **8 × 4.95 × 3 m** room has two seating areas. The shelving divider
faces the sofas on one side and provides a blue bench facing the TV console
on the other. The aisle along the open side connects both areas.
Three pairs of tall windows line the opposite wall.

![Blue bench opposite the TV console and the freestanding television](renders/bench.png)

[Robot at 29 cm](renders/robot.png) · [Both chairs](renders/chairs.png)

## Open storage and surface details

The three storage views show the **All → Open** preset. Look through
the [lounge face](renders/open_divider.png) and the [bench face](renders/open_bench.png)
of the divider. Its open side bays also have openings in the fixed
collision model. The [TV console](renders/open_console.png) shows all
three drawers extended above the two lowered doors. Plants and mugs
are deferred. The aisle stays clear.

Each distance below runs from the camera to the visible surface at
the centre of the image. The previews use Cycles with Filmic in Blender
3.6.23. A lit world and a single area light above the aisle supplement
the lamp diffusers.

| Detail | Distance |
| --- | ---: |
| [Large sofa cushion join](renders/seam.png) | 22.3 cm |
| [Small sofa arm](renders/small_arm.png) | 25.5 cm |
| [Wooden stool corner band](renders/stool.png) | 24.1 cm |
| [Chair seat and frame](renders/chair.png) | 26.5 cm |
| [Floor lamp diffuser](renders/lamp.png) | 27.1 cm |
| [Shelving divider bench](renders/divider.png) | 24.8 cm |
| [TV console drawer front](renders/console.png) | 28.4 cm |
| [Wall display camera](renders/wall_display.png) | 24.6 cm |
| [Television foot and bezel](renders/tv_display.png) | 25.8 cm |
| [Window handles](renders/window_handles.png) | 21.5 cm |
| [Window corner](renders/window_corner.png) | 23.7 cm |
| [Carpet and skirting](renders/carpet.png) | 22.8 cm |
| [Sockets and wall finish](renders/sockets.png) | 25.3 cm |

## Inspect in Blender

Copy this whole folder with its [notices](NOTICE.md). Start with an empty
scene, open [load_in_blender.py](load_in_blender.py) in the Text Editor
and select **Run Script**. Switch to **Material Preview**. The room has an
open top and an open side opposite the windows for direct inspection of
its interior.

- Select a root empty such as `small_sofa_3` in the Outliner and press
  `G` to move it. Each of the 12 loose objects moves independently.
- Edit a mesh in **Edit Mode** or change its material to update every
  placement of that furniture type. Large and small sofas have separate meshes.
- In the 3D Viewport, press `N` and open **Sofa Room → Pose Presets**.
  Select **All** or an individual joint, then choose **Initial**, **Closed**,
  **Half-open** or **Open**. Use the **Opening** slider for intermediate poses.
  When joints have different openings, the slider shows their average.
  The panel is available during the Blender session that ran the loader.
- Select a `*_joint` empty and adjust **Object Properties → Custom
  Properties → Open** from 0 to 1 to control it directly, including in a
  saved Blender file. Every joint starts closed. The 11 divider doors and
  two console flaps swing 90°. The three console drawers travel 320 mm.
- To inspect solid collision meshes, hide **Visual Meshes** and show
  **URDF Collisions → Solid Colliders** in the Outliner.
- To check alignment, show **Visual Meshes** and **URDF Collisions**, then
  hide **Solid Colliders** and show **Wireframe Colliders**. Visual meshes
  and both collision views follow the same controls.

## Inspect the windows

Use **Rendered** view in Cycles with a lit world. Look through the lower
panes at the slim guard rails, then move sideways to see the reflected
furniture shift across the glass. The upper panes have individual slats
behind them. Each pair uses the same fixed window model.

[Curved locking handles](renders/window_handles.png) ·
[Frame, glazing bead and hinge](renders/window_corner.png)

The glass uses glTF `KHR_materials_transmission`. In Blender 3.6,
Material Preview can show opaque panes. Cycles shows their transmission
and reflections. The world provides the view beyond the glass. The room
includes no exterior buildings or photographic backdrop.

## Inspect the displays

In Cycles, move the viewpoint from the aisle towards the windows. The
wall display softens reflected light more than the television. Both
have separate cover glass and dark panels. Other viewers need glTF
`KHR_materials_transmission` support to show the glass over the panel.

[Wall camera and speaker grilles](renders/wall_display.png) ·
[TV frame, post and foot](renders/tv_display.png)

## Load the environment

Use [scene.json](scene.json) as the entry point. Load
[environment.urdf](environment.urdf) at the origin with a fixed base.
It contains the room, both screens, the shelving divider and the TV
console. The television stands on two feet fixed to the console top.
The windows are fixed.

Load each `objects` entry as a separate rigid body using its `urdf`,
`id` as a unique prefix and `spawn` as the initial pose. Entries can
share one URDF. Each pose contains XYZ in metres followed by an XYZW
quaternion. Z points up. X runs from the wall screen to the TV console
and Y from the open side to the windows. The origin is at floor level
at the open end of the wall holding the wall screen.

[trajectory.json](trajectory.json) records one initial frame. Each
`semantics` file describes surfaces, handles or storage in the named
link frames. Apply the corresponding body pose or joint transform when
using these coordinates.

| Loose object | Count | Width × depth × height (mm) |
| --- | ---: | --- |
| Large sofa | 1 | 2040 × 787.4 × 723.9 |
| Small sofa | 3 | 939.8 × 787.4 × 723.9 |
| Wooden stool | 4 | 320 × 320 × 460 |
| Floor lamp | 2 | 620 × 360 × 1940 |
| Chair | 2 | 400 × 400 × 500 |

## Measurement and placement

The original [measurement notes](dimensions.md) mix centimetres and
inches. Both sofa depths are 31 inches and both heights are 28.5 inches.
The small sofa is 37 inches wide and the large sofa is 204 cm wide.
The divider measures 3050 × 850 × 1810 mm. The console has a 2400 × 430 mm
footprint and an estimated height of 600 mm.

Placements follow the wide lounge view. They are estimates, as are the
lamp and chair dimensions, architectural details, screen sizes and joint
travel. The third small sofa sits about 850 mm from the divider so the
cabinet doors can open. The room preserves the portable models' dimensions
and travel limits. Wires and loose accessories are omitted.

[Carpet and skirting](renders/carpet.png) ·
[Sockets below the wall display](renders/sockets.png)
