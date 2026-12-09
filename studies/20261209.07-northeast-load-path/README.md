# Variant 04 northeast load path

[Open the updated 3D model](../../viz/20261209.07-northeast-load-path/garage-3d.html). The viewer marks the reinforced BE.upper rail, the loft collector, N2 and the W3 pin.

## Selected refinement

- Replace the full W6×8.5 **BE.upper** rail with an ASTM A500 **HSS 6×4×⅜**, six inches deep. Preserve the top elevations and move the beam axis down 0.085 in. The east face moves 0.03 in. and all 12 lean-to rafter cuts and eccentric links follow the new face. The 83 in. E.W3–N2 piece retains the moment connections of 04. The field piece on the south side of E.W3 retains its bending release at that interface. [Atlas Tube rectangular HSS properties](https://www.atlastube.com/wp-content/uploads/2018/04/A500-Rectangle-Current.pdf#page=6)
- Add one **HSS 4×4×¼** collector at the loft, X = 211.5 in., from **E.W3 at B-2** to **N2 at B-N**, Y = 185 to 268 in. Its ends release bending and transfer axial force. The floor-level B-2 and B-N lines carry transverse transfer into the rest of the frame. E.W3 lands on B-2, so its vertical reaction travels through the floor framing. The N2 and E-N2 steel continue down to their modeled bases. No brace crosses the upper northeast bay or the aligned north door openings.
- Carry forward the south **BW** pin at **W3**. The first-order released end has effectively zero moment and sees peak axial and vertical shear of 6.50 and 6.06 kip in separate envelope cases. The BW piece north of W3 retains its moment connection. The accepted model remains a separate release.

## What passes

Existing model basis includes 96 mph Exposure B, the inherited gravity and seismic cases, 20 kip/in roof diaphragm, pinned bases and idealized moment connections. Ratios are demand divided by screened capacity. The first-order and P–Delta reaction balances close within 0.10 and 0.46 lb per axis, respectively. The existing span-deflection screen returns no flags for this trial. Wind displacements are comparative service results.

| Screen | Original 04 first order | Updated first order | Updated P–Delta |
|---|---:|---:|---:|
| BE.upper | 1.76 | 0.61 | 0.61 |
| E.W3 | 0.76 | 0.81 | 0.81 |
| N2 | 0.60 | 0.66 | 0.66 |
| B-2 | 0.75 | 0.74 | 0.74 |
| New loft collector |  | 0.01 | 0.01 |
| Worst member outside the decked cap | 1.76 | 0.94 | 0.91 |
| Worst decked-cap member | 3.76 | **3.72** | **22.30** |
| Peak loft wind movement, in. | 0.604 | 0.592 | 0.591 |
| Peak roof high-point wind movement, in. | 0.278 | 0.281 | 0.284 |

The tube alone brings BE.upper below 1.0 and accounts for nearly all of the change in local wind stiffness. The collector gives a discrete tie that reached 1.50 kip axial across the modeled load cases. The isolated northeast region still has a north–south sidesway mechanism with the collector installed. In a completed-frame unit-load check at the top of E.W3, the two northeast bases take only about 2% of the east probe and 5% of the north probe in the applied direction. The surrounding framing provides most of the resistance in these probes. Keep the transverse transfer into B-2/B-N and the temporary restraint in the erection plan. [OSHA steel assembly guidance](https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.754)

## What needs engineering

The 83 in. BE.upper return brings about **26 kip-ft bending and 8 kip shear** to its more heavily loaded knee, as separate envelopes. The E.W3–B-2 joint needs to carry roughly **9.7 kip axial force** from the post at the loft and its attached moment and torsion. The new HSS beam-to-HSS post moment joints need a positive force path through the post walls. Check local yielding, punching, distortion, connection rotation and weld access, and develop a stiffened or diaphragm connection where required. Verify the receiving B-2/B-N transfer details and foundation reactions, including about 8.16 kip maximum uplift at W4 in the first-order model. [Steel Tube Institute guidance on HSS moment joints](https://steeltubeinstitute.org/resources/wide-flange-beam-hss-column-moment-connections/)

The northeast and retained-frame **members** meet the preliminary screen. The complete structure does not pass because the trial hip cap still exceeds capacity and exhibits large second-order sensitivity. The first-order flag is the southeast hip bottom chord and the P–Delta flag is a cap deck channel. The 22.30 ratio is a stability sensitivity, with no sizing credit. Check the selected finished roof system and supplier bearing restraint before approval.

[Full screening runs, joint actions and unit probes](comparison.json) · [Revised geometry](../../viz/20261209.07-northeast-load-path/geometry.json)

```sh
python studies/20261209.07-northeast-load-path/check.py /tmp/garage-ne-final
python studies/20261209.07-northeast-load-path/deliver.py /tmp/garage-ne-final /tmp/garage-ne-view
```
