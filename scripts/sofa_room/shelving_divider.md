# Shelving divider

Use Blender 3.6.23 from the repository root. The first command reads
the [standalone URDF](../../environments/aicor_sofa_room/objects/sofa_room/shelving_divider/model.urdf)
and writes one GLB per link. The bench, posts and fixed hinge parts
belong to the anchored link. No old GLB, cache or reference photograph
is needed. A one-thread clean build reproduced all 12 GLBs byte for byte.

```sh
blender -b -t 1 --factory-startup --python-exit-code 1 -P scripts/sofa_room/shelving_divider.py
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/render.py -- shelving_divider
blender -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/verify_storage.py -- shelving_divider
```

[Assemble and verify the room](README.md#assemble-the-environment) after
updating the master. Run the tests after assembly so the controls, panel
openings and contact checks exercise the current deliveries. Set
`BLENDER` to the executable if it is outside your PATH.

```sh
python3 -m unittest discover -s tests -p test_shelving_divider.py
```

## Side openings and moving parts

The [window and aisle end views](../../environments/aicor_sofa_room/objects/sofa_room/shelving_divider/README.md#open-sides)
show which panels were removed. The window-end photograph shows the
wall beyond the first and third bays up from the floor. At the opposite
end the second and fourth bays are open. The TV can be seen between
the middle posts of the two upper mug bays. The long collision boxes
at these three uprights now cover only the retained sections. Their
front and rear posts, decks and door pivots are unchanged. The fixed
assembly keeps its original mass and inertia estimates.

The tests probe open and solid rows in the exported meshes and both
URDFs. They also check 121 contacts on each marked bench surface,
the annotated storage volumes, grips and interior fittings.
`verify_storage.py` opens one door at a time and then all 11 together
through the sidebar controls. At 1° intervals it tests moving mesh
triangles against the fixed cabinet and other links. This supplements
the room verifier's external collider checks. It is a sampled sweep,
so it can miss contacts between samples.

## Room review

The comparison uses the portable room loader, Blender 3.6.23, Cycles,
four samples, denoising, seed 13, Filmic, no contrast look, exposure 0
and gamma 1. Use the three area lights from `review.py`, world colour
(0.32, 0.34, 0.38), a 36 mm sensor, zero shift and 800 × 600 pixels.
Rotate the bench, upper cabinet and shelf views to portrait. Camera and
target are in divider-local metres. In the room, (x, y, z) maps to
(5.57 + y, 3.30 − x, z). Open all divider doors for the last five views.

| View | Camera | Target | Lens in mm |
| --- | --- | --- | ---: |
| Lounge | −0.11, −4.08, 1.35 | 0.02, 0, 1.19 | 27 |
| Bench | 2.61, 1.97, 1.34 | 0.51, 0.06, 0.87 | 24 |
| Fabric | −0.017, 0.55, 0.592 | −0.124, 0.403, 0.437 | 36 |
| Gap | 0.345, −0.629, 0.989 | 0.275, −0.387, 0.95 | 32 |
| Gap at an angle | 0.16, −0.584, 0.88 | 0.287, −0.386, 0.935 | 34 |
| Fabric at an angle | −0.22, 0.225, 0.621 | −0.132, 0.28, 0.444 | 28 |
| Window end | −0.396, −2.14, 1.18 | −0.656, −0.36, 0.91 | 24 |
| Upper cabinet | 0.668, −2.09, 1.03 | 1.01, −0.256, 0.926 | 22 |
| Bench shelves | 1.658, 1.76, 1.193 | 1.13, 0.31, 0.426 | 24 |
| Hinge | −1.296, −0.52, 0.724 | −1.499, −0.391, 0.676 | 30 |
| Pull fastener | 0.913, −0.662, 1.72 | 0.699, −0.738, 1.67 | 33 |

The first export made the bench look charcoal. Correcting the colour
values stored in the sRGB maps brought the weave and the grey panels
closer to the daylit photographs. The two fabric views at 24.8 and
20.8 cm show the stitches tracking the softened edge. The oblique gap
view at 24.0 cm shows vertical grain and a change of highlight across
the black pulls. The frontal ray goes between the doors to the back
panel. The hinge view at 24.5 cm shows the backing plate bridging
the gap at the rounded post. In the 23.3 cm view of the grey door a
silver screw head stands just proud of the inside face.

The original photos show wider views. Weave pitch, seam spacing, the
two-piece hinge profile and screw heads are estimates. The photographed
cabinet interiors catch stronger window reflections.

The bench and open lounge photographs show the room through the bay
above the oak panel. Stems pass through the deck above that bay. Its
opening has two black cross rails matching the frame above. The grey
inserts on either side sit 9 mm below the rails, an estimated recess
that keeps both black edges visible from the aisle. Both the
visual mesh and the collision boxes leave the bay clear from front to
back and from above. Its base at 1143 mm still supports the annotated
storage volume. The tests probe both paths, the rails, the base and
the solid panels in the adjacent bays.
