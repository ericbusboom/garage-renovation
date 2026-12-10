# Three girders with one crane runway

[Open the 3D model](garage-3d.html) · [Force diagram](center-load-diagram.svg) · [Analysis notes and comparison](../../studies/20261210.01-center-runway-crane/README.md)

Use **Trolley detail** for the four tandem trolleys, **Carriage** for travel and **Show 2,000 lb tip case at full extension** for the five load arrows. The outer W8×24s remain part of the roof. The trolley and reverse-load hardware are concept envelopes.

| Whole-garage case | 20 kip/in first order | 20 kip/in second order | 5 kip/in first order | 5 kip/in second order |
|---|---|---|---|---|
| 2,000 lb static, continuous kingposts | [Result](static-first-order.json) | [Result](static-second-order.json) | [Result](static-soft-first-order.json) | [Result](static-soft-second-order.json) |
| Equipment and impact, continuous kingposts | [Result](equipment-first-order.json) | [Result](equipment-second-order.json) | [Result](equipment-soft-first-order.json) | [Result](equipment-soft-second-order.json) |
| 2,000 lb static, accepted kingpost releases | [Result](accepted-roof-first-order.json) | | [Result](accepted-roof-soft-first-order.json) | |
| Equipment and impact, center runway bending released at both ends | [Result](pinned-equipment-first-order.json) | [Result](pinned-equipment-second-order.json) | | |
