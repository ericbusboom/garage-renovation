# Lighter upper steel frame

[Accepted assembly](../../viz/20261207.02-openscad-garage/garage-3d.html) · [Experimental assembly](../../viz/20261207.03-light-upper-frame/garage-3d.html)

## What the accepted frame actually does

- **W3, W4, and N2** run from the ground to the upper roof. SW0 and S1 start at the ground but stop at the low roof edge. **E.clerestory and E.W3** are continuous across the lean-to beam elevation, starting at the loft beam level, 112.5 in. above the origin. W1, W2 and S3 also start at the loft beam level.
- The loft deck, its live load, the floor beams and the three ground-to-roof posts are common to the comparisons. The three main cross-building roof beams span 245.5 in. on the model centerlines. The rafters are already HSS 2×2×⅛.
- The nominal accepted member weight is about 9,766 lb, including wood. About 3,721 lb of it is steel above the loft beam centerline, counting just the upper portions of members that cross that line. The weight figures exclude connection hardware, cladding, and field detailing.

## Screening basis

[`screen.py`](screen.py) rebuilds the current accepted frame in memory, changes named sections on independent copies, and runs the same PyNite second-order screening model with the L100 loft-live case. It retains the existing load assumptions, member centerlines, modeled joint releases, brace positions and stiffness, and connection offsets. The screen checks stability, a maximum demand/capacity ratio of 1.0, the model’s span-deflection limits, and wind drift of H/400 or better. It assumes the section properties in the project’s steel library and the bending orientation used by the PyNite model.

The centerline swaps leave bearing heights and connections for a separate design pass. Check revised rafter seats, the roof-plane offsets, HSS face and connection limit states, collectors, uplift, and the forces delivered into the loft and foundations. The existing model’s lateral system contains unresolved moment-transfer assumptions and the results are preliminary. A passing model here establishes a candidate for further design review.

## Results

The lightest passing case tested saves **416.6 lb**, about **11% of the above-loft steel** and **4.3% of total modeled framing weight**. It uses 4×6×¼ rectangular HSS for R-W1, R-W3 and R-W4, 2×4×⅛ HSS for the short upper posts W1 and S3, and 4×4×3⁄16 HSS for W2 and E.clerestory. E.W3 stays at 5×5×¼. BWI governs the whole frame at 0.849. E.top remains 4×4×¼ and screens at 0.820 in this case.

| Case | Saved | Peak demand / capacity | Worst wind drift | Screen |
|---|---:|---:|---:|---|
| Accepted | — | 0.896 | H/414 | Pass |
| Five upper posts as 4×4×3⁄16 HSS | 229 lb | 0.860 | H/398 | Drift |
| Five upper posts as 3×3×3⁄16 HSS | 323 lb | 0.907 | H/384 | Drift |
| Five upper posts as 2×4×⅛ HSS | 402 lb | 0.895 | H/378 | Drift |
| Three cross-roof beams as 4×6×¼ HSS | 211 lb | 0.847 | H/455 | Pass |
| Roof beam changes and selective post reductions, shown in the viewer | 417 lb | 0.849 | H/438 | Pass |
| Roof beam changes and five 2×4 posts | 612 lb | 0.903 | H/410 | Four roof span-deflection failures |
| Reduce the wall of the existing 4×4 E.top | 43 lb | 1.033 | H/413 | E.top strength |

The larger 612 lb reduction illustrates the distinction between the global wind-drift check and stiffness within the roof. The two controlling flat rafters report L/141 and L/146 against the screen’s L/180 limit. [All 14 runs and governing results](screening.json).

## Shed-style framing concept

A roof built more like a shed would trade the sparse welded upper frame for repetitive roof trusses or joists bearing on light-gauge wall panels or discrete HSS posts. Structural C-studs would need tracks, jamb and header details at openings, and tested or engineered sheathing or braced bays. The roof diaphragm and collectors would deliver wind and seismic forces to braced wall segments aligned with the steel below. The long clerestory glazing and loft loading door constrain where those braced bays can go. Roof-panel uplift and the load transfer where the new upper wall meets the loft beam deserve early study.

As a material comparison, a 3½ in. 54-mil ClarkDietrich 350S162-54 structural C-stud weighs 1.41 lb/ft. It is an example of a member used in repetitive light framing, with gross section properties and installation requirements specific to that product. Layout and restraint are part of the system. This study does not assign it an HSS capacity or claim a shed-system weight saving. [Manufacturer structural design guide](https://www.clarkdietrich.com/sites/default/files/media/documents/CD_Structural_Design_Guide.pdf#page=9) · [AISI structural framing and seismic standards](https://www.buildusingsteel.org/aisi-design-standards-s100-s200-s300-s400-series/)

## Rebuild

Use the [garage build environment](../../src/garage-openscad/README.md). From the repository root, run:

```sh
python studies/20261207.01-light-upper-frame/screen.py
python studies/20261207.01-light-upper-frame/build_view.py /tmp/garage-light-upper
```

`screen.py` can also take case names to rerun only those cases. `build_view.py` reruns the lightest candidate that passed and exports it to its own folder. The accepted release and `viz/latest` continue to serve their original roles.
