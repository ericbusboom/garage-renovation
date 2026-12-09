# Perimeter moment frame trial

[Open the trial in 3D](../../viz/20261209.01-perimeter-moment-frames/garage-3d.html).
Select **North** to see the rear doors or **Frame** to see the
columns and braces. The result colors correspond to the three-frame
sensitivity with the accepted roof joints.

## Layout

- Keep N1 at its original west jamb at X = 40.35 in. and extend it
  from the base to R-W4. The lower leaves meet at a seam without a center
  post. The upper opening is a single door to the east of N1, in the
  yellow bay of the north-wall markup. It matches the width and height
  of the lower leaf directly below it, about 83.01 × 106.5 in. N-M moves to
  the east jamb at X = 127.3625 in. The upper diagonal BR-NU-1 runs from
  that jamb's foot to the north beam at N2, entirely in the adjacent wall
  bay. N-M2 is absorbed into N1.
- Shift shelving S3 east 14.25 in., from X = 112.75 to 127 in., to clear
  the upper opening. The shelf stays parallel to S2 with a 34.5 in. gap
  between them. This checks the modeled opening and shelf footprint.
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
| Two perimeter frames | 4.62 | 0.902 | 0.82 in. |
| Three frames with the braced northeast return | 4.28 | 0.997 | 0.52 in. |

The northeast return improves stiffness versus the two-frame trial and
eliminates the two floor-deflection exceedances in the first-order comparison.
The roof bottom chords still fail the preliminary screen. The P-Delta
sensitivity flags large local roof responses in both trials. Those excursions warrant
stability and connection verification before sizing any members from the
results. The fully pinned arrangements give no usable member-demand results.

[Comparison and connection schedules](comparison.json)

```sh
python studies/20261209.01-perimeter-moment-frames/perimeter_trial.py \
  /tmp/garage-perimeter-solve --view /tmp/garage-perimeter-view
```
