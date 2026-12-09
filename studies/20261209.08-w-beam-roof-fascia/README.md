# Level W-beam fascia and transverse roof girders

[Open the framing trial in 3D](../../viz/20261209.08-w-beam-roof-fascia/garage-3d.html)

The four existing edge members, W.top, E.top, CT.top and R-W4, form a
245.5 × 197 in. rectangular ring of matching W8×24 sections. Their top
flanges all land at elevation 238.25 in. in the project's coordinate
system. The painted ring is the structural fascia. The previous
nonstructural fascia strip is removed and the soffit remains. The hip
framing and skin move down 2 in. with the new bearing plane.

The west and east transverse trusses each sit on a W14×22 spanning
197 in. north–south between the fascia webs. Their top flanges are
flush with the ring, and the truss heels sit 5¼ in. inboard of the
fascia centerlines on the girders. The short 48½ in. lower ridge tie
still connects the truss centers. The center ridge above it remains
a separate member. The four hip trusses still land on the perimeter
at the corners.

**Cap deck channel** was the old name for a crossbar supporting the
metal roof deck. Channel 03 ran along part of the west eave, directly
above W.top. The fascia now takes the ten eave pieces' tributary
loads. The interior crossbar row remains.

## Structural screen

The trial uses the December 7 roof structural frame, with 96 mph wind
at Exposure B and the established 20 psf roof and 100 psf loft live loads.
The newer accepted door and southeast framing remain outside this
analytical model. Girder-to-fascia connections and truss seat
offsets are idealized as rigid. No reductions in wide-flange unbraced
lengths are credited at the truss attachment points.

| Check | First order | Second order |
|---|---:|---:|
| E.top | 0.691 | 0.691 |
| Cross W girder | 0.127 | 0.127 |
| Cross E girder | 0.149 | 0.149 |
| Whole garage, BWI governs | 0.889 | 0.887 |
| Peak cap service vertical movement | 0.284 in. | 0.285 in. |

The 5 kip/in deck sensitivity peaks at 0.693 at E.top and 0.887 in the
full frame. The 20 kip/in first-order state gives a lowest calculated
elastic buckling multiplier of 2.70. These are member and stiffness
screens. Welds, web bearing, flange restraint, uplift anchorage, and
the revised lower framing and foundations require separate checks.

The girders receive about **2,934 of 7,670 lb (38%)** in the isolated upper-roof
live-load test. With the truss heels bearing directly on the fascia
the share was **24%**. Trying the existing interior crossbar row at
one-third and one-quarter of the distance from the eave to the ridge
raised the girder share to 43% and 45%, respectively, but overloaded
the transverse truss top chords. The displayed trial keeps the row at
mid-slope. The fascia and its posts still carry a substantial share
through the eaves and hip corners.

Modeled steel weight for the roof and the four perimeter members rises
from about **1,660 lb** in the previous tube-chord trial to **3,210 lb**.
Peak cap service movement drops from 0.45 in. to 0.28 in.

## Rebuild

Use the [garage OpenSCAD environment](../../src/garage-openscad/README.md).
The second-order runs use a 12-inch numerical cap mesh without
changing the physical unbraced lengths.

```sh
python studies/20261209.08-w-beam-roof-fascia/roof_fascia.py /tmp/garage-fascia --heels-on-girders --view
python studies/20261209.08-w-beam-roof-fascia/roof_fascia.py /tmp/garage-fascia --heels-on-girders --second-order --mesh 12
python studies/20261209.08-w-beam-roof-fascia/roof_fascia.py /tmp/garage-fascia-soft --heels-on-girders --second-order --mesh 12 --deck-shear 5000
```
