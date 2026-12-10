# Level end rafters on the W8×24 roof

[Open the accepted level rafters in 3D](../../viz/20261209.10-level-end-rafters/garage-3d.html)

The two end rafters run horizontally east–west at Y = 169.5 in., on the
center ridge's line in plan. They sit 18 in. below the elevated center
ridge so they stay under the existing hip roof. Their outer ends sit on
the fascia and their inner ends meet the transverse truss kingposts.
At each interior crossbar, a 7.13-inch seat post transfers roof load to
the horizontal tube. The post ends bear against the steel faces, with
short work-point offsets in the solver.

The analysis retains the accepted southeast and north door framing
and the 96 mph Exposure B basis. In the 20 kip/in second-order run, the
west and east end rafters reach 0.36 and 0.49 of their modeled capacity.
The whole frame remains below 0.90 in its member screen. The lowest
first-order elastic buckling multiplier drops from 4.54 in the previous sloped-rafter
roof to 1.12 with the level rafters, under the gravity combination with roof and
loft live loads. A separate first-order run with the softer 5 kip/in
deck gives a multiplier of 0.92 for the same combination. The geometry was selected for the accepted model. That stability
finding remains open.

Rebuild using the [garage OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python src/garage-openscad/build.py /tmp/garage-level-ends --ground-floor-north-brace
```
