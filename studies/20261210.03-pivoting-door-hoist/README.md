# Pivoting loft door with separate frame and payload hoists

**December 10, 2026 · Concept and whole-garage screen**

[Interactive swing model](../../viz/20261210.03-pivoting-door-hoist/garage-3d.html) · [Three-position drawing](../../viz/20261210.03-pivoting-door-hoist/frame-sequence.svg) · [Kinematic and solver files](../../viz/20261210.03-pivoting-door-hoist/README.md)

## Mechanism

- A U-shaped frame pivots at **the upper loading door's loft sill**, with brackets at N1 and N-M. The 96 in pivot-to-crown length and 75 in leg-center spacing are trial dimensions. With 4 in tube envelopes the outer width is 79 in in the modeled 83 in opening. The pivots are at y = 265 in and z = 120 in. The crown reaches y = 310.07 in at 28 degrees out, about **39.6 in past the north posts**. At 28 degrees in, it reaches y = 219.93 in, about **48 in inside the north wall work line**.
- The **payload hoist** stays at the center of the crown and its line remains vertical as the frame swings. Lift the payload clear of the loft threshold before transferring it through the door. The diagrams and viewer use an illustrative load outline. Check the actual machine and rigging envelopes over the entire swing.
- The proposed **frame-control winch** is illustrated at CT.top. Its cable reaches a grooved sheave just below R-W4, centered above the pivot axis. The working line between sheave and crown shortens from 49.4 in to 9.0 in at upright and lengthens to 49.4 in inboard. The existing upper door is shown open for transfer.
- **The upper line alone cannot steer the frame through upright.** At this position it passes through the pivot axis and has zero moment arm. Winding in pulls toward upright on either side. Winding out lets gravity tip the frame toward whichever side it is already on. A real sheave offset shifts the zero-leverage angle, and a suspended load makes an uncontrolled handoff unsuitable. Use one reversible, load-holding push/pull drive with a nonzero lever arm through the transfer, or add an independent controlled sweep line that can pull the crown across center and hold it while the upper line is paid out. Use positive parking restraints at the endpoints. The proposed drive is a design change and needs its own force model.
- Specify a **grooved, guarded sheave sized to the actual wire rope**, and load-holding controls for both motions. The sheave stays under substantial load on the inboard swing because both rope legs pull toward the garage. [Wire Rope Works sheave and rope guidance](https://www.wireropeworks.com/pdf/MN_TB_02.pdf) · [ASME B30.7 winches](https://www.asme.org/codes-standards/find-codes-standards/winches) · [ASME B30.16 hoists](https://www.asme.org/codes-standards/find-codes-standards/b30-16-overhead-underhung-stationary-hoists)

## Endpoint reactions

| Symmetric 28-degree endpoint | 2,000 lb static only | Equipment and impact screen |
|---|---:|---:|
| Frame-control line tension | 0.94 kip | 1.40 kip |
| Sheave resultant, outside | 0.35 kip | 0.52 kip |
| Sheave resultant, inside | 1.83 kip | 2.72 kip |
| Each hinge resultant, equally shared | 0.91 kip | 1.40 kip |
| Gravity torque about the pivot, either direction | 7.51 kip-ft | 11.18 kip-ft |

The unamplified case is a 2,000 lb vertical load at the crown. The equipment screen adds 250 lb of hoist and rigging, 25% vertical impact on that load group and about 255 lb of trial frame self-weight. The table gives unfactored magnitudes. At the inboard endpoint, the equipment case puts approximately **2.68 kip south and 0.51 kip down** at the sheave. The existing garage combination that uses 1.6H scales its resultant to **4.36 kip**, before combining with other building actions. The loft brackets transmit load to B-N/N1 and B-N/N-M. The same frame control produces opposite horizontal hinge reactions as the frame crosses upright.

## Garage frame

The whole-garage runs apply the endpoint reactions at the two loft joints, CT.top and R-W4, including the couples from bracket offsets. They use the previously studied continuous kingposts and two deck stiffnesses.

| Loaded equipment endpoint | Max member ratio, 20 kip/in second order | Max member ratio, 5 kip/in second order |
|---|---:|---:|
| Outside | 0.862 at BWI | 0.862 at BWI |
| Inside | 0.940 at BWI | **1.077 at BR-N-2** |

The **inboard swing exceeds the upper north brace screen** with the softer deck model. BR-N-2 gives 1.076523 with the 12 in roof-element mesh, 1.076522 with 8 in and 1.076519 with 6 in. Elastic buckling factors remain above 2.51 under both endpoint loadings, so the brace result is the governing second-order member check. Start the revised lateral load path at the sheave mount, the runway top connections and the loft hinge joints, then recheck BR-N-2 with the selected actuator scheme.

The moving frame, sheave, crown, leg welds and hinge assemblies are represented by geometry and reaction demands. Their capacities, and those of the final control mechanism, remain to be checked.

## Rebuild

The solver uses the garage PyNite and OpenSCAD environment. The SVG uses Matplotlib. The 3D generator imports mesh helpers from the earlier ReportLab study.

```sh
python studies/20261210.03-pivoting-door-hoist/kinematics.py
python studies/20261210.03-pivoting-door-hoist/run_frame.py --side outside
python studies/20261210.03-pivoting-door-hoist/run_frame.py --side inside
python studies/20261210.03-pivoting-door-hoist/run_frame.py --side inside --refine-soft-second 8
python studies/20261210.03-pivoting-door-hoist/run_frame.py --side inside --refine-soft-second 6
python studies/20261210.03-pivoting-door-hoist/build_view.py
python studies/20261210.03-pivoting-door-hoist/draw_sequence.py
```
