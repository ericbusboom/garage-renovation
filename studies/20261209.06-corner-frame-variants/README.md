# Corner frames with pinned infill

[Compare the ten 3D models and results](../../viz/20261209.06-corner-frame-variants/index.html) · [Open the three-corner proposal](../../viz/20261209.06-corner-frame-variants/01-three-corners/garage-3d.html) · [Plan](PLAN.md) · [Complete member and support inventory](inventory.md)

![Plan and elevations of the three corner regions and W3 splice](../../viz/20261209.06-corner-frame-variants/frame-layout.png)

## The proposal

- **Southeast shed.** S1 and the hinge post on the west, E-S2 and E-S3 on the east. Local pieces of B-S and B-SO, the shed west beam and the short part of BE form a 93.5 × 65.5 in. centerline rectangle. Retain the south X behind the utility area and keep the 40 in. entry and shared north opening free of braces. The model uses the accepted moved S1 at X = 154 in., reconnects the south diagonals and replaces the original east door post.
- **Northwest return.** For the second principal assembly the study uses W3–W4–N1. That puts the requested BW connection at W3 on the edge of the region and treats E-N2/N2 as the separate optional third frame. Local sections of BW and W.top form the west leg, and B-N and R-W4 form the north leg. The accepted aligned north doors set the inner boundary. Option 06 gives the northwest most of its lateral restraint from existing diagonals and puts the main moment joints in the shed and northeast regions.
- **Northeast return.** N2 and E-N2 form the 36 in. lower north portal. N2 and E.W3 form the 83 in. upper east return. E.W3 ends at the loft, so this upper return needs a transfer path to the ground. The trial puts the lower diagonal outside the north doors and the upper diagonal in the east plane. The upper diagonal crosses BE.upper near Y = 216.22 in. The model has independent bars at that location. A gusseted intersection, offset or alternative route needs to be resolved before detailing. The outboard north diagonal needs a door/gusset clearance check as well.
- **Field framing.** In the splice trial, the 248 in. south BW segment ends at W3 with its two bending rotations released. The 83 in. north BW segment retains its connection to the W3–W4 corner. The two share translation at W3, carrying axial force and shear. The model retains the beam’s roll restraints and exposes the analysis end releases. The other field splices let the field pieces meet the local frames as separate pieces. The comparison retains continuous steel within each modeled span, including at numerical mesh subdivisions. Option 07 tests continuous rail runs through the region boundaries.

## Whole-building screen

The common reference has the revised shed and north door geometry with inherited connections. The screen uses the garage's 96 mph Exposure B wind basis, inherited elastic directional seismic cases, 100 psf loft live load, 20 psf roof live load and the 20 kip/in cap diaphragm idealization. Supports hold translation including uplift and leave rotation free, except for option 09's four idealized fixed shed bases. The proposed shed hinge and west rail use assumed HSS5×5×¼ and W12×16 sections. Rebuilt south diagonals are straight pinned HSS with a full-length buckling check. Bearing offsets and the supplier roof geometry remain in the common model. It uses the inherited load polygons and loft framing, with no credited stiffness from existing walls, no new loft sheet diaphragm and no connection or foundation design. The projected collectors in 08 are an explicit sensitivity.

| Case | Concept tested | Loft wind in. | Roof wind in. | First-order frame / roof ratio | P–Delta roof ratio |
|---|---|---:|---:|---:|---:|
| 00 | Revised geometry, inherited connections | 0.303 | 0.161 | 0.89 / 2.53 | 12.77 |
| 01 | Three corners, hybrid NE, BW splice | 0.606 | 0.319 | 1.19 / 3.87 | 109.54 |
| 02 | Two corners, no additional NE return | 0.733 | 0.470 | 1.01 / 3.33 | 136.38 |
| 03 | Shed side brace and retained north open portal | 0.591 | 0.266 | 1.19 / 3.89 | 132.82 |
| 04 | NE moment only | 0.604 | 0.278 | 1.76 / 3.76 | 18.90 |
| 05 | NE diagonal braces with simple knees | 0.633 | 0.341 | 1.19 / 3.69 | 90.82 |
| 06 | Existing NW diagonals with simple knees | 0.599 | 0.327 | 1.19 / 3.79 | 42.68 |
| 07 | Continuous rails through the corner boundaries | 0.571 | 0.291 | 1.10 / 3.81 | 24.89 |
| 08 | Discrete loft collectors across the north loft bay | 0.626 | 0.338 | 1.19 / 3.87 | 80.66 |
| 09 | Full rotational restraint at four shed bases | 0.518 | 0.207 | 1.20 / 3.85 | 1316.66 |
| 10 | Moment releases at cap bearing flanges | 0.706 | 0.748 | 1.18 / 2.94 | Failed force balance |

The three-corner proposal reduces whole-building roof wind movement 32% relative to 02. It doubles loft-level movement relative to the inherited-connection reference. The existing E.slope screen reaches 1.19, the trial southeast hip bottom chord reaches 3.87 and uplift at the W4 footing reaches about 6.90 kip. The south BW joint in 01 transferred up to 6.42 kip axial and 5.72 kip vertical shear, with negligible calculated first-order end moment. Those are separate envelope maxima. Keeping rail continuity in 07 reduces first-order loft movement from 0.606 to 0.571 in. and raises the south BW end-moment envelope at W3 to 29.94 kip-ft. Option 04 shows the trade-off in the northeast if the upper brace runs into BE.upper: a similar loft displacement with the retained-frame screen reaching 1.76 at BE.upper. Option 08 reduces measured upper-story relative movement from 0.267 to 0.120 in. while increasing overall loft displacement from 0.606 to 0.626 in. Its projected steel requires headroom and connection checks. Option 09 is a foundation-stiffness upper bound. Option 10 shows how much a plausible change in bearing rotation can affect the roof response.

All ten solved the first-order frame stiffness and exceeded the trial roof member screen. The first-order force balance closed to within 0.11 lb per axis using the rounded applied load totals. The 2 lb reaction-balance screen rejects the returned P–Delta solution for 10, which missed the X force balance by about 643 lb. The very large P–Delta ratios mark severe sensitivity to modeled geometric stiffness, end restraints and member discretization. Treat those ratios as instability or modeling flags, with no sizing or ranking credit assigned to them. Compare a supplier-calculated cap with defined seat, uplift and shear restraint before deciding which bays must take stabilizing forces. The comparison holds the inherited seismic force basis constant to isolate changes in load path. Seismic qualification of the chosen system, coefficients, steel sections and connections requires separate engineering.

## Build the corners first

The [isolated stage checks](erection.json) keep only members inside each region and the modeled pinned bases. Apply independent 1 kip horizontal resultants east and north and a separate 12 kip-in couple about vertical. For 01 the completed shed box moves 0.20 in. east and 0.30 in. north at the maximum checked top node. The completed northwest L is much softer in isolation, with 2.63 in. east and 2.03 in. north under the respective probes. The isolated upper northeast return has a north–south sidesway mechanism without the field/diaphragm path. The brace substitutions in 03 and 06 are very soft in their isolated stages even though the completed building solves.

For design development, plan temporary restraint in both horizontal directions and against plan twist before the first pieces become free-standing. The erection engineer can stage the shed box first, tie the northwest legs early, and hold the northeast upper return to an independent temporary restraint until B-2, the designated collectors and the adjoining stabilizing system are installed. Install the remaining pin-connected steel in the sequence the temporary works checks support, and keep temporary restraints until the permanent connections and diaphragms are effective. Project-specific erection loads, connections, lifting and foundation checks are still open. [OSHA steel assembly and plumbing-up requirements](https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.754)

## Rules of thumb behind the comparisons

- A simple beam end needs rotation capacity and a path for all assigned forces. At W3, check the axial force of the collector as well as vertical shear, rotation clearance, beam roll restraint and the independent moment joint to the north. Fully restrained HSS knees can be governed by local wall behavior even when the beam passes. [AISC 360-22, especially B3 and Chapter J](https://www.aisc.org/aisc/publications/current-standards/) · [Steel Tube Institute on AISC Design Guide 24](https://steeltubeinstitute.org/resources/aisc-design-guide-no-24-2nd-edition/)
- Spread lateral resistance between nonconcurrent wall lines so the building resists plan twist as well as direct X and Y loads. Triangulation gains in-plane stiffness without requiring beam-end fixity, but a narrow brace amplifies axial force and anchor demand. A 36 in. × 112.5 in. north brace alone takes about 3.28 kip axial and creates a 3.13 kip vertical reaction couple per 1 kip horizontal shear. Include collector and diaphragm chords, compression buckling and gusset deformation. [NIST guide to steel concentrically braced frames](https://www.nist.gov/publications/nehrp-seismic-design-technical-brief-no-8-seismic-design-steel-special-concentrically-braced-frame-systems-a-guide-for-practicing-engineers) · [NIST guide to wood diaphragms](https://www.nist.gov/programs-projects/national-earthquake-hazards-reduction-program-nehrp-coordination)
- Evaluate relative story displacement and cladding and door compatibility with a defined service wind. As a comparison datum H/400 is about 0.28 in. over the 112.5 in. lower story. The project service screen uses D + 0.6W, and the final cladding and door limits and service wind must be agreed for the design. Check P–Delta and foundation/connection flexibility before sizing from elastic analyses. [AISC serviceability guidance](https://www.aisc.org/globalassets/modern-steel/steelwise/30735_dg3.pdf) · [NIST moment-frame design brief](https://www.nist.gov/publications/nehrp-seismic-design-technical-brief-no-2-seismic-design-steel-special-moment-frames)

The [comparison data](../../viz/20261209.06-corner-frame-variants/comparison.json) includes each agent's independent check, both analysis orders, applied release schedules, uplift, first-order deflection flags and stiffness diagnostics. The model checks the null modes before fixing any otherwise inactive single-column axial spin coordinate. The reaction at a constrained spin coordinate is checked to remain negligible. No free translation is constrained to make the solve run.

## Reproduce

Use the [garage OpenSCAD environment](../../src/garage-openscad/README.md). Each trial is defined in `variants/` and all use the same runner. Raw member-level results are written to the output directory.

```sh
python studies/20261209.06-corner-frame-variants/run.py /tmp/garage-corners
python studies/20261209.06-corner-frame-variants/run.py /tmp/garage-corners --pdelta
python studies/20261209.06-corner-frame-variants/erection.py studies/20261209.06-corner-frame-variants/erection.json
python studies/20261209.06-corner-frame-variants/publish.py /tmp/garage-corners /tmp/garage-corner-view
```
