# Garage OpenSCAD build

Rebuild the [accepted full-opening W12 garage](../../viz/latest/garage-3d.html) from the repository root with
`python3 src/garage-openscad/accepted_w12.py`, then `python3 studies/20261212.02-foundations/build.py`.
The scripts require Python 3.9+ and Node for script validation. They verify and package the selected
[buildability study](../../studies/20261211.12-buildability/README.md) geometry and loads.
See the [release notes](../../viz/20261212.01-accepted-w12/README.md) before using the results.

Rebuild the December 11 coordinated frame with `python src/garage-openscad/accepted_frame.py`. This uses the existing assembly and coordinated frame exports,
then reconstructs the hollow brace ends and plates with manifold3d. The checks read back the packed solids.
See the [release notes](../../viz/20261211.07-accepted-frame/README.md) for the scope of the selection.

Rebuild the preceding utility viewer and geometry with
`python src/garage-openscad/accepted_utilities.py /tmp/garage-accepted-utilities`.
It exports the changed shed and loft equipment from `utilities.scad` and
`data/model/accepted-utility-layout.json` over the retained crane release.
That release's member colors reflect its stowed and deployed load checks.

Rebuild the preceding crane release and its analysis with
`python src/garage-openscad/build.py /tmp/garage-accepted --accepted-crane`.
It includes the selected 36 in sliding-tube crane and continuous roof kingposts.

For native OpenSCAD exports of the underlying garage building, the retained frame comes from `lean_to_rafters.build()`, which resolves the COMPAS baseline and its Python design revisions. The base-building build uses the W8×24 roof with level end rafters, the accepted southeast plan in `data/model/accepted-southeast-layout.json`, and BR-N-2 in the upper northwest bay. Use `--ground-floor-north-brace` to rebuild the preceding level-end-rafter layout or `--flat-cap` for the earlier flat-cap assembly. `build.py` passes member IDs, endpoints, section dimensions, rafter cut profiles, and deck extents to OpenSCAD. [`frame.scad`](frame.scad) defines the display profiles for the members. HSS sections use their outside dimensions. Connection hardware and welds are outside the scope of the model.

- [`walls.scad`](walls.scad) defines the walls, doors, glazing, and stairwell partition. It uses frame datums and the retained opening measurements from `data/model/parameters.json`. The retained south wall follows the structural visualization’s 5 in. thickness.
- [`roofs.scad`](roofs.scad) defines the solar roof, hipped cap, lean-to, trim, and skylight from frame datums.
- [`layout.scad`](layout.scad) defines the floors and editable location and size records for the cabinets, equipment envelopes, work surfaces, walkways, and machine clearance. Loft furniture and walkways follow the loft floor elevation. The placement records use the coordinate system of the current shop layout.

## Build and view

Use a Python environment with `PyNiteFEA==3.2.0`, numpy, plotly, pillow, shapely, matplotlib, and trimesh. The build uses OpenSCAD with the Manifold backend. It finds `openscad` on `PATH` or in `/Applications/OpenSCAD.app` and accepts `--openscad /path/to/openscad`.

```sh
python src/garage-openscad/build.py /tmp/garage-openscad
python -m http.server 8765 --bind 127.0.0.1 --directory /tmp/garage-openscad
```

Open [the viewer](http://127.0.0.1:8765/garage-3d.html) while the server is running.

| Output | Use |
|---|---|
| `garage.scad` | Standalone generated assembly. Set `part` and `piece` to isolate a component. Edit the source modules for changes you want to keep. |
| `*.stl` | Separate nonframe OpenSCAD component exports in millimetres, with X east, Y north, and Z up. |
| `garage.glb` | Textured glTF binary in metres, with named components and category metadata. Uses glTF’s Y-up convention. |
| `garage-3d.html` | The Robot Garage reference viewer with category presets and member-level structural colors. Meshes and the stairwell texture are embedded. The page loads three.js 0.147.0 from jsDelivr. |

The color dropdown uses the original structural viewer’s demand/capacity, governing-load, and moment-frame palettes. The accepted build writes its display geometry as JSON. The previous decked-roof release includes the coupled first- and second-order screening for that geometry.

The mural is a detail from Diego Rivera’s *Detroit Industry*, photographed by Mary Ann Sullivan. The reference image in `data/images/rivera-north-main-scene.jpg` is for personal and educational use.

## Selected west post

Run `python src/garage-openscad/accepted_post.py` from the project root to assemble the selected B-2 post release. It preserves the utility layout. The upper frame and crane analyses predate this support. Use the [post study](../../studies/20261211.03-b2-post/README.md) for the comparison basis.
