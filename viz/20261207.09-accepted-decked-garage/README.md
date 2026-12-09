# Decked angle-iron roof and previous garage layout

[Current accepted southeast layout](../latest/README.md)

[Open the full garage in 3D](garage-3d.html). Select **Frame** to expose the
roof framing and **How hard is it working?** to see first-order demand colors.
Click a member to see its governing combination. The purple lower tie joins
the bottom-chord centers of the two transverse roof trusses.

## Whole-garage PyNite screen

The six trusses, short ridge and lower tie, intermediate 4 in. channels,
east and west end rafters, and deck membrane share one stiffness model with
the original garage, including the loft and the lean-to. The roof bears at
ten joints on the existing clerestory, north and side beams. The five flat
rafters and interior flat-cap beam R-W3 are removed. The original upper-cap
surface loads are replaced by hip-face loads, including the deck allowance
and steel self-weight. The remaining surfaces keep their original load
models. The run uses the existing project's 100 psf loft live load,
20 psf roof live load and directional wind and seismic load procedures.
Existing supports and releases are retained. Roof seats are idealized with
short steel members and rigid offsets down to the receiving beam axes.

The December 9, 2026 rerun uses a **96 mph, three-second gust and Exposure B**.
The parcel lookup in [ASCE's Hazard Tool](https://ascehazardtool.org/) returned
95.98 mph for ASCE 7-22, Risk Category II. The surrounding residential terrain
supports Exposure B in a preliminary review of
[SanGIS aerial imagery](https://gis.sangis.org/maps/rest/services/Public/Imagery_2019/ImageServer).
The existing solver retains its ASCE 7-16 wind pressure procedure. Peak upper
roof uplift before dead load is **5,476 lb (14.3 psf average)**, down from
7,866 lb (20.5 psf) in the previous Exposure C run.

The first-order 20 kip/in deck trial solved 27 strength and eight service
combinations. The three main vertical gravity balances closed within
0.04 lb. Seven roof members exceed the preliminary member screen. The west
transverse bottom chord governs at **2.54** under the north-to-south uplift
case, with about **1.40 kip of compression** and its full 197 in. length
unbraced. The east transverse bottom chord reaches **2.02** in that case.
The northwest hip bottom chord reaches **2.12** under gravity loading.
The retained garage members peak at **0.88** at BWI in the same run. The
5 kip/in sensitivity also flags both transverse bottom chords.

The archived coarse P-Delta run at 20 kip/in reported an east bottom-chord
ratio of 31.23 under a seismic combination. The later [roof chord stability
study](../../studies/20261209.04-roof-chord-stability/README.md) traces that
spike to member-result interpolation. The refined solution removes the
spike and still finds roof capacity exceedances. The modeled tension
in the added lower ridge tie reaches about **2.4 kip** in the first-order
gravity combination with roof and loft live loads, so the tie connections
require design too.

“Accepted” records the selected geometry. This roof screen still requires
resolution of bottom-chord stability, verification of the deck stiffness and
seats, and project-specific connection and lateral design. The thin shells
represent diaphragm stiffness. Roof checks use an elastic bending and
flexural-buckling screen for the trial angle and cold-formed sections. The
second-order results use the existing member discretization and do not
include measured imperfections or geometric stiffness in the deck shells.
[PyNite stability and discretization](https://pynite.readthedocs.io/en/stable/PDelta.html)

[First-order results and deck sensitivity](analysis.json) ·
[Second-order member results](analysis-second-order.json) ·
[Coupled geometry and seat connections](geometry.json) ·
[Previous garage assembly](../20261207.02-openscad-garage/garage-3d.html)

The archived screen was built from source at revision
[`b357b99`](https://github.com/ericbusboom/garage-renovation/tree/b357b99).
