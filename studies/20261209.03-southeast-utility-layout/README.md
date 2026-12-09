# Southeast shed utility layout and 40-inch entry

December 9, 2026 · Revision to [option B](../20261209.02-southeast-shed-opening/README.md)
using Eric's cyan laundry and red sink/bench markup. The current
revision adds the outward swing and west-wall equipment elevation.

[Accepted drawing](../../plans/southeast-entry-utility.png) · [Study plan and west-wall elevation](../../viz/20261209.03-southeast-utility-layout/southeast-utility-plan.png)

## Entry and framing

- Hold the west jamb at X=111.5 in., beside the south-wall bench, and
  extend the modeled opening to X=151.5 in. The east jamb moves 8 in.
  east and the opening center moves 4 in. east. Hinge the door on the new east jamb
  post and swing the leaf outward to the south. Confirm actual slab,
  frame and clear-opening dimensions and the exterior landing geometry
  when selecting the door.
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
| Shed electrical panel | On the inside face of the west wall near S1. Target the operating controls at 4–6 ft above the shed floor. The 30-in. enclosure is shown centered at 60 in. |
| Powerwall | Mount low on the same wall, toward the new hinge post. The concept elevation places the enclosure bottom at 4 in. above the floor. |
| Shed rack | Center the rack directly above the Powerwall. The concept elevation places its bottom at 76 in. above the floor, leaving 28.5 in. above the modeled Powerwall envelope. |

Confirm actual breaker-handle heights, access, equipment working space,
and mounting details with the selected equipment. Have the installer
review the overhead rack location against Tesla's clearance and
falling-object requirements.
[Tesla Powerwall 3 clearance requirements](https://energylibrary.tesla.com/docs/Public/EnergyStorage/Powerwall/3/InstallManual/BackupGateway/2/en-us/GUID-7E161A9E-D054-498C-AF43-A1FB06005DEA.html)

## Rebuild

Run `MPLBACKEND=Agg python3 studies/20261209.03-southeast-utility-layout/draw_plan.py`
with Matplotlib installed. The drawing uses the [accepted frame geometry](../../viz/20261207.09-accepted-decked-garage/geometry.json),
[south entry opening](../../data/model/parameters.json), and
[accepted layout envelopes](../../src/garage-openscad/layout.scad).
