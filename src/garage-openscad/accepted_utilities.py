"""Apply the accepted utility layout to the retained sliding-tube crane release."""

import argparse
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import build as cad

ROOT = cad.SOURCE.parents[1]
BASE = ROOT / "viz/20261210.04-accepted-sliding-tube-crane"
CONFIG = ROOT / "data/model/accepted-utility-layout.json"
PARTS = (
    cad.Part("Shed L-shaped countertop", "workbenches", "layout", "#c69670", piece="counter"),
    cad.Part("Shed south-return sink", "workbenches", "layout", "#c4cbd0", piece="sink"),
    cad.Part("Shed corner water heater", "equipment", "layout", "#e7e9eb", piece="heater"),
    cad.Part("Shed diagonal server cabinet", "equipment", "layout", "#435466", piece="server"),
    cad.Part("Loft electrical panel", "equipment", "layout", "#9daebd", piece="panel"),
    cad.Part("Loft Powerwall", "equipment", "layout", "#e5e9ef", piece="powerwall"),
)
PAYLOAD = re.compile(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>")


def export_parts(openscad, layout):
    c, s, h, r = (layout[key] for key in ("counter", "sink", "heater", "server"))
    panel, powerwall = (layout["loft"][key] for key in ("panel", "powerwall"))
    variables = dict(**c, sink_origin=s["origin"], sink_size=s["size"],
                     heater_center=h["center"], heater_diameter=h["diameter"], heater_height=h["height"],
                     server_center=r["center"], server_size=r["size"], server_angle=r["angle_degrees"],
                     panel_origin=panel["origin"], panel_size=panel["size"],
                     powerwall_origin=powerwall["origin"], powerwall_size=powerwall["size"])
    with TemporaryDirectory(prefix="garage-utilities-") as temp:
        directory = Path(temp)
        model = directory / "utilities.scad"
        data = "\n".join(f"{key} = {json.dumps(value)};" for key, value in variables.items())
        model.write_text(data + "\n" + (cad.SOURCE / "utilities.scad").read_text())
        return {part.name: cad.pack_mesh(part, cad.export_stl(
            openscad, model, directory / f"{part.piece}.stl", part)) for part in PARTS}


def export_walls(openscad, geometry):
    from accepted_layout import accepted_analysis_model
    from north_doors import wall_dimensions

    cap, *_ = accepted_analysis_model(openscad, upper_north_brace=True)
    part = next(part for part in cad.PARTS if part.name == "Walls")
    with TemporaryDirectory(prefix="garage-utility-walls-") as temp:
        directory = Path(temp)
        model = directory / "garage.scad"
        cad.write_scad(model, cap.frame, cap.cuts, southeast=geometry["southeast"],
                       north_door=wall_dimensions(geometry["north_doors"]),
                       added_frame=geometry["steel"], hidden_frame=cap.removed,
                       steel_fascia=(geometry["fascia_top_in"], geometry["hip_eave_in"],
                                     geometry["fascia_supports"], geometry["transverse_girders"]))
        return cad.pack_mesh(part, cad.export_stl(openscad, model, directory / "walls.stl", part))


def build(openscad, output):
    layout = json.loads(CONFIG.read_text())
    geometry = json.loads((BASE / "geometry.json").read_text())
    obsolete = set(layout["remove"])
    geometry["southeast"]["layout"] = [
        row for row in geometry["southeast"]["layout"] if row[0] not in obsolete
    ]
    shed = geometry["southeast"]["shed"]
    shed["west_wall_inset_in"] = layout["shed_west_wall_inset"]
    west_inside = geometry["southeast"]["door"]["east_jamb"] + shed["wall_thickness"] + shed["west_wall_inset_in"]
    counter = layout["counter"]
    if not (math.isclose(counter["return_origin"][0], west_inside)
            and math.isclose(west_inside + counter["return_size"][0], counter["east_origin"][0])):
        raise ValueError("Counter return does not span from the west wall to the east counter")
    geometry["utility_layout"] = {key: value for key, value in layout.items() if key != "remove"}
    geometry["status"] = "accepted utility and enclosure layout; earlier preliminary sliding-tube crane analysis"
    page = (BASE / "garage-3d.html").read_text()
    payload = PAYLOAD.search(page)
    if payload is None:
        raise ValueError("Accepted crane viewer has no mesh payload")
    quantum, view, meshes = payload.groups()
    if float(quantum) != cad.MESH_QUANTUM:
        raise ValueError("Accepted crane viewer uses a different mesh quantum")
    view, meshes = json.loads(view), json.loads(meshes)
    for name in obsolete:
        del meshes[name]
    meshes.update(export_parts(openscad, layout))
    meshes["Walls"] = export_walls(openscad, geometry)
    view["sub"] = "Accepted assembly · inset shed wall · sliding-tube crane"
    view["dims"] = "Structural colors use the preceding crane analysis. Shed wall support requires coordination."
    replacement = f"const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};"
    page = page[:payload.start()] + replacement.replace("</", "<\\/") + page[payload.end()-len("</script>"):]
    page = page.replace('        <button class="btn" type="button" id="shed-view"',
                        '        <button class="btn" type="button" id="loft-utilities">Loft utilities</button>\n'
                        '        <button class="btn" type="button" id="shed-view"')
    hook = "  const frameItem = ITEMS.find(it => it.id === 'frame');"
    if hook not in page or 'id="loft-utilities"' not in page:
        raise ValueError("Accepted crane viewer layout controls changed")
    page = page.replace(hook, """  $('loft-utilities').addEventListener('click', () => {
    applyPreset('shop');
    for (const id of ['doors', 'glazing']) {
      const item = ITEMS.find(it => it.id === id);
      item.mode = 'off';
      applyItem(item);
    }
    syncPresets();
    controls.target.set(360, 2500, 3960);
    camera.position.copy(controls.target).add(new THREE.Vector3(4600, 1500, 1100));
    controls.update();
    queueDraw();
  });
""" + hook)
    shed_camera = """      const hinge = new THREE.Vector3(...VIEW.southEntry.hinge);
      controls.target.copy(hinge).add(new THREE.Vector3(1100, -390, 1150));
      camera.position.copy(controls.target).add(new THREE.Vector3(300, -6900, 2200));"""
    if shed_camera not in page:
        raise ValueError("Accepted crane viewer shed camera changed")
    page = page.replace(shed_camera, """      controls.target.set(5010, -690, 1450);
      camera.position.copy(controls.target).add(new THREE.Vector3(-2000, 4450, 900));""")
    output.mkdir(parents=True, exist_ok=True)
    (output / "garage-3d.html").write_text(page)
    (output / "geometry.json").write_text(json.dumps(geometry, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    options = parser.parse_args()
    build(options.openscad, options.output)


if __name__ == "__main__":
    main()
