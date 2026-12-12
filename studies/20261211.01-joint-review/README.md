# Garage joint review and repair sequence

**Draft engineering study • December 11, 2026 • Model snapshot cf3ddb1.** The [accepted utility layout](../../viz/20261210.05-accepted-utility-layout/README.md) carries forward the [sliding crane analysis](../../viz/20261210.04-accepted-sliding-tube-crane/README.md). This review leaves both intact. The results describe preliminary model behavior. They do not establish connection capacity, a crane rating, foundation adequacy or permission to build.

## Joint register

Use the station ID to move between these records. Coordinates are inches east, north and up in the project datum. Use actual coordinates even where an older node name contains a different number.

- [Stations](stations.csv) groups nodes connected by analytical offsets. There are 241 locations including 11 supports and four guide load points. Each is a review location and can include several attachments. The coordinate is the lowest node, with ties broken by north then east. IDs apply to this snapshot. A release in the station list applies only to the indicated member at that location.
- [Element ends](end-actions.csv) covers the 378 physical ends of 189 named members, 594 interior segment ends and both ends of 83 stiff offsets. A mesh label denotes a subdivision along one member. The solver adds further numerical subdivisions inside these elements. Retained rotation means no local release was set. A pinned support can still rotate. A through member can transfer internal moment without delivering that moment to a crossing member.
- [Base reactions](bases.csv) gives concurrent signed building reactions for minimum vertical, maximum vertical and peak horizontal resultant at each support. Negative up means the model relies on hold-down. Reverse the reactions for loads on the foundation. [Axis flags](axis-flags.csv) compare displayed straight axes with solver paths. [Parallel paths](parallel-paths.csv) lists stiff links collinear with physical segments for more than 0.01 in, using 0.001 in line tolerance.
- [Mesh contacts](contacts.csv) covers all pairs sharing a station plus overlaps above 0.01 in³ elsewhere. The eight blank station fields are direct review leads. Within a station some pairs connect via a third part. A gap may be intentional fit-up. HSS meshes are solid outer envelopes. Volume cannot establish interference of the actual tube walls, adequacy of a connection or steel quantity.

End values are independent absolute maxima of axial force N, resultant shear V, torsion T and resultant bending M at element ends in **lb and lb-in**. Each is tagged with state, deck stiffness in kip/in and load combination. Use the signed concurrent components at a common connection face for design. Combining these peaks would mix load cases. The combination labels come from the project. H includes the working crane load in C2, C3 and C4 despite its omission from the labels. The ledger covers strength actions, including on wood. The project checks wood members with service combinations separately.

## Reproduction

Use Python 3.13 with the [garage environment](../../src/garage-openscad/README.md), PyNiteFEA 3.2.0, Manifold3D 4.0.0 and the OpenSCAD CLI. From this folder use a fresh work directory outside the repository. Pass the OpenSCAD executable with `--openscad` on other installations.

```sh
work=$(mktemp -d)
PYTHONHASHSEED=0 python solve_review.py "$work"
python audit.py "$work"
```

The runner intercepts the existing crane study in memory. It rebuilds stowed and working states with 5 and 20 kip/in deck assumptions and checks all 189 ratios against each corresponding second-order release. Each state has 27 strength and eight service combinations. The temporary NPZ files retain signed local element end vectors in PyNite order, node positions and simultaneous reactions for each strength case. Raw outputs stay outside the study. To rebuild just the register, use `--only baseline` on the solver step. The audit checks both ends of each member, actual rotation flags after subdivision, released moments, support restraints, common node coordinates and the linked pairs. It also checks the nine published result files for force imbalance. Numerical equilibrium alone cannot validate the loads, stiffness or construction.
