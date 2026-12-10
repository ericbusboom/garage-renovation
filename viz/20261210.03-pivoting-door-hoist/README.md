# Pivoting door frame and two hoists

[Interactive model](garage-3d.html) · [Three-position drawing](frame-sequence.svg) · [Study notes](../../studies/20261210.03-pivoting-door-hoist/README.md) · [Line geometry and statics](frame-kinematics.json)

Use **Frame angle** to swing from outboard to inboard. **Payload drop** operates independently and can lower the illustrated load to the loft. The purple line controls frame angle and the blue line represents the payload hoist. At upright the purple line goes through the pivot axis and cannot drive the transition by itself.

| Endpoint | 20 kip/in first order | 20 kip/in second order | 5 kip/in first order | 5 kip/in second order |
|---|---|---|---|---|
| Outboard | [Result](outside-first-order.json) | [Result](outside-second-order.json) | [Result](outside-soft-first-order.json) | [Result](outside-soft-second-order.json) |
| Inboard | [Result](inside-first-order.json) | [Result](inside-second-order.json) | [Result](inside-soft-first-order.json) | [Result](inside-soft-second-order.json) |

[Inboard softer-deck second order at 8 in mesh](inside-soft-second-order-8in.json) · [At 6 in mesh](inside-soft-second-order-6in.json)
