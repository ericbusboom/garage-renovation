# Project agent guidance

Work from the organized project areas: `report/`, `studies/`, `data/`, `viz/`, `render/`, `plans/`, `src/`, `public/`, and `archive/`. Read any more specific `AGENTS.md` before changing files below it; in particular, `report/AGENTS.md` controls the report.

Keep the repository checked in during substantial work. At coherent, tested checkpoints, review the staged changes, make a descriptive commit, and push the current branch to its configured remote unless the user has asked to keep the work local. Do this periodically during long tasks and once more when the requested work is complete. Never commit credentials, local virtual environments, caches, nested repository metadata, or unrelated machine state.

`public/` is the deployable static site for `garage.busboom.org`. Keep links relative, include `public/CNAME`, and verify the site locally before publishing changes. Generated structural visualizations belong in dated `viz/YYYYMMDD.NN-<slug>/` releases; `viz/latest` is the authoritative pointer to the selected working release. Read `viz/README.md` before creating or replacing a visualization release. Keep solver experiments and intermediate options in `studies/`, and keep logs and caches out of `viz/`. Only copy a reviewed public-facing artifact into `public/` intentionally.

The accepted garage assembly is listed in `viz/assembly-models.json` (Eric, 2026-12-07). Build experimental designs as separate studies and linked visualization releases. Promote a study to the accepted view only after Eric selects it.

Show only the accepted model in the garage web viewer's navigation (Eric, 2026-12-09). Keep historical and trial viewers available through their study links.

Buy the garage roof framing as finished structural products (Eric, 2026-12-07). Prefer a standard supplier system that fits the roof and bearings, or have a truss manufacturer engineer and deliver complete assemblies. Update the model from the supplier’s submittal. The experimental shapes are for comparison and vendor coordination.

## Robot Garage wiki

This project is listed on the Robot Garage wiki under CAD Design Projects:
http://robot-garage.home/cad-design-projects/garage-renovation. Keep that page current
when the project changes (how: http://robot-garage.home/agents). Read the
design guidelines, tips and tricks first:
http://robot-garage.home/cad-design-projects/guidelines, and add any new
standing rule from Eric there, dated, as well as here.
