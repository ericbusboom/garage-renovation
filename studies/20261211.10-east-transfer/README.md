# Matching R-W1 and BE.upper · December 11, 2026

[Full comparison](../../viz/20261211.10-east-transfer/index.html) · [W12 corner](../../viz/20261211.10-east-transfer/match19/garage-3d.html#corner) · [Accepted frame](../../viz/20261211.07-accepted-frame/garage-3d.html)

## What to carry forward

Price two W12 weights and keep the loft independent. Review **W12×19 for R-W1, BE.upper and B-2**, keeping the existing W12×16s elsewhere. Leave outer BE at W14×22 during this pass. This is an engineering candidate with an **unresolved over-capacity check on BE.upper**. It keeps shapes already used in this trial, avoids a new rectangular girder profile and eliminates both guided joints. It adds about 128 lb of modeled member steel versus accepted. Matching two weights, or one, cannot establish the installed cost. Ask for the effects of stock lengths, drops, coping, five shoe attachments, end plates, restraint and field work.

### Reading the W12 options

The schedule covers twelve marks. The nine original W12×16s are BW, BWI, B-SO, B-S, B-N, B-1, B-1A, B-2 and the shed west beam. R-W1 and outboard BE are W14×22. The original BE.upper mark covers three W6×8.5 pieces. The other roof and crane members stay as selected. In the table, 16 and 19 indicate the nominal weight in lb/ft of a W12. Percentages are maximum preliminary member demand divided by modeled capacity across the primary runs. See [checks](../../viz/20261211.10-east-transfer/checks.csv) for individual results.

| Option | R-W1 | BE.upper at full span | Upper at 114 in | Outer BE | B-2 live sag, in | Δ gross lb |
|---|---:|---:|---:|---:|---:|---:|
| Matched 16 | 96.2% | 160.4% | 49.2% | 60.5% | 0.565 | +4 |
| Matched 19 | 69.8% | 119.7% | 38.5% | 60.4% | 0.565 | +128 |
| Simple ends 19 | 98.5% | 121.3% | 39.3% | 60.3% | 0.565 | +128 |
| Ring 19 | 69.8% | 120.1% | 38.4% | 90.0% | 0.566 | +42 |
| All 16 | 96.1% | 161.4% | 49.1% | 116.4% | 0.714 | −232 |
| All 19 | 69.9% | 119.5% | 38.2% | 90.2% | 0.566 | +538 |
| Diagonals 19 | 69.4% | 48.1% | 20.3% | 60.6% | 0.565 | +261 |

- **Matched** holds outer BE, uses the indicated W12 on both perpendicular upper beams and keeps B-2 at W12×19. The upper girder runs 265½ in from S3 to N2. It is continuous across both post lines with released end bending. Its top stays flush with R-W1 at 161.916 in on S3. The previous offset between centroids disappears. Merge the common work point in both the analysis and the coordination model. S3 itself starts on B-S at loft height. It has no direct support at grade. N2 continues down to grade. The outer BE is 36 in east of BE.upper.
- **Simple ends** releases bending at both R-W1 ends. The other W12 packages retain its original moment transfer. The drop in stiffness takes R-W1 roof deflection from about 0.126 to 0.215 in and its demand ratio from about 70% to 99%. In the retained-end model the two ends see approximately 4.8 and 7.2 kip-ft of peak strong-axis moment. Verify actual connection stiffness, tube faces, rotation, torsion and local transfer before using that result. The [Steel Tube Institute discussion of W-beam to HSS-column moment connections](https://steeltubeinstitute.org/resources/wide-flange-beam-hss-column-moment-connections/) describes why a connection check matters here.
- **Ring** changes outer BE too. Standardizing the other eight lighter marks at 19 adds another 496 lb in the **all 19** option. The **all 16** option leaves B-2 over the 0.677 in live target and outer BE over 100% even with the current 83 in lateral restraint assumption. No shoring or construction sequence is modeled.
- **Diagonals** adds two HSS3×3×3/16 webs in the plane of BE.upper and E.top. This redistributes loads and reduces demand on the long girder. The tubes occupy wall space and require new joints. Their areas enter the weight comparison. The W12 3D view is the plain matched trial. No seismic qualification is assigned to these diagonals or the rigid end trials.

### What the bracing assumption buys

The full-span screen uses 245½ in for R-W1 and the entire length for continuous BE.upper. The 114 in column holds the same recovered demands and substitutes a different unbraced length for the strength check. It is a sensitivity only. Rafter contact and post locations alone establish no reliable restraint. Identify which flange is in compression under both directions of load. Check the restraint path, attachments, strength, stiffness, torsion, effective lengths, load height and moment gradient by segment. See [AISC 360-16 Appendix 6](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_june-2019_linked.pdf#page=294). The solver flags slenderness for both matched W12×19s, approximately 299 for R-W1 and 323 for BE.upper with the original assumptions. At outer BE the issue runs in the opposite direction. Increasing the assumed 83 in gap to 114 in takes the ring W12×19 from about 90% to 126%.

### What changes in CAD

- In the [matched view](../../viz/20261211.10-east-transfer/match19/garage-3d.html#rw), holding the R-W1 top edge raises its centroid by 0.75 in and retains contact under all five shoes. The flange narrows from 5.00 to 4.01 in. Check the actual bearing area, shoe edges and welds. The twelve rafter ends at BE.upper are trimmed by a nominal 0.035 in at the new flange face in the trial model. Their analysis work points stay fixed. The W8×15 trial needs a 0.04 in trim. Contact at the flange edge is only a location for an engineered attachment. The packed mesh allows 0.0004 in for rounding at wide-flange seats.
- A direct W12×19 substitution at the original outer BE axis leaves a 0.75 in gap at twelve rafter toes and three post bearings. Six beam ends, eight ribs and three plate edges overlap the substituted solid. This fit probe uses the matched trial geometry. The all-19 floor and the diagonals would need their own detailing. Only the marked four trials are full scenes.
- B-2 keeps the 118.50 in top and 106.30 in underside. Its physical centroid is 0.10 in below the retained analysis axis. Include that eccentricity in final calculations. Reuse the B-2 end cuts, plates, bolt groups and 29 seats from the previous loft study. None of its guide components appears in a trial. The gold solids mark interface space only. All changed frame solids were tested for static pairwise overlaps above 0.001 cubic inch and intended contacts within 0.001 in. The geometry files record unresolved wall, post, glazing, roof, mural and storage overlaps under joint_review.east_transfer. The existing 236 roof conflicts remain a separate coordination issue. Crane motion, erection access, fabrication tolerances, thermal movement and deformed clearances remain outside this test.

## Where the loft load goes

In the matched W12×19 trial the short E.W3 post still pulls upward on BE.upper, with 0.12–2.09 kip tension at the post foot. It needs positive attachment even though it no longer reaches B-2. E.top and W.top screen at 18.2% and 18.6%. N2 falls to 28.3%.

The accepted frame ties the two posts to the loft. Making the three pieces of BE.upper heavier leaves almost the same transfer at E.W3. To isolate the loft effect, subtract a solve with just the factored floor live term removed from C2. The stowed 5 kip/in W12×19 two-link case gains 9.04 kip lift at B-2. About 7.59 kip goes into E.top there and 1.45 kip into BE.upper. E.top takes 84–85% of that local increment across the primary cases. At the clerestory the sloped framing adds another route. Avoid summing the two post loads as a roof reaction.

Removing the upper part of E.W3 while keeping a two-way link between B-2 and BE.upper eliminates that direct path to E.top. The link in the 8 in tube case lifts B-2 by 2,343 lb under dead plus loft live load and pushes down by 1,670 lb under dead plus roof live load, stowed at 5 kip/in. The 10 in tube trial also reverses. A tension-only rod would go slack and require a different solve. The two-way versions still connect to the roof indirectly through the clerestory. With separate upper and lower W12×19s and three transverse beams framed into BE.lower, the lower member reaches 1.183 in of live deflection against 0.738 in, and 143% even with assumed restraint at 83 in.

The [8 in rectangular tube](../../viz/20261211.10-east-transfer/garage-3d.html#east) clears storage along the girder but leaves 0.47 in at each rafter. Both upper posts end on BE.upper. E.W3 is in tension at its foot in all primary strength cases. [Leaving it out](../../viz/20261211.10-east-transfer/omit8/garage-3d.html#east) cuts 88 lb versus this two-post option while the dead plus roof live movement grows from 0.280 to 0.491 in. The other foot reverses. Even in that open bay, the roof-heavy stowed 5 kip/in combination gives about 1.46 and 1.42 kip upward at the S3 and N2 ends. The sloped rafters put 1.10 kip downward into BE.upper. A majority transfer to the shed cannot be assumed. The supplier must confirm any need for the omitted post and differential movement limits. The light [W8×15](../../viz/20261211.10-east-transfer/w15/garage-3d.html#east) fits closely and reaches 91.7% with slenderness flagged, while W8×13 exceeds 112%.

## Scope and reproduction

32 schedules × 5 runs give 160 second-order frame runs. Each uses the [coordinated model](../20261211.06-coordinated-frame/README.md) with 59 strength combinations, nine standard service cases and one diagnostic. Primary runs use stowed and deployed equipment and 5 or 20 kip/in upper deck assumptions. Each schedule has a separate deployed 20 kip/in R = 2 sensitivity. R = 3.25 is inherited for comparison. Verify current site criteria, seismic system eligibility, amplified drift, load combinations, wind and crane effects, diaphragm and collector actions, W4 uplift, the BWI post footing, foundations and actual supplier reactions. The roof is to be engineered by the supplier. No section, weld, bracing detail or seismic system is approved here.

The accepted control reproduces each prior member ratio and governing case and all twelve support vectors for all five runs. Checks include second-order convergence, equilibrium, active sections, releases, the common S3 work point, load paths and whole-building results. The omitted post cases retain a free-ended arm at E.top for the lateral case and displacement probe. There is no link down to BE.upper at that location except as explicitly described. Added dead allowances are 25 lb each at four upper stations on every modified frame, including the omitted station, and 25 lb at five more stations for BE.lower. Gross member weights use section area and model length. They omit these allowances, connection steel, cuts, waste and labor. The applied diagnostic retains crane live load when deployed. Chord movements use 17 stations per element on the roof girders and 65 on the loft spans.

- [Member properties](https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/) follow the retained US shapes workbook. The HSS trials use a simplified compact-section screen and 50 ksi assumed yield. Nominal square-edged CAD walls differ from the design thickness used for section properties. Verify availability, slender walls, weak-axis bending, buckling, torsion, concentrated loads, force reversal and local failure modes. See [STI on rectangular HSS connections](https://steeltubeinstitute.org/resources/transverse-plate-to-squarerectangular-hss-connections/).
- [Forces](../../viz/20261211.10-east-transfer/forces.csv) are global vertical lb, positive in the direction of the suffix. The c and w prefixes denote E.clerestory and E.W3. The upper field acts on the girder, the post field at the base of the upper post, the loft field on the loft through the link. Blanks mean absent. [End vectors](../../viz/20261211.10-east-transfer/local-ends.csv) use solver local i and j actions in lb and lb-in, and [support vectors](../../viz/20261211.10-east-transfer/supports.csv) use global east, north, up in lb. Use simultaneous values from one combination.
- Use the coordinated study environment with OpenSCAD, manifold3d, trimesh and Node. Run from this directory. The last line works with the checked-in release alone.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
scratch=$(mktemp -d)
for option in $(python -c 'from transfer import TESTS; print(*TESTS)'); do
    python transfer.py "$scratch" "$option" || exit 1
done
python east_report.py "$scratch"
python verify.py
```
