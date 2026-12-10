# Accepted garage with the sliding-tube crane

**Selected December 10, 2026**

[Open the accepted model](garage-3d.html) · [Selected geometry](geometry.json) · [Crane study and guide details](../../studies/20261210.02-sliding-tube-crane/README.md)

The accepted crane uses two 8 ft **HSS4×4×¼** sliding legs beneath Cross W and Cross E. It includes the front hoist crosshead and the rear tie, with 42 in of slide and 36 in of nose projection past the north posts. Four parked trolley guides support the tubes. Steel keepers carry rear uplift and brass wedges take up play. The accepted roof analysis uses continuous Cross W and Cross E kingposts through the level-rafter joints.

The viewer opens with the crane **stowed**. Select **Sliding-tube crane** to show the installed arrangement fully extended with the **2,000 lb static** force arrows. The demand colors show the governing member ratio from the typical-deck second-order stowed and deployed runs.

## Whole-garage rerun

The installed crane weighs approximately **626 lb** in the model, including the trolley guides, crossheads and 150 lb hoist. It is included in dead load and seismic mass in both installed positions. The deployed case adds **2,000 lb payload**, 100 lb of rigging and a 25% vertical impact allowance on payload, rigging and hoist, giving **2,662.5 lb** in the live crane load case. This split applies the building's separate dead and crane load factors without counting the hoist twice. The reference static case applies the payload alone, at the physical nose.

| Result | Stowed with installed weight | Deployed with equipment and impact |
|---|---:|---:|
| Highest second-order member ratio across both roof deck stiffnesses | 0.902, BWI | 0.894, BWI |
| Highest second-order W8×24 runway member ratio | 0.077 | 0.074 |
| Highest second-order north fascia ratio | 0.133 | 0.186 |
| Lowest elastic buckling multiplier, 20 kip/in deck | 2.420 | 2.414 |
| Lowest elastic buckling multiplier, 5 kip/in deck | 2.429 | 2.423 |

The deployed crane applies **6,471 lb down** at the front guide row and **3,183 lb up** at the rear row before load factors. With symmetric sharing, the 1.2D + 1.6H portions of the strength combination give **5.04 kip down per front guide** and **2.53 kip up per rear guide** from the crane. Those are connection demands. The global building model uses vertical reactions at the runway axes. Local flange and HSS wall bearing, steel keepers, trolley and slide locks, welds and bolts, lateral effects and unequal sharing remain detailed-design checks.

| Case | 20 kip/in first order | 20 kip/in second order | 5 kip/in first order | 5 kip/in second order |
|---|---|---|---|---|
| Deployed equipment and impact | [Result](analysis.json) | [Result](analysis-second-order.json) | [Result](analysis-soft-deck-linear.json) | [Result](analysis-soft-deck.json) |
| Installed stowed | [Result](stowed-analysis.json) | [Result](stowed-analysis-second-order.json) | [Result](stowed-analysis-soft-deck-linear.json) | [Result](stowed-analysis-soft-deck.json) |
| 2,000 lb static at the nose | [Result](static-analysis.json) | | | |

Use the [garage PyNite and OpenSCAD environment](../../src/garage-openscad/README.md) to rebuild the release.

```sh
python src/garage-openscad/build.py /tmp/garage-accepted --accepted-crane
```
