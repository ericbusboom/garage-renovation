# East roof load path, N2 and steel weight · 11 December 2026

[Interactive comparison](http://127.0.0.1:8784/20261211.08-east-beam/) · [Release files](../../viz/20261211.08-east-beam/README.md) · [Accepted frame](../../viz/20261211.07-accepted-frame/README.md) · [Analysis basis](../20261211.06-coordinated-frame/README.md)

**Keep the accepted geometry and sections while the east load path is resolved.** This study changes neither the assembly nor its navigation. The results describe an idealized elastic model. No connection, support, deletion, material order or fabrication has been approved.

## What loads E.top

Both roof beams are W8×24, 197 in long, with the same assumed 197 in unbraced length. The viewer selects the highest demand/capacity ratio independently for each member over four runs. E.top reaches 57.5% in C2 at 5 kip/in deck stiffness. W.top reaches 19.5% in C3 at 20 kip/in. Both are stowed. Comparing simultaneous loads confirms the difference.

| Stowed crane, 5 kip/in upper deck | E.top | W.top | E.W3 | W3 | E.clerestory | W2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C2, 1.2D + 1.6L + 0.5Lr | 32.98 | 8.25 | −8.99 | +2.37 | −3.53 | −0.52 |
| Same with loft live L removed | 6.58 | 5.13 | −0.56 | +1.85 | +1.84 | +0.90 |
| L alone, 100 psf on five floor surfaces | 16.49 | 1.94 | −5.27 | +0.33 | −3.37 | −0.89 |
| Roof live Lr alone | 1.85 | 2.58 | +0.20 | +0.81 | +1.59 | +0.89 |
| C3, 1.2D + L + 1.6Lr | 24.81 | 9.93 | −5.61 | +3.07 | +0.25 | +0.99 |

The first two columns give maximum absolute local Mz at analytical segment ends in kip-ft. The other columns give axial load in kips just above loft level, positive in compression. D includes stowed equipment. Dead and live loads are solved together where shown. Separate nonlinear response maxima cannot be added. The extra 41.90 kips of unfactored loft live load follow the existing floor surfaces. Verify areas and storage patterns before relying on that distribution.

W3 continues to grade. E.W3 begins at B-2, 36 in inboard of BE. The B-2 post is at BWI on the other side of this span. The modeled C2 vertical movement at the foot of E.W3 is 0.557 in downward versus 0.001 in at W3. The east tube stretches and pulls upward on B-2. Its head pulls down on the roof joint by 9.85 kips. E.top has its maximum end moment immediately north of E.W3. E.clerestory begins on B-1 and also connects to the sloping roof and transverse truss. Under C2 it has 3.53 kips of tension at the foot and 3.28 kips of compression at the head. Its foot force cannot be added directly to E.W3 as a roof point load. W2 begins on BW. The west braces and east transfer framing are different too.

[Signed foot forces](../../viz/20261211.08-east-beam/post-forces.csv) from 59 strength combinations in each primary run show tension in E.W3 in all 236 observations, 0.27–9.07 kips. E.clerestory reverses, with 149 tension observations and a 3.82 kip maximum pull. These counts describe combinations, not probabilities. Direct inspection of the accepted meshes confirms touching surfaces. The solver shares translations and rotations at the feet, and uses roof offsets. Contact in CAD gives no verified tension or moment capacity.

| Stowed diagnostic at 5 kip/in | C2 E.top / W.top, kip-ft | S2 B-1 / B-2 relative sag, in |
| --- | ---: | ---: |
| Accepted joints | 32.98 / 8.25 | 0.512 / 0.507 |
| Both feet pinned with vertical ties | 33.38 / 8.03 | 0.597 / 0.555 |
| Same, E.W3 free vertically | 12.38 / 7.96 | 0.531 / 0.808 |
| Same, both free vertically | 6.79 / 7.61 | 0.728 / 0.808 |

These are sensitivity tests. The last two release local axial translation at the specified post feet in both directions, keeping transverse and torsional continuity. They omit geometric stiffness of just the open first segments so relative gap movement cannot create fictitious axial strain. They retain actual elastic stiffness elsewhere and applied member weights. There is no compression-only contact, gap closure or installation sequence in these tests. S2 sag is sampled relative to the line from BWI to BE. A bending pin alone retains the hanging action.

**Next review.** Reconcile both end details and the BE.upper intersections with the structural engineer and roof supplier. Establish whether the floor may hang from the upper frame. If so, verify the full force path, including local flange, web, HSS wall, weld and attachment demands at both ends. If bearing is intended, rerun with contact, gaps, the separate lateral restraints, and loads applied in construction sequence. Recheck B-1, B-2, BE, N2, E.top, roof bearings, service deflections and the lateral system. Reconcile analytical connection assumptions with [AISC 360-16 Section B3](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_march-2021.pdf#page=71) and [STI guidance on HSS moment transfer](https://steeltubeinstitute.org/resources/wide-flange-beam-hss-column-moment-connections/). The project screening basis still needs current permit review.

## North posts

N-M is HSS3×3×1/8 from B-N to R-W4. The upper diagonal BR-NU-1 shares its foot work point and has a modeled gusset against N-M. The governing case at 13.4% is C4, deployed crane and 5 kip/in deck. Holding all other C4 factors fixed and adding WX+.pi increases the midheight absolute local My from 0.041 to 0.604 kip-ft. In the same run, wind-free C3 puts 2.44 kips of compression at the foot. The displayed family identifies one controlling combination. Removing N-M would also change the brace detail.

In stowed C2, the base reactions of N2 and E-N2 are 17.22 and 2.24 kips. N2 runs all the way to E.top and R-W4. E-N2 ends at BE and B-N, 36 in farther east. Splitting N2 with both loft ends pinned takes its upper foot moment from 2.33 to zero while the head stays near 19.45 kip-ft. Its four-run peak changes from 70.6% to 70.0%. Releasing the head alone cuts N2 to 16.2% but increases the trial northwest hip bottom chord from 83.3% to 94.9%, and from 97.1% to 108.3% in the separate R=2 sensitivity. Keep N2 continuous in the comparison baseline. Revisit it after the east connection and actual supplier roof stiffness are known.

## Weight and fit

The two W14×22s have separate histories. [The prior east frame](../../archive/20260924.01-viz-cleanup/legacy-structural-analysis/s3-removal/door-frame/west-column-options/rafter-bay-revision/brace-reduction/continuous-east-posts/w6x8p5-simple.json) put BE at 122.8% as W12×16. Changing BE and E.top together reduced BE to 58.0% in that earlier layout. [The S3 removal study](../../src/structural-analysis-v6/s3_report.py) increased R-W1 to W14×22. The following comparisons use the current supports and loads.

| Independent trial or package | Nominal lb saved | Main constraint |
| --- | ---: | --- |
| W.top, CT.top and R-W4 at W8×18 | 344 | Seat, bottom elevation and fascia changes |
| Twelve HSS5×5×3/16, retaining N2, E.W3 and E.clerestory | 451 | HSS walls, local load transfer, braced posts and bases |
| Those two changes together | 795 | Primary peak 81.5%, R=2 test 95.9%. Peak loft translation component rises from 0.415 to 0.435 in |
| Same plus both crane rails at W8×18 | 992 | Wheel geometry and runway checks |
| All six W8×18 only | 640 | E.top exceeds the screen at 103.9% |
| All six W8×21 only | 320 | E.top 81.9%, trolley and fascia rework |
| All 15 five-inch posts at HSS4×4×1/4 only | 540 | Northwest trial chord 100.7% at R=2, all post interfaces change |
| BE W12×16 and R-W1 W12×19 only | 227 | BE 67.6%, R-W1 69.8%, N2 80.3%, fit and restraint |
| W12 pair plus 992 lb package | 1,219 | Northwest trial chord reaches 100.09% at R=2 |

Use the 795 lb case for preliminary pricing, retaining both rails and the three highly loaded east posts. No dollar savings assumed. Even low-ratio W4 sees 20.1 kips modeled uplift in the baseline. The [W8 fascia concept](../20261209.08-w-beam-roof-fascia/README.md) aligned the six beams. W8×24 and W8×15 have the same 0.245 in web. At fixed top elevation, W8×18 drops the rolling surface 0.28 in and cuts the projected overlap per roller from 2.05 to 1.425 in. W8×15 leaves 0.81 in. Verify local flange effects, trolley compatibility, uplift, fatigue and dynamics with the supplier. The [ASME B30.17 scope](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails) includes runway systems. These shape tests give no equipment rating.

B-SO is already W12×16. BE is at loft level and R-W1 is at the higher sloping roof. Both are W14×22. Reducing just BE saves 166 lb but raises N2 from 70.6% to 80.3% and BE S2 sag from 0.238 to 0.353 in. Reducing both to W12×16 puts R-W1 at 96.1%. An unchanged-axis W12×16 BE intersects six incoming ends and eight ribs. Three bearings and twelve rafter seats lose 0.85 in. R-W1 loses contact at five shoes with either W12 and retains a slenderness warning.

Verify the assumed BE lateral restraint first. Holding the controlling strong-axis moment fixed and changing only the unbraced length from 83 to 265.5 in takes the flexural ratio from 0.37 to 1.55 for the baseline and 0.61 to 3.15 for BE W12×16. This is a bounding calculation at one demand station. It does not establish that the long unbraced length applies. Check effective brace locations, strength and stiffness for each compression flange, including moment reversals, per [AISC Appendix 6](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_march-2021.pdf#page=295).

## Reproduction

Use the [coordinated solver environment](../20261211.06-coordinated-frame/README.md), Node, manifold3d, and the retained [AISC v16 workbook](../20260908.03-structural-analysis-v3/sources/aisc-v16.xlsx). Run from this folder. Scratch models stay outside the repository.

```sh
export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
scratch=$(mktemp -d)
for trial in $(python -c 'from screen import CHANGES; print(*CHANGES)'); do
    python screen.py "$scratch" "$trial"
done
for trial in $(python -c 'from results import EXTRA; print(*sorted(EXTRA))'); do
    python screen.py "$scratch" "$trial" --cases deployed-20-reduced
done
for trial in accepted deployed hinge free3 freeBoth; do
    python paths.py "$scratch" "$trial"
done
python results.py "$scratch"
python verify.py
```

The 23 options each use stowed and deployed crane states and both 5 and 20 kip/in upper deck assumptions. Every primary baseline ratio and governing combination is compared to the prior solver record. Thirteen options include a separate deployed 20 kip/in R=2 run, including the retained baseline. The 105 summaries each include 59 strength and nine service combinations. Five separate diagnostic runs add five isolation cases each. Only force and movement comparisons use these extra cases. Local positive axial force at the lower end means compression. Reported moment magnitudes use absolute local values. The 83 in BE check and the estimates of alignment loss are distinct from the fixed-axis section trials.

Checks cover solver convergence, section assignment, reactions, force and moment balance, releases, archived end vectors, CAD contacts, report contents and JavaScript syntax. The inherited code checks and deck, foundation, crane and supplier assumptions remain preliminary. The strength ratios exclude connection design and do not establish seismic eligibility. Trial steel weight uses nominal section differences at modeled lengths, excluding cut adjustments, connection changes and erection labor.
