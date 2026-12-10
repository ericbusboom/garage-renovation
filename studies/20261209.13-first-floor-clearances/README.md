# First-floor clearances

December 9, 2026 · Field coordination from the accepted model.

![Dimensioned first-floor plan and southeast shed detail](first-floor-clearances.png)

| Location | Modeled face-to-face clearance |
| --- | --- |
| Washer/dryer at the shed jamb | 56 in. from cabinet face to jamb. The rest of the appliance frontage north of the jamb opens directly into the shop. |
| Sink | 51 in. from counter edge to the electrical panel opposite the basin, or 56 in. to the bare wall. |
| Counter north of the sink | 48.4 in. to the Powerwall. The overhead rack projects farther and leaves 42 in. in plan at and above its underside, 76 in. above the floor. |
| Metal bench, south | 72 in. from the bench to the north face of the shed hinge post. At the same X coordinate, the previous south-wall laundry cabinet left 42 in. Relocating it gained 30 in. there. |
| Metal bench, east | 36 in. to the east cabinets. |
| Metal bench, north | 43.5 in. to the saw. |
| Metal bench, west | The wood bench meets the metal bench. |

The dimensions come from the [accepted model geometry](../../viz/20261209.10-level-end-rafters/geometry.json)
and [OpenSCAD layout](../../src/garage-openscad/layout.scad). The layout
file supplies the previous laundry position for the comparison. Actual
appliance-door swings, handles, and equipment service clearances require
selected-product dimensions.

Regenerate the image with Matplotlib installed.

```sh
MPLBACKEND=Agg python studies/20261209.13-first-floor-clearances/draw_plan.py
```
