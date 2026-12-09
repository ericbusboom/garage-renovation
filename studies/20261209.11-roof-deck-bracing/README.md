# Roof deck bracing with level end rafters

December 9, 2026. This study uses the accepted level-rafter garage, including
the southeast framing and 96 mph Exposure B wind. In the 3D model, the east
and west end rafters still run horizontally from the fascia to their
respective cross-truss kingposts. Each reaches the sloped deck through a
short post at the intermediate crossbar.

[Open the accepted 3D model](http://127.0.0.1:8765/latest/garage-3d.html)

## Deck and screws to quote

Use ASC **BS-36, 1½-in. 22-ga galvanized structural B deck**, beneath the
standing-seam weather roof. Lay the ribs down each facet. The modeled mid-row
gives a nominal maximum downslope support interval of
sqrt(53² + 9²) = 53.8 in., before edge overhangs and any changes in the
bearing layout. Use the 5-ft catalog column for the screening comparison.
Use the **36/7 pattern** at the supports and start with **12-in. sidelap
spacing**. Have ASC confirm the table for BS-36 in writing. Page 76 names
BN-36 in the section heading and BS-36 in the specific table footer.
[ASC B deck](https://ascsd.com/products/b-deck-1-5-roof-deck/) ·
[ASC catalog, printed p. 76](https://ascsd.com/wp-content/uploads/DL022_RoofDeck-Catalog.pdf#page=76) ·
[ASC Southern California sales and engineering](https://ascsd.com/contact/)

| Connection | Quote candidate |
| --- | --- |
| Sheet sidelaps | ITW Buildex #12-14 × ¾-in. TEKS/1 hex washer head, for the sheet stack admitted by the evaluation report |
| W8×24 fascia, where it directly supports deck | ITW Buildex #12-24 × 1½-in. TEKS/5 hex washer head, with a 0.125–0.500 in. listed drilling range for the total stack. The nominal 0.400-in. flange plus one sheet is about 0.430 in. |
| Thin HSS crossbars | Provide engineered deck-bearing strips or angles (3/16-in. steel is a starting detail) as the fastening substrate. Use #12-24 × ⅞-in. TEKS/4 where the total stack is 0.125–0.250 in. Check thicker end laps and confirm screw length and tip clearance through the actual seat detail. |

A roughly 0.030-in. sheet and 0.083-in. crossbar wall make only a 0.113-in.
stack. This falls below the 0.125-in. drilling minimum for the diaphragm
support screws above. Lighter drill-point screws can drill thin steel.
Their diaphragm strength and slip for a direct HSS attachment would need
separate substantiation. The strips and angles require their own connection
to the framing. The profile supplier should detail continuous deck
attachment at the hips, ridge and eaves, including minimum bearing,
cut-panel fasteners and transfer into the fascia. Check edge and corner
uplift, combined uplift and shear, and the standing-seam clips against the
project loads before ordering. No fasteners were checked against those
local uplift pressures in this study.
[ICC-ES diaphragm fastener evaluation ESR-3270](https://cdn-v2.icc-es.org/wp-content/uploads/report-directory/ESR-3270.pdf#page=1) ·
[ITW screw dimensions and drilling ranges, ESR-1976](https://www.itwbuildex.com/pdf/ESR-1976.pdf#page=4)

## Whole-garage PyNite screen

The two catalog stiffnesses below use the constant terms of the published
G′ equations. Each equation adds a term for the panel length relative to
its span. The model treats G′ as effective shear stiffness for isotropic
quad elements. The deck is connected to the frame at shared nodes and
the mesh omits the triangular tip cells. It idealizes continuity and
connector slip and does not resolve individual screw forces, local roof
member buckling, deck geometry or field seam details. Sampled deck shear
is the largest absolute local membrane shear at the quad integration
points over the strength combinations. It does not establish demand on
an individual collector, cut edge or connector.

| Seam spacing | Catalog G′, kip/in at 5 ft | Catalog factored shear | Existing joint model, buckling factor | Continuous kingposts, buckling factor | Sampled shear with continuous kingposts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 in. | 123.8 + 15.8R | 718 lb/ft | 0.879 | 4.517 | 409 lb/ft |
| 6 in. | 154.1 + 9.1R | 1,029 lb/ft | 0.850 | 4.515 | 464 lb/ft |

An elastic factor below 1.0 means the modeled mode occurs before the full
factored load. At both catalog stiffnesses the existing connection model
governs under the roof-live gravity combination. The west rafter's inboard
end moves sideways, along the transverse W8×24 girder. Refining the maximum
cap element size from 24 to 12 in. reproduced the factors to six decimals.
The accepted model's lower 5 and 20 kip/in deck assumptions gave 0.923 and
1.124. A 60 kip/in spot check gave 0.989. The first-order force distribution
changes with deck stiffness, so the factor need not increase with G′.

The inboard seat cuts the analysis kingpost into two elements and the
current release rule hinges each piece through the shared joint, including
a 1.5-in. segment above the girder seat. Keep the real kingpost tube
continuous through the level-rafter attachment and detail the rafter into
its side. The alternate solve removes the artificial interior hinge while
retaining the end releases. The first mode then moves to west wall brace
BR-W-2 under the earthquake combination. At the original 5 kip/in soft
deck setting the continuous-kingpost trial still gives 4.563, corroborating
that this change comes from the connection model. The 12-in. screw
schedule is a reasonable deck candidate, with a sampled in-plane shear of
409/718 lb/ft. This comparison is a screen for the covered bays. The
kingpost, side connection, diaphragm boundary and roof uplift still need
connection design and review.

This is a study. Its joint variant is separate from the accepted release.

## Reproduce

Run from the repository root using the garage Python environment and
OpenSCAD installation.

```sh
python studies/20261209.11-roof-deck-bracing/check.py 8 20 60 123.8 154.1
python studies/20261209.11-roof-deck-bracing/check.py --mesh 12 123.8 154.1
python studies/20261209.11-roof-deck-bracing/check.py --continuous-kingposts 123.8 154.1 5
```
