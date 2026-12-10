# Fully extended crane with 2,000 lb at the boom tip

**December 9, 2026 · Whole-garage screening**

[Loaded garage in 3D](../../viz/20261209.16-crane-tip-load/garage-3d.html) · [Load diagram](../../viz/20261209.16-crane-tip-load/load-diagram.svg) · [Crane geometry](../20261209.15-bridge-end-truck-hoist/README.md) · [Accepted building baseline](../../viz/20261209.13-upper-north-brace/README.md)

**The load case fails the roof stability screen.** The member demand-to-capacity ratios stay below 1.0, but the elastic buckling multiplier falls to **0.512** at the 20 kip/in roof deck stiffness and **0.467** at 5 kip/in. The typical-deck mode concentrates in the **west level end rafter**. The softer-deck run switches to the **east level end rafter**. Those results persisted on the refined mesh. Resolve the roof end-rafter restraint and load path before using this case to establish a crane rating.

## Input and transfer to the garage

The point load is at the **physical tip**, y = 312 in, on the centerline x = 88.75 in. The steel tip is 41.5 in beyond the north posts and 6 in beyond the model's outer trolley hook position. The front and rear wheel stations remain at y = 258 and 198 in. Taking moments about the front row gives 1,800 lb of uplift at the rear row, and vertical equilibrium gives 3,800 lb down at the front row. With equal sharing across the 48.5 in runway gauge, these are the four forces applied to the building:

| Runway force | Cross W | Cross E | Total |
|---|---:|---:|---:|
| Front row at y = 258 in | 1,900 lb down | 1,900 lb down | 3,800 lb down |
| Rear row at y = 198 in | 900 lb up | 900 lb up | 1,800 lb up |

The run places the four equivalent vertical forces at exact stations along the accepted W8×24 runway axes. Centered loading, symmetric sharing and engaged rear restraints are assumed. The model retains the accepted whole-garage geometry, connections, support idealizations, 100 psf loft load, 20 psf roof live load, 96 mph Exposure B wind and seismic cases. It puts the crane payload in load case **H** with the project's existing factors, including 1.6H in C2 and 1.0H in C3. The governing buckling case is **C3, 1.2D + 1.6Lr + 1.0L + 1.0H**. The payload-only analysis is first-order and unfactored. Force and moment equilibrium were verified separately for that case.

The building run uses the accepted support and roof connection idealizations, including the accepted wind enclosure assumptions. Equipment self-weight, impact, side thrust, brake forces, eccentric pickup, open-door wind pressure and local wheel, screw-pad, bolt, weld, flange and connection checks are outside this case. The load split presumes both rear pads engage. Check those paths and use supplier geometry and load data for a working-load assessment. [ASME scope for underhung cranes and end trucks](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails)

## Whole-garage results

| Member | Accepted, no crane | Loaded, 20 kip/in | Loaded, 5 kip/in |
|---|---:|---:|---:|
| BWI, highest member ratio | 0.900 | 0.894 | 0.895 |
| Cross W girder | 0.070 | 0.062 | 0.063 |
| Cross E girder | 0.067 | 0.059 | 0.066 |
| R-W4, north fascia | 0.120 | 0.154 | 0.157 |
| CT.top, south end of runways | 0.153 | 0.143 | 0.147 |
| N1, west opening jamb | 0.076 | 0.091 | 0.091 |
| N2, east north support | 0.804 | 0.807 | 0.812 |
| BR-N-2, upper northwest brace | 0.101 | 0.168 | 0.202 |

The table gives the existing second-order member demand envelopes. The no-crane column uses the accepted 20 kip/in result. A drop in a member's ratio reflects load superposition and the governing combination for that load state. Both load states still apply to the structure. The isolated 2,000 lb case adds about **1,378 lb** of vertical base reaction at N1 and **1,021 lb** at N2. Reaction reductions elsewhere bring the total back to 2,000 lb.

| Roof deck shear stiffness | Matched no-crane buckling multiplier | Loaded, 24 in mesh | Loaded, 12 in mesh | Loaded mode |
|---|---:|---:|---:|---|
| 20 kip/in | 1.073 | 0.512 | 0.512 | West level end rafter |
| 5 kip/in | 0.864 | 0.467 | 0.467 | East level end rafter |

The unloaded models with the four added stations reproduce the accepted multipliers. Halving the cap element-length target from 24 to 12 in changes either loaded factor by less than 0.000001. A factor below 1.0 flags instability under the governing **combined** load pattern. It is a multiplier on that entire pattern. Second-order convergence and member ratios below 1.0 do not establish stability in the presence of this flag.

## Boom and crossmember demands

- At the front crossmember, the boom bending moment from the 2,000 lb tip load is **9,000 lb-ft**. The same moment contribution in the 1.6H gravity load combination is 14,400 lb-ft.
- Simple-span transverse crossmember demands over the runway gauge are about **3,840 lb-ft** front and **1,819 lb-ft** rear, with reversed bending at the rear. End-truck stiffness and actual connections will affect these demands.
- The drawn boom profile gives a gross elastic estimate of **4.39 ksi** bending stress and **0.078 in** of boom-only tip deflection using a steel modulus of 29,000 ksi and 98.51 in⁴ gross inertia. Combining that bending with the isolated whole-building movement of the two wheel rows gives **about 0.10 in downward at the tip**. This idealized estimate excludes deformation of the bridge crossmembers, joints, hoist and rear restraints. The displayed profile is a placeholder for product selection.

## Rebuild

Use the accepted garage [analysis environment](../../src/garage-openscad/README.md). The run uses OpenSCAD to rebuild the accepted input geometry and PyNite to solve the building. The two diagnostic commands write separate audit files.

```sh
python studies/20261209.16-crane-tip-load/run.py
python studies/20261209.16-crane-tip-load/run.py --baseline --only first-order soft-first-order --output /tmp/garage-crane-baseline
python studies/20261209.16-crane-tip-load/run.py --only first-order soft-first-order --mesh 12 --output /tmp/garage-crane-refined
python studies/20261209.16-crane-tip-load/present.py --baseline /tmp/garage-crane-baseline --refined /tmp/garage-crane-refined
```
