# Independent loft and guided east posts · December 11, 2026

[Interactive comparison](http://127.0.0.1:8784/20261211.09-independent-loft/) · [Full garage in 3D](http://127.0.0.1:8784/20261211.09-independent-loft/garage-3d.html) · [Data](../../viz/20261211.09-independent-loft/README.md) · [Original diagnosis](../20261211.08-east-beam/README.md) · [Solver basis](../20261211.06-coordinated-frame/README.md)

**Keep the accepted assembly unchanged. Carry B-2 W12×19 forward for an independent loft.** Keep B-1 W12×16, N2 continuous, the post under BWI at J097 and the original column and floor lines. Have the project engineer establish the required movement and force paths together with the supplier before choosing the joint. The one-inch travel and spherical parts visualize the motion. Their installation, capacity, procurement and cost are unverified. No steel order, wall work, member deletion or fabrication is authorized by this study.

## Decision record

- With both feet guided, the separate live-load B-2 check drops from 0.713 in with W12×16 to 0.565 in with W12×19. The project criterion is 0.677 in over the 243.75 in BWI-to-BE span. Under dead plus live, W12×19 reaches 0.644 in against 1.016 in. B-1 controls at 0.638 in live, 0.727 in total. These are relative deflections. The accepted tied frame has less total sag at B-2 because the upper structure participates. Do not promise a stiffer floor than the accepted case.
- The four-run E.top peak falls from 57.5% to 23.2%, W.top from 19.5% to 19.2%, N2 from 70.6% to 41.1%. BE rises from 40.5% to 59.7%. The guides still take horizontal force. The upper framing, including BE.upper, still loads the posts. The E.W3 head reaches 1.432 kip tension and 10.43 kip-ft absolute local My over eight runs. The E.W3 foot stays open in these 544 cases. E.clerestory bears in 205 of them with up to 2.522 kips compression. Horizontal resultants reach 0.913 and 0.610 kip respectively. Each number is its own maximum. Use simultaneous vectors in [guide-forces.csv](../../viz/20261211.09-independent-loft/guide-forces.csv).
- An engineered tie is a separate design option. With an ideal rotation-free positive tie on the same pin line, W12×16 B-2 needs up to 9.25 kips pull at E.W3, 10.06 kips tension at its head and 3.43 kips pull at the other foot. With W12×19 these are 8.37, 9.22 and 3.68 kips. A ¼ in keeper on W12×19 still takes up to 5.84 and 1.90 kips pull. These checks give actions only. The accepted shared node also restrains rotations and has a different force distribution. Verify the details and associated stiffness per [AISC 360-16, connections](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_march-2021.pdf#page=333).
- For initial contact at the undeformed datum, maximum relative opening is 0.7635 in at E.W3 and 0.5992 in at E.clerestory. With the lower stop fitted under stowed dead load, those become 0.7486 and 0.6820 in. E.W3 now bears in 61 of 340 cases, up to 346 lb. Assuming instead ¼ in already taken up when fitted leaves just 0.00135 in at E.W3 in the worst case. No nominal one-inch travel should be selected on this evidence. Establish installation procedure, survey tolerance, deflections during erection, thermal movement, friction, binding, uplift, stop engagement and impact. Specify the design earthquake displacement independently of these force-level runs.

## Bracing and foundations

The modeled shear tabs at B-1, B-1A and B-2 do not prove lateral stability of BE. These three points divide the distance between E-S3 and E-N2 into 68.5, 57, 57 and 83 in segments. Holding the trial's peak 718,490 lb-in strong-axis moment fixed and applying the inherited flexural calculation at 50 ksi and Cb = 1 yields the following bounds.

| Credited intermediate points | Max gap, in | Trial W14×22 | W12×19 pair with lighter package |
| --- | ---: | ---: | ---: |
| All three | 83 | 59% | 88% |
| Omit B-1A | 114 | 72% | 124% |
| Omit B-1 | 125.5 | 79% | 144% |
| Omit B-2 | 140 | 95% | 170% |
| None | 265.5 | 250% | 400% |

Each option uses its own peak moment. This test does not relocate that peak or recalculate the actual moment diagram for each segment. Verify force transfer and effective bracing at the compression flange in both directions, including twist restraint of the incoming beams, joist blocking and the assumed B-2 36 in length. See [AISC Appendix 6](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_march-2021.pdf#page=295).

BWI post peak compression rises from 27.28 to 29.77 kips, with S2 reaching 19.38 kips. W4 reaches 20.90 kips uplift with 9.99 kips simultaneous shear. At R = 2 the uplift reaches 35.78 kips and BR-W-2 reaches 96.5%. Verify both bases, anchors, overturning resistance, foundation stiffness, diaphragm shear paths, collectors, gussets and current seismic criteria. The inherited R = 3.25 and alternative R = 2 runs establish no system eligibility. Peak primary loft horizontal component changes from 0.415 to 0.422 in, then 0.442 in for the lighter package. These movements are unamplified. [Support forces](../../viz/20261211.09-independent-loft/support-forces.csv) use global east, north, up, in lb. Use one combination at a time.

## Pricing order

1. Obtain installed prices for the B-2 upgrade and both movement joints. Compare a standard guide or sliding bearing with the cost of deliberate positive ties and the required upper support reinforcement. Verify supplier roof reactions, local force transfer and bearing locations. A captured block needs a practical split or insertable assembly, retention, access, wear protection and a verified way to accommodate rotation.
2. With the guides, price W8×18 at E.top, W.top, CT.top and R-W4. Keep Cross W and Cross E as W8×24. Rework fascia, seats and bearing elevations before a section change. The four W8 substitutions save 442 lb nominal, or 372 lb including B-2.
3. Separately price twelve HSS5×5×3/16 substitutions with N2 and both guided posts retained at ¼ in. The net saving including B-2 is 381 lb. Check local wall failure modes, brace loads, bolt bearing and base plates, especially at W4. See [STI HSS connection limits](https://steeltubeinstitute.org/resources/hss-reference-guide-no-4-hss-connection-limit-states-and-limits-of-applicability/).
4. Combined net saving is 823 lb versus accepted before fittings, cuts and labor. The main member screen peaks at 78.0%, the R = 2 sensitivity at 94.5%. The W12×16 BE options exceed 111% and engage the stop. Paired W12×19 leaves about 0.020 in of nominal travel and relies heavily on the intermediate braces. A W12×19 R-W1 alone adds 61 lb saving but requires five seats to be reworked. A lighter trolley girder changes wheel fit. See [prior interference tests](../20261211.08-east-beam/README.md). No dollar savings inferred.

## Analysis and geometry

The 17 options cover stowed and deployed equipment, each at 5 and 20 kip/in upper deck stiffness. All add a separate R = 2 deployed 20 kip/in sensitivity. The main guide and lighter option also cover lift in seismic combinations, lower loft stiffness and coastal exposure. Each of the 91 solves includes 59 strength and nine service combinations. Checks include convergence, full free DOF residuals, force and moment balance, local post force equilibrium, contact law, solver sections, all 12 supports and service movements. The first four runs govern the 191 viewer colors. Unbraced length warnings persist. See [checks.csv](../../viz/20261211.09-independent-loft/checks.csv). Ratios are preliminary member checks. Elastic factors describe the active contact branch only.

- Solver axes are east, up, south. The separate nodes are 8.75 in above the loft work lines. Each foot can rotate, with near-rigid horizontal translation springs at 1,000 kip/in. The beam receives the offset couple. A 10 kip/in horizontal sensitivity gives 0.764 in E.W3 opening. Bearing or an engaged upper stop uses 10,000 kip/in penalty stiffness. Open axial stiffness is zero. The active branch is solved separately per combination with geometric stiffness updated. The free case suppresses both vertical stops. Negative free motion only defines a diagnostic limit.
- Fitted datums use the matching free stowed S1 position, reset once for each deck stiffness and held through deployment. The additional ¼ in starting offset is illustrative. The tests approximate the effect of setting the stop at different points. They omit temporary shoring, component-by-component installation, compliance of the bearing itself, dynamic impact and accumulated permanent movement. Each guide has 50 lb added dead allowance split between the two nodes. Original gross unbraced post lengths are retained in screening. Guide CSV vectors use solver local end conventions in lb and lb-in. Positive contact force means bearing on the beam. Positive head axial force is tension. The foot vector also includes the pin-side load. The contact field isolates force transmitted to the beam.
- Relative vertical deflection uses 65 stations per element, subtracting the chord between deformed supports. Compare S6, S2 and the pointwise difference S2 minus S1, including H when applicable. End actions use the converged solver. Section trials retain original analysis work lines. For B-2 the finished top is at 118.50 in and underside at 106.30 in. The physical centroid is 0.10 in below the analysis axis. Resolve that eccentricity during final design. Properties follow the retained [AISC shapes database](https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/).
- The two cut B-2 sections, four bolt groups and plates, 29 seats, two hollow post ends and ten guide pieces replace or add 50 displayed objects. Check 439 intended contacts and the existing roof conflict list. The model has no new static frame overlap above 0.001 in³ and no overlap with floor solids for changed parts. Wall-envelope overlap at B-2 increases about 8.72 in³. Review wall pockets and access, storage, glazing, roof surfaces and 236 existing roof pairs with the supplier. The inherited crane display meshes are excluded from the solid collision test. The guide fit remains inside the existing post envelope at rest.
- The first straight fork overlapped at eight clerestory positions. The revised concept passes 41 straight travel samples per guide and 1,088 rotation and travel checks using the displayed meshes, including upper and lower stop tests. The guide housing is the reference frame. Apply relative rotations at the spherical center, clip penalty penetration at contact and idealize horizontal restraint as rigid for fit. The inner race is bounded by its circumsphere. Mesh clearance is for display. This check omits deformed adjacent parts, fabrication tolerances, pin stress, welds, local instability and full assembly sequence.

## Reproduction

Use the [coordinated solver environment](../20261211.06-coordinated-frame/README.md), the [east study section catalog](../20261211.08-east-beam/shapes.py), OpenSCAD, manifold3d, trimesh and Node. Run in this directory. Keep the free option ahead of fitted and offset. Raw outputs go to scratch.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
scratch=$(mktemp -d)
for option in $(python -c 'from loft import OPTIONS; print(*OPTIONS)'); do
    python loft.py "$scratch" "$option" || exit 1
done
python loft_report.py "$scratch"
python verify.py
```

The [release](../../viz/20261211.09-independent-loft/README.md) is separate from the accepted viewer. The verification script works from the checked-in release without solving again.
