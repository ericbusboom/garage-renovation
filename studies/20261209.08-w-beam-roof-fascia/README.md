# Level W-beam fascia and transverse roof girders

[Open the framing trial in 3D](../../viz/20261209.08-w-beam-roof-fascia/garage-3d.html)

The four existing edge members, W.top, E.top, CT.top and R-W4, form a
245.5 × 197 in. rectangular ring of matching W8×24 sections. Their top
flanges all land at elevation 238.25 in. in the project's coordinate
system. The painted ring is the structural fascia. Its corners are mitered in the
model. The posts, mullions and braces stop at elevation 230.32 in.,
at the underside of the bottom flange. The previous
nonstructural fascia strip is removed and the soffit remains. The hip
framing and skin move down 2 in. with the new bearing plane.

The west and east transverse trusses each sit on a W8×24 spanning
197 in. north–south between the fascia webs. Both flanges align with
the matching ring, and the ends are shown coped at the fascia. The
truss heels sit 5¼ in. inboard of the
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
analytical model. Girder-to-fascia connections, underside bearing
offsets, and truss seats are idealized as rigid. No reductions in wide-flange unbraced
lengths are credited at the truss attachment points.

| Check | First order | Second order |
|---|---:|---:|
| E.top | 0.703 | 0.704 |
| Cross W girder | 0.060 | 0.060 |
| Cross E girder | 0.071 | 0.071 |
| Whole garage, BWI governs | 0.885 | 0.883 |
| Peak cap service vertical movement | 0.274 in. | 0.274 in. |

The 5 kip/in deck sensitivity peaks at 0.706 at E.top and 0.882 in the
full frame. The 20 kip/in first-order state gives a lowest calculated
elastic buckling multiplier of 3.06. These are member and stiffness
screens. Cope strength, welds, web bearing, flange restraint, uplift anchorage, and
the revised lower framing and foundations require separate checks.

The equal-depth girders receive about **2,802 of 7,670 lb (37%)** in
the isolated upper-roof live-load test. In the earlier W14×22 trial,
seating the truss heels on the girders raised the share from 24% to
38%. Moving the crossbar row down from mid-slope raised it as far as
45%, but overloaded the transverse truss top chords. The current
trial keeps the row at mid-slope.

Modeled steel weight for the roof and the four perimeter members is
about **3,270 lb**. Peak cap service movement is about **0.27 in.**


## Rebuild

Use the [garage OpenSCAD environment](../../src/garage-openscad/README.md).
The second-order runs use a 12-inch numerical cap mesh without
changing the physical unbraced lengths.

```sh
python studies/20261209.08-w-beam-roof-fascia/roof_fascia.py /tmp/garage-fascia --heels-on-girders --view
python studies/20261209.08-w-beam-roof-fascia/roof_fascia.py /tmp/garage-fascia --heels-on-girders --second-order --mesh 12
python studies/20261209.08-w-beam-roof-fascia/roof_fascia.py /tmp/garage-fascia-soft --heels-on-girders --second-order --mesh 12 --deck-shear 5000
```
