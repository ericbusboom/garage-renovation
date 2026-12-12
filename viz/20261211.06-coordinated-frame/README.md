# Garage connection review · 11 December 2026

Open the [whole garage](garage-3d.html) or [structural review](results.html). The [current accepted model](../latest/garage-3d.html) incorporates the coordinated frame and corrected brace ends. The original comparison uses the [earlier B-2 assembly](../20261211.04-accepted-b2-post/garage-3d.html). This separate recommendation keeps the selected post at B-2, continuous BWI and BE, and adds an east diagonal. Engineering review, field verification and supplier design remain open. Do not use the trial hardware or foundation assumptions for construction.

Use Before and Revision to compare from a fixed camera. Choose [B-2](garage-3d.html#j97), [B-1A](garage-3d.html#j78), [east wall](garage-3d.html#east), [W4](garage-3d.html#w4), [foundations](garage-3d.html#bases), [roof](garage-3d.html#roof) or [clearances](garage-3d.html#clash). Red regions locate envelope intersections. Use the parts controls to hide individual groups. The measurements in the viewer are millimeters. The analytical geometry uses inches.

## Engineering files

- [Methods, inputs and limitations](../../studies/20261211.06-coordinated-frame/README.md) and [geometry](geometry.json) identify the assumptions and physical details. Packed solids govern cut shapes. Analytical member axes run between work points.
- [Station checks](stations.csv) associate 388 work points with members, bending and torsion releases and open design checks. Work point names are persistent identifiers. Use the coordinate columns for location.
- [Joint vectors](joint-actions.csv) contain one simultaneous signed local force and moment vector at each absolute component peak for every physical element end, including offsets, with duplicate cases collapsed. The six release flags follow local x, y, z, rx, ry, rz. Units are lb and lb-in. Apply the actual offsets to the connection faces before sizing. Full simultaneous primary strength arrays remain in the study.
- [Base vectors](base-actions.csv) give reactions on the frame positive east, north and up. Reverse signs for forces on the footing. [Bearing summary](bearings.json) includes simultaneous actions at minimum vertical, maximum vertical and maximum horizontal force. Member and reaction envelopes cover the four main runs only. Read the more adverse seismic sensitivity before using them.
- [Member checks](members.csv) use gross member properties. [Panel springs](panel-actions.csv) list unsigned peaks and the associated case. [Fit checks](fit.csv) report positive volume above 0.001 in³. Contacts alone cannot establish capacity. The supplied roof shapes remain conceptual.

To serve from the repository, run `python3 -m http.server 8784 --bind 127.0.0.1 --directory viz` and open the [local viewer](http://127.0.0.1:8784/20261211.06-coordinated-frame/garage-3d.html).
