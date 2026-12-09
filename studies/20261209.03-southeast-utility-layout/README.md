# Southeast shed utility layout and 40-inch entry

December 9, 2026 · Revision to [option B](../20261209.02-southeast-shed-opening/README.md)
using Eric's cyan laundry and red sink/bench markup.

[Same-scale top-down comparison](../../viz/20261209.03-southeast-utility-layout/southeast-utility-plan.png)

## Entry and framing

- Hold the west jamb at X=111.5 in., beside the south-wall bench, and
  extend the modeled opening to X=151.5 in. The east jamb moves 8 in.
  east and the opening center moves 4 in. east. The study assumes a west
  hinge and an inward swing. Confirm actual slab, frame and clear-opening
  dimensions when selecting the door.
- Remove the full shared wall between the door and the east wall. Keep
  B-S over the entry and the open connection between garage and shed.
  Replace the previous east jamb with the post at the new east jamb.
- With the illustrative 5-in. wall and post envelope, move the shed's
  west wall, S1, the new overhead beam, and the new post together from
  X=169.5 to X=154.0 in. The 15.5-in. westward shift adds about 7 sq. ft.
  to the shed on the B-S and B-SO centerlines. Extend the shed pad and
  south wall to match. The overhead beam still runs 65.5 in. in plan
  between S1 at B-SO and the new post at B-S. Member sizes, support and
  foundation, and the changed connections and lateral load path require
  engineering.

## Utility placement

| Item | Location in the plan |
| --- | --- |
| LC laundry cabinet | Turn the 58 × 30 in. cabinet to face west along the east wall, just south of GF-C1. Its south end extends through the former shared wall line. The modeled gap to GF-C1 is 2 in. |
| Sink and bench | Use the red zone along the east wall. Place the sink at its south end against the wall at B-SO. |
| Water heater | Tuck the modeled 20-in.-diameter unit below the bench north of the sink, with a removable front and room for connections to be coordinated. |
| Shed electrical panel | Try the inside face of the new west wall near the garage opening. |
| Powerwall | Try the inside face of the same new wall, south of the panel, to free the sink and bench run. The modeled gap from its front to the bench is 48.4 in. |
| Shed rack | Try the B-SO wall between the Powerwall and sink, with access from the shed aisle. |

The panel, Powerwall and rack positions are layout candidates. Verify
mounting and equipment working space together, including the rack
projection, the laundry and heater service space, site-specific electrical
requirements, and the Powerwall's location requirements.
[Tesla Powerwall 3 clearance requirements](https://energylibrary.tesla.com/docs/Public/EnergyStorage/Powerwall/3/InstallManual/BackupGateway/2/en-us/GUID-7E161A9E-D054-498C-AF43-A1FB06005DEA.html)

## Rebuild

Run `MPLBACKEND=Agg python3 studies/20261209.03-southeast-utility-layout/draw_plan.py`
with Matplotlib installed. The drawing uses the [accepted frame geometry](../../viz/20261207.09-accepted-decked-garage/geometry.json),
[south entry opening](../../data/model/parameters.json), and
[accepted layout envelopes](../../src/garage-openscad/layout.scad).
