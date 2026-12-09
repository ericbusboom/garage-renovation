# Previous W8×24 roof with sloped end rafters

[Current accepted roof with level end rafters](../latest/README.md)

[Open the accepted garage in 3D](garage-3d.html). Select **Frame** to
expose the level W8×24 fascia and the two equal-depth transverse girders.
Choose **Southeast shed** and **Open south door** to inspect the 40-inch
entry, the relocated S1, and the equipment. The north doors and moved
S3 shelving follow the selected layout.

The fascia bears on the supporting posts at elevation 230.32 in. Both
transverse girder flanges are flush with the fascia, and the girder
ends are shown with the copes from the selected trial. The short lower
ridge tie remains in the roof. The southeast frame includes the
relocated S1, the HSS5×5×¼ hinge-post screening section, and the
W12×16 west shed beam. The post heads bear at the B-S and B-SO bottom
flanges, and the south diagonals connect to the moved framing.

## Whole-garage PyNite screen

The model uses the existing directional pressure procedure at **96 mph,
Exposure B**, 100 psf loft live load, 20 psf roof live load, and the
inherited elastic seismic cases. The shed west and south extension
wall loads are assigned to the revised frame. The closed-door wind
condition, pinned bases, inherited frame connections, and idealized
bearing offsets are screening assumptions. Separate moment-frame and
collector studies remain outside the selected configuration.

The viewer colors show the first-order results. The whole-frame
maximum is **0.897 at BWI** in the first-order check and **0.896 at
BWI** in the refined second-order check. The two W8×24 roof girders
screen at **0.062 and 0.071**. In the southeast, S1 is at **0.141**,
the hinge post at **0.148**, and the west shed beam at **0.324** in
the first-order run. Peak modeled roof service displacement under
dead and roof live load is about **0.27 in.**

The first-order buckling sensitivity gave a minimum elastic multiplier
of 4.54. The coarse second-order mesh produced a spurious BR-NU-1
moment spike under wind. The refined 12-inch and independent 6-inch
brace meshes both give about **0.318** for that member with the same
144.78 in. physical unbraced length. The full force balance closes
within 0.18 lb per direction across the refined runs.

Geometry acceptance and the member screens leave the cope, weld,
bearing, uplift anchorage, and foundation design for detailed checks.
The calculated peak uplift is approximately 6.64 kip at the W4 base.
[PyNite second-order analysis and mesh guidance](https://pynite.readthedocs.io/en/stable/PDelta.html)

[Geometry and connections](geometry.json) ·
[First-order analysis](analysis.json) ·
[Second-order analysis](analysis-second-order.json) ·
[Softer-deck sensitivity](analysis-soft-deck.json) ·
[Earlier southeast layout](../20261209.05-accepted-southeast-layout/garage-3d.html)

Rebuild with the [garage OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python src/garage-openscad/build.py /tmp/garage-sloped-ends --sloped-end-rafters
```
