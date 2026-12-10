# Center-runway cantilever crane

**December 10, 2026 · Three-girder study**

[Interactive 3D model](../../viz/20261210.01-center-runway-crane/garage-3d.html) · [Force diagram](../../viz/20261210.01-center-runway-crane/center-load-diagram.svg) · [Solver files](../../viz/20261210.01-center-runway-crane/README.md) · [Two-runway comparison](../20261209.18-crane-steel-and-docks/README.md)

Cross W and Cross E stay in place as roof girders. Add **Cross Center**, a third W8×24 centered between them at x = 88.75 in. Its 197 in span runs between CT.top and R-W4 at the same elevation as the two existing girders. Its nominal steel weight is **394 lb**. The solver treats it as a separate runway with no assigned roof tributary load or attachment to the lower ridge tie at midspan.

Four tandem trolleys hang the 120 in W8×24 boom below the center rail. Two trolleys form each load group with 8 in trial spacing within a pair and 60 in between pair centers. The four center stations at full extension are **y = 194, 202, 254, and 262 in**. A separate blue trolley carries the hoist on the boom's lower flange. The viewer shows the four carriers bolted to a common boom assembly through conceptual connection plates. The choice of bolted plates, trolley axles or custom side plates remains part of the carriage design.

The retained carriage stroke is **52 in**, and the 2,000 lb arrow is at the physical steel tip, y = 312 in, 41.5 in past the north posts. The moving hoist's outer center is 6 in inboard of that tip. The illustrative front trolley envelope has **0.25 in** to the inside of the transverse fascia flange in the deployed position. The actual wheelbase, bumper and stop may require retreating the front station and reducing reach. The boom sits approximately **6 in lower** than in the bridge study.

## Load case and results

| Fully extended load | Front pair down | Rear pair up | North end to R-W4 | South end to CT.top |
|---|---:|---:|---:|---:|
| 2,000 lb static, at geometric tip | 3,800 lb | 1,800 lb | 2,455 lb down | 455 lb up |
| 2,000 lb payload plus equipment and vertical impact | 5,670 lb | 2,397 lb | 3,847 lb down | 575 lb up |

The force values are unfactored crane increments applied to the building. Each trolley is assigned half of its pair's vertical force at its exact station. The heavier sensitivity includes 250 lb of rigging, hoist and hoist trolley lumped at the tip, a 25% vertical impact allowance on the tip group, 240 lb of boom and 220 lb of moving carrier hardware at the midpoint between the pairs. The normal building loads, 96 mph Exposure B basis and existing crane combination factors are retained. The new center girder self-weight is included in building dead load.

| Whole-garage screen, continuous-kingpost roof | 2,000 lb static | Equipment and impact |
|---|---:|---:|
| Peak center W8×24 demand/capacity | 0.107 | 0.138 |
| Peak north fascia demand/capacity | 0.172 | 0.222 |
| Peak whole-building member ratio, BWI | 0.897 | 0.895 |
| Lowest buckling factor at 20 kip/in roof deck stiffness | 2.461 | 2.461 |
| Lowest buckling factor at 5 kip/in roof deck stiffness | 2.468 | 2.468 |
| Approximate isolated tip displacement, nominal deck | 0.153 in down | 0.214 in down |

Displacement includes the idealized boom bending and the movement of the four runway stations. It excludes bracket, wheel and attachment flexibility. With the accepted interior kingpost releases, the 2,000 lb case gives buckling factors of **1.141** and **0.928** at the two roof deck stiffnesses. Keep the tested continuous kingposts in the comparison. The current roof still uses the outer girders as roof-truss chords and seats. A roof with the center girder alone would require a new roof load path.

The equipment case at 20 kip/in also screens with bending released at both ends of Cross Center, while retaining torsional restraint there. That run gives **0.137** at the center beam, a **2.462** global buckling factor and crane end increments of **3,837 lb down north** and **564 lb up south**. The vertical result is insensitive to this change in the end bending assumption.

## What changes from the two-runway crane

- The two transverse bridge beams and rear docks on Cross W and Cross E drop out of the moving assembly. The 2,000 lb payload sends **1,900 lb down into each front trolley** and **900 lb up into each rear capture** with equal sharing. The equipment case raises those increments to about **2,835 lb down** and **1,199 lb up** per trolley, before the 1.6 factor used in the C2 case.
- A single narrow runway has to resist carriage roll and boom twist. A rear keeper must actually carry reverse vertical force, and the trolley/boom assembly needs a positive longitudinal lock and side restraint. The diagram shows under-flange capture envelopes for discussion. Specify a fitted captured carriage with an engineered path to the runway web for reverse and side loads. Check lower-flange local bending, wheel and keeper loading, torsion, unequal contact and the effect of an eccentric suspended load before assigning a working load. [ASME B30.17](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails)
- The north connection now takes the entire center-runway reaction at one spot near the middle of the fascia. With equipment and the existing 1.6 factor the rigid-joint vertical-only screen implies **6.16 kip added down at R-W4** and **0.92 kip added up at CT.top**. Combine these with building actions and include moments or torsion required by the eventual connections. The ratio of 0.138 screens the W8×24 member in the building model. It does not check the local wheel or attachment areas.

## Rebuild

Use the established PyNite and OpenSCAD garage environment, Matplotlib for the drawing and ReportLab for the earlier viewer geometry helpers.

```sh
python studies/20261210.01-center-runway-crane/run_center.py --case static
python studies/20261210.01-center-runway-crane/run_center.py --case equipment
python studies/20261210.01-center-runway-crane/run_center.py --case accepted-roof --only first-order soft-first-order
python studies/20261210.01-center-runway-crane/run_center.py --case pinned-equipment --only first-order second-order
python studies/20261210.01-center-runway-crane/build_view.py
python studies/20261210.01-center-runway-crane/draw_loads.py
```
