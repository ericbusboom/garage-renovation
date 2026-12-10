# Steel and docks for the 2,000 lb cantilever crane

**December 9, 2026 · Sizing trial**

[3D crane and docking study](../../viz/20261209.18-crane-steel-and-docks/garage-3d.html) · [Member and dock plan](../../viz/20261209.18-crane-steel-and-docks/dock-plan.svg) · [Dock receiver section](../../viz/20261209.18-crane-steel-and-docks/dock-detail.svg) · [Analysis releases](../../viz/20261209.18-crane-steel-and-docks/README.md)

## Steel to use for the trial design

| Location | Section or connection |
|---|---|
| Red 120 in boom | One **W8×24, ASTM A992**. Tie it against twist at both crossmembers. Fit the trolley to the 6.50 in bottom flange. Keep the trolley path clear of bracing and fasteners. |
| Front and rear crossmembers | Two **W10×22, ASTM A992**. Keep the rows 60 in apart. Connect the boom directly below the crossmembers and provide torsional restraint at those connections, particularly at the front crossmember where the boom bottom flange is in compression during an outboard lift. |
| Runways | Keep both accepted **W8×24s**. Add a web-backed receiver at each of the four deployed stations. Transfer the lift forces through the receivers into the runway webs and adjoining flange, with the attachments above or outside the wheel sweep. |
| Cross-truss kingposts | Keep both **HSS 1½×1½×⅛** tubes continuous through the level-rafter attachments. Connect the rafters to the tube sides and preserve the tested post end conditions. |
| Runway end connections | Give each north end a positive connection into **R-W4** for **5 kip factored added downforce**, and each south end a positive connection into **CT.top** for **1 kip factored added uplift**. Carry these in combination with the existing building forces. |

Use [AISC shape dimensions and properties](https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/) and the [AISC 360 steel specification](https://www.aisc.org/aisc/publications/current-standards/aisc-360) to finish the member and joint details.

## What to build at the four docks

- **Front:** Two fixed steel seats, each designed for **6 kip factored down**. Use positive metal-to-metal bearing with captive shims or a mechanical take-up to seat the bridge at both sides. The wheels carry the empty bridge during travel. Set the seats to pick up the lift reaction.
- **Rear:** Two positive keepers, each designed for **3 kip factored uplift**. Start the detail with **two ⅜ in Grade 50 clevis ears**, a **½ in Grade 50 moving tongue**, and a **1 in retained smooth pin in double shear**. Keep the ear bearing centers within the 1¼ in pin span used in the screening calculation. Use a travel lock or keyed bearing faces for fore-aft and side loads. The drawing uses **1 kip factored per horizontal axis per dock** as a local starting target.
- **Load transfer to the steel:** Start with paired **⅜ in Grade 50 upper-web reinforcement plates** and receiver cheeks that extend down outside the wheel path. A removable or swing-away crosspiece closes the load path when parked. Carry the receiver forces into the web with the load centered across it. Keep the **running flange and wheel lane clear**. Use all four dock contacts when lifting. A rear pad pushing into a bottom-flange overhang leaves the wheel flange carrying local reverse bending and is replaced by the web-backed keeper in this design.

At the largest local target resultant, the 1-inch pin screens at **19.6 ksi elastic bending** and **3.9 ksi average double shear**. The projected bearing stresses are **8.2 ksi** in each ear and **12.3 ksi** in the tongue. These are demand calculations. Finalize the pin material and retention, hole edge distances, plate tear-out, weld groups, bracket prying and fatigue against the installed geometry. Lay out the receiver before cutting its plates, since the existing end truck profile controls the clear sweep. Check the compression flange and torsional restraint at the boom root together with local trolley clearance.

## What the heavier run says

The analysis uses the continuous-kingpost roof and 2,000 lb net payload. The added trial weights are 100 lb of rigging, 150 lb of trolley and hoist, 240 lb of boom, about 178 lb of crossmembers and 250 lb for end trucks and other moving hardware. A **25% vertical impact allowance** is applied to the 2,250 lb tip group, and the building study uses its existing crane case factors. The analysis treats the whole 3,480 lb vertical crane case in H to screen it. Catalog weights and supplier forces replace these budgets in the finished design.

The combined vertical crane case gives **5,774 lb down on the front row** and **2,293 lb up at the rear row**, before the building load factor. With either rail taking 60% and a 1.6 load factor, the payload and equipment case reaches **5.54 kip down** per front seat and **2.20 kip up** per rear keeper. The rear rises to **2.43 kip** if the weights that counteract uplift are ignored. The 6 and 3 kip dock targets round these demands up. The crane contribution at the runway ends peaks at **3.91 kip factored down at a north end** and **0.40 kip factored up at a south end**. These are added demands at the relevant beam ends. At the bases, the largest factored crane increments are **3.86 kip down at N1**, **2.99 kip down at N2** and **0.58 kip uplift at EF@268**. Include them in the existing bearing and anchor checks.

| Screen | Demand or result |
|---|---:|
| W8×24 boom root, factored major-axis moment | 20.64 kip-ft |
| W10×22 crossmember, factored major-axis moment | 9.33 kip-ft front, 3.71 kip-ft rear |
| Peak W8×24 runway member ratio | 0.092 west, 0.088 east |
| Peak north fascia member ratio | 0.195 |
| Peak west and east continuous kingpost ratios | 0.272 west, 0.516 east |
| Peak whole-building second-order member ratio | 0.894, BWI |
| Lowest elastic buckling multiplier with 20 or 5 kip/in deck stiffness | 2.513 or 2.522, BR-N-1 governs in the existing seismic combination |

The W8×24 boom major-axis screening resistance is **78.8 kip-ft** using a 108 in assumed buckling length and Cb = 1.0, with the root restrained against twist. This is a sensitivity check, and the boom-to-crossmember connections must supply that restraint. The W10×22 crossmember screen is **97.5 kip-ft** with the compression flange restrained at the ends in either bending direction. The building cases test a centered split and 60/40 in each direction. They represent vertical equivalents on the runway axes, so the local dock horizontal load targets, bracket eccentricity, open-door wind and fabrication-dependent fatigue checks still need to be applied to the finished assembly.

## Pick this up for detailed design

The 3D study shows the selected sections, boom restraints and four dock locations. Use **Engage four docks at full extension** to show the receivers closed with the rear pins in place. Moving the carriage hides the engagement parts while the fixed upper-web reinforcement and moving tongues stay visible. The model treats the lower crosspieces and their cheeks as removable envelopes. Their open or stowed mechanism remains a design item.

Start at the interfaces between the dock receiver, the W8×24 upper webs and the end-truck crossheads. Lay out the actual truck and wheel sweep, then size the receiver attachments, shear keys and weld groups for the targets above. Resolve the pin fit and retention as part of the same model. The study geometry records the work points and force directions for that next pass.

## Rebuild

Use Python with ReportLab for the viewer generator and the garage [PyNite and OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python studies/20261209.18-crane-steel-and-docks/size_crane.py --case center
python studies/20261209.18-crane-steel-and-docks/size_crane.py --case west
python studies/20261209.18-crane-steel-and-docks/size_crane.py --case east
python studies/20261209.18-crane-steel-and-docks/draw_docks.py
python studies/20261209.18-crane-steel-and-docks/build_view.py
```
