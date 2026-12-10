# Bridge end truck hoist at the north loft door

**December 9, 2026 · Concept revision**

[Moving 3D model](../../viz/20261209.15-bridge-end-truck-hoist/garage-3d.html) · [Plan, elevations and rear stop section](../../viz/20261209.15-bridge-end-truck-hoist/bridge-end-truck-hoist.pdf) · [Original carriage study and static reactions](../20261209.14-rolling-cantilever-hoist/README.md)

One continuous underhung bridge end truck runs north–south on each of Cross W and Cross E. The front and rear wheel stations are 60 in apart, and each station has wheels on both sides of the girder web. The wheel treads run on top of the girders' bottom flanges. Two east–west crossmembers connect the trucks at their wheel stations. Their top surfaces are flush with Cross W and Cross E. The 120 in red boom bolts directly against the underside of the crossmembers. The blue manual push trolley rides the boom's lower flange, with its hoist attachment below. Eric's photos establish the layout and orientation. Dimensions for the kit, its attachments and the blue trolley remain estimates pending a supplier drawing.

## Height and travel

| Model check | Result |
|---|---:|
| Cross W, Cross E and crossmember top | +238.25 in |
| Crossmember underside and directly attached boom top | +228.00 in |
| Existing upper door head | +225.75 in, 2.25 in of overlap with the boom |
| Upper door head extended to north fascia soffit | +230.32 in, 2.32 in of nominal vertical clearance |
| Raised hook above loft deck, from the placeholder envelope | 76.75 in |
| Front end truck tip to inside fascia flange at full deployment | 1.25 in nominal |
| Outer hook beyond north post face | 35.5 in |
| Stowed boom tip behind inner leaf | 5.5 in |

The illustrative crossmembers are 10.25 in deep, so their undersides are 2.32 in below the runway undersides while their tops line up. Matching the crossmembers' undersides exactly to the runways with the direct connection would leave zero nominal clearance at the fascia. The taller upper opening now matters. The modeled high opening trims the existing head infill beneath the steel. A door head, finish, seal or hardware projecting into the opening would use some of the 2.32 in. Account for tolerances, relative deflection and the full swept envelope, including the end truck bumpers and runway fasteners. Actual truck geometry may reduce the available stroke and reach.

## Rear screw stops

The drawing shows one upward-adjusting pad on each rear end truck, directly under its runway's lower flange. The bracket moves with the truck. During empty carriage travel the pads are retracted. At deployment the pads are shown touching the flange undersides, where they could give the rear wheel stations a separate path for uplift. The 3D checkbox shows the two pad positions. The drawing leaves screw, bracket and pad details open.

At this reach, the ideal static increment from a 1,000 lb vertical hook load is 1,800 lb downward at the front row and 800 lb upward at the rear row. The geometry retains the original lever arms. The rear pads' actual forces depend on load sharing, equipment weights, engagement and deflections. Check the pad and screw, bracket and its connections, local flange bending and the runway connection reactions as one load path. A separate positive travel lock carries longitudinal forces. Any end truck or adapted trolley should be reviewed in the combined system for both directions of load, including unbalanced engagement and racking. Confirm the equipment and rating with the crane supplier and structural engineer. [ASME B30.17 application to end trucks and underhung cranes](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails) · [ASME NUM-1 construction rules](https://www.asme.org/codes-standards/find-codes-standards/rules-for-construction-of-cranes-monorails-and-hoists-%28with-bridge-or-trolley-or-hoist-of-the-underhung-type%29)

## Rebuild

Run `python studies/20261209.15-bridge-end-truck-hoist/build.py` from the garage repository with ReportLab installed. The script reuses the original crane study's geometry basis and viewer.
