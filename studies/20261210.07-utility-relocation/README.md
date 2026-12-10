# Shed and loft utility relocation

**Layout selected December 10, 2026.** [Dimensioned plan](../../plans/shed-and-loft-utilities.png) · [Accepted 3D viewer](../../viz/20261210.05-accepted-utility-layout/garage-3d.html)

## Shed

The east counter wraps onto the south wall with a 24 in. deep return. The sink faces north, at the end of the straight south approach from the shop. The 20 in. water heater envelope moves beneath the southeast corner. The server cabinet is centered above the heater with its open front facing northwest at 45° to both walls. It uses the trial 22 in. wide × 11 in. deep × 24 in. high envelope, with its bottom at 76 in. above the floor and the door omitted. The modeled envelope leaves about ⅓ in. to each inside corner wall. Check the actual rack envelope, mount, wiring access, heater replacement access, and exposure to heat or water at that location.

The shed west wall shifts 18.4 in. east as shown in the [L-shaped counter study](../20261210.06-l-shaped-shed-counter/README.md). A short return closes the gap from the existing door jamb to the wall. The south wall starts at the narrower shed corner. The sink cabinet and counter shorten to the new inside face, giving 37.6 in. of clear width beside the east counter. The slab and steel from the preceding release remain displayed, including the S1 post outside the inset wall. The structural connection and support of the shifted enclosure still require coordination.

## Loft

The electrical panel and Powerwall are placed on the east face of the stairwell partition, facing the main room. The panel is on the south end of the pair, just north of the CNC. The Powerwall is closer to the landing. Both are shown surface-mounted. The dashed rectangles show a 36 in. deep plan allowance in front of each enclosure, with the CNC gantry ending south of those rectangles. The Powerwall allowance extends 1.5 in. past the north end of the partition into the open landing area.

This is the accepted equipment layout for coordination. Confirm loft floor and backing capacity, selected panel mounting and working space, Powerwall ventilation, and manufacturer/installer approval for the wall position. The loft partition is modeled as a 2 in. envelope. Tesla calls for 32 in. of lateral wall space for Powerwall 3; at this set-out the north edge of that allowance extends into the open end of the partition. Confirm the end condition or extend the mounting surface before fixing that detail. The structural analysis linked from the accepted release is the preceding crane and frame analysis. It does not include the new loft equipment load or anchorage. [Tesla Powerwall 3 mounting clearances](https://energylibrary.tesla.com/docs/Public/EnergyStorage/Powerwall/3/InstallManual/BackupGateway/2/en-us/GUID-7E161A9E-D054-498C-AF43-A1FB06005DEA.html)

## Rebuild the drawing

```sh
MPLBACKEND=Agg python studies/20261210.07-utility-relocation/draw_utilities.py
```
