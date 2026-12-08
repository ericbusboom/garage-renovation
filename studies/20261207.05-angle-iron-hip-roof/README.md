# Angle-iron hip roof study

[Open the interactive roof model](../../viz/20261207.06-angle-iron-hip-roof/garage-3d.html).

The upper cap keeps its two ridge junctions and short east–west center ridge.
A north–south triangular angle truss spans from the clerestory header to the
north roof beam at each ridge junction. Their peaks are 48.5 in. apart and
their bearings are 197 in. apart on center. Four tapered angle trusses run
from the junctions to the inset corner bearings, with their top chords directly
under the hips. A single angle connects the peaks under the short ridge.
The hip and transverse trusses share the peak and lower joint at each meeting
point, including the transverse truss's center vertical.

The roof meshes use the accepted cap geometry. The angles have L-shaped
sections with display dimensions, and the bearing blocks show where the
trusses meet the retained eave steel at differing heights. The study covers
primary framing geometry. Roof panel supports, bracing, member capacity,
gussets, and the transfer into the existing eave steel still need to be worked
out before the layout can be evaluated for construction.

Rebuild from the repository root with the
[garage OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python studies/20261207.05-angle-iron-hip-roof/build_angle_view.py \
  viz/20261207.06-angle-iron-hip-roof/garage-3d.html
```

## Metal roof support

[Open the panel-support trial in 3D](../../viz/20261207.07-roof-panel-support/garage-3d.html).
The cap pitches **2.04:12**. Standing-seam panels run downslope, with raised
seams from eave to ridge or hip. The diagonally cut panel ends need support,
closures, and flashing at the hips. A vertical-leg, mechanically seamed
structural panel such as MBCI BattenLok HS is a reference system. Its listed
minimum slope is ½:12, it can clip directly to suitable purlins, and the
manufacturer publishes a hip detail. Select the panel, fasteners, clip layout,
edge and corner uplift assembly together. The modeled 16.65 in. row spacing is
a trial, with the hardware, span limits and loads for the selected product
still to be verified. The tested roof assumes the project's aluminum cladding
allowance. ATAS 2 in. Field-Lok is an aluminum option to check with the
manufacturer for this support layout.
[MBCI structural panel data](https://www.mbci.com/wp-content/uploads/Widen%20Assets/Data%20Sheets/Panel%20Data%20SheetsSHEL25_MBCI_BattenLok-HS-Data-Sheet_0706209991127_RevD_MS_0325_WEB.pdf#page=1) ·
[MBCI hip details](https://shop.mbci.com/store/mbci/en/Products/Panels/Standing-Seam-Roof-Panels/BattenLok%C2%AE-HS/p/BattenLok_HS) ·
[ATAS panel and hip details](https://atas.com/products/metal-roofing-systems/standing-seam/2-field-lok)

A solid deck is also possible with a panel approved for deck installation.
Plywood or OSB still needs closely spaced secondary framing and panel-edge
support where required. The bare trusses leave bays far wider than ordinary
sheathing can span. A deck can provide lateral restraint if its diaphragm,
fasteners, edge details and load transfer into the steel are designed for it.
The open-purlin trial instead includes discrete roof-plane diagonals. MBCI
does not assign diaphragm or purlin stability to the standing-seam panels.
[APA sheathing span ratings](https://www.apawood.org/for-builders) ·
[MBCI installation manual, diaphragm and bracing](https://www.mbci.com/wp-content/uploads/Widen%20Assets/ManualsMBCI25_BattenLokHS-Manual_0705239991101_RevC_MS_0125_WEB.pdf#page=5)

## PyNite checks

The solver takes the six-truss geometry and shared ridge junctions from
OpenSCAD. A pin-jointed, axial-only rank check of the bare geometry found
28 unconstrained modes even with held bearing translations. The beam-column
trials add purlins and diagonals in the roof plane. Webs and bracing transfer
through moment-released ends. The angles use weak principal elastic stiffness
in both bending directions as a screening approximation. The separate eave
check applies the roof reactions to the retained garage frame with the replaced
flat cap framing removed.

| Trial | Worst preliminary strength ratio | Largest relative purlin midspan deflection under dead + roof live |
|---|---:|---:|
| Drawn angles and long purlins | 1.87, transverse top chord. A web reaches 1.79. | 1.33 in. |
| Larger angles and long purlins | 1.14, long purlin | 1.33 in. |
| Larger angles and two end rafters over the side posts | 0.97, end-rafter bearing stub. The top chord reaches 0.81. | 0.15 in. |

The third trial uses L3×3×3/16 chords, L2×2×3/16 webs, HSS 4×2×1/8
purlins, and two trial HSS 4×2×3/16 end rafters.
The latter bear over W3 and E.W3, shortening the longest purlin from 197
to 114 in. Those two seats take up to **2.32 kip down** and **0.91 kip up**.
The receiving-frame run gives the clerestory header the largest vertical
movement of the four receiving beams, about **0.13 in.** under the roof
service load alone. The cap trial weighs about **2,703 lb of steel** and
**3,854 lb total dead load** with covering and allowances, about 10 psf.
The steel sizes and close purlin rows are screening choices.

The cap covers 383.5 sq ft on plan. The cases include 20 psf roof live
load, explicit steel self-weight, 3 psf for cladding and other roof materials,
and 25 psf nominal vertical suction, including asymmetric suction patterns.
The suitability of the selected panel and clips for local wind pressures
at edges and corners, lateral loading of the building, flexible seat effects,
angle eccentricity and buckling, connections and anchorage remain open.
The 0.97 bearing-stub ratio leaves little margin even in the screening model.
The roof and receiving-frame runs are one-way and linear. Roof bearing motion
does not feed back into the cap, and existing floor and wall loads are outside
the receiving-frame increment. The ratios use elastic bending and an E3-style
flexural buckling screen. Full single-angle design requires the applicable
connection, beam-column and buckling checks.
[AISC 360 specification](https://www.aisc.org/aisc/publications/current-standards/aisc-360) ·
[PyNite member formulation](https://pynite.readthedocs.io/en/latest/member.html)

[Case results and reactions](roof-screen.json)

```sh
python studies/20261207.05-angle-iron-hip-roof/check_roof.py
python studies/20261207.05-angle-iron-hip-roof/build_panel_view.py \
  viz/20261207.07-roof-panel-support/garage-3d.html
```
