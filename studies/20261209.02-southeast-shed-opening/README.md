# Southeast shed wall opening

December 9, 2026 · Ground-floor layout and framing concept.

[Follow-up plan with the 40-inch door and utility layout](../20261209.03-southeast-utility-layout/README.md)

[Top-down comparison image](../../viz/20261209.02-southeast-shed-opening/southeast-shed-plan.png) ·
[Visualization release](../../viz/20261209.02-southeast-shed-opening/README.md)

The study looks at the garage’s southeast corner. The shared wall is the
accepted model’s retained south wall (SL2), with LC on the garage face and
the shed rack and electrical panel on the shed face. The south entry door
sits just west of LC. The Powerwall mounts to the east shed wall, and the
water heater sits on the shed floor.

## Opening and framing

| Option | Wall removed at plan level | Configuration |
| --- | --- | --- |
| A · Shed width | 74 in., from the S1 alignment to the inside face of the east wall | Keeps the wall between the door and the proposed post. |
| B · To the door | 100 in., from the door’s east jamb to the inside face of the east wall | Removes 26 in. more wall and retains the door jamb. The proposed post interrupts the opening. |

Dimensions describe the wall cut. Finished clear widths depend on posts,
jambs, and finishes. The door is shown in its modeled closed position.

Both trials retain B-S, the existing east–west beam above the partition.
The new beam is shown running north from structural post S1 at the shed’s
outer edge to a new vertical post on the B-S line. The proposed centerline
is 65.5 in. long in plan. In model coordinates, the endpoints are
(169.5, −63) and (169.5, 2.5). The new post symbol is illustrative.
The accepted frame also carries B-SO along the outer shed edge and BE
along the east edge. The study plots framing locations only. Member
sizes, elevations and connections for new steel, post bearing, existing
wall loads and lateral resistance, and temporary support remain open.

## Laundry cabinet discussion

LC measures 58 × 30 in. in the model. Its current footprint is ghosted in
both options. The rack and electrical panel also need new mounting
locations. The plan retains the Powerwall and water heater where modeled.

- **West of the south entry door.** Put LC on the same wall on the other
  side of the door. The cabinet would occupy the easternmost 58 in. of
  the modeled south-wall bench. Check the door swing and appliance access.
- **Rotate LC along the east wall.** This preserves the bench and moves
  LC away from the shared wall. The cabinet run has only 51.5 in. between
  the inside south wall line and the start of GF-C1, so fitting LC requires
  rearranging the adjacent east-wall cabinets. Check access and the
  laundry connections once a position is selected.

## Rebuild

Run `MPLBACKEND=Agg python3 studies/20261209.02-southeast-shed-opening/draw_plan.py`
with Matplotlib installed. The plan uses the accepted release’s
[frame geometry](../../viz/20261207.09-accepted-decked-garage/geometry.json),
the modeled [cabinet and equipment footprints](../../src/garage-openscad/layout.scad),
the [wall schedule](../../src/garage-openscad/walls.scad), and the
[south entry opening record](../../data/model/parameters.json).
