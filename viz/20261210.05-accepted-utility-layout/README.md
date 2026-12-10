# Accepted garage with updated shed and loft utilities

**Selected December 10, 2026.**

[Open the accepted 3D viewer](garage-3d.html) · [Dimensioned plan](../../plans/shed-and-loft-utilities.png) · [Layout and installation coordination](../../studies/20261210.07-utility-relocation/README.md)

Choose **Southeast shed** for the west wall shifted 18.4 in. east, the short return at the existing door jamb, and the L-shaped counter, south-facing approach to the sink, and southeast water heater with the diagonal server cabinet above. Choose **Loft utilities** for the main-room face of the stairwell partition, with the panel south of the Powerwall. The server cabinet is a tentative equipment envelope with an open front.

The frame, shed pad, exterior doors, and 36 in. sliding-tube crane carry through from the [preceding accepted release](../20261210.04-accepted-sliding-tube-crane/README.md). Its [structural analysis](../20261210.04-accepted-sliding-tube-crane/analysis.json) is the basis for the member colors. The new shed wall is an enclosure layout. Its support and connections, plus loft equipment loads and anchorage, remain open.

Use the [OpenSCAD build environment](../../src/garage-openscad/README.md) to regenerate the viewer and geometry.

```sh
python src/garage-openscad/accepted_utilities.py /tmp/garage-accepted-utilities
```
