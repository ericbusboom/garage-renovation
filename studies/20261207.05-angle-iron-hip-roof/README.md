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
