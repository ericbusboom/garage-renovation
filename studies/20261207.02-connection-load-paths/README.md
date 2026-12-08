# Garage roof joint and load-transfer trials

[Accepted assembly](../../viz/20261207.02-openscad-garage/garage-3d.html) · [Roof joint trial](../../viz/20261207.04-connection-load-paths/garage-3d.html) · [Hip truss concept](../20261207.03-hip-roof-trusses/README.md)

## Where the accepted demand comes from

At the original governing stations, removing loft live load from the factored gravity combination reduces main-axis bending from **19.6 to 4.0 kip-ft** at W3 and **14.5 to 3.3 kip-ft** at E.top. The remaining load includes the full factored dead load and roof live load. Local torsion in the governing combination is **0.06 kip-ft** in W3 and **0.56 kip-ft** in E.top. A targeted torsion-only release at the west end of R-W3 and the north end of E.top changes the whole-member utilization by less than 0.2 percentage points at both highlights. The model points to loft-driven bending transferred through the joints.

## Connection options

| Trial | W3 | E.top | B-2 | Worst wind drift | Preliminary screen |
|---|---:|---:|---:|---:|---|
| Accepted | 76% | 90% | 64% | H/414 | Pass |
| Torsion release only at the two roof connections | 76% | 90% | 64% | H/414 | Pass |
| Release bending at B-2’s west end where it meets W3 | 38% | 92% | 74% | H/404 | Pass |
| Release bending at R-W3’s west end where it meets W3 | 68% | 84% | 66% | H/407 | Pass |
| **West roof release plus main-axis release at E.top’s N2 end** | **71%** | **63%** | **69%** | **H/406** | **Pass** |
| Same west roof release, with both bending axes released at the E.top north end | 71% | 63% | 69% | H/393 | Drift |
| Release E.top bending at all three posts | 77% | 5% | 68% | H/372 | Drift |
| Release E.top at all three posts and add one east-wall diagonal | 61% | 9% | 57% | H/385 | Diagonal and E.slope exceed capacity, drift |

The highlighted case releases both bending rotations of R-W3 at the west post and only local `Rz` of E.top at N2. E.top retains its other bending restraint, its axial load path, and torsional restraint. The highest member ratio moves to **BWI at 86%**, and no modeled span-deflection limits are exceeded. The H/406 wind drift leaves a small margin over H/400. The alternative that drops W3 to 38% shifts demand to B-2 and E.top. The added diagonal routes load into the east-wall system and overloads the trial diagonal and E.slope.

The models retain the accepted member sizes and load assumptions. The brace trials add the stated diagonal to otherwise identical copies. These ideal releases are screening assumptions. A one-axis release needs a connection with the modeled stiffness and force-transfer behavior, verified together with the adjacent HSS, welds or bolts, torsion restraint, and erection conditions. [AISC connection provisions](https://www.aisc.org/globalassets/aisc/publications/standards/a360-16w-rev-june-2019.pdf#page=71) · [PyNite release definitions](https://pynite.readthedocs.io/en/latest/member.html)

## Reproduce

```sh
python studies/20261207.02-connection-load-paths/screen.py
python studies/20261207.02-connection-load-paths/build_view.py /tmp/garage-connection-trial
```

[All 14 trials and gravity sensitivities](screening.json). The viewer is a separate release colored from the selected trial’s own rerun.
