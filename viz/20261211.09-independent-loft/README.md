# Independent loft and east post guides · 11 December 2026

[Review and load-case viewer](http://127.0.0.1:8784/20261211.09-independent-loft/) · [Full 3D trial](http://127.0.0.1:8784/20261211.09-independent-loft/garage-3d.html) · [Methods and checks](../../studies/20261211.09-independent-loft/README.md) · [Accepted assembly](../20261211.07-accepted-frame/README.md)

Separate study for review. The 3D model shows W12×19 B-2 with the top held flush, both one-inch guide concepts and the original support layout. The lighter options are calculation comparisons only. Use **Slot section** to see the moving carriage in its initial position. Use the report to see how far the pin rises under load. The spherical parts and stops describe clearances and degrees of freedom. Fabrication, product selection and capacities remain open.

- [geometry.json](geometry.json) records original work points, two guide nodes, contacts and clearance checks.
- [members.csv](members.csv) records governing ratios over four primary runs for the 3D trial. The roof is a supplier coordination model.
- [checks.csv](checks.csv) covers 91 runs. Check the service spans separately from the member ratios.
- [guide-forces.csv](guide-forces.csv) includes signed local end vectors, vertical contact and horizontal reactions. [support-forces.csv](support-forces.csv) includes simultaneous reactions for the primary design comparison and the lighter package, including sensitivities.
- [results.json](results.json) contains the comparison and all 544 guide cases for the interactive report.

No changes to the accepted selection or public site. Do not issue these details for construction.
