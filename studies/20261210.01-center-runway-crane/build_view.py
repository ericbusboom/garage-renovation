#!/usr/bin/env python3
"""Show the third girder, tandem trolleys and static forces in the garage viewer."""

import base64
import json
from math import cos, pi, sin
from pathlib import Path
import re
from runpy import run_path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "viz" / HERE.name
PRIOR = "20261209.18-crane-steel-and-docks"
BRIDGE = "20261209.15-bridge-end-truck-hoist"
reference = run_path(str(ROOT / "studies" / BRIDGE / "build.py"))
Mesh = reference["Mesh"]
XC, SOFFIT, RAIL_TOP = (reference[key] for key in ("XC", "SOFFIT", "RAIL_TOP"))
BOOM_TOP, BOOM_BOTTOM = 222.0, 214.07
WHEEL_BASE = SOFFIT + .4
HALF_TROLLEY = 2.5
RAIL_COLOR, TROLLEY_COLOR = "#155874", "#d99b2f"
FRONT_COLOR, REAR_COLOR = "#b23e2d", "#8756a8"


def beam(x, y0, y1, z):
    mesh = Mesh()
    mesh.box(x-3.25, y0, z, x+3.25, y1, z+.4)
    mesh.box(x-.1225, y0, z+.4, x+.1225, y1, z+7.53)
    mesh.box(x-3.25, y0, z+7.53, x+3.25, y1, z+7.93)
    return mesh


def trolley(y, rear):
    mesh, capture = Mesh(), Mesh()
    for lo, hi in ((XC-4.35, XC-3.6), (XC+3.6, XC+4.35)):
        mesh.box(lo, y-HALF_TROLLEY, 223.3, hi, y+HALF_TROLLEY, 234.0)
    for wheel_y in (y-1.2, y+1.2):
        for lo, hi in ((XC-3.65, XC-1.2), (XC+1.2, XC+3.65)):
            mesh.cylinder("x", lo, hi, wheel_y, WHEEL_BASE+1.05, 1.05)
    mesh.box(XC-4.35, y-1.75, BOOM_TOP, XC+4.35, y+1.75, 223.8)
    if rear:
        for lo, hi in ((XC-3.6, XC-1.4), (XC+1.4, XC+3.6)):
            capture.box(lo, y-1.4, SOFFIT-.80, hi, y+1.4, SOFFIT-.12)
    return mesh, capture


def force_arrow(x, y, z, direction):
    mesh = Mesh()
    tip = (x, y, z)
    ring_z, tail_z = z-direction*5, z-direction*19
    mesh.cylinder("z", min(tail_z, ring_z), max(tail_z, ring_z), x, y, .75)
    ring = [(x+2.5*cos(i*pi/6), y+2.5*sin(i*pi/6), ring_z) for i in range(12)]
    mesh.face(*(ring[::-1] if direction > 0 else ring))
    for i in range(12):
        j = (i+1) % 12
        if direction > 0:
            mesh.face(ring[i], ring[j], tip)
        else:
            mesh.face(ring[j], ring[i], tip)
    return mesh


def lower_hoist(mesh, quantum):
    # The bridge study's manual trolley was shifted to the selected W8×24 tread.
    dz = (BOOM_BOTTOM+.4) - (RAIL_TOP-10.2-7.93+.4)
    raw = base64.b64decode(mesh["p"])
    coords = list(struct.unpack(f"<{len(raw)//4}i", raw))
    for i in range(2, len(coords), 3):
        coords[i] += round(dz*25.4/quantum)
    return {**mesh, "p":base64.b64encode(struct.pack(f"<{len(coords)}i",*coords)).decode()}


def build():
    result = json.loads((OUT/"static-second-order.json").read_text())
    basis = result["crane_load_basis"]
    rail = "Cross Center girder"
    page = (ROOT/"viz"/PRIOR/"garage-3d.html").read_text()
    data = re.search(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>", page)
    quant, config, packed = data.groups()
    quantum, config, packed = float(quant), json.loads(config), json.loads(packed)
    remove = {"carriage-trolleys","crossmembers","boom","boom-joints","dock-mounts",
              "dock-tongues","dock-receivers","dock-pins"}
    meshes = {name: (lower_hoist(p, quantum) if p["category"] == "hoist" else p)
              for name,p in packed.items() if p["category"] not in remove}

    def add(name, group, color, mesh):
        meshes[name] = mesh.pack(quantum, group, color)

    for name in ("Cross W girder", "Cross E girder"):
        meshes[name].update(category="side-rails", color="#667e8d")
    add(rail, "runways", RAIL_COLOR, beam(XC,71,268,SOFFIT))
    check = result["members"][rail]
    meshes[rail]["member"] = dict(section="W8×24", dcr=check["dcr"], combo=check["combo"])
    add("120 in W8×24 boom", "boom", "#c33c27", beam(XC,basis["tail_y_in"],basis["tip_y_in"],BOOM_BOTTOM))
    assert max(row["y"] for row in basis["reactions_on_building"][rail].values()) + HALF_TROLLEY < 264.75
    for name,row in basis["reactions_on_building"][rail].items():
        y, f = row["y"],row["force_z_lb"]
        mesh, catch = trolley(y, f>0)
        add(f"{name.title()} carriage trolley", "carriage-trolleys", TROLLEY_COLOR, mesh)
        if f>0:
            add(f"{name.title()} positive capture envelope", "captures", REAR_COLOR, catch)
        add(f"{name.title()} · {abs(f):,.0f} lb {'up' if f>0 else 'down'}", "forces",
            REAR_COLOR if f>0 else FRONT_COLOR, force_arrow(XC,y,SOFFIT,1 if f>0 else -1))
    add("Physical boom tip · 2,000 lb down", "forces", FRONT_COLOR,
        force_arrow(XC,basis["tip_y_in"],BOOM_TOP,-1))
    config.update(title="Center-runway cantilever crane",
                  sub="Three W8×24 girders · four tandem trolleys · one crane runway",
                  dims="2,000 lb static tip load shown at full extension.",
                  models=[dict(label="Accepted model",href="../20261209.13-upper-north-brace/garage-3d.html"),
                          dict(label="Two-runway crane",href=f"../{PRIOR}/garage-3d.html"),
                          dict(label="Force diagram",href="center-load-diagram.svg")])
    payload = f"const MESH_Q={quant}; const VIEW={json.dumps(config)}; const MESHES={json.dumps(meshes)};"
    page = page[:data.start()] + payload.replace("</","<\\/") + page[data.end()-len("</script>"):]
    page = page.replace("<title>Crane steel and docking receivers</title>","<title>Center-runway cantilever crane</title>")
    page = page.replace('id="dockEngaged" checked> Engage four docks at full extension',
                        'id="showForces" checked> Show 2,000 lb tip case at full extension')
    start = page.index("      {id: 'runways',")
    stop = page.index("      {id: 'kingposts',", start)
    page = page[:start] + """      {id: 'runways', label: 'Cross Center W8×24 runway'},
      {id: 'side-rails', label: 'Cross W and Cross E roof girders'},
      {id: 'opening', label: 'North opening and steel'},
      {id: 'old-head', label: 'Existing head infill', mode: 'off'},
      {id: 'carriage-trolleys', label: 'Four tandem trolleys', move: -.12},
      {id: 'captures', label: 'Rear uplift capture envelopes', move: -.19},
      {id: 'forces', label: '2,000 lb tip and four station loads'},
""" + page[stop:]
    page = page.replace("const dockedComponent = it.id === 'dock-receivers' || it.id === 'dock-pins';",
                        "const loadArrow = it.id === 'forces';").replace("!dockedComponent", "!loadArrow")
    page = page.replace("$('dockEngaged')","$('showForces')")
    page = page.replace("'carriage-trolleys', 'crossmembers', 'boom', 'hoist', 'boom-joints', 'dock-tongues'",
                        "'carriage-trolleys', 'captures', 'boom', 'hoist'")
    page = page.replace("it.id === 'dock-receivers' || it.id === 'dock-pins'", "it.id === 'forces'")
    page = page.replace('data-view="docks">Docks', 'data-view="docks">Trolley detail')
    assert "dockEngaged" not in page and "side-rails" in page
    (OUT/"garage-3d.html").write_text(page)


if __name__ == "__main__":
    build()
