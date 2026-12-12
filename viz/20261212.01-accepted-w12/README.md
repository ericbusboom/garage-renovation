# Accepted garage · December 12, 2026

[Garage assembly](garage-3d.html) · [Post loads](footings.html) · [Foundation investigation](../../studies/20261212.02-foundations/README.md) · [Source comparison](../20261211.12-buildability/index.html) · [Prior release](../20261211.07-accepted-frame/garage-3d.html)

Eric selected the recommended full-opening option from the [buildability review](../../studies/20261211.12-buildability/README.md). The selected layout is the starting point for engineering. Do not use it for fabrication, construction, permitting or crane operation.

- BE.upper, R-W1 and B-2 use W12×19. The other W12×16 marks and outer BE at W14×22 remain. The W8×24 perimeter preserves the north opening. Cross W and Cross E stay in the building.
- Six HSS5×5 posts keep ¼ in walls, nine use 3/16 in walls. The B-2 wall post at J097 remains HSS4×4×¼. Its intended embedment has no specified depth. The model ends at floor level.
- The revised seats, web connections and rail ends come from the selected trial. Nominal savings are about 175 lb after modeled hardware, relative to December 11. There is no guided joint.
- **Color** includes roof steel. **Connection views** include S3, fit conflicts, W4 and the B-2 base. The crane remains a separate toggle. Select a grade post to open its loads. The [CSV](foundation-loads.csv) gives forces on foundations in pounds. Its signs reverse the reactions on steel.
- The viewer carries four primary runs. BE.upper reaches 90.7% with the calculated bending gradient, 129.3% with uniform moment. Verify the actual restraint, torsion, connections, diaphragm, lateral system, site loads, foundations and supplier roof details. Resolve glazing, wall, roof and storage clashes before fabrication. See the [open items](../../studies/20261211.12-buildability/README.md#what-needs-to-be-proved).

From the repository root run `python3 src/garage-openscad/accepted_w12.py` then `python3 studies/20261212.02-foundations/build.py`. These reproduce the accepted display from the saved full-opening mesh, geometry, member checks and support cases. They do not rerun the structural solver.
