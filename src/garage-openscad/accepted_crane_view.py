"""Compose the accepted garage display from the selected sliding-frame view."""

import json
import re


def utilisation_color(value, stops):
    for (lo, start), (hi, end) in zip(stops, stops[1:]):
        if value <= hi:
            fraction = max(0, min(1, (value-lo)/(hi-lo)))
            colors = [tuple(bytes.fromhex(color[1:])) for color in (start, end)]
            return "#" + "".join(f"{round(a+(b-a)*fraction):02x}" for a,b in zip(*colors))
    return stops[-1][1]


def load_family(combo):
    if combo.startswith("S"):
        return "service"
    if "[W" in combo:
        return "wind"
    if "[E" in combo:
        return "seismic"
    return "gravity"


def build_view(output, root, study, deployed, stowed, include_rear_tie):
    page = (root/"viz"/study/"garage-3d.html").read_text()
    payload = re.search(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>", page)
    if payload is None:
        raise ValueError("Sliding-frame viewer has no mesh payload")
    quantum, view, meshes = payload.groups()
    view, meshes = json.loads(view), json.loads(meshes)
    for name, mesh in meshes.items():
        if "member" not in mesh or name not in deployed["members"]:
            continue
        row, state = max(((a["members"][name], state) for a,state in ((deployed,"deployed"),(stowed,"stowed"))),
                         key=lambda row: row[0]["dcr"])
        dcr, combo = row["dcr"], row["combo"]
        mesh["member"].update(dcr=dcr, combo=f"{combo} · {state}")
        mesh["colors"].update(utilisation=utilisation_color(dcr, view["utilisation"]),
                              governing=view["governing"][load_family(combo)])
    view.update(title="Garage renovation",
                sub="Accepted assembly · 36 in sliding-tube crane · continuous roof kingposts",
                dims="Structural colors show the governing stowed or deployed second-order member ratio.",
                initialPreset="assembly", initialCamera="iso", hasResults=True,
                models=[dict(label="Accepted model",href="garage-3d.html",current=True)])
    data = f"const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};"
    page = page[:payload.start()] + data.replace("</","<\\/") + page[payload.end()-len("</script>"):]
    page = page.replace("<title>Sliding square-tube crane</title>","<title>Garage renovation</title>")
    page = page.replace('id="carriage" min="0" max="42" value="42"', 'id="carriage" min="0" max="42" value="0"')
    page = page.replace('id="carriageVal" for="carriage">Deployed', 'id="carriageVal" for="carriage">Stowed')
    page = page.replace('id="parked" checked>', 'id="parked" disabled>')
    page = page.replace("    $('carriage').value = 42;\n    $('parked').checked = true;",
                        "    $('carriage').value = 0;\n    $('parked').checked = false;")
    if include_rear_tie:
        page = page.replace("label: 'Optional rear tie', move: -.32, mode: 'off'",
                            "label: 'Rear anti-racking tie', move: -.32")
    page = page.replace("    frameItem.parts.forEach(part => {",
                        """    ['frame', 'runways', 'opening', 'kingposts']
      .flatMap(id => ITEMS.find(it => it.id === id).parts).forEach(part => {""")
    page = page.replace('        <button class="btn" type="button" id="shed-view"',
                        '        <button class="btn" type="button" id="crane-view">Sliding-tube crane</button>\n'
                        '        <button class="btn" type="button" id="shed-view"')
    after = "  $('parked').addEventListener('change', moveTubes);"
    if after not in page:
        raise ValueError("Sliding crane control block is missing")
    page = page.replace(after, after + """
  $('crane-view').addEventListener('click', () => {
    applyPreset('frame');
    $('carriage').value = $('carriage').max;
    $('parked').checked = true;
    moveTubes();
    setView('docks');
  });""")
    page = page.replace("  resize(); applyTheme(); applyPreset(VIEW.initialPreset ?? 'assembly');",
                        "  resize(); applyTheme(); applyPreset(VIEW.initialPreset ?? 'assembly'); moveTubes();")
    (output/"garage-3d.html").write_text(page)
