# Upper roof cap · tapered rafters versus hip trusses

[Open the garage roof in 3D](../../viz/20261207.05-roof-framing/garage-3d.html). The viewer shows the accepted roof skin over four simple north–south tapered trusses, with the solid-web rafters as an alternate. The simple trusses are a new geometry concept. The four-hip calculations below document the earlier experimental network. The solid-web CAD option now follows each local hip profile with a level bottom flange. The 4-to-10 in. beam calculation below is the earlier idealized sizing study.

![Side-by-side roof plans and member profiles](roof-options.svg)

Both trials keep the accepted cap outline. The bearing lines are 197 in. apart north–south. The hip cap rises 18 in. to a short east–west ridge. The solar slope and the east lean-to are outside this comparison.

## Tapered-web north–south rafters

The trial uses seven simply supported primary members, with half tributary width at the side edges. The elastic beam model has a constant trial flange width and plate thickness. The web depth grows from **4 in. at each bearing to 10 in. at midspan**. Under the same uniform load, the full-width interior rafter deflects **0.49 in. at midspan**, about L/400, compared with **0.29 in.** for the constant 10 in. profile with the same flange and web thicknesses. The seven tapered members weigh about **442 lb**, compared with **530 lb** for the constant-depth reference. That is a **17% reduction within the primary-member comparison**. The primary-member weight excludes the collectors, purlins, bridging, and connection plates. The illustrative plate thicknesses have not been checked for web buckling or support bearing, lateral-torsional buckling, attachment, or uplift.

The rafters put about **8 kip on each bearing line** under the common factored roof gravity load, or about **1.3 kip at each end of an interior rafter**. The south bearing line is the clerestory at Y = 71 in. The north line is the north eave. The load still needs to travel through those frames and into the posts.

## Four tapered hip trusses and the ridge

The hip scheme follows the sloping cap and uses an axial steel network with a short ridge, lower chords and ties, and roof-plane bracing. It sends **3.9–4.1 kip per corner** under the same illustrative cap gravity load. In the first uniform-tube trial, the controlling hip web reaches a **1.16 axial demand/capacity ratio** under the model’s full-length compression check. The next size tested for the hip chords and webs brings it to **0.58**. The resulting space-truss takeoff is about **1,225 lb** including the modeled ridge, perimeter, and ties. This is a trial of the particular truss and tie arrangement, with purlins, joints, erection restraint, and uplift design outside the estimate. The axial check assumes pinned ends and full member buckling lengths. [Hip form and tie sensitivity](../20261207.03-hip-roof-trusses/README.md)

The truss transfers load more directly to the four corners, but **two corners still bear on the loft frame** at W2 and E.clerestory. The ridge and ties do real work. The roof-only model requires a stable triangulated tie plane to keep gravity thrust out of the supporting frame.

## What moved in the full-frame gravity test

I rerouted the accepted upper cap’s dead and roof live loads to the two proposed bearing layouts, holding their total equal to the accepted case. This isolates the receiving-frame gravity path. The full frame retains its existing roof-member stiffness and self-weight. It does not model the candidate roof systems as replacements, and the resulting drift ratios and member checks cannot verify their lateral systems.

| Receiving-frame result | Accepted | Tapered rafters | Four hips |
|---|---:|---:|---:|
| CT.top clerestory beam | 47% | 67% | 25% |
| W2 upper corner post | 44% | 51% | 46% |
| E.clerestory upper corner post | 39% | 39% | 41% |
| W3 west post | 76% | 72% | 71% |
| E.top east roof edge | 90% | 88% | 87% |

The tapered system is the lighter primary-member trial. The hip system produces the clearer shift away from the clerestory beam, with a heavier trial takeoff. The weights have different boundaries because the modeled space truss includes ties and perimeter bars, while the tapered beam takeoff excludes its collectors. Neither roof is selected for the accepted model.

## Reproduce

From the repository root, use the garage Python environment and run `python studies/20261207.04-tapered-roof-comparison/compare.py` and then `python studies/20261207.04-tapered-roof-comparison/draw.py`. [Calculation results](comparison.json).

Build the roof-only OpenSCAD assembly and standalone three.js viewer with `python studies/20261207.04-tapered-roof-comparison/build_roof_view.py /tmp/garage-roof-3d`.
