# Visualizations

Interactive and generated visualizations are published here as dated releases.
Release directories use the same naming scheme as studies:
`YYYYMMDD.NN-<slug>`.

The authoritative working release is always [`latest`](latest), a relative
symlink that can point to any retained release. Do not infer current status from
the largest version number or newest modification time. The current accepted layout is:

- [Latest structural frame](latest/garage-3d.html)
- [Release notes](latest/README.md)
- [Display geometry](latest/geometry.json)
- [Previous crane analysis before the post](20261210.04-accepted-sliding-tube-crane/analysis.json)
- [Structural screening for the earlier decked roof](20261207.09-accepted-decked-garage/README.md)

Eric selected the full-opening [W12 frame](20261212.01-accepted-w12/README.md) on December 12, 2026.
The [accepted garage assembly](latest/garage-3d.html) includes W12×19 at BE.upper, R-W1 and B-2, the W8×24 roof perimeter, the B-2 post and the revised connections.
See the [12 post loads](latest/footings.html) and [foundation investigation](../studies/20261212.02-foundations/README.md). Engineering is preliminary.
The [previous coordinated frame](20261211.07-accepted-frame/README.md) and [section comparison](../studies/20261211.12-buildability/README.md) remain available.
Use **Frame** to see the structure and **Assembly** to restore the building.
The [previous frame analysis](../studies/20261211.06-coordinated-frame/README.md) and [post comparison](../studies/20261211.03-b2-post/README.md) remain separate.
Use **Color** for the full frame, including roof members. Click a member to see its peak ratio and governing case across the four primary runs.
Use **Southeast shed** and **Loft utilities** for the equipment locations. **Sliding crane** turns the stowed or deployed assembly on and off. Cross W and Cross E stay with the frame. **Deploy crane** shows full travel and the 2,000 lb static force arrows.
The [previous assembly](20261207.02-openscad-garage/garage-3d.html) retains the flat cap framing. The
[model registry](assembly-models.json) links the accepted assembly and separate
experiments, including the [lighter upper frame](20261207.03-light-upper-frame/garage-3d.html),
the [roof joint trial](20261207.04-connection-load-paths/garage-3d.html),
the [roof framing options](20261207.05-roof-framing/garage-3d.html),
the [angle-iron hip roof](20261207.06-angle-iron-hip-roof/garage-3d.html),
the [dense roof panel-support trial](20261207.07-roof-panel-support/garage-3d.html),
and the [lighter decked angle-iron roof](20261207.08-decked-angle-roof/garage-3d.html).

## Revision workflow

Small corrections to the active design regenerate files in the directory to
which `latest` points. A major geometry, analysis, or presentation direction
gets a new `YYYYMMDD.NN-<slug>` directory. Copy only the useful starting assets,
update that release's README and manifest, review it, and then repoint `latest`.

If a new direction is abandoned, leave its numbered directory for history and
repoint `latest` to the selected earlier release. This makes rollback explicit
and avoids treating the numerically newest release as automatically approved.

Keep `viz/` reviewable: one README and manifest per release, the visualization,
and the data needed to understand it. Solver experiments, intermediate options,
logs, screenshots, and development branches belong in `studies/` or `archive/`.
The superseded pre-versioning visualization tree is retained at
`archive/20260924.01-viz-cleanup/legacy-structural-analysis/`.
