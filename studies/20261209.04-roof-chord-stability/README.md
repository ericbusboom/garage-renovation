# Roof chord stability study

[Open the roof study in 3D](../../viz/20261209.04-roof-chord-stability/garage-3d.html) ·
[Comparison data](comparison.json)

This study uses the December 7 decked-roof structural frame at 96 mph,
Exposure B, with the established 20 psf roof and 100 psf loft live loads.
It does not assign analytical sections or connections to the provisional
framing in the newer southeast-layout release.

## Previous flat frame

The historical roof used five 2-inch square-tube rafters and a W12×16 below
them. Those six members weigh **563 lb** and peak at **0.51** demand/capacity.
Increasing its distributed upper-roof area from 336 to 384 square feet to
match the hip roof raises the peak to **0.57**. The lowest calculated elastic
buckling multiplier is **5.55** for that comparison. The matched-area
sensitivity leaves the flat wind coefficients and flat support geometry in
place.

The decked hip frame weighs **857 lb** including its channels, seats and
bearings. Its two transverse truss bottom chords span 197 inches without
verified lateral restraint. Uplift reverses their axial force, and the west
one reaches **2.54** with about **1.40 kip** of compression in the first-order
screen. The northwest hip chord reaches **2.12** under gravity. The longer
compression paths and some flexible seats explain why the heavier frame
screens worse.

## Second-order result check

The reported **31.23** east-chord ratio used a coarse member mesh. In the
same seismic combination, PyNite sampled about **56,700 lb-in** on a member
element whose actual end moments were at most **616 lb-in**. The member
was in tension. The sampled P-Delta interpolation denominator fell to
0.25% of its unloaded term, which accounts for the spike. At a 12-inch
beam mesh the largest sampled moment in that chord and combination was
about **606 lb-in**. Refinement kept the physical 197-inch unbraced length.
The original roof still reaches **2.50** in the refined second-order run.

The study also checks elastic buckling independently using the elastic
and geometric stiffness matrices at the first-order load state. Several
refined hip trials have buckling multipliers below 1.0 even when their
ordinary member ratios are below 1.0. The low modes included torsional
motions of open channels and end rafters, and a hip web mode. The linear
buckling calculation uses idealized connections and the modeled deck
stiffness. It complements the preliminary member screen and does not
establish imperfection-sensitive or connection capacity.

## Alternatives

| Framing | Modeled roof steel | Peak first-order roof demand/capacity | Lowest elastic buckling multiplier |
|---|---:|---:|---:|
| Previous flat frame, matched roof area | 563 lb | 0.57 | 5.55 |
| Original decked hip | 857 lb | 2.54 | 0.61 |
| Add diagonals to restrain the angle bottom chords | 898 lb | 1.75 |  |
| Tube bottom chords only | 891 lb | 1.39 |  |
| Tube chords, ridge and stronger seats | 911 lb | 0.98 | 0.73 |
| Tube chords and extra upper-hip restraints | 978 lb | 0.99 | 0.74 |
| Closed-section hip framing | 1,033 lb | 0.93 | 3.17 |
| Lighter closed-section hip framing | 994 lb | 0.74 | 3.13 |

The added diagonals brought the west cross-truss bottom chord from 2.54
to 1.09 with brace credit. It still reached 2.53 when checked at its
unbraced length. The west seat and northwest hip then governed.

The [lighter closed-section hip](../../viz/20261209.04-roof-chord-stability/garage-3d.html)
retains the six truss lines and existing number of roof crossbars. It changes
the bottom chords, hip top chords, webs, crossbars, end rafters, center ridge
and seats to selected closed tubes. The west and east cross-truss bottom
chords drop to **0.54** and **0.42**, respectively. All screened roof members
stay below **0.74** for both deck stiffnesses, 5 and 20 kip/in, and in the
refined second-order runs. The existing BWI member governs the full frame
at **0.88**. Peak modeled cap service movement is **0.45 inches**. The lowest
elastic buckling multiplier is **3.13** across both stiffness assumptions.

The flat load path is the better starting point when steel weight drives
the redesign. Keeping the hip’s six-truss layout favors the lighter
closed-section trial. A supplier would need to verify real tube and angle
sections, connections, deck attachment, bearings and uplift anchorage.

## Reproduce the runs

Use the [garage OpenSCAD environment](../../src/garage-openscad/README.md).
The output choice controls mesh density only and leaves the physical brace
points and the unbraced-length assumptions intact.

```sh
python studies/20261209.04-roof-chord-stability/check_chords.py /tmp/garage-flat.json --trial flat-matched-area --audit-stability
python studies/20261209.04-roof-chord-stability/check_chords.py /tmp/garage-hip.json --trial light-closed --max-element-length 24 --audit-stability --view /tmp/garage-hip-view
python studies/20261209.04-roof-chord-stability/check_chords.py /tmp/garage-hip-second.json --trial light-closed --max-element-length 12 --second-order
```
