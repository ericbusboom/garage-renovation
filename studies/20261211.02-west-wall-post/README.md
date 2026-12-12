# West wall post at B-1A and BWI

On December 11, 2026 Eric requested a single post between the two existing west windows, embedded in concrete below grade. The [full garage study](../../viz/20261211.02-west-wall-post/garage-3d.html) starts with the post in pink. Choose **Window bay** to look west from the shop or **Post head** to look up at the crossing. The [accepted assembly](../../viz/20261210.05-accepted-utility-layout/garage-3d.html) remains available separately.

The study adds one hollow steel post at J078. The beam axes meet at X 3.75, Y 128, Z 112.5 inches. The post occupies a pocket in the 7½ inch wall from the floor to the flange underside at Z 106½. Its axis is 26½ and 25¼ inches from the respective window openings. The trial HSS4×4×¼ leaves 1¾ inches on each side within the modeled wall thickness. The pocket models displacement of the wall material only. Survey framing, utilities and construction access behind the lathe before planning work. Both original beam shapes and window openings are unchanged.

The elevation shows the intended concrete embedment schematically. The 3D solid stops at floor level. Below-floor length, section selection, reinforcement, foundation size, soil response, corrosion protection, construction sequence and connection details require engineering. No lateral bracing credit is assigned. The existing slab and wall have no assumed capacity for this load.

## Why the head detail matters

The four second-order L100 runs use the inherited stowed and deployed crane cases and both 5 and 20 kip/in upper roof deck stiffnesses. The base holds translation at floor level with free rotation. A bending release at the top of the post and a single 6 inch offset link connect the bearing to the beam axes. This isolates the new support without assuming a fixed embedment. Post self-weight includes only the modeled above-floor portion. Values below are maxima over the four runs in each set.

| Analytical assumption | Dead plus floor live reaction | Peak factored compression | Largest force residual |
|---|---:|---:|---:|
| Add only the post to the inherited beam model | 25,959 lb | 40,342 lb | 0.1531 lb |
| Separate sensitivity with cross beams released for bending on both sides of BWI at J078 and J097 | 14,967 lb | 23,181 lb | 0.1487 lb |

The [joint review](../20261211.01-joint-review/README.md) explains why both original beams cannot physically run through each crossing. The change in post reaction depends on where bending can transfer. Neither result sizes the footing. The sensitivity keeps axial force, shear and torsional continuity and changes no CAD geometry. Resolve the continuous member, beam end connections, bearing and local flange or web reinforcement. Reconcile loads, stiffness, stability and soil conditions with the responsible structural engineer before sizing the base. [AISC Design Guide 1](https://www.aisc.org/aisc/publications/design-guides) covers embedded column bases and their stiffness.

[Deployed](deployed.json) · [Stowed](stowed.json) · [Deployed sensitivity](deployed-shear.json) · [Stowed sensitivity](stowed-shear.json)

## Rebuild

Use the [garage build environment](../../src/garage-openscad/README.md) and manifold3d. From this directory run the following commands. The generator checks the quantized hollow post, bearing, pocket, glazing and equipment against the actual display meshes. The solver rebuilds the inherited crane frame and checks the absolute force residual against 0.2 lb. Original analysis colors are removed from the study viewer.

```sh
python generate.py
python solve.py deployed
python solve.py stowed
python solve.py deployed --shear
python solve.py stowed --shear
```
