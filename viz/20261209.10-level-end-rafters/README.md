# Accepted garage with level end rafters

[Open the accepted garage in 3D](garage-3d.html). Choose **Frame** to see
the W8×24 fascia and transverse girders, the short lower ridge tie,
and the two level end rafters. **Southeast shed** and **Open south door**
show the selected entry and equipment layout.

The west and east end rafters run horizontally along the ridge line in
plan, 18 in. below the center ridge. The roof skin retains its hip
contour. Short posts carry the existing deck crossbars to the end
rafters. The aligned north doors, S3 location, and relocated southeast
framing carry forward from the previous assembly.

## Whole-garage PyNite screen

At **96 mph, Exposure B**, BWI governs the first-order member screen
at **0.897**. In the 20 kip/in deck second-order screen, the west
and east end rafters reach **0.36 and 0.49** of modeled member capacity.
The 20 kip/in first-order elastic buckling multiplier is **1.12**.
With the softer 5 kip/in deck, it drops to **0.92** under the gravity
combination with roof and loft live loads. That remains an open
stability finding for the selected geometry. The roof deck and its
attachment, the connections, and the foundations require verification.

[Geometry](geometry.json) · [First-order analysis](analysis.json) ·
[Second-order analysis](analysis-second-order.json) ·
[Softer-deck buckling analysis](analysis-soft-deck-linear.json) ·
[Softer-deck second-order analysis](analysis-soft-deck.json) ·
[End-rafter study](../../studies/20261209.10-level-end-rafters/README.md) ·
[Previous sloped-rafter assembly](../20261209.09-accepted-w8-roof/garage-3d.html)

Rebuild using the [garage OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python src/garage-openscad/build.py /tmp/garage-ground-floor-north-brace --ground-floor-north-brace
```
