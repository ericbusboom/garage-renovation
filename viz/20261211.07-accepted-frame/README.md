# Accepted garage · coordinated framing · December 11, 2026

[Whole garage](garage-3d.html) · [Assembly data](geometry.json) · [Previous selection](../20261211.04-accepted-b2-post/README.md) · [Analysis record](../../studies/20261211.06-coordinated-frame/README.md)

Eric selected the coordinated frame for the garage layout. The viewer opens in Assembly. Use Frame to see the structure through the roof and floors. BWI, the terminating loft beams, the B-2 post, bracing and neutral steel connection hardware share regular frame visibility and depth testing. Camera rotation, cuts, picking and measurement use the same solids. Comparison views, labels, highlights and collision overlays stay in the archived studies.

The 191 member lines, 12 supports, section schedule and modeled releases are unchanged from the coordination run. The two plates on the lower north diagonal join it to N1 and W4. They belong to a separate wall from the B-2 post. The revised solid model builds eight hollow braces with square ends and 16 gusset tongues entering opposing slots from those ends. The generator checks both slot mouths, engagement, tip clearance, surrounding metal, contact with the correct column and clashes using decoded viewer meshes. The original south X crossing is retained.

The trial geometry establishes intended fit only. No weld, fastener, gusset capacity or footing design has been approved. The prior frame analysis includes hardware weight allowances and idealized stiffness. Its force results have not been recalculated for detailed connections. The supplier roof, its 236 schematic overlap pairs, existing clearance issues and design checks remain as recorded in the [engineering review](../20261211.06-coordinated-frame/results.html). Reconcile actual details and field measurements before fabrication.

Regenerate and check from the repository root with `python src/garage-openscad/accepted_frame.py` using the project CAD environment. The generator uses the regular utility viewer and the retained coordinated geometry. It has no dependency on the value of the latest symlink.
