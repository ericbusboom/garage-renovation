# B-2 post and loft connections · December 11, 2026

**Decision.** Eric accepted the [west post at B-2](../../viz/20261211.04-accepted-b2-post/README.md). Keep one post and the existing beam sizes for pricing. The [review model](../../viz/20261211.05-frame-review/garage-3d.html) and [findings](../../viz/20261211.05-frame-review/results.html) go beyond that selection. They are conceptual. A licensed structural engineer needs to establish the design basis and design the joints, bracing and foundations before fabrication.

## What the post solves

The [first review](../20261211.01-joint-review/README.md) found 1.331 in sag with BWI interrupted and a different span. This study keeps BWI continuous through both loft crossings. B-1A and B-2 stop on each side. Both ends of BWI and the B-1 tee also use simple bending releases. The design retains axial force, shear and twist at those work points. The W12×16 sections are unchanged.

The following are independent maxima under dead plus 100 psf floor live load with the crane stowed or deployed and the upper roof deck at either 5 or 20 kip/in. Span sag is measured down from the line joining the displaced supports. Total movement is measured down from the unloaded position. The project target applies to the first measurement. The checks sample 65 positions per physical element on each span. The 37.75 in returns each bend less than 0.001 in. The northern BWI span curves upward as much as 0.037 in.

| Member | Span, in | Sag, in | Span/240, in | Total movement, in |
|---|---:|---:|---:|---:|
| B-1A east of BWI | 243.75 | 0.656 | 1.016 | 0.898 |
| B-2 east of BWI | 243.75 | 0.514 | 1.016 | 0.623 |
| B-1 east of BWI | 243.75 | 0.546 | 1.016 | 0.795 |
| BWI south of post | 182.50 | 0.235 | 0.760 | 0.323 |

The new support controls the movement of BWI. In paired first-order runs at 20 kip/in with the crane deployed, J078 drops 0.966 in without it and 0.230 in with it. The BWI demand/resistance ratio falls from 1.106 to 0.723. The B-1A span itself still bends about 0.656 in. No comparison of dissimilar beam layouts is needed. Allowing rotation at all three far ends as well changes the deployed sag to 0.657 in on B-1A and 0.517 in on B-2. The second-order results with the post pass the project's span screen. Vibration, lumber creep, connection slip, differential settlement, point loads, local deformation and other applicable deflection checks remain open.

## What changed in the model

| Location | Physical and analytical change | Remaining check |
|---|---|---|
| [J078](../../viz/20261211.05-frame-review/garage-3d.html#j78) and [J097](../../viz/20261211.05-frame-review/garage-3d.html#j97) | Seven cut ends in total along BWI including B-1 and both end headers. Relief cuts clear the flanges. Bolt sets pass through holes in the incoming webs and plates. A cap replaces the upper half inch of the post. BWI bears on the cap. | B-1A and B-2 long ends transfer up to 7,862 and 8,193 lb vertical respectively. Derive forces at actual plate faces from concurrent actions. Include torsion, bolt eccentricity, rotation, cope stability, net section, welds, local web and flange resistance and access. Confirm whether stiffeners are required. |
| [Joists](../../viz/20261211.05-frame-review/garage-3d.html#seat) | Raise all 54 by 2.375 in to the deck, trim both ends, and show 108 trial steel seats with 2 in of modeled bearing. Move bay 3 joists 3–5 to X 12.6875, 28.6875 and 44.6875. The fifth joist clears N1 by 1.0875 in. | Verify lumber grade, fasteners, shelf bending, weld access, blocking, twist restraint, diaphragm shear and concentrated loads. The analysis keeps gross spans between steel axes, including the vertical offset to the joist centroid as an unresolved detail. |
| [South X](../../viz/20261211.05-frame-review/garage-3d.html#shed) | BR-S-1 remains continuous. BR-S-2 stops either side between two trial gussets. The axes share a work point. The original full compression lengths are retained. | Design both plates, HSS wall transfer, welds, joint rotation and out-of-plane stability. |
| Columns and roof | Bypass the two posts' obsolete high points. Interpolate W.rear.brace and BE.upper along their true end lines. Remove three parallel rigid offsets and eight links over real roof webs. Release bending on both ends of the two CT diagonals, rear brace and runways. | Confirm actual solar seats, S3, roof interfaces, hip intersections, skinny compression members, fascia restraint, torsion, runway guides and erection support. Retain the supplier-designed roof and crane scope. |
| Wind and earthquake | Exclude five interior floor surfaces only from wind in this study. WX+.pi upward force falls from 14,435 to 8,949 lb. The total L100 load stays 41,902 lb. Save horizontal displacements at eight loft and roof points for both seismic combination families. | Reconcile all exterior pressures and resultant moments. Confirm soil, occupancy, lateral system, R, torsion, orthogonal and vertical effects, stability, anchorage, collectors and story drift. The inherited seismic assumptions are unverified. |

The [geometry file](../../viz/20261211.05-frame-review/geometry.json) carries 487 physical segments, four crane guide splits within them, 73 links, 12 shell cells and the actual end-release map. Analytical nodes use the solved coordinates even where the inherited ID contains a former coordinate. CAD envelopes use the selected assembly as their source. Cuts govern over nominal member axes. No hardware dimensions are selected for fabrication. See [AISC 360-16 Chapter J](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_march-2021.pdf#page=171) and [AISC beam cope guidance](https://www.aisc.org/globalassets/modern-steel/archives/2018/02/designingbeamcopes.pdf#page=1).

The fit test reads back the actual viewer vertices at 0.01 mm precision. All joists touch the deck and seats. Every seat meets its supporting web. The new loft and brace crossings have no detected positive frame overlap above 0.001 in³. Seventeen overlaps on the edited pieces elsewhere are verified unchanged, including perimeter joints, posts at B-2 and both ends of the shed braces. Forty-seven edited parts meet solid wall volumes. The [red overlap view](../../viz/20261211.05-frame-review/garage-3d.html#wall) helps locate that work. Clear glazing in the model does not establish clearance at actual headers or studs. A window rebuild alone may leave access work at B-1A.

## Support and cost decisions

The B-2 support reaches 17,172 lb service and 26,559 lb factored compression. The smallest factored reaction is 1,512 lb compression. The floor-level analysis base holds translations and releases rotations. No embedment depth, slab strength, anchor properties or soil stiffness has been assigned. W4 needs particular attention with 7,868 lb uplift and 3,755 lb simultaneous horizontal reaction.

The [east beam option](../../viz/20261211.05-frame-review/garage-3d.html#east) is a separate test. Let only the south BE segment rotate over E-S3 on the Y 2.5 in line. Retain twist. All four variants then put E-S2 in 787–841 lb compression under factored gravity versus as much as 5,599 lb uplift. Wind still gives 1,519 lb uplift. The maximum E.slope ratio rises from 0.685 to 0.846 and the largest sampled seismic horizontal component rises from 0.726 to 0.841 in. Test a designed bearing and splice against the cost of retaining continuity and designing the hold-down. The ring in the viewer locates the test. No splice has been selected. Keep the shed west beam unchanged pending a stability check.

Cost priority is to compare 108 repeated seats against a compatible supplier hanger including blocking, installation and finish. At $5 difference per end the spread is $540. Trial steel details add about 169 lb before cuts, including about 122 lb for the seats. The runs add 170 lb as nodal dead weight with no cut deduction. No steel savings or supplier prices are assumed.

## Analysis audit

- All four principal runs pass the 0.2 lb global force check. The maximum is 0.179946 lb. No load-coverage or project span flags appeared. The highest reported screening ratio is 0.778 on a wood joist. These results depend on gross sections and assumed restraint including where other members frame into beams. They do not establish connection resistance, allowable crane load or building stability.
- BR-N-2 was sensitive to internal discretization in early single-element runs. In the final deployed case both 12 in and 6 in internal meshes give 0.0798 with full 134.85 in buckling length. The mesh change adds no physical support. The four [support](support-actions.csv) and [selected joint](end-actions.csv) case sets preserve simultaneous signed forces. End actions are local solver vectors at work points in lb and lb-in. Base reactions use project east, north and up. The NPZ records include all ends and all 27 strength combinations.
- The optional deck test adds twelve 10 kip/in diagonal springs over the six floor rectangles on the steel axes, excluding the stair opening. At 20 kip/in roof stiffness with the crane deployed, the largest sampled seismic horizontal component falls from 0.717 to 0.646 in. This is a stiffness sensitivity. Actual deck stiffness and attachment resistances need calibration. The primary cases give no extra loft diaphragm credit. The saved displacements are elastic components in combined load cases, not code-amplified story drifts.
- The illustrative storage share adds 10,475 lb to seismic weight only. Base shear rises from 5,912 to 8,061 lb and the matched linear BR-N-1 ratio from 0.618 to 0.802. Five second-order sensitivities exceed the force tolerance. They are storage at 0.318 lb, no post at 0.249 lb, shed west beam releases at 1.777 lb and two combined shed trials at 0.208 and 0.298 lb. Exclude them from decisions. The matched linear controls have residuals below 0.001 lb. Resolve numerical convergence and check moment equilibrium before relying on the flagged cases.
- Historical studies, the general load builder and the accepted layout stay separate. Apply these study corrections to subsequent engineering runs only after review. The prior [joint audit](../20261211.01-joint-review/README.md) gives the outstanding roof, lateral, local and fabrication checks.

## Reproduction

Use OpenSCAD with the project dependencies and PyNiteFEA 3.2.0, NumPy 2.5.5, SciPy 1.18.1, manifold3d 4.0.0 and trimesh 5.2.2. From this study folder run the following. The last two commands work with the saved checks.

```sh
export PYTHONHASHSEED=0
for state in deployed stowed; do
  for variant in second soft-second; do
    python analysis_review.py "$state" "$variant"
    python analysis_review.py "$state" "$variant" east
  done
done
for test in fine far deck storage without west shed; do
  python analysis_review.py deployed second "$test"
done
python analysis_review.py stowed soft-second shed
for test in review storage without; do
  python analysis_review.py deployed second "$test" --linear
done
python release.py
python verify.py
```
