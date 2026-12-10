# Rolling cantilever hoist through the north loft door

**December 9, 2026 · Concept study**

[Move the carriage and hoist in 3D](../../viz/20261209.14-rolling-cantilever-hoist/garage-3d.html) · [Dimensioned plan and elevations](../../viz/20261209.14-rolling-cantilever-hoist/rolling-cantilever-hoist.pdf) · [Accepted frame geometry](../../viz/20261209.13-upper-north-brace/geometry.json)

The arrangement fits the modeled north loft opening in plan and has room to stow. For the 10 ft trial, the outer hook is **35.5 in beyond the north post face**. The deciding issue is the rear pair's uplift when the loaded hook is outside. The carriage needs an engineered way to transmit that uplift while keeping all four trolleys aligned, or a separate structural support that engages before lifting. An ordinary trolley's suspended-load rating does not establish its capacity for reverse loading.

## Layout and door clearance

- Two W8×24 roof-level girders, **Cross W and Cross E**, provide candidate runways. They run from y = 71 to 268 in, at x = 64.5 and 113 in. The trial boom is centered between them at x = 88.75 in. The four carriage trolleys carry two crossmembers, and the boom hangs below the crossmembers so its separate hoist trolley can run continuously on its bottom flange.
- The upper door is 83.01 in wide in the accepted geometry. The centered hook is 45.90 in from the west jamb and 37.11 in from the east jamb. These are centerline distances before accounting for the load, sling spread, door hardware or sway.
- The modeled upper head is z = 225.75 in and the steel soffit is z = 230.32 in. The trial shows a side-hinged upper leaf opening to the steel soffit by removing 4.57 in of head infill below the fascia. The placeholder boom top at z = 210 in is already 15.75 in below the existing head, so keep the shorter leaf as an option. Show actual hinge, latch, stop and hold-open hardware in the clearance model before choosing the door.
- The modeled loft surface is z = 119.25 in. The raised hook at z = 178 in is 58.75 in above that surface before rigging and load height. The hook can lower outside to the pickup elevation if the hoist has the required chain travel. To bring a load inside, its underside must clear the loft threshold and its rigging and top must fit below the moving crane equipment. A continuous ground-to-roof door in this bay crosses B-N and the loft deck and would require a separate framing study.

| Station, y in | Stowed | Deployed |
|---|---:|---:|
| Rear trolley pair | 146 | 198 |
| Front trolley pair | 206 | 258 |
| Boom tail | 140 | 192 |
| Boom tip | 260 | 312 |
| Hook at outermost position on boom | 254 | 306 |

The 120 in boom has a 6 in tail behind the rear pair, 60 in between pairs and 54 in beyond the front pair. A further 6 in from the tip is allowed for the hoist stop and hook offset. The leading trolley center is held 10 in back from the runway work point so the trolley's assumed 4 in forward envelope stops 2.75 in short of the inside edge of the transverse fascia flange. The actual wheelbase, stops, runway end connections and fastener clearances determine that setback. Carriage travel is 52 in. Stowed, there is 5.5 in from the tip to the modeled inner door plane. Deployed, the tip is 41.5 in past the post face and the hook is 35.5 in past it, or 38.5 in past the modeled wall skin.

## Static load path

For a vertical load increment **P**, hoist overhang **e** measured from the front pair, and row spacing **S**, the signed loads applied to the runways are **front = P(1 + e/S)** and **rear = −P(e/S)**, with downward positive. The moment at the front pair from that load is **P × e**.

| Hook location, relative to front pair | Front load | Rear load |
|---|---:|---:|
| 60 in behind, over rear pair | 0 | 1.00 P down |
| 30 in behind, between pairs | 0.50 P down | 0.50 P down |
| Over front pair | 1.00 P down | 0 |
| 12.5 in ahead, at north post face | 1.21 P down | 0.21 P up |
| 48 in ahead, maximum hook reach | 1.80 P down | 0.80 P up |

For every **1,000 lb applied at the outer hook**, the increment is 1,800 lb down at the front pair, 800 lb up at the rear pair and 4,000 lb-ft of boom moment at the front pair. Symmetric static sharing would give 900 lb down and 400 lb up per runway. Actual sharing depends on stiffness, tolerances, wheels, twist and lateral loading. A simple-span check over the 197 in runway work-point span gives about 596 lb down at the north bearing and 96 lb up at the south bearing **per runway** from this idealized 1,000 lb increment. The combined building model and connections determine actual support loads.

The moving hoist's own weight follows the same lever arm as the hook. A uniformly weighted boom in this geometry puts 90% of its dead weight on the front pair and 10% on the rear pair. Add crossmember and carriage dead weights at their respective rows. Evaluate empty and loaded operation, wheel-load redistribution, hoist impact, wind and sway outside, braking and stops, flange bending, girder torsion and fatigue, connection force reversal, roof load combinations, and vertical and lateral deflection. The current building analysis does not include crane loads.

### Reach sensitivity

Same 2:1 boom-to-spacing ratio, 6 in tail, 6 in hook end allowance and 10 in front setback. Each wider trial needs correspondingly more retraction to keep the same door margin.

| Pair spacing | Boom length | Outer hook past post face | Rear uplift per 1,000 lb at outer hook |
|---:|---:|---:|---:|
| 48 in | 96 in | 23.5 in | 750 lb |
| 60 in | 120 in | 35.5 in | 800 lb |
| 72 in | 144 in | 47.5 in | 833 lb |
| 84 in | 168 in | 59.5 in | 857 lb |

## Operating concept and supplier questions

1. Hold the upper door open and extend the empty carriage with the hook raised. At the deployed position, engage a positive travel lock and a separately rated uplift capture, or use a manufacturer-designed captured runway system that can take the reverse loads. End stops limit travel. A parking brake, travel lock and uplift restraint serve distinct functions.
2. With the carriage secured, run the independent hoist trolley to the pickup point, make the vertical lift, and move the load onto its loft landing area. Check the full envelope of the load and rigging at the threshold. The study assumes carriage travel with an empty hook between stowed and deployed positions. Loaded carriage travel would add design cases and operating controls.
3. Compare a continuously captured carriage with a carriage that mechanically docks into engineered restraints at the deployed position. The latter can confine the primary uplift case to a fixed location if lifting outside is disabled until the dock is engaged. Both versions need controlled alignment across the two rails, clearance at the fascia joints and a defined method to confirm lock engagement.
4. Give the crane supplier the heaviest intended load with rigging, largest load dimensions, pickup position from the wall, desired loft landing position and duty cycle. Request wheel loads and spacing, uplift and lateral reactions, equipment depth, tolerances, stops and controls. A structural engineer can then check the two girders, their splices and attachments, the fascia and inboard framing, and the complete load path. Applicable design, installation and commissioning requirements can be reviewed with the supplier using [ASME B30.17 for underhung cranes and monorails](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails), [ASME B30.16 for hoists](https://www.asme.org/codes-standards/find-codes-standards/b30-16-overhead-underhung-stationary-hoists) and [ASME NUM-1](https://www.asme.org/codes-standards/find-codes-standards/rules-for-construction-of-cranes-monorails-and-hoists-%28with-bridge-or-trolley-or-hoist-of-the-underhung-type%29).

## Rebuild

From the repository root, run `python studies/20261209.14-rolling-cantilever-hoist/build.py` with ReportLab installed. The build uses the pinned accepted visualization and the garage viewer template.
