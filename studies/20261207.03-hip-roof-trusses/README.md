# Hip-shaped trusses for the upper roof cap

![Roof plan and tapered hip truss section](hip-roof-concept.svg)

The follow-up [tapered roof comparison](../20261207.04-tapered-roof-comparison/README.md) adds trial member sizes and full-frame gravity routing.

## Two roof systems worth comparing

| Concept | Primary load path | What to check first |
|---|---|---|
| North–south variable-depth rafters | Panels and purlins deliver load to repeated rafters. The rafters deliver vertical reactions to the clerestory and north eave lines. | Which spans need depth, what supports the two bearing lines, and whether their collectors can keep the middle side posts out of the gravity path. |
| Four hip trusses with a short ridge | Purlins feed the four sloping hip trusses and the ridge. Each hip has a lower chord and webs below the roof slope. Roof-plane bracing and bottom ties complete the system. | How the ridge takes compression, where the horizontal ties fit, and whether the four bearing points can support the larger concentrated reactions. |

Light-gauge C- or Z-purlins are secondary members. The variable-depth primary members the owner described are web-tapered steel rafters or trusses with varying depth. The web depth can follow the bending demand, which also depends on whether the ends are pinned or rigid. [MBMA purlin guide](https://mbma.com/news/mbma-publishes-roof-framing-design-guide) · [AISC/MBMA tapered steel design guide](https://www.aisc.org/aisc/publications/design-guides/design-guides-for-download/)

## First roof-only check

The accepted upper cap has an 18 in. rise and a **48.5 in. east–west ridge**. There are four diagonal hips. Their plan runs from the four bearings to the ridge are each about 11.6 ft. The four trial bearings are **W2 and E.clerestory** at the south edge of this cap and **W4 and N2** at the north edge. W4 and N2 continue to grade. W2 and E.clerestory bear on the loft-level frame, which still needs to carry the redistributed force.

[`concept.py`](concept.py) checks a roof-only idealization with axial members, upper roof-plane bracing, and lower chords, perimeter ties, and diagonal ties. It uses the gross cap plan area of 383.5 ft², the accepted superimposed 8 psf dead allowance, and 20 psf roof live load. It folds the overhang area back into the supported plan as a tributary load. The resulting `1.2D + 1.6Lr` gravity load is about 16.0 kip. The model apportions roughly **3.9–4.1 kip vertically per corner** with no gravity reactions at the intermediate side posts, since the concept gives the new roof frame only those four bearings.

The ties are consequential. With horizontal movement locked at the four corner bearings, the same model pushes about **4.7 kip in each plan direction at each corner**. With a triangulated lower tie plane and only enough horizontal restraints to locate the roof under this gravity case, the model carries that thrust internally. A concept without the two lower diagonals had a mechanism under those restraints. The tied model also developed about 13.1 kip compression in the short ridge. [Gravity reactions and axial forces](gravity-reactions.json)

The test uses a common illustrative axial stiffness for all bars. It establishes a possible load path under symmetric gravity, with the stated idealizations. Member sizing, asymmetric gravity, wind suction and reversal, bearing and connection checks, and a new whole-garage analysis are still required. The accepted dead allowance includes 2 psf for low hip-cap framing. The trial has no separate takeoff or calculated steel weight yet. The solar slope and the east lean-to are outside this cap study. The accepted full-frame model is separate.

## Reproduce

Use the project [Python environment](../../src/garage-openscad/README.md), then run `python studies/20261207.03-hip-roof-trusses/concept.py`.
