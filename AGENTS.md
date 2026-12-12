# Project agent guidance

Work from the organized project areas: `report/`, `studies/`, `data/`, `viz/`, `render/`, `plans/`, `src/`, `public/`, and `archive/`. Read any more specific `AGENTS.md` before changing files below it; in particular, `report/AGENTS.md` controls the report.

Keep the repository checked in during substantial work. At coherent, tested checkpoints, review the staged changes, make a descriptive commit, and push the current branch to its configured remote unless the user has asked to keep the work local. Do this periodically during long tasks and once more when the requested work is complete. Never commit credentials, local virtual environments, caches, nested repository metadata, or unrelated machine state.

`public/` is the deployable static site for `garage.busboom.org`. Keep links relative, include `public/CNAME`, and verify the site locally before publishing changes. Generated structural visualizations belong in dated `viz/YYYYMMDD.NN-<slug>/` releases; `viz/latest` is the authoritative pointer to the selected working release. Read `viz/README.md` before creating or replacing a visualization release. Keep solver experiments and intermediate options in `studies/`, and keep logs and caches out of `viz/`. Only copy a reviewed public-facing artifact into `public/` intentionally.

The accepted garage assembly is listed in `viz/assembly-models.json` (Eric, 2026-12-07). Build experimental designs as separate studies and linked visualization releases. Promote a study to the accepted view only after Eric selects it.

Show only the accepted model in the garage web viewer's navigation (Eric, 2026-12-09). Keep historical and trial viewers available through their study links.

Buy the garage roof framing as finished structural products (Eric, 2026-12-07). Prefer a standard supplier system that fits the roof and bearings, or have a truss manufacturer engineer and deliver complete assemblies. Update the model from the supplier’s submittal. The experimental shapes are for comparison and vendor coordination.

Keep all new garage supports independent of and clear of the original foundations (Eric, 2026-12-12). The existing floor may be cut and excavated for new foundations. Give the old slab and footings no structural credit. Preserve the accepted post locations in comparison studies unless Eric selects a change.

Treat cabinets, machines and other shop items as movable for foundation planning (Eric, 2026-12-12). Their locations can inform staging. Check fixed utilities separately.

## Project documentation

Keep project documents, research, and study updates organized in the internal
Garage Renovation wiki in ChatGPT Pages (Eric, 2026-12-09). Use the Robot Garage
Wiki's [Garage Renovation entry](http://robot-garage.home/cad-design-projects/garage-renovation)
as the stable project reference and link to the internal hub. Update that entry
when the project reference or hub link changes.

Read the Robot Garage Wiki's [design guidelines](http://robot-garage.home/cad-design-projects/guidelines)
before design work. Record new standing rules from Eric there and here, with dates.
