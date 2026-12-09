# Perimeter moment frame trial

[Open the trial in 3D](../../viz/20261209.01-perimeter-moment-frames/garage-3d.html).
Select **North** to see the aligned door pairs or **Frame** to see the
columns and braces. The result colors correspond to the three-frame
sensitivity with the accepted roof joints.

## Layout

- Move N1 to X = 125.925 in., the midpoint between the original lower
  door jambs, merge N-M2 into it, and extend N1 from the base to R-W4.
  Keep the lower opening's outside edges. Center the 69 in. upper opening
  over it and split both openings around the continuous post. Remove the
  two lower north diagonals attached to the old N1 and the upper diagonal
  that would cross the relocated door.
- Weld the intended northwest frame along W3–W4–N1 and the southeast
  frame along E-S3–E-S2–S1. The southeast outer posts reach their existing
  lean-to eave beam, while the inner northwest posts reach the upper cap's
  eave rails. Simple beam connections release bending at member ends.
  Uninterrupted members retain their continuity. Bases retain the accepted
  support conditions and the existing eccentric links stay in the model.
- The current file lacks members literally named E2 and N. For the optional
  northeast return, use the inner N2 post, the outboard E-N2 post, and the
  adjoining east E.W3 post. Use the existing north rails to connect the
  return, and add two pinned braces in the east wall and outboard north
  bay, clear of the doors. These identities are a trial interpretation.

## Coupled PyNite comparison

All trials use the accepted decked cap, with 20 kip/in effective diaphragm
stiffness and the same gravity, storage, directional wind and seismic load
basis. Releasing the roof assemblies' member ends along with the surrounding
frame produces a singular first-order stiffness matrix with either two or
three perimeter frames. The stiffness check located movement at the pinned
roof assembly, including sidesway of the cap over its bearings and motion
of bottom-chord joints. Direct multiplication by the first-order stiffness
matrix confirmed that translating the cap horizontally 1 in., with the
bearing bases fixed, developed less than 0.001 lb of resisting force in
either direction in both fully released cases. Some unused nodal rotations are eliminated by the
solver setup. No translational support is added to make the pinned cases
solve.

Keeping the accepted roof's internal and seat connection assumptions gives
the following first-order comparison. Ratios are screening demand divided
by capacity. The two sensitivity cases are conditional on that retained
roof continuity.

| Model | Worst roof ratio | Worst retained-frame ratio | Peak service wind drift |
|---|---:|---:|---:|
| Accepted | 4.08 | 0.88 | 0.35 in. |
| Two perimeter frames | 4.57 | 1.03 | 1.58 in. |
| Three frames with the braced northeast return | 4.22 | 0.99 | 0.63 in. |

The northeast return improves stiffness versus the two-frame trial and
eliminates the two floor-deflection exceedances in the first-order comparison.
The roof bottom chords still fail the preliminary screen. The P-Delta
sensitivity flags large bottom-chord response in both trials and a large
northeast brace response in the three-frame trial. Those excursions warrant
stability and connection verification before sizing any members from the
results. The fully pinned arrangements give no usable member-demand results.

[Comparison and connection schedules](comparison.json)

```sh
python studies/20261209.01-perimeter-moment-frames/perimeter_trial.py \
  /tmp/garage-perimeter-solve --view /tmp/garage-perimeter-view
```
