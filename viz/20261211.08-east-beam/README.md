# East and west roof forces · December 11, 2026

[Interactive side elevations, N2 releases and weight options](index.html) · [Study and regeneration](../../studies/20261211.08-east-beam/README.md) · [Accepted garage](../20261211.07-accepted-frame/garage-3d.html)

This separate comparison leaves the accepted frame unchanged. Use **Remove loft live** to see how the east loft attachments affect roof demand. The dimensions and force signs refer to the analytical work points. Only selected members are drawn. The diagnostic releases are ideal limits. A structural engineer must verify the actual load path and joints before section changes.

- [Post forces](post-forces.csv) gives the axial force at the bottom of each of seven upper posts, positive in compression. The table covers all 236 primary strength observations per post.
- [Run checks](checks.csv) contains 92 primary and 13 higher seismic demand summaries. The loft component is an unamplified displacement in inches. The ratios exclude connection checks.
- [Member results](members.csv) gives each member’s independent peak, section, governing case and warnings for each trial. The separate R=2 sensitivity is excluded.
- [Comparison data](results.json) includes signed diagnostic end forces, connection tests, the N2 local end vectors in lb and lb-in, simultaneous N2 and E-N2 base reactions in lb, and geometric fit measurements. Member arrays follow the order section, ratio, run, case, mode, flags. The stress array gives maximum ratio, governing member, northwest hip bottom chord 01 ratio and BR-W-2 ratio in the R=2 test.
