# Garage joint and weight review · Study 12

[Compare trials and price stock](index.html) · [Full opening in 3D](clearance-garage-3d.html) · [Lighter roof in 3D](garage-3d.html) · [Method, results and limits](../../studies/20261211.12-buildability/README.md) · [Accepted frame](../20261211.07-accepted-frame/garage-3d.html)

The W8×24 perimeter maintains the north opening and saves an estimated 175 lb. W8×18 would save about 619 lb while losing 0.21 in of clear height. Both include 94 lb of modeled connection hardware. End restraint, local strength, seismic behavior, bases, glazing and roof coordination still require engineering. These are separate trials. The accepted model and public website stay as selected.

Use **Whole frame** to restore context. Choose **S3 joint**, **E.clerestory**, **Rail end** or **Roof clips** for the trial steel. **Seat fit**, **Glass fit** and the lighter trial’s **North fit** show increased scene intersections in color against ghosted steel. Use **Assembly** for the surrounding garage. The **Color** menu includes the roof, with the full-span moment gradient used on BE.upper and R-W1. The upper beam reaches 129% or 127% with uniform moment. Neither alternative has verified restraint. The 3D viewers use Three.js from jsDelivr.

Use the W12 selector to see [W12×22 with the full opening](w22/clearance-garage-3d.html) or [W12×22 with the light rim](w22/garage-3d.html). These two additional models use uniform moment for the upper girders in the viewer. BE.upper reaches 99.0% and 97.4%, then 102.7% and 101.1% with softer joints. The first adds an estimated 23 lb. The second saves 421 lb. Both still require verification of restraint. The dashboard includes a like-for-like comparison using both calculation methods.

## [File inventory](manifest.json)

The top folder contains the 119 W12×19 runs. The w22 subfolder contains 23 W12×22 runs with the same file conventions. Files named **clearance-** refer to the W8×24 full opening. Their unprefixed counterparts refer to the lighter W8×18 rim. Shared comparisons use **clearance** and **repeat** respectively as the option identifiers.

| Files | Contents |
|---|---|
| results.json, runs.csv, options.json | 142 runs, 50 parameter settings across the two folders. Four primary runs for eleven settings. One primary for the early comparisons. See the primary counts in results. |
| members.csv, girders.csv, bounds.csv, weight.csv | Complete option member results with prior check, independent W12 screens, joint sensitivity and gross nominal weight comparisons. |
| geometry.json, stiffness.csv, envelope.csv | Work points, finite offsets and spring assumptions, four-run peak values in the viewer. The packed solids live in the HTML. |
| combinations.csv, actions.csv, supports.csv | Signed joint vectors, deformations, W12 check components and support reactions. Use matching run and combination for concurrent actions. |
| parts.csv, fit.json, contacts.csv, existing.csv, scene.csv | Added hardware weight, frame contact and access checks, inherited overlaps, and surrounding envelope conflicts with bounding boxes in inches. |
| stock.json | Illustrative nesting and purchased tube weights under three stock menus. |

Units are lb, in, lb-in and radians unless labeled. Angles in girder summaries use degrees. Joint actions are spring force K times child-relative deformation. Beam tabs use local x along the beam and y approximately up. Post x is vertical, y west and z south. Positive seat Fx is tension. The remaining connector axes use solver coordinates east, up and south. Support reactions are east, north and up. The file named bounds contains additional joint assumptions. It does not guarantee upper or lower limits. Physical verification, tolerances, rigging, roof submittals and connection design remain open.
