# Accepted garage with BR-N-2 at the second floor

[Open the garage in 3D](garage-3d.html). Choose **Frame** and **North** to see the brace in the upper W4–N1 bay. BR-N-2 is 112.5 in. higher, with the same section, length and slope. BR-N-1 stays at the ground floor.

The [brace study](../../studies/20261209.13-upper-north-brace/README.md) documents the new work points and compares the preliminary 96 mph Exposure B results with the [previous release](../20261209.10-level-end-rafters/garage-3d.html). The softer-deck elastic buckling multiplier is 0.864 and the roof stability finding remains open. The new brace connections require design.

[Geometry](geometry.json) · [First-order analysis](analysis.json) · [Second-order analysis](analysis-second-order.json) · [Softer-deck buckling analysis](analysis-soft-deck-linear.json) · [Softer-deck second-order analysis](analysis-soft-deck.json)

Rebuild using the [garage OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python src/garage-openscad/build.py /tmp/garage-upper-north-brace
```
