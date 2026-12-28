# Window pairs

Edit `windows.py`, [assemble the room](README.md#assemble-the-environment)
and run `python3 -m unittest discover -s tests -p test_room_windows.py`.
Use `-t 1` for repeatable exports. In Blender 3.6.23 an isolated window
export and the full assembly produced identical GLBs. Neither operation
reads the photographs.

The three fixed links share one model. The two lower panes and the two
upper transoms each use 6 mm of slightly tinted glass with a refractive
index of 1.5. The dark perimeter seals turn the corners of the sash. A
guard rail sits behind each lower pane and tilted blinds behind each
transom. Profiles, hardware sizes and material properties are estimates
from the wider views. The guard rail and the lock levers are visual
details. The original closed-window and sill collision boxes are unchanged.

The powder coat has a 32 mm repeat. The granite uses a 2 m wide field of
speckles and darker veins with colour coordinates continuing over the
front lip. Three small reference patches had standard deviations of
about 23–28 sRGB levels on a scale of 0–255. A seeded generator
approximates that variation. No pixels from the photographs are used.

## Matched review

For the isolated comparison, load the open room at `ac50fd6`, then
repeat with just `assets/window.glb` changed. Use `review.capture` on
standalone copies. Both passes used Blender 3.6.23, Cycles, Filmic with
no look, exposure 0, gamma 1, the three `review.LIGHTS` area lights,
world colour (0.32, 0.34, 0.38), four denoised samples, seed 13 and
960 × 720 pixels. Use the existing seating, front and portrait TV views
in `review.VIEWS`. The additional landscape views use a 36 mm sensor,
zero shift and a 5 mm near clip. Coordinates are in room metres.

| View | Position | Target | Lens (mm) |
| --- | --- | --- | --- |
| Centre pair | 4.02, 2.4, 1.51 | 3.9, 5, 1.5 | 22 |
| Along the glass | 5.08, 4.14, 1.45 | 3.90, 5, 1.25 | 28 |
| Blue bench | 7.33, 2.25, 1.12 | 5.88, 3.54, 0.74 | 30 |
| Handle | 3.958, 4.669, 1.058 | 3.955, 4.90, 1.032 | 32 |
| Handle from the side | 4.13, 4.778, 1.103 | 3.96, 4.90, 1.03 | 32 |
| Frame from below | 4.613, 4.749, 1.714 | 4.79, 4.96, 1.892 | 28 |
| Frame corner | 4.682, 4.78, 1.832 | 4.785, 4.95, 1.942 | 32 |
| Corner from the side | 4.585, 4.825, 1.891 | 4.785, 4.95, 1.942 | 29 |
| Sill | 4.675, 4.713, 0.267 | 4.785, 4.904, 0.15 | 32 |
| Transom | 3.67, 4.68, 2.50 | 3.82, 4.95, 2.58 | 24 |
| Upper catch | 3.714, 4.762, 2.52 | 3.82, 4.95, 2.58 | 30 |

- The first trial's slats appeared closed from both seating areas.
  Reducing their tilt separated the rows. The guard is visible through
  the lower panes. From the oblique angle the sofa, stools and divider
  shift in the reflected scene. The fixed area lights produce bright
  rectangular reflections near the upper rails.
- The lock housing initially pinched above the lever. Softening the
  transition and dulling the metal brought the side view closer to
  the reference. Both handle views reach the nickel grip at 21.5–21.6 cm.
  The near corner view reaches the mitred glazing bead at 23.7 cm.
  At 25 cm the sill shows a rounded stone lip above the dark plinth.
  The broad transom comparison led to a raised rim around each upper
  catch for the closer view.
- From the side the frame corner is 24.7 cm away. The upper catch view
  reaches the stile at 22.4 cm. The two public previews use the frontal
  **Handle** and **Frame corner** poses, rendered in the assembled room
  including the corrected divider opening and black rails.
- In the front view the contact shadow under the large sofa was nearly
  unchanged. The centre seat picked up a slightly brighter reflection.
  The carpet at the window end of the blue bench darkened a little
  beside the plinth. No exterior view is packaged. The colour beyond
  the panes depends on the world, so the courtyard visible in the
  photographs is absent.

## Separate daylight check

Replayed the front, TV and bench pairs with a brighter world (1.8, 2.1,
2.45) and only the 235 W aisle light. The glass followed the world colour
more closely than the original opaque panels. In the front view, the mean
8-bit grayscale value in a lower pane changed from 180 to 156 with the
fixed lighting and from 204 to 226 with the brighter world. The sample
extends from pixel (302, 70) to (417, 170), excluding the far edges.
The following patches compare the two window designs within each setup.
Values are rounded and include Cycles denoising.

| View and patch in pixels | Fixed lighting, old → new | Brighter world, old → new |
| --- | --- | --- |
| Front, under sofa (323, 553) to (565, 565) | 46 → 45 | 57 → 57 |
| Front, seat (405, 401) to (550, 450) | 72 → 75 | 73 → 75 |
| Bench, floor beside plinth (775, 525) to (807, 542) | 128 → 122 | 120 → 113 |
| Bench, blue cushion (647, 401) to (703, 419) | 114 → 112 | 104 → 105 |

The brighter world washed out some of the white frame detail. Light
also enters through the open top and aisle, so this comparison measures
appearance in the open room. It does not isolate solar illuminance.
Only Cycles with Filmic in Blender 3.6.23 was tested.
