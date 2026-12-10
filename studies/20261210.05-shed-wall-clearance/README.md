# Shed west wall and utility clearances

December 10, 2026 · Layout study based on the [accepted first-floor geometry](../../viz/20261210.04-accepted-sliding-tube-crane/geometry.json).

![Current shed and two eastward west-wall shifts, with south-wall brace elevations](shed-wall-clearances.png)

| West wall set-out | Wall face to counter | Powerwall face to counter | Shed pad area lost | Inside shed strip lost |
| --- | ---: | ---: | ---: | ---: |
| Current | 56 in. | 48.4 in. | — | — |
| 36 in. east, Powerwall inset 6 in. | 20 in. | 18.4 in. | 15.75 sq ft | 14.50 sq ft |
| 18.4 in. east, Powerwall inset 6 in. | 37.6 in. | 36 in. | 8.05 sq ft | 7.41 sq ft |
| 12.4 in. east, Powerwall surface-mounted | 43.6 in. | 36 in. | 5.43 sq ft | 4.99 sq ft |

The S1 and E-S2 post centers are 63 in. south of the existing garage wall’s outside face at y=0. Both wall-shift trials keep that north–south dimension. The shed pad runs to the post centerline in the model.

The pad area uses the 63 in. run from the south frame line to y=0. The inside strip uses the 58 in. run from the south inside face to y=0. The existing pad can stay in place. The plans keep the door, counter, sink, laundry, and Powerwall north–south station in place. The Powerwall follows the relocated west wall east. The proposed short return from the original jamb closes the gap at the entrance, with the hinge post retained to preserve the door opening. Moving the shed wall line requires coordination of the south corner column, shed west beam and supports, the wall return, the south braces and the foundation.

## Wall and utility coordination

- Use plywood sheathing and stucco outside as the wall assembly concept. The two trial plans show the west bay open on the inside. An 11 in. rack projecting 5 in. requires 6 in. of usable recess depth. The modeled wall envelope is 5 in., so the proposed pocket needs a revised section that accommodates the sheathing, framing, equipment attachments and bracing. At the old rack elevation, its front would be 15 in. from the counter in the 36 in. shift, or 32.6 in. in the 36 in. aisle option.
- Keep the Powerwall at its current height and north–south station. The trial recess places the modeled 7.6 in. deep unit 6 in. back, leaving 1.6 in. projecting. Confirm that the pocket, mounting, airflow, required access and rack placement work with the selected unit. Tesla specifies unobstructed rear and lower-front vents, access and working space, and clearance around and above Powerwall 3. [Tesla installation clearances](https://energylibrary.tesla.com/docs/Public/EnergyStorage/Powerwall/3/InstallManual/BackupGateway/2/en-us/GUID-7E161A9E-D054-498C-AF43-A1FB06005DEA.html)
- Set the panel face flush with the south inside face. The trial box uses the model's 16 × 30 × 5 in. envelope, with its left edge 2 in. from the new west inside face and its bottom 45 in. above the floor. The south elevation carries the modeled X-brace end heights to the relocated post line. The 36 in. shift intersects BR-S-2 at that panel position. The 18.4 in. shift clears the brace projection at the same set-out. Check brace connections, panel box depth and working space against the sink counter before fixing the mounting location.

Regenerate the plan with Matplotlib.

```sh
MPLBACKEND=Agg python studies/20261210.05-shed-wall-clearance/draw_plan.py
```
