# Carpet and wall finishes

[Rebuild the room](README.md#assemble-the-environment) with `-t 1` for
repeatable exports. Run `python3 -m unittest discover -s tests -p test_room_shell.py`
with `BLENDER` set to the executable to include the standalone loader test.

The stool and TV console views show a square tuft around one tenth of the
distance between dots. The model keeps the original 65 mm pitch. A 325 mm
tile contains 25 different dots, with irregular outlines and changes in
pile direction at about four samples per mm. The cut edge of the carpet
is 6 mm thick. Its upper face is level at Z 0. The horizontal row on the
skirting matches the pitch on the floor. A rounded 8 mm dark binding
finishes the top of the strip. The skirting on each end wall retains
the original 14 × 90 mm section.

Light beside the floor lamp reveals staggered rows in the ivory wall
covering. The estimated weave repeats at 3 × 2.4 mm, with small deviations
over a 96 mm tile. Both materials embed procedural colour, tangent-space
normal and roughness maps. Relief affects light and leaves contact planes
unchanged. No photograph, painted shadow or background is used as a texture.

## Sockets

The low white fitting below the wall display is visible in the wide sofa
view. Its three outlets have an estimated 50 mm pitch. The model puts the
centre of the case at Y 2.95 m and Z 175 mm, with 40 mm projection. The
square fitting is visible beside a door on the omitted side of the room.
The silver bezel and graphite insert follow that reference. Its location
on the existing opposite end wall, between the console and floor lamp,
is an estimate. It is centred at Y 4.125 m and Z 255 mm and projects
17 mm. The exact sections, contacts and fasteners are estimates.
Both fittings are visual only and carry no cables.

## Second-angle review

These six additional views used the isolated room loader and the
[public preview lighting and sampling](delivery.md) in Blender 3.6.23.
Positions and targets are in room metres. Distances are centre-ray hits.

| Surface | Position | Target | Lens (mm) | Distance (cm) |
| --- | --- | --- | ---: | ---: |
| Carpet | 0.162, 2.685, 0.132 | 0.061, 2.56, 0 | 32 | 20.8 |
| Skirting | 0.167, 2.676, 0.092 | 0.014, 2.56, 0.057 | 31 | 19.5 |
| Three sockets | 0.249, 2.846, 0.14 | 0.04, 2.95, 0.175 | 29 | 25.2 |
| Wall covering | 0.111, 3.151, 0.214 | 0, 3.001, 0.224 | 55 | 18.7 |
| Square socket | 7.819, 4.027, 0.294 | 7.983, 4.125, 0.255 | 45 | 20.6 |
| Square socket, reverse | 7.858, 4.215, 0.222 | 7.983, 4.125, 0.255 | 46 | 16.9 |

The reverse angle shows irregular tufts continuing at the same pitch
across the darker skirting, a narrow binding highlight and continuous
floor contact. The sockets sit flush against the wall with recessed
contacts. Highlights move across the silver bezel. No stretched weave,
clipping or detached parts were visible. Compared with the room and
furniture photographs the open room looks lighter and cooler, with
softer shadows. Denoising softens the weave and leaves faint specks by
the square socket. The photographs cannot confirm its exact position
or profile. These stills do not establish temporal stability.
