# Garage OpenSCAD build

The frame comes from the same `lean_to_rafters.build()` function used for the working structural view. It resolves the COMPAS baseline and the Python design revisions used by PyNite. `build.py` passes member IDs, endpoints, section dimensions, and rafter cut profiles to [`frame.scad`](frame.scad). The OpenSCAD profiles are display envelopes. HSS sections use their outside dimensions, and welds and connection hardware are outside this model’s scope.

[`walls.scad`](walls.scad) is the editable source for this build’s wall layout, including doors, glazing, the stairwell partition, and the nonstructural posts at the door and stairwell. It takes frame datums from the generated member records and retained opening measurements from `data/model/parameters.json` via `existing.py`. The retained south wall follows the working visualization’s 5 in. thickness. OpenSCAD extrudes the panels and cuts the openings.

## Build

Use a Python environment with PyNiteFEA 3.2.0, numpy, plotly, pillow, shapely, matplotlib, and trimesh. Use OpenSCAD with the Manifold backend. The command uses `openscad` from `PATH` or `/Applications/OpenSCAD.app` by default, and accepts `--openscad /path/to/openscad`.

```sh
python src/garage-openscad/build.py /tmp/garage-openscad
```

| Output | Use |
|---|---|
| `garage.scad` | Standalone generated assembly. To make a lasting change, edit `walls.scad` or the frame source, then rebuild. Set `part` to choose a category and `piece` to draw one member or panel. |
| `frame.stl`, `walls.stl`, `doors.stl`, `glazing.stl` | OpenSCAD exports in millimetres, X east, Y north, Z up. |
| `garage.glb` | Four named nodes in metres, with glTF’s Y-up convention. The southwest origin is shared with the structural model. |
| `frame-and-walls.html` | Orbit preview with the GLB embedded. The page loads three.js 0.147.0 from jsDelivr. |

The September Plotly viewer still carries the engineering overlays, roof surfaces, floor and cabinet layout, equipment, and mural. This build starts the OpenSCAD migration with the frame and walls. The three.js sidebar will follow separately.
