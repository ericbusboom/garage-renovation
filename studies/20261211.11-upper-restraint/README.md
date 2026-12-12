# BE.upper restraint and seat height · December 11, 2026

[Interactive comparison](../../viz/20261211.11-upper-restraint/index.html) · [Clerestory in the complete W12 trial](../../viz/20261211.10-east-transfer/match19/garage-3d.html#cler) · [Basis and alternatives](../20261211.10-east-transfer/README.md)

## Recommendation

Carry W12×19 for R-W1, B-2 and BE.upper into joint review. Keep the independent loft, outer W14×22 BE and existing W12×16s. This preserves the trial geometry and needs no guided loft joint. Start with E.clerestory and E.W3 before adding diagonals, changing the beam or counting on rafter restraint. The trial adds about 128 lb over the accepted assembly before detailing. Price the joints and any local reinforcing with the steel.

The most important uncertainty is how much the beam twists when the posts pull or push on its top. The original pin at the beam center misses that lever arm. Use the raised seat for subsequent trials, with stiffness supported by actual details. The assumed ½ in seat marks space for design. The nominal 5 in post is wider than the 4.01 in flange. No plate, bolt group, weld or stiffener is sized here.

| BE.upper post bases | Prior method | Full span with gradient | Clerestory lateral brace only, Cb = 1 | Service twist | Factored twist |
|---|---:|---:|---:|---:|---:|
| Pin on beam axis | 119.7% | 81.1% | 81.8% | 1.54° | 2.53° |
| Pin 6.6 in above axis | 117.3% | 79.1% | 81.4% | 2.44° | 5.07° |
| Both raised seats resist roll | 115.8% | 77.8% | 79.8% | 0.31° | 0.75° |

Each cell is the peak of four primary second-order frame runs. Ratios screen axial load, bending and shear. The gradient and lateral-brace checks are separate alternatives. Both assume adequate end restraint and omit combined torsion. The angles are peak absolute node rotations. No rotation limit has been established. A large rotation also calls the small-displacement assumptions into question.

## Joint work in priority order

1. **[E.clerestory](../../viz/20261211.10-east-transfer/match19/garage-3d.html#cler), 68½ in from S3.** Check transfer of lateral force near the compression flange, post bending, post torsion and local web and flange response. Follow reactions through the top connection, roof and return framing. The projected lateral path reaches 7.09 kip/in against a preliminary 3.36 kip/in target before slip. Including connector flexibility in series can consume this margin. The post also sees both compression and tension.
2. **[E.W3](../../viz/20261211.10-east-transfer/match19/garage-3d.html#post), 182½ in from S3.** Verify a continuous tension connection through both ends. It takes 0.13–2.11 kip tension in the primary strength cases with roll resisted. Bearing alone cannot provide this. Its isolated lateral path reaches only 0.05 kip/in against 2.77. It can still help resist rotation. No individual rafter exceeds 26% of its corresponding stiffness target. Group restraint requires supplier confirmation.
3. **[S3](../../viz/20261211.10-east-transfer/match19/garage-3d.html#south) and [N2](../../viz/20261211.10-east-transfer/match19/garage-3d.html#north).** Verify end roll restraint, bearing and load transfer into the full frame. S3 starts on B-S. R-W1 reaches 70.0% with its current ends and 98.5% with released bending in study 10. Check both end moments and the five roof shoes. The full-length slenderness flags remain, about 299 for R-W1 and 323 for BE.upper. Retain the outer BE until its restraint and fit-up are resolved.

The raised pin releases both bending rotations of the posts. The restrained case ties only the rotation about the beam length to the post foot while retaining the in-plane release. Both cases retain post-axis torsion. In the restrained case the peak factored roll moments are 0.448 and 0.151 kip-ft at the clerestory and E.W3 respectively. Peak post-axis torques reach 1.30 and 0.52 kip-ft. With raised pins the corresponding torques reach 1.94 and 1.12 kip-ft. Design from simultaneous vectors. These maxima can occur in different combinations.

## Checks and assumptions

- Reuse the study 10 matched geometry. Three boundary conditions × two crane states × two deck stiffnesses (5 and 20 kip/in) give 12 primary runs with inherited R = 3.25. Three additional deployed 20 kip/in runs use R = 2. Each includes 59 strength and nine service combinations. The inherited diagnostic remains outside the reported envelopes. The raised pin peaks in service wind S5. Restraining both feet shifts peak service twist to S4. BR-W-2 reaches 94.9% in the separate R = 2 test. Verify site loads, code edition, seismic system, drift, all collectors, support uplift and foundations separately.
- The original calculation uses Cb = 1 over 265½ in. Evaluate the full-span moment diagram in each combination per [AISC 360-16 F1 and F2](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_march-2021_linked.pdf#page=103). With [tabulated section properties](https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/) rts = 1.02 in and ho = 11.9 in, the original pin gives 120.3% at Cb = 1 and 81.1% with the gradient. Retaining the earlier property approximation gives 119.7% and 80.7%. The raised pin reaches 16.89 kip-ft near E.clerestory in C3 with Cb about 1.51. For hypothetical brace points use the original capacity routine with Cb = 1 on individual segments. Axial capacity retains the full length. The 197 in longest segment requires an effective clerestory brace. The 114 in two-brace assumption is unsupported.
- For each attachment apply a unit lateral force and balancing end loads in simple-span proportions. Remove girder weak bending and torsion, retain the rest of the garage and in-plane compliance, release the other intermediate lateral attachments and hold interior rotations fixed. A second calculation frees interior rotations and applies the force at each post seat with reactions at the end flange centroids. Results differ by less than 1%. All projections assume ideal local transfers.
- For a preliminary single-curvature point-brace target combine [Appendix 6.3](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_june-2018.pdf#page=299) and [6.4](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16-spec-and-commentary_june-2018.pdf#page=302). Use the shorter adjacent span L, Cd = 1, modeled flange spacing h = 11.85 in, and separate primary maxima M = 202,625 lb-in and P = 202 lb. Compare against (10M/h + 8P)/(0.75L) in lb/in, plus an additional stability force of 0.02M/h + 0.01P ≈ 344 lb alongside the joint loads. Check compression on either or both flanges, local distortion, load height and reversal explicitly. The R = 2 test has local reversal and is excluded from that comparison. This screen gives no torsional-brace qualification.
- Condense all other frame degrees of freedom to six at each of sixteen stations. Subtract BE.upper before adding its independent beam matrix. Keep intermediate girder nodal inertia and distributed loads on the girder side of the virtual connections. End loads stay with the supporting frame. Use first-order solutions for the spring and elastic stability comparisons. No spring to ground is introduced. For illustration, 1,000 kip-in/rad at the clerestory alone, E.W3 alone or both gives 1.11°, 2.11° or 0.35° against 2.39° with both released. Free end warping with girder warping stiffness included gives 0.69°, 1.33° or 0.31° against 1.87°. Releasing post-axis torsion in the raised pin model increases the first-order peak without warping to 3.35°. Obtain real moment–rotation behavior and the roof and glazing movement limits before relying on any result.
- The elastic stability probe uses cubic Hermite lateral displacement and roll with free warping, Cw = 131 in⁶, and first-order internal actions. It includes a destabilizing height term for downward point loads at half depth and ignores favorable axial tension and upward load effects. An eigenvalue measures an ideal elastic critical load multiplier for that stress field. It supplies no resistance factor, imperfection or yielding model, construction-stage check, connection strength or seismic qualification. The constant-moment fork-ended benchmark gives 197,228.89 versus 197,228.88 lb-in analytically. The controlling result for each setting changes by less than 0.3% upon mesh refinement. The zero-stiffness rotational model reproduces the separate raised pin solution at first order.

## Analysis files

See [release manifest](../../viz/20261211.11-upper-restraint/manifest.json). Loads use lb, lb-in, inches and radians unless labeled. Angles use degrees. A positive local post Fx at the i end indicates compression. Use one combination and run for concurrent actions.

- **runs, strength, angles, girder** cover envelopes, individual combination checks, signed station rotations and element actions. Sagging Mz is negative. The plot reverses this sign. The solver uses 33 points per segment, with fewer points shown.
- **connections, rafters, supports, members** give local post foot actions (Mx about post, Mz along the beam line), global girder-side rafter link actions for raised pins, global support reactions and member screens including flags. Members retain the original capacity method. The prior [viewer](../../viz/20261211.10-east-transfer/match19/garage-3d.html#corner) retains its original results.
- **restraint, spring, elastic** give the projected lateral paths, finite rotational stiffness trials and first-order sensitivities. Blank free-rotation values apply to rafters. In results.json, null stiffness in options means the existing tie. Zero means release of that component. Lateral releases leave vertical support in place.

## Reproduce

Use the [study 10 environment](../20261211.10-east-transfer/README.md) with the same dependencies and OpenSCAD. From this folder run the following. The last command alone checks the retained release with standard Python and Node.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
scratch=$(mktemp -d)
for model in "" --seat --roll; do
    python collect.py "$scratch" $model || exit 1
    python collect.py "$scratch" --points $model || exit 1
done
python evaluate.py "$scratch"
python verify.py
```
