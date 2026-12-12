# Moving the single post to B-2

[Compare both locations in 3D](../../viz/20261211.03-b2-post/garage-3d.html) · [B-1A study](../20261211.02-west-wall-post/README.md) · [Joint review](../20261211.01-joint-review/README.md)

**December 11, 2026. Price B-2 as the lower demolition option if the window jamb can stay.** The new post can be approached from the end of the wall being opened. B-1A requires access between the two windows behind the lathe. B-2 carries a higher load and may require rebuilding the end of the window opening. Compare the installed price of shoring, window and finish work, excavation, footing and steel at each location. Both use the same trial post and beams, so there is no modeled steel saving.

## Fit at the demolition line

The [ground floor outline](../20260925.03-ground-floor-outline/README.md) keeps the west wall south of W3 and removes the old wall north of it. The [accepted wall model](../../src/garage-openscad/walls.scad) ends that retained segment at Y 185 in. Moving the trial HSS4×4×¼ from J078 to J097 shifts it 57 in north along BWI. The post axis is X 3.75, Y 185 in. The bearing is at Z 106½ in, 6 in below the beam axes. The solid is clipped at floor level. Concrete embedment is schematic.

The post extends from Y 183 to 187 in. Its south 2 in enter the retained wall. The north window ends at Y 182 in, leaving **1 in to the steel**. This is geometric clearance to the modeled opening. The CAD omits the actual jamb studs, header bearing, fasteners, trim and installation tolerance. Verify those items and the existing foundation edge in the field before counting the access savings. The pocket between the windows is gone. The new post clears the lathe, the D1 cabinet and its table envelope. The remaining beams, windows, equipment, doors and crane keep their accepted geometry.

## Post reactions and BWI demand

Each row gives independent maxima over both crane positions and both upper roof deck stiffnesses, 5 and 20 kip/in. Service is dead plus the project L100 floor live load. The C2 gravity combination governs factored compression. A member demand/capacity ratio of 1.0 is the screening limit. The original beam solids overlap at both crossings, so the inherited model only serves as a reference. The second case releases bending at the four B-1A and B-2 ends framing into continuous BWI while retaining axial, shear and torsional transfer.

| Connection assumption | Single post | Service load | Factored compression | BWI demand/capacity | Post demand/capacity |
|---|---|---:|---:|---:|---:|
| Inherited continuity | B-1A | 25,959 lb | 40,342 lb | 0.603 | 0.393 |
| Inherited continuity | B-2 | 27,795 lb | 43,138 lb | 0.866 | 0.418 |
| Cross beams released | B-1A | 14,967 lb | 23,181 lb | 0.433 | 0.224 |
| Cross beams released | B-2 | 17,027 lb | 26,351 lb | 0.780 | 0.254 |

The eight B-2 runs had no project span-deflection flags. Peak absolute force imbalance was 0.14482 lb against the project 0.2 lb check. The B-1A crossing moves down as much as 0.280 in under service gravity when the post is at B-2. This is a joint displacement. The member deflection routine checks original end-to-end chords and requires a separate span check after detailing the joints.

The shear case shows up to 105.8 lb uplift at the post in C5 with the deployed crane and softer deck. Repeating that single case with the [joint review's interior-floor wind exclusion](wind-check.json) changes the minimum reaction to 1,525.2 lb compression. The gravity reaction stays unchanged. Reconcile the exterior pressure model and connection forces before relying on either wind result.

The analysis holds all three translations at floor level and allows base rotation. It releases bending at the column head and connects the bearing to the crossing with one offset. The study gives no seismic bracing credit to this post. Resolve the beam cuts, load path, head bearing and local reinforcement. The responsible structural engineer must verify the existing foundation, soil, concrete embedment, rotational restraint, uplift and construction sequence before sizing the support. [AISC Design Guide 1](https://www.aisc.org/aisc/publications/design-guides) covers embedded bases and base stiffness.

[Deployed](deployed.json) · [Stowed](stowed.json) · [Deployed shear case](deployed-shear.json) · [Stowed shear case](stowed-shear.json) · [Single wind diagnostic](wind-check.json)

## Reproduce

Use the [garage environment](../../src/garage-openscad/README.md) with manifold3d. Run these commands from this directory. The [shared generator](../20261211.02-west-wall-post/generate.py) uses the accepted assembly and the earlier study's wall and post meshes for the comparison switch. The B-2 viewer opens with one post, one bearing link and one new support. The accepted assembly stays selected.

```sh
python run.py build
python run.py deployed
python run.py stowed
python run.py deployed --shear
python run.py stowed --shear
python run.py wind-check
```
