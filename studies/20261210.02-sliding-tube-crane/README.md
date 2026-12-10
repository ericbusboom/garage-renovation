# Sliding square-tube crane on two runways

**December 10, 2026 · 36 and 48 in reach study**

The 36 in configuration was selected. See the [accepted model and installed load rerun](../../viz/20261210.04-accepted-sliding-tube-crane/README.md).

[Open the 36 in 3D study](../../viz/20261210.02-sliding-tube-crane/garage-3d.html) · [Both reaches and stowed position](../../viz/20261210.02-sliding-tube-crane/tube-layout.svg) · [Solver files](../../viz/20261210.02-sliding-tube-crane/README.md)

Cross W and Cross E remain the two W8×24 runways. Four beam trolleys support the sliding guides, two under each runway. The trolleys are parked in the operating position while the two **96 in HSS4×4×¼ tubes** slide north–south through their guides. A front HSS crosshead joins the legs, with a fixed centered hoist near the nose. The optional rear crosshead closes the U into a rectangle and can help control racking. In this layout both crossheads stay outside their respective guides along the modeled stroke. The equipment case includes both crossheads. The solver treats the lift as centered, with equal force on the two tracks.

The guide concept shows a welded side on the fabricated guide body and a removable bolt-on steel keeper. The receiver and hanger geometry are envelopes. Any modification to a commercial trolley body or frame needs its load path checked for the combined arrangement. At the rear, **use the brass wedge to take up play**, and use positive steel capture to transfer uplift into the runway. Use a positive longitudinal lock for the beam trolleys and a separate stop or lock for the sliding frame, so both are held during a lift. The closed guide, keeper, bolt group and local bearing into the rail remain detail work. [ASME B30.17 for underhung hoists and crane runways](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails)

## Why the guides moved

The roof girders run from y = 71 to y = 268 in, with the midpoint at y = 169.5 in. A front guide at y = 179.5 in and a rear guide at y = 81 in, as an illustration of just ahead of center and near the south end, are already **98.5 in apart**. A 96 in tube could not span those stations. Even with the rear station moved forward, a nose 36 in beyond the posts would have to sit **127 in beyond that original front station**.

This trial puts the front guide at y = 258 in, near the opening, and leaves 6 in of tube behind the rear guide at full extension. Both variants retract to y = 264.5 in at the nose for the modeled closed door. The nominal hoist attachment is 2 in behind the outer edge of the front crosshead, so 36 and 48 in of nose projection correspond to about 34 and 46 in of hook reach. The lift is applied at the outer nose for comparison with the previous study and for a conservative longitudinal lever arm.

| Setup | Rear guide | Guide spacing | Slide stroke | Nose ahead of front guide |
|---|---:|---:|---:|---:|
| 36 in nose projection | y = 216.5 in | 41.5 in | 42 in | 48.5 in |
| 48 in nose projection | y = 228.5 in | 29.5 in | 54 in | 60.5 in |

## Whole-garage and tube checks

| Load or result | 36 in | 48 in |
|---|---:|---:|
| 2,000 lb static nose load, total front row down | 4,337 lb | 6,102 lb |
| 2,000 lb static nose load, total rear row up | 2,337 lb | 4,102 lb |
| Equipment case with the existing 1.6 crane factor, per front guide down | 5.18 kip | 7.26 kip |
| Equipment case with the existing 1.6 crane factor, per rear guide up | 2.55 kip | 4.63 kip |
| HSS4×4×¼ leg first-yield bending ratio, equipment case | 0.64 | 0.81 |
| Calculated isolated nose drop, equipment case | 0.51 in | 0.78 in |
| Peak existing runway member ratio, equipment case | 0.076 | 0.091 |
| Peak north fascia member ratio, equipment case | 0.190 | 0.196 |
| Lowest elastic buckling factor, continuous kingposts | 2.513 | 2.513 |

The building model uses the accepted frame with continuous roof kingposts from the crane trial. It applies the four vertical guide forces at their exact y stations and checks whole-building equilibrium. The equipment case includes 250 lb of hoist and rigging at the nose, 25% impact on the nose load group, approximately 183 lb of tube legs, 46 lb for each crosshead and a trial allowance of 200 lb for trolleys and guides. The elastic nose drop includes tube bending, simple-span front crosshead bending and calculated runway motion. Load sharing, lateral motion, trolley wheels, keeper and guide stresses, HSS wall bearing, welds and local runway flange bending are outside these member checks. The tube section properties use the garage's rounded-corner HSS model and 50 ksi trial steel. [AISC HSS section data](https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/)

**Carry the 36 in version forward first.** For 48 in projection, a **108 in** leg geometrically restores the 41.5 in guide spacing while keeping the same front guide and 6 in heel. That longer-tube option would need its own weight, travel and strength check.

## Rebuild

Use the garage PyNite and OpenSCAD environment for the solver and Matplotlib for the diagrams. The viewer imports geometry helpers from the earlier study, which uses ReportLab.

```sh
python studies/20261210.02-sliding-tube-crane/run_tubes.py --reach 36 --only first-order second-order
python studies/20261210.02-sliding-tube-crane/run_tubes.py --reach 48 --only first-order second-order
python studies/20261210.02-sliding-tube-crane/run_tubes.py --reach 36 --equipment
python studies/20261210.02-sliding-tube-crane/run_tubes.py --reach 48 --equipment
python studies/20261210.02-sliding-tube-crane/build_view.py
python studies/20261210.02-sliding-tube-crane/draw_layout.py
```
