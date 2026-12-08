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

## PyNite checks · dense-grid comparison

The first published run put the purlin's weak inertia into PyNite's vertical
bending axis. The table below uses the corrected orientation. The old 1.33 in.
figure overstated the deflection of a 4×2 tube installed 4 in. deep.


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
| Drawn angles and long purlins | 1.87, transverse top chord. A web reaches 1.79. | 0.45 in. |
| Larger angles and long purlins | 0.87, hip top chord | 0.45 in. |
| Larger angles and two end rafters over the side posts | 1.00, end-rafter bearing stub. The top chord reaches 0.81. | 0.05 in. |

The third trial uses L3×3×3/16 chords, L2×2×3/16 webs, HSS 4×2×1/8
purlins, and two trial HSS 4×2×3/16 end rafters.
The latter bear over W3 and E.W3, shortening the longest purlin from 197
to 114 in. Those two seats take up to **2.39 kip down** and **0.92 kip up**.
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
The bearing-stub ratio is effectively at the screening limit.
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

## Purlin load audit

The modeled cap covers 383.51 sq ft in plan. The **0.9 psf aluminum roof
covering weighs about 345 lb** across the entire cap. The old tube comparison
uses 3 psf of superimposed dead load including that covering and the insulation,
flashing and miscellaneous allowances. Each steel member also carries its own
weight in the model. The 20 psf unreduced roof live load is a separate
maintenance-load assumption from the project basis. It adds about 7,670 lb
spread across the entire cap in the service check.
[San Diego residential roof framing reference](https://www.sandiego.gov/development-services/forms-publications/information-bulletins/140)

The governing 197 in. simply supported HSS 4×2×⅛ sees 11.923 sq ft of roof
area in the dense-grid trial, about 3.1% of the cap. Its service load is
approximately 347 lb distributed along the tube. The close spacing was a
trial input, and the solver distributes the area among all the supports.

| Contribution | Load on this single tube |
|---|---:|
| Thin aluminum roof alone | 10.7 lb |
| Insulation, flashing and miscellaneous allowances | 25.0 lb |
| Tube self-weight | 73.0 lb |
| 20 psf roof live load | 238.5 lb |

At the corrected strong-axis inertia of 2.654 in⁴, the simple-beam expression
`5wL⁴/(384EI)` and PyNite each give **0.449 in.** at 21.15 lb/ft total.
The cladding alone contributes about **0.014 in.**, and all modeled dead loads
on that tube contribute about **0.14 in.** The orientation correction is in
the roof-study adapter, where the depth is assigned to the proper solver
axis. The saved whole-garage model has its own historical section conventions.

## Decked roof · one intermediate row per face

[Open the lighter 3D roof](../../viz/20261207.08-decked-angle-roof/garage-3d.html).
This keeps the six-truss layout and tests **one intermediate row on each
face**, with thin, lipped cold-formed channels between the eave and ridge
supports. The 4 in. channels are approximately **1.51 lb/ft** against **4.44
lb/ft** for the old 4×2 tube. The two short end rafters are 6 in. channels,
about **1.89 lb/ft**, bearing over W3 and E.W3. Upper roof framing drops from
60 panel support segments to 20. The dense grid of steel diagonals is removed
and the installed sheathing is modeled as the diaphragm.
[4 in. channel data](https://www.clarkdietrich.com/sites/default/files/media/documents/CD_Structural_Design_Guide.pdf#page=11) ·
[6 in. channel data](https://www.clarkdietrich.com/products/structural-studs)

The trial uses **22-gauge, 1½ in. structural steel deck**, around 1.9 psf,
beneath a separate weather layer. The deck spans about **50 in.** across
the support rows. Verco's grade 50 Type B single-span table at the next
longer listed span of 5 ft gives 211 psf inward strength and 93 psf at
L/240, compared with approximately 38 psf factored inward panel pressure
and 25 psf service vertical pressure in the trial. That is a uniform
inward screening comparison. Uplift attachment, single- and double-span
conditions, hip cuts, edge support, fasteners, bracing during erection, and
the approved covering assembly still need design.
[Verco deck properties and loads](https://vercodeck.com/files/catalogs/VercoDeckSolutions_2026.pdf#page=82) ·
[MBCI metal-deck roof assemblies](https://shop.mbci.com/store/mbci/en/Products/Panels/Standing-Seam-Roof-Panels/BattenLok%C2%AE-HS/p/BattenLok_HS)

| Angle trial with 4 in. channels | Peak preliminary ratio at assumed deck stiffness of 20 kip/in |
|---|---:|
| All angles as drawn | 1.65 at the short ridge |
| Original 2 in. chords, 2 in. webs and 3 in. short ridge | 0.89 at a top chord |
| 3 in. chords, 2 in. webs and 3 in. short ridge | 0.78 at the short ridge |

The lighter targeted trial weighs **839 lb of framing steel** and about
**2,719 lb total dead load**, including the structural deck and roof covering.
The channel deflection is **0.264 in.** under dead plus roof live load.
The same targeted trial with only 5 kip/in of diaphragm stiffness reaches
**1.28** at the top chord. The diaphragm is represented by equivalent thin
shells over the four-sided bays, with tributary gravity loads on the framing.
These are stiffness sensitivity cases. Verco's published diaphragm examples
assume other spans and attachment details, often with thicker and wider
supports than these thin channels. The actual deck-to-channel connection,
bearing width, uplift restraint, cold-formed buckling and local load transfer
need verification before crediting the modeled stiffness or sizing the roof.
[Verco diaphragm and fastening design guide](https://vercodeck.com/files/datasheets/RoofDeckTechNotes-VercoMarch_25.pdf#page=13)

[Decked roof screen](deck-screen.json)

```sh
python studies/20261207.05-angle-iron-hip-roof/check_deck.py
python studies/20261207.05-angle-iron-hip-roof/build_panel_view.py --decked \
  viz/20261207.08-decked-angle-roof/garage-3d.html
```

### Lower ridge tie

The decked viewer adds a purple L2×2×3/16 trial member 48.5 in. long,
directly below and parallel to the center ridge. It joins the centers of
the two transverse truss bottom chords at the shared hip junctions. The
PyNite trial releases bending at both ends of the tie.

| Effective deck stiffness | Peak preliminary ratio before and after | Lower tie gravity compression |
|---|---:|---:|
| 5 kip/in | 1.279 → 1.287 | 243 lb |
| 20 kip/in | 0.888 → 0.892 | 109 lb |

The governing hip top chord and the conclusion at each assumed deck
stiffness are the same. The tie's gussets and its effect on out-of-plane
stability remain outside the screening model.
[Lower tie sensitivity results](ridge-tie-screen.json)
