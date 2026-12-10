#!/usr/bin/env python3
"""Add the sized steel and removable dock envelopes to the moving crane viewer."""

import base64
import json
from pathlib import Path
import re
from runpy import run_path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "viz" / HERE.name
PREVIOUS = "20261209.15-bridge-end-truck-hoist"
prior = run_path(str(ROOT / "studies" / PREVIOUS / "build.py"))
Mesh = prior["Mesh"]
XW, XC, XE = (prior[k] for k in ("XW", "XC", "XE"))
FRONT, REAR, HEEL, TIP = (prior[k] for k in ("FRONT", "REAR", "HEEL", "TIP"))
RAIL_TOP = prior["RAIL_TOP"]

# AISC displayed dimensions and concept envelope dimensions in model inches.
BRIDGE_DEPTH, BRIDGE_WIDTH, BRIDGE_WEB, BRIDGE_FLANGE = 10.2, 5.75, .240, .360
BOOM_DEPTH, BOOM_WIDTH, BOOM_WEB, BOOM_FLANGE = 7.93, 6.50, .245, .400
BRIDGE_BOTTOM = RAIL_TOP - BRIDGE_DEPTH
BOOM_BOTTOM = BRIDGE_BOTTOM - BOOM_DEPTH
TRUCK_HALF_WIDTH, TRUCK_TOP = 4.35, 235.4
FIXED_OUTER_X, FIXED_BOTTOM = 3.25, 236.35
DOCK_CHEEK_X, DOCK_Z = 5.40, 224.1
FRONT_PLATE, REAR_PLATE = "#288061", "#7a5895"
SIZE_CASE = json.loads((OUT / "center-first-order.json").read_text())
TARGETS = SIZE_CASE["crane_sizing"]["docking_targets"]


def bridge_section(y):
    mesh = Mesh()
    x0, x1 = XW + TRUCK_HALF_WIDTH, XE - TRUCK_HALF_WIDTH
    mesh.box(x0, y - BRIDGE_WIDTH/2, BRIDGE_BOTTOM, x1, y + BRIDGE_WIDTH/2, BRIDGE_BOTTOM + BRIDGE_FLANGE)
    mesh.box(x0, y - BRIDGE_WEB/2, BRIDGE_BOTTOM + BRIDGE_FLANGE,
             x1, y + BRIDGE_WEB/2, RAIL_TOP - BRIDGE_FLANGE)
    mesh.box(x0, y - BRIDGE_WIDTH/2, RAIL_TOP - BRIDGE_FLANGE, x1, y + BRIDGE_WIDTH/2, RAIL_TOP)
    return mesh


def boom_section():
    mesh = Mesh()
    mesh.box(XC - BOOM_WIDTH/2, HEEL, BOOM_BOTTOM, XC + BOOM_WIDTH/2, TIP, BOOM_BOTTOM + BOOM_FLANGE)
    mesh.box(XC - BOOM_WEB/2, HEEL, BOOM_BOTTOM + BOOM_FLANGE,
             XC + BOOM_WEB/2, TIP, BRIDGE_BOTTOM - BOOM_FLANGE)
    mesh.box(XC - BOOM_WIDTH/2, HEEL, BRIDGE_BOTTOM - BOOM_FLANGE, XC + BOOM_WIDTH/2, TIP, BRIDGE_BOTTOM)
    return mesh


def receivers(x, y, front):
    fixed, removable, pins, tongue = (Mesh() for _ in range(4))
    # Only the upper-web plates remain in the sweep with the cassette open.
    # Final attachment, seating and clearances are left for the fitted detail.
    for lo, hi in ((x-FIXED_OUTER_X, x-.125), (x+.125, x+FIXED_OUTER_X)):
        fixed.box(lo, y-.1875, FIXED_BOTTOM, hi, y+.1875, RAIL_TOP-.4)
    for side in (-1, 1):
        face = x + side*DOCK_CHEEK_X
        removable.box(face-.1875, y-2.25, DOCK_Z-1.2, face+.1875, y+2.25, RAIL_TOP-.4)
        lo, hi = sorted((face, x + side*(FIXED_OUTER_X-.1875)))
        removable.box(lo, y-2.25, FIXED_BOTTOM, hi, y+2.25, FIXED_BOTTOM+.375)
    removable.box(x-DOCK_CHEEK_X, y-2.25, DOCK_Z-1.5,
                  x+DOCK_CHEEK_X, y+2.25, DOCK_Z-1.0)
    tongue_bottom = DOCK_Z-1.0+(.22 if front else 0)
    tongue.box(x-1.45, y-.25, tongue_bottom, x+1.45, y+.25, BRIDGE_BOTTOM+.04)
    tongue.box(x-TRUCK_HALF_WIDTH, y-1.25, BRIDGE_BOTTOM-.10,
               x+TRUCK_HALF_WIDTH, y+1.25, 229.25)
    if front:
        removable.box(x-1.65, y-1.25, DOCK_Z-1.0, x+1.65, y+1.25, DOCK_Z-1.0+.22)
    else:
        for offset in (-.575, .575):
            removable.box(x-1.34, y+offset-.1875, DOCK_Z-1.0,
                          x+1.34, y+offset+.1875, DOCK_Z+1.05)
        pins.cylinder("x", x-.95, x+.95, y, DOCK_Z, .5)
        # The transverse section in the screen is illustrative. Show the pin
        # along Y through the fixed ears and center tongue.
        pins.vertices = [(x+py-y, y+px-x, pz) for px, py, pz in pins.vertices]
        pins.indices.reverse()
    return fixed, removable, pins, tongue


def following_trolley(mesh, quantum):
    # Let the retained manual trolley and hoist follow the new boom's wheel tread.
    dz = (BOOM_BOTTOM + BOOM_FLANGE) - prior["BOOM_TREAD"]
    coords = list(struct.unpack(f'<{len(base64.b64decode(mesh["p"]))//4}i', base64.b64decode(mesh["p"])))
    for i in range(2, len(coords), 3):
        coords[i] += round(dz * 25.4 / quantum)
    return {**mesh, "p":base64.b64encode(struct.pack(f"<{len(coords)}i", *coords)).decode()}


def main():
    assert FIXED_BOTTOM > TRUCK_TOP and TRUCK_HALF_WIDTH > FIXED_OUTER_X
    page = (ROOT / "viz" / PREVIOUS / "garage-3d.html").read_text()
    data = re.search(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>", page)
    quant, config, packed = data.groups()
    quantum, config, packed = float(quant), json.loads(config), json.loads(packed)
    meshes = {name: (following_trolley(mesh, quantum) if mesh["category"] == "hoist" else mesh)
              for name, mesh in packed.items()
              if mesh["category"] not in {"crossmembers", "boom", "stop-brackets", "stop-screws"}}

    def add(name, category, color, mesh):
        meshes[name] = mesh.pack(quantum, category, color)

    add("120 in W8×24 boom", "boom", "#c33c27", boom_section())
    for row, y in (("Front", FRONT), ("Rear", REAR)):
        add(f"{row} W10×22 crossmember", "crossmembers", "#ca8a24", bridge_section(y))
        stiffeners = Mesh()
        for lo, hi in ((XC-1.85, XC-BOOM_WEB/2), (XC+BOOM_WEB/2, XC+1.85)):
            stiffeners.box(lo, y-.1875, BOOM_BOTTOM+3.65, hi, y+.1875, BRIDGE_BOTTOM-BOOM_FLANGE)
        for x in (XC-1.6, XC+1.6):
            for yy in (y-1.35, y+1.35):
                stiffeners.cylinder("z", BRIDGE_BOTTOM-.7, BRIDGE_BOTTOM+.65, x, yy, .28)
        add(f"{row} boom connection and torsional restraint envelope", "boom-joints", "#9f4a2b", stiffeners)
        for side, x in (("west", XW), ("east", XE)):
            front = row == "Front"
            limit = TARGETS["minimum_front_vertical_target_lb" if front else "minimum_rear_vertical_target_lb"]
            color = FRONT_PLATE if front else REAR_PLATE
            fixed, engaged, pins, tongue = receivers(x, y, front)
            add(f"{row} {side} fixed upper-web reinforcement", "dock-mounts", color, fixed)
            add(f"{row} {side} moving dock tongue", "dock-tongues", color, tongue)
            add(f"{row} {side} receiver · {limit/1000:g} kip {'down' if front else 'uplift'} target",
                "dock-receivers", color, engaged)
            if not front:
                add(f"Rear {side} retained 1 in pin", "dock-pins", "#bc84d9", pins)

    for name in ("Cross W web 02", "Cross E web 02"):
        meshes[name].update(category="kingposts", color="#4d8e73")
    config.update(title="Crane steel and docking receivers",
                  sub="W8×24 boom · W10×22 crossmembers · four deployed docks",
                  dims="Receiver geometry is a concept envelope. See the seat and pin details.",
                  models=[dict(label="Accepted model", href="../20261209.13-upper-north-brace/garage-3d.html"),
                          dict(label="Dock plan", href="dock-plan.svg"),
                          dict(label="Receiver detail", href="dock-detail.svg"),
                          dict(label="Load case", href="../20261209.16-crane-tip-load/garage-3d.html")])
    payload = f"const MESH_Q={quant}; const VIEW={json.dumps(config)}; const MESHES={json.dumps(meshes)};"
    page = page[:data.start()] + payload.replace("</", "<\\/") + page[data.end()-len("</script>"):]
    page = page.replace("<title>Bridge end truck hoist</title>", "<title>Crane steel and docking receivers</title>")
    page = page.replace("id=\"rearStops\"> Engage rear screw stops when deployed",
                        "id=\"dockEngaged\" checked> Engage four docks at full extension")
    page = page.replace("label: 'Flush-top crossmembers and bolts'", "label: 'W10×22 crossmembers'")
    page = page.replace("""      {id: 'stop-brackets', label: 'Rear stop brackets', move: -.3},
      {id: 'stop-screws', label: 'Rear screw stop pads', move: -.36},""", """      {id: 'boom-joints', label: 'Boom joints and stiffeners', move: -.32},
      {id: 'dock-mounts', label: 'Fixed upper-web reinforcement'},
      {id: 'dock-tongues', label: 'Moving dock tongues', move: -.3},
      {id: 'dock-receivers', label: 'Dock seats and keepers', move: -.42},
      {id: 'dock-pins', label: 'Rear keeper pins', move: -.48},
      {id: 'kingposts', label: 'Continuous roof kingposts', move: .05},""")
    page = page.replace("label: 'Cantilever boom'", "label: 'W8×24 cantilever boom'")
    page = page.replace("    if (it.id === 'stop-screws' && $('rearStops').checked) it.group.position.z += 38.10;\n", "")
    # Fold dock engagement into visibility so component toggles, reset, and
    # explode cannot accidentally restore a closed receiver during motion.
    page = page.replace("    it.group.visible = on;", """    const dockedComponent = it.id === 'dock-receivers' || it.id === 'dock-pins';
    it.group.visible = on && (!dockedComponent || $('dockEngaged').checked);""")
    page = page.replace("'hoist', 'stop-brackets', 'stop-screws'", "'hoist', 'boom-joints', 'dock-tongues'")
    page = page.replace("""    $('rearStops').disabled = !deployed;
    if (!deployed) $('rearStops').checked = false;
    applyItem(ITEMS.find(it => it.id === 'stop-screws'));""", """    $('dockEngaged').disabled = !deployed;
    if (!deployed) $('dockEngaged').checked = false;
    ITEMS.filter(it => it.id === 'dock-receivers' || it.id === 'dock-pins').forEach(applyItem);""")
    page = page.replace("$('rearStops')", "$('dockEngaged')").replace("    $('dockEngaged').checked = false;\n    moveCrane();",
                                                                         "    $('dockEngaged').checked = true;\n    moveCrane();")
    page = page.replace('      <button class="btn" data-view="crane">', '''
      <button class="btn" data-view="docks">Docks</button>
      <button class="btn" data-view="crane">''')
    page = page.replace("    crane: [", "    docks: [-1.35, -1.1, -0.34],\n    crane: [")
    page = page.replace("(v === 'crane' ? 12300", "(v === 'docks' ? 5100 : v === 'crane' ? 12300")
    page = page.replace("const focus = v === 'crane' ?", f"""const focus = v === 'docks'
      ? new THREE.Vector3({XC * 25.4:.2f}, {(FRONT + REAR) * 12.7:.2f}, {228 * 25.4:.2f})
      : v === 'crane' ?""")
    assert "rearStops" not in page and "stop-screws" not in page and "dock-pins" in page
    (OUT / "garage-3d.html").write_text(page)


if __name__ == "__main__":
    main()
