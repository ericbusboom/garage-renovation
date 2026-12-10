#!/usr/bin/env python3
"""Redraw the rolling hoist with bridge end trucks, using the prior study's viewer."""

import base64
import json
import re
import runpy
import struct
from math import cos, pi, sin
from pathlib import Path

from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "viz" / HERE.name
PRIOR = "20261209.14-rolling-cantilever-hoist"
basis = runpy.run_path(str(HERE.parent / PRIOR / "build.py"))
XW, XC, XE = (basis[key] for key in ("XW", "XC", "XE"))
FRONT = basis["FRONT_DEPLOYED"]
REAR, HEEL, TIP, HOOK = basis["stations"](FRONT)
SOFFIT = basis["SOFFIT"]
RAIL_TOP = basis["FASCIA"]["start"][2] + basis["FASCIA"]["depth"] / 2
OLD_HEAD = basis["OLD_HEAD"]

# Trial envelopes in model inches. X east, Y north, Z up.
# Bridge top is flush with both runways. Extra bridge depth drops the direct
# connection below the fascia. No separate hanger is modeled.
BOOM_TOP = 228.0
BOOM_BOTTOM = BOOM_TOP - 8
HOOK_Z = BOOM_BOTTOM - 24
TRUCK_END = 5.5
PAD_TRAVEL = 1.5
RAIL_TREAD = SOFFIT + 0.4
BOOM_TREAD = BOOM_BOTTOM + 0.5
Y_INSIDE_FASCIA = basis["FASCIA_INSIDE"]


class Mesh:
    """Collect study primitives as indexed triangles in the viewer's format."""

    def __init__(self):
        self.vertices = []
        self.indices = []

    def face(self, *points):
        first = len(self.vertices)
        self.vertices.extend(points)
        for j in range(1, len(points) - 1):
            self.indices.extend((first, first + j, first + j + 1))

    def box(self, x0, y0, z0, x1, y1, z1):
        points = [(x0,y0,z0), (x1,y0,z0), (x1,y1,z0), (x0,y1,z0),
                  (x0,y0,z1), (x1,y0,z1), (x1,y1,z1), (x0,y1,z1)]
        for corners in ((0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)):
            self.face(*(points[i] for i in corners))

    def cylinder(self, axis, start, end, u, v, radius):
        def point(length, i):
            angle = pi * i / 8
            a, b = u + radius * cos(angle), v + radius * sin(angle)
            return (length, a, b) if axis == "x" else (a, b, length)

        low = [point(start, i) for i in range(16)]
        high = [point(end, i) for i in range(16)]
        self.face(*reversed(low))
        self.face(*high)
        for j in range(16):
            k = (j + 1) % 16
            self.face(low[j], low[k], high[k], high[j])

    def pack(self, quantum, category, color):
        def encode(values, fmt):
            return base64.b64encode(struct.pack(f"<{len(values)}{fmt}", *values)).decode()

        coords = [round(value * 25.4 / quantum) for point in self.vertices for value in point]
        return dict(p=encode(coords, "i"), i=encode(self.indices, "H"), w=2,
                    category=category, color=color, opacity=1)


def build_view():
    page = (ROOT / "viz" / PRIOR / "garage-3d.html").read_text()
    data = re.search(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>", page)
    quantum, view_json, meshes_json = data.groups()
    view, meshes = json.loads(view_json), json.loads(meshes_json)
    meshes = {name: data for name, data in meshes.items()
              if data["category"] not in {"carriage-trolleys", "crossmembers", "boom", "hoist"}}

    def add(name, category, color, mesh):
        meshes[name] = mesh.pack(float(quantum), category, color)

    for name, x in (("West", XW), ("East", XE)):
        channels, wheels, bracket, screw = (Mesh() for _ in range(4))
        south, north = REAR - TRUCK_END, FRONT + TRUCK_END
        for lo, hi in ((x - 4.35, x - 3.85), (x + 3.85, x + 4.35)):
            channels.box(lo, south, 229, hi, north, 235.4)
        for lo, hi in ((x - 4.35, x - 3.4), (x + 3.4, x + 4.35)):
            channels.box(lo, south, 228.5, hi, north, 229)
        for y in (REAR, FRONT):
            for lo, hi in ((x - 3.85, x - 1.05), (x + 1.05, x + 3.85)):
                wheels.cylinder("x", lo, hi, y, RAIL_TREAD + 1.8, 1.8)
        for y in (south + .4, north - .4):
            channels.box(x - 4.35, y - .25, 227.8, x + 4.35, y + .25, 228.5)
        bracket.box(x - 4.35, REAR - 1, 226, x + 4.35, REAR + 1, 228)
        for lo, hi in ((x - 4.35, x - 3.85), (x + 3.85, x + 4.35)):
            bracket.box(lo, REAR - 1, 228, hi, REAR + 1, 229.25)
        screw.cylinder("z", 223.5, SOFFIT - PAD_TRAVEL - .35, x, REAR, .43)
        screw.cylinder("z", SOFFIT - PAD_TRAVEL - .35, SOFFIT - PAD_TRAVEL, x, REAR, .88)
        add(f"{name} bridge end truck channels", "carriage-trolleys", "#d89c29", channels)
        add(f"{name} bridge end truck wheels", "carriage-trolleys", "#c18522", wheels)
        add(f"{name} rear stop bracket (concept)", "stop-brackets", "#636a72", bracket)
        add(f"{name} rear screw stop pad (concept)", "stop-screws", "#805b99", screw)

    for name, y in (("Front", FRONT), ("Rear", REAR)):
        bridge, bolts = Mesh(), Mesh()
        lo, hi = XW + 4.35, XE - 4.35
        # Side flanges and a centered web give a recognizable crossmember without
        # selecting a structural product or prescribing connection hardware.
        bridge.box(lo, y - 2.3, BOOM_TOP, hi, y + 2.3, BOOM_TOP + .45)
        bridge.box(lo, y - .22, BOOM_TOP + .45, hi, y + .22, RAIL_TOP - .45)
        bridge.box(lo, y - 2.3, RAIL_TOP - .45, hi, y + 2.3, RAIL_TOP)
        for x in (XC - 1.6, XC + 1.6):
            for hole_y in (y - 1.25, y + 1.25):
                bolts.cylinder("z", BOOM_TOP - .78, BOOM_TOP + .74, x, hole_y, .32)
        add(f"{name} crossmember, flush top", "crossmembers", "#c67c21", bridge)
        add(f"{name} direct boom connection (schematic)", "crossmembers", "#783f2f", bolts)

    boom = Mesh()
    boom.box(XC - 3, HEEL, BOOM_BOTTOM, XC + 3, TIP, BOOM_TREAD)
    boom.box(XC - .245, HEEL, BOOM_TREAD, XC + .245, TIP, BOOM_TOP - .5)
    boom.box(XC - 3, HEEL, BOOM_TOP - .5, XC + 3, TIP, BOOM_TOP)
    add("120-inch red cantilever boom", "boom", "#c33c27", boom)

    trolley, wheels, hoist = Mesh(), Mesh(), Mesh()
    for lo, hi in ((XC - 4.35, XC - 3.45), (XC + 3.45, XC + 4.35)):
        trolley.box(lo, HOOK - 4.2, BOOM_BOTTOM - 4, hi, HOOK + 4.2, BOOM_TREAD + 2.2)
    for y in (HOOK - 2.5, HOOK + 2.5):
        for lo, hi in ((XC - 3.45, XC - 1.1), (XC + 1.1, XC + 3.45)):
            wheels.cylinder("x", lo, hi, y, BOOM_TREAD + 1.2, 1.2)
    trolley.box(XC - 4.35, HOOK - .7, BOOM_BOTTOM - 4.9, XC + 4.35, HOOK + .7, BOOM_BOTTOM - 4)
    trolley.box(XC - .55, HOOK - .55, BOOM_BOTTOM - 6, XC + .55, HOOK + .55, BOOM_BOTTOM - 4.9)
    hoist.box(XC - 3.0, HOOK - 2.9, HOOK_Z + 6, XC + 3.0, HOOK + 2.9, BOOM_BOTTOM - 7)
    hoist.cylinder("z", HOOK_Z, HOOK_Z + 6, XC, HOOK, .2)
    add("Blue manual push trolley, wheels above the bottom flange", "hoist", "#177caf", trolley)
    add("Manual trolley wheels", "hoist", "#26313e", wheels)
    add("Hoist and raised hook envelope", "hoist", "#536c77", hoist)

    view.update(title="Bridge end truck hoist",
                sub="Flush-top crossmembers · direct boom connection · empty carriage travel",
                dims="48.5 in runway gauge · 120 in boom",
                initialCamera="crane",
                models=[dict(label="Accepted model", href="../20261209.13-upper-north-brace/garage-3d.html"),
                        dict(label="Previous crane", href=f"../{PRIOR}/garage-3d.html"),
                        dict(label="Study drawing", href="bridge-end-truck-hoist.pdf")])
    payload = f"const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};"
    page = page[:data.start()] + payload.replace("</", "<\\/") + page[data.end() - len("</script>"):]
    page = page.replace("<title>Rolling cantilever hoist</title>", "<title>Bridge end truck hoist</title>")
    page = page.replace("label: 'Four carriage trolleys'", "label: 'Bridge end trucks and wheels'")
    page = page.replace("label: 'Two crossmembers'", "label: 'Flush-top crossmembers and bolts'")
    page = page.replace("label: 'Hoist and independent trolley'", "label: 'Manual trolley and hoist'")
    page = page.replace("      {id: 'boom',", """      {id: 'stop-brackets', label: 'Rear stop brackets', move: -.3},
      {id: 'stop-screws', label: 'Rear screw stop pads', move: -.36},
      {id: 'boom',""")
    page = page.replace('    <div class="shortcuts">', '''    <label class="check">
      <input type="checkbox" id="rearStops"> Engage rear screw stops when deployed
    </label>
    <div class="shortcuts">''')
    page = page.replace("'crossmembers', 'boom', 'hoist'", "'crossmembers', 'boom', 'hoist', 'stop-brackets', 'stop-screws'")
    page = page.replace("    const hook = +$('hoistPos').value;", f"""    const hook = +$('hoistPos').value;
    const deployed = travel === {basis['TRAVEL']};
    $('rearStops').disabled = !deployed;
    if (!deployed) $('rearStops').checked = false;
    applyItem(ITEMS.find(it => it.id === 'stop-screws'));""")
    page = page.replace("  $('hoistPos').addEventListener", "  $('rearStops').addEventListener('change', moveCrane);\n  $('hoistPos').addEventListener")
    page = page.replace("    moveCrane();\n    explode", "    $('rearStops').checked = false;\n    moveCrane();\n    explode")
    page = page.replace("    it.group.position.z = explode * (it.move || 0);", f"""    it.group.position.z = explode * (it.move || 0);
    if (it.id === 'stop-screws' && $('rearStops').checked) it.group.position.z += {PAD_TRAVEL * 25.4:.2f};""")
    page = page.replace('      <button class="btn" data-view="iso">', '''      <button class="btn" data-view="crane">Crane detail</button>
      <button class="btn" data-view="iso">''')
    page = page.replace("    iso:   ", "    crane: [-1.15, 1.4, -0.25],\n    iso:   ")
    page = page.replace("    const dist = SIZE.length() * 1.8", "    const dist = (v === 'crane' ? 12300 : SIZE.length() * 1.8)")
    page = page.replace("    controls.target.copy(TARGET);\n    camera.position.copy(TARGET).addScaledVector(d, dist);", f"""    const focus = v === 'crane' ? new THREE.Vector3({XC * 25.4}, 6450, 5530) : TARGET;
    controls.target.copy(focus);
    camera.position.copy(focus).addScaledVector(d, dist);""")
    page = page.replace("clearPts(); setView('iso');", "clearPts(); setView(VIEW.initialCamera ?? 'iso');")
    (OUT / "garage-3d.html").write_text(page)


def build_sheet():
    rl_config.useA85 = False
    c = Canvas(str(OUT / "bridge-end-truck-hoist.pdf"), pagesize=(960, 620), invariant=True)
    c.setTitle("Bridge end truck hoist at the north loft door")
    ink, gray, pale, rail, gold, red, blue, violet = map(
        HexColor, ("#172b35", "#556873", "#d9e4e8", "#517689",
                   "#c68a2d", "#bc402c", "#1878a3", "#805b99"))

    def label(x, y, text, size=10, color=ink, bold=False, center=False):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        (c.drawCentredString if center else c.drawString)(x, y, text)

    def line(x0, y0, x1, y1, color=gray, width=1, dashed=False):
        c.setStrokeColor(color)
        c.setLineWidth(width)
        c.setDash(3, 3) if dashed else c.setDash()
        c.line(x0, y0, x1, y1)

    def rect(x, y, w, h, color):
        c.setFillColor(color)
        c.rect(x, y, w, h, fill=1, stroke=0)

    def circle(x, y, r, color):
        c.setFillColor(color)
        c.circle(x, y, r, fill=1, stroke=0)

    label(35, 580, "Bridge end truck hoist at the north loft door", 25, bold=True)
    label(35, 557, "December 9, 2026  /  Concept envelopes in inches  /  Elevations compressed vertically", 10, gray)
    line(35, 544, 925, 544, pale)
    label(35, 521, "DEPLOYED SIDE ELEVATION", 11, bold=True)
    label(625, 521, "PLAN OF THE MOVING BRIDGE", 11, bold=True)

    for deployed, base_z in ((True, 362), (False, 212)):
        front = FRONT if deployed else basis["FRONT_STOWED"]
        r, heel, tip, hook = basis["stations"](front)
        sy = lambda y: 65 + (y - basis["SOUTH"]) * 2.1
        sz = lambda z: base_z + (z - 119.25) * .93
        line(sy(basis["SOUTH"]), sz(119.25), sy(basis["NORTH"]), sz(119.25), pale, 3)
        rect(sy(basis["SOUTH"]), sz(SOFFIT), sy(basis["NORTH"])-sy(basis["SOUTH"]), (RAIL_TOP-SOFFIT)*.93, rail)
        line(sy(basis["NORTH_FACE"]), sz(119), sy(basis["NORTH_FACE"]), sz(248), gray, .65, True)
        rect(sy(r-TRUCK_END), sz(228.5), (60+2*TRUCK_END)*2.1, 3.05, gold)
        for y in (r, front):
            circle(sy(y), sz(RAIL_TREAD+1.8), 3.6, gold)
        rect(sy(heel), sz(BOOM_BOTTOM), 252, 7.44, red)
        rect(sy(hook) - 6, sz(BOOM_BOTTOM-6), 12, 6.2, blue)
        rect(sy(hook) - 4, sz(HOOK_Z + 6), 8, 9, gray)
        line(sy(hook), sz(HOOK_Z+6), sy(hook), sz(HOOK_Z), gray, 1)
        rect(sy(r)-2.5, sz(224), 5, (SOFFIT-224-(0 if deployed else PAD_TRAVEL))*.93, violet)
        rect(sy(Y_INSIDE_FASCIA), sz(SOFFIT), 13.65, (RAIL_TOP-SOFFIT)*.93, rail)
        if deployed:
            line(sy(basis["NORTH_FACE"]), sz(151), sy(hook), sz(151))
            for y in (basis["NORTH_FACE"], hook):
                line(sy(y)-2, sz(151)-3, sy(y)+2, sz(151)+3)
            label(sy(basis["NORTH_FACE"])+7, sz(151)+7, "35.5 hook reach", 8, gray)
            label(sy(r)-36, sz(207), "Rear screw pad", 9, violet)
            line(sy(r), sz(213), sy(r), sz(223), violet, .7)
            label(sy(basis["NORTH_FACE"])+5, sz(245), "North post face", 8, gray)
            label(72, sz(231)+13, "Cross W / Cross E and flush-top crossmembers", 9, rail)
        else:
            label(35, 340, "STOWED SIDE ELEVATION", 11, bold=True)
            line(sy(basis["INNER_DOOR"]), sz(119), sy(basis["INNER_DOOR"]), sz(230.32), gray, 1.6)
            label(sy(basis["NORTH_FACE"])+5, sz(206), "5.5 behind leaf", 8, gray)
            label(sy(heel), sz(193), "120 overall boom", 8, red)

    px = lambda y: 632 + (y - 186) * 2.03
    py = lambda x: 351 + (x-XW) * 2.6
    for x, name in ((XW, "Cross W"), (XE, "Cross E")):
        line(px(186), py(x), px(basis["NORTH"]), py(x), rail, 2)
        rect(px(REAR-TRUCK_END), py(x)-5, (60+TRUCK_END*2)*2.03, 10, gold)
        label(px(186), py(x)+10, name, 9, rail)
        circle(px(REAR), py(x), 3.3, violet)
    for y in (REAR, FRONT):
        line(px(y), py(XW), px(y), py(XE), gold, 6)
    line(px(HEEL), py(XC), px(TIP), py(XC), red, 6)
    circle(px(HOOK), py(XC), 4, blue)
    line(px(basis["NORTH_FACE"]), 333, px(basis["NORTH_FACE"]), 498, gray, .8, True)
    label(638, 322, "60 wheel-station spacing  /  48.5 runway gauge", 9, gray)
    label(638, 303, "Yellow end truck on each runway", 9, gold)
    label(638, 288, "Violet rear screw pads under each runway flange", 9, violet)
    label(638, 273, "Blue manual trolley on lower flange of red boom", 9, blue)

    line(35, 185, 925, 185, pale)
    label(35, 162, "DIRECT CONNECTION AND DOOR HEAD", 11, bold=True)
    label(35, 141, f"Crossmember top +{RAIL_TOP:g}. Boom top +{BOOM_TOP:g}, bolted under both crossmembers.", 9)
    label(35, 123, "Existing upper head +225.75 overlaps the boom by 2.25.", 9)
    label(35, 105, "Tall leaf to steel soffit +230.32 gives 2.32 nominal clearance.", 9)
    label(35, 87, "Confirm clearance under load and through door hardware.", 9)
    label(563, 162, "REAR SCREW STOP CONCEPT", 11, bold=True)
    label(563, 141, "Pads rise from the rear trucks to the runway flange undersides.", 9)
    label(563, 123, "Projected hook load adds 1.8 P down front and 0.8 P up rear.", 9)
    label(563, 105, "Check flange contact, bracket strength and positive travel lock.", 9)
    label(563, 87, "No equipment, fastener or working-load rating assigned.", 9)
    line(35, 64, 925, 64, pale)
    label(35, 42, "Basis: accepted garage frame and Eric's two equipment references. Wheel, bridge, boom, trolley and stop shapes are illustrative.", 8.5, gray)
    c.showPage()

    label(35, 580, "Rear crossmember and uplift restraint", 25, bold=True)
    label(35, 557, "Section looking north through the rear wheel stations  /  Schematic  /  Elevations in inches", 10, gray)
    line(35, 544, 925, 544, pale)
    sx = lambda x: 474 + (x-XC)*12
    sz = lambda z: 284 + (z-224)*12

    def section_box(x0, z0, x1, z1, color):
        rect(sx(x0), sz(z0), (x1-x0)*12, (z1-z0)*12, color)

    for x, name in ((XW, "Cross W girder"), (XE, "Cross E girder")):
        section_box(x-3.25, RAIL_TOP-.4, x+3.25, RAIL_TOP, rail)
        section_box(x-.125, RAIL_TREAD, x+.125, RAIL_TOP-.4, rail)
        section_box(x-3.25, SOFFIT, x+3.25, RAIL_TREAD, rail)
        for lo, hi in ((x-4.35,x-3.85), (x+3.85,x+4.35)):
            section_box(lo, 228, hi, 235.4, gold)
        for lo, hi in ((x-3.85,x-1.05), (x+1.05,x+3.85)):
            section_box(lo, RAIL_TREAD, hi, RAIL_TREAD+3.6, gold)
        section_box(x-4.35, 226, x+4.35, 228, gray)
        section_box(x-.4, 223.5, x+.4, SOFFIT-.35, violet)
        section_box(x-.88, SOFFIT-.35, x+.88, SOFFIT, violet)
        label(sx(x), sz(RAIL_TOP)+16, name, 10, rail, center=True)

    section_box(XW+4.35, BOOM_TOP, XE-4.35, RAIL_TOP, gold)
    section_box(XC-3, BOOM_TOP-.5, XC+3, BOOM_TOP, red)
    section_box(XC-.245, BOOM_TREAD, XC+.245, BOOM_TOP-.5, red)
    section_box(XC-3, BOOM_BOTTOM, XC+3, BOOM_TREAD, red)
    for x in (XC-1.6, XC+1.6):
        section_box(x-.25, BOOM_TOP-.78, x+.25, BOOM_TOP+.74, ink)
    label(sx(XC), sz(RAIL_TOP-.7)-13, "Rear crossmember", 11, ink, bold=True, center=True)
    label(sx(XC)+51, sz(224), "Direct bolted connection", 10, red)
    line(sx(XC)+45, sz(224)+3, sx(XC+1.6)+3, sz(BOOM_TOP-.35), red)
    label(sx(XC), sz(217)-7, "Red boom section", 10, red, center=True)
    label(742, 239, "Pad bears up against", 10, violet)
    label(742, 225, "runway lower flange", 10, violet)
    line(741, 252, sx(XE)+7, sz(SOFFIT)-5, violet)
    label(140, 239, "Bracket carries the pad", 10, gray)
    label(140, 225, "with the moving end truck", 10, gray)
    line(181, 251, sx(XW)-9, sz(226)+1)
    line(35, 183, 925, 183, pale)
    label(35, 159, "TRAVEL", 11, bold=True)
    label(35, 138, "Pads retracted. Wheels carry the bridge on top of each runway's lower flange.", 10)
    label(35, 109, "DEPLOYED LIFT", 11, bold=True)
    label(35, 88, "Pads engaged under both rear flanges. A separate positive lock restrains longitudinal travel.", 10)
    line(35, 64, 925, 64, pale)
    label(35, 42, "The screw, contact face and bracket are schematic. Their design and the runway's local flange capacity remain open.", 9, gray)
    c.showPage()
    c.save()


if __name__ == "__main__":
    assert FRONT + TRUCK_END < Y_INSIDE_FASCIA
    assert OLD_HEAD < BOOM_TOP < SOFFIT < RAIL_TOP
    assert basis["stations"](basis["FRONT_STOWED"])[2] < basis["INNER_DOOR"]
    build_view()
    build_sheet()
