# Roof connection trial for the 2,000 lb crane

**December 9, 2026 · Design screening**

[Roof connection comparison](../../viz/20261209.17-crane-roof-continuity/roof-connection.svg) · [Crane load and existing 3D model](../../viz/20261209.16-crane-tip-load/README.md) · [Solver results](../../viz/20261209.17-crane-roof-continuity/README.md)

Keep the two roof-truss kingposts continuous through the connections to the level end rafters. The accepted solver has a rotational release at each internal joint. The trial represents the kingpost as one tube across that elevation and leaves its end-release assumptions in place. Both level end rafters still land at the same elevations and connect to the sides of their respective kingposts. The previous roof deck study identified this hinge with the garage unloaded by the crane. This trial tests the same connection change with the **2,000 lb payload applied at the physical tip**. [Earlier roof deck study](../20261209.11-roof-deck-bracing/README.md)

## Whole-garage results

| Deck shear stiffness | Minimum buckling factor, accepted joint model | Minimum buckling factor, continuous kingposts | Continuous kingposts, governing roof-live gravity case only |
|---|---:|---:|---:|
| 20 kip/in | 0.512 | 2.513 | 8.192 |
| 5 kip/in | 0.467 | 2.522 | 6.894 |

The governing mode shifts from a level roof rafter in the gravity case to **BR-N-1**, the lower north wall brace, in the existing `0.9D + 1.0E [EX-]` seismic combination. The second-order member envelope peaks at **0.895** at BWI. The larger of the two runway girder ratios is **0.069**, and the north fascia peaks at **0.158**. The east kingpost rises to **0.513** because its continuous section now transfers bending through the rafter elevation. Across the two deck cases the modeled kingpost bending at that elevation reaches **118 lb-ft west** and **311 lb-ft east**. These are internal tube moments at the joint elevation. The rafter attachment still needs its own force extraction and connection design.

## Work needed to rate the crane

1. **Roof supplier.** Ask for the two roof assemblies with continuous kingposts and side connections for the level rafters. Have the supplier detail kingpost seats, attachment eccentricity, combined tube loads, restraint at both ends and the load transfer into the fascia and roof diaphragm. Use the supplier's connection details and effective stiffnesses in the final garage analysis.
2. **Crane supplier.** Specify **2,000 lb of payload plus rigging**, the 48.5 in runway gauge, the 60 in wheel-row spacing and the full reach. Require a carriage designed for **rear uplift** and a separate positive travel lock. The starting static payload forces are **1,900 lb down at each front station** and **900 lb up at each rear station**, with **9,000 lb-ft** of boom bending at the front row. Ask the supplier for vertical, reverse, lateral and longitudinal loads from the actual equipment, and a coordinated design for the boom, crossmembers, trucks and uplift restraint. Any screw-pad detail would need engineering for the full reverse load path. [ASME NUM-1](https://www.asme.org/codes-standards/find-codes-standards/rules-for-construction-of-cranes-monorails-and-hoists-%28with-bridge-or-trolley-or-hoist-of-the-underhung-type%29) · [ASME B30.17](https://www.asme.org/codes-standards/find-codes-standards/b30-17-cranes-monorails)
3. **Building structural engineer.** Apply the equipment reactions, including dead weight, impact, load swing, unequal load sharing and braking, to the whole garage. Resolve the local bottom flanges, wheel and uplift contact, girder connections, fascia, north jamb and foundation reactions. Check runway alignment and the door opening with actual hardware and deflection. The current boom top has **2.32 in nominal clearance** to the fascia in the taller opening. Include commissioning, inspection and testing in the equipment and building design scope.

The trial clears the global buckling screen for the specified static payload and the existing modeled load combinations. The final working load depends on the actual roof details, building connections and crane equipment.

## Reproduce

Use the [garage Python and OpenSCAD environment](../../src/garage-openscad/README.md).

```sh
python studies/20261209.17-crane-roof-continuity/run_trial.py
python studies/20261209.17-crane-roof-continuity/draw_trial.py
```
