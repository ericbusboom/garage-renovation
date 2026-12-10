#!/usr/bin/env python3
"""Build the concept sheet and a moving overlay on the pinned garage model."""

import base64
import json
import re
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "viz/20261209.13-upper-north-brace"
OUT = ROOT / "viz" / HERE.name
GEOMETRY = json.loads((BASE / "geometry.json").read_text())
WEST = GEOMETRY["members"]["Cross W girder"]
EAST = GEOMETRY["members"]["Cross E girder"]
FASCIA = GEOMETRY["members"]["R-W4"]
DOORS = GEOMETRY["north_doors"]
XW, XE = (m["start"][0] for m in (WEST, EAST))
XC = (XW + XE) / 2
SOUTH, NORTH = WEST["start"][1], WEST["end"][1]
SOFFIT = FASCIA["start"][2] - FASCIA["depth"] / 2
FASCIA_INSIDE = NORTH - FASCIA["width"] / 2
INNER_DOOR = NORTH - GEOMETRY["members"]["N1"]["width"] / 2
NORTH_FACE = NORTH + GEOMETRY["members"]["N1"]["width"] / 2
LEFT, RIGHT = DOORS["upper_left_in"], DOORS["upper_right_in"]
FLOOR = GEOMETRY["members"]["B-1"]["start"][2] + GEOMETRY["members"]["B-1"]["depth"] / 2 + .75
OLD_HEAD = FLOOR + DOORS["lower_head_axis_in"] - GEOMETRY["members"]["B-N"]["depth"] / 2

# Trial picks in inches. Axes are east, north and up, as in the accepted model.
SPACING = 60
BOOM_LENGTH = 2 * SPACING
TAIL = 6
END_ALLOWANCE = 6
FRONT_DEPLOYED = NORTH - 10
FRONT_STOWED = 206
BOOM_TOP, BOOM_BOTTOM = 210, 202
RAISED_HOOK = 178
TRAVEL = FRONT_DEPLOYED - FRONT_STOWED
OVERHANG = BOOM_LENGTH - SPACING - TAIL
MAX_HOOK = OVERHANG - END_ALLOWANCE  # relative to leading row
MIN_HOOK = -SPACING                 # illustrative inboard travel limit


def stations(front, hook_offset=MAX_HOOK):
    rear = front - SPACING
    heel = rear - TAIL
    tip = heel + BOOM_LENGTH
    return rear, heel, tip, front + hook_offset


def check_geometry():
    rear, heel, tip, hook = stations(FRONT_DEPLOYED)
    assert SOUTH < stations(FRONT_STOWED)[1] < rear < FRONT_DEPLOYED
    assert tip > hook > NORTH_FACE
    assert stations(FRONT_STOWED)[2] < INNER_DOOR
    assert FRONT_DEPLOYED + 4 < FASCIA_INSIDE
    assert LEFT < XC - 6 < XC + 6 < RIGHT
    assert FLOOR < RAISED_HOOK < BOOM_BOTTOM < BOOM_TOP < OLD_HEAD < SOFFIT
    assert BOOM_LENGTH == 2 * (FRONT_DEPLOYED - rear)
    front_reaction = 1 + (hook - FRONT_DEPLOYED) / SPACING
    rear_reaction = -(hook - FRONT_DEPLOYED) / SPACING
    assert abs(front_reaction + rear_reaction - 1) < 1e-9
    assert abs(front_reaction * SPACING - (hook - rear)) < 1e-9
    assert (heel + tip) / 2 == FRONT_DEPLOYED - TAIL


def build_viewer():
    source = (BASE / "garage-3d.html").read_text()
    quantum, view, meshes = re.search(
        r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>", source
    ).groups()
    meshes, view = json.loads(meshes), json.loads(view)
    # The accepted walls and door leaves are combined meshes. Keep them as a
    # switchable reference and draw the revised north opening separately.
    view.update(
        title="Rolling cantilever hoist",
        sub="North loft opening · preliminary geometry · carriage travel shown empty",
        dims="48.5 in runway gauge · 120 in boom",
        models=[
            dict(label="Accepted model", href="../20261209.13-upper-north-brace/garage-3d.html"),
            dict(label="Study drawing", href="rolling-cantilever-hoist.pdf"),
        ],
        initialPreset="frame", initialColor="white", hasResults=False,
    )
    view["upper"][1] = stations(FRONT_DEPLOYED)[2] * 25.4

    def add_part(name, category, color, boxes, opacity=1):
        vertices, indices = [], []
        for x0, y0, z0, x1, y1, z1 in boxes:
            start = len(vertices)
            vertices.extend([(x0,y0,z0), (x1,y0,z0), (x1,y1,z0), (x0,y1,z0),
                             (x0,y0,z1), (x1,y0,z1), (x1,y1,z1), (x0,y1,z1)])
            faces = [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]
            for a, b, c, d in faces:
                indices.extend(start + i for i in (a, b, c, a, c, d))
        coords = [round(a * 25.4 / float(quantum)) for vertex in vertices for a in vertex]
        def encode(values, code):
            return base64.b64encode(struct.pack(f"<{len(values)}{code}", *values)).decode()
        meshes[name] = dict(p=encode(coords, "i"), i=encode(indices, "H"), w=2,
                            category=category, color=color, opacity=opacity)

    for name, x in (("Cross W girder", XW), ("Cross E girder", XE)):
        meshes[name].update(category="runways", color="#327296")
    meshes["R-W4"].update(category="opening", color="#546879")
    meshes["B-N"].update(category="opening")
    for name in ("N1", "N-M", "BR-NU-1", "BR-N-2"):
        meshes[name].update(category="opening")
    add_part("Existing upper head infill, removed in tall-door trial", "old-head", "#d57558",
             [(LEFT, INNER_DOOR, OLD_HEAD, RIGHT, INNER_DOOR + 2, SOFFIT)], .75)
    add_part("Trial opening at north wall (clear aperture)", "opening", "#40a38e",
             [(LEFT, INNER_DOOR, SOFFIT - .6, RIGHT, INNER_DOOR + 1, SOFFIT),
              (LEFT, INNER_DOOR, FLOOR, RIGHT, INNER_DOOR + 1, FLOOR + .6),
              (LEFT, INNER_DOOR, FLOOR, LEFT + .6, INNER_DOOR + 1, SOFFIT),
              (RIGHT - .6, INNER_DOOR, FLOOR, RIGHT, INNER_DOOR + 1, SOFFIT)])
    rear, heel, tip, hook = stations(FRONT_DEPLOYED)
    for row, y in (("Front", FRONT_DEPLOYED), ("Rear", rear)):
        for side, x in (("west", XW), ("east", XE)):
            add_part(f"{row} {side} carriage trolley envelope", "carriage-trolleys", "#e7a83e",
                     [(x - 4, y - 4, 225, x - 2, y + 4, 233),
                      (x + 2, y - 4, 225, x + 4, y + 4, 233),
                      (x - 4, y - 3, 221, x + 4, y + 3, 225)])
        add_part(f"{row} crossmember and boom hanger", "crossmembers", "#cf832e",
                 [(XW - 3, y - 2, 215, XE + 3, y + 2, 221),
                  (XC - 2, y - 2, BOOM_TOP, XC + 2, y + 2, 215)])
    add_part("120-inch cantilever boom envelope", "boom", "#c33c27",
             [(XC - 3, heel, BOOM_BOTTOM, XC + 3, tip, BOOM_BOTTOM + .5),
              (XC - .25, heel, BOOM_BOTTOM + .5, XC + .25, tip, BOOM_TOP - .5),
              (XC - 3, heel, BOOM_TOP - .5, XC + 3, tip, BOOM_TOP)])
    add_part("Hoist trolley, body and raised hook envelopes", "hoist", "#338167",
             [(XC - 5, hook - 4, 198, XC + 5, hook + 4, 201.8),
              (XC - 5, hook - 4, 184, XC + 5, hook + 4, 198),
              (XC - .25, hook - .25, RAISED_HOOK, XC + .25, hook + .25, 184),
              (XC - 1.5, hook - 1, RAISED_HOOK, XC + 1.5, hook + 1, RAISED_HOOK + 1)])

    template = (ROOT / "src/garage-openscad/preview.html").read_text()
    data = f"const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};"
    template = template.replace("/*TITLE*/", view["title"]).replace("/*DATA*/", data.replace("</", "<\\/"))
    template = template.replace("  const GROUPS = [", """  const GROUPS = [
    {id: 'crane', name: 'Crane study', items: [
      {id: 'runways', label: 'Cross W and Cross E'},
      {id: 'opening', label: 'North opening and steel'},
      {id: 'old-head', label: 'Existing head infill', mode: 'off'},
      {id: 'carriage-trolleys', label: 'Four carriage trolleys', move: -.12},
      {id: 'crossmembers', label: 'Two crossmembers', move: -.25},
      {id: 'boom', label: 'Cantilever boom', move: -.4},
      {id: 'hoist', label: 'Hoist and independent trolley', move: -.55},
    ]},""").replace("frame: {walls: 'ghost', doors: 'ghost'", "frame: {walls: 'off', doors: 'off'")
    template = template.replace('    <div class="shortcuts">', f'''
    <div class="ctl" role="group" aria-label="Crane travel">
        <label for="carriage">Carriage</label>
        <div class="inline"><input type="range" id="carriage" min="0" max="{TRAVEL}" value="{TRAVEL}">
          <output class="val" id="carriageVal" for="carriage">Deployed</output></div>
        <label for="hoistPos">Hoist travel</label>
        <div class="inline"><input type="range" id="hoistPos" min="{MIN_HOOK}" max="{MAX_HOOK}" value="{MAX_HOOK}">
          <output class="val" id="hoistVal" for="hoistPos">+{MAX_HOOK} in</output></div>
    </div>
    <div class="shortcuts">''')
    template = template.replace("  $('explode').addEventListener", f"""  const moving = new Set(['carriage-trolleys', 'crossmembers', 'boom', 'hoist']);
  function moveCrane() {{
    const travel = +$('carriage').value;
    const hook = +$('hoistPos').value;
    $('carriageVal').value = travel === 0 ? 'Stowed' : travel === {TRAVEL} ? 'Deployed' : travel + ' in';
    $('hoistVal').value = (hook > 0 ? '+' : '') + hook + ' in';
    ITEMS.filter(it => moving.has(it.id)).forEach(it => {{
      it.group.position.y = (travel - {TRAVEL} + (it.id === 'hoist' ? hook - {MAX_HOOK} : 0)) * 25.4;
    }});
    clearPts();
  }}
  $('carriage').addEventListener('input', moveCrane);
  $('hoistPos').addEventListener('input', moveCrane);
  $('explode').addEventListener""").replace("    setSouthDoor(false);", f"""    setSouthDoor(false);
    $('carriage').value = {TRAVEL};
    $('hoistPos').value = {MAX_HOOK};
    moveCrane();""")
    template = template.replace("[-1.0, -1.55, 1.05]", "[-1.0, 1.55, 1.05]")
    (OUT / "garage-3d.html").write_text(template)


def build_sheet():
    from reportlab import rl_config
    from reportlab.lib.colors import HexColor
    from reportlab.pdfgen.canvas import Canvas

    rl_config.useA85 = False
    c = Canvas(str(OUT / "rolling-cantilever-hoist.pdf"), pagesize=(936, 648), invariant=True)
    c.setTitle("North loft rolling cantilever hoist")
    ink, gray, light = map(HexColor, ("#182b36", "#556b76", "#dce6e9"))
    rail, orange, red, green = map(HexColor, ("#327296", "#bf771e", "#ba3d2d", "#327962"))

    def label(x, y, text, size=10, color=ink, bold=False, centered=False):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        (c.drawCentredString if centered else c.drawString)(x, y, text)

    def line(x0, y0, x1, y1, color=gray, width=1, dashed=False):
        c.setStrokeColor(color)
        c.setLineWidth(width)
        if dashed:
            c.setDash(3, 3)
        c.line(x0, y0, x1, y1)
        c.setDash()

    def box(x, y, w, h, color):
        c.setFillColor(color)
        c.rect(x, y, w, h, fill=1, stroke=0)

    def dim(x0, x1, y, text):
        line(x0, y, x1, y, gray, .65)
        for x in (x0, x1):
            line(x - 2, y - 3, x + 2, y + 3, gray, .8)
        label((x0 + x1) / 2, y + 5, text, 8, gray, centered=True)

    def arrow(x, y0, y1, color):
        line(x, y0, x, y1, color, 1.4)
        tail = 5 if y0 > y1 else -5
        for delta in (-3, 3):
            line(x, y1, x + delta, y1 + tail, color, 1.4)

    label(34, 610, "North loft rolling cantilever hoist", 27, bold=True)
    label(35, 587, "Concept study  /  December 9, 2026  /  Inches  /  Elevations vertically compressed  /  No working load assigned", 11, gray)
    line(34, 573, 902, 573, light)
    label(35, 548, "SIDE ELEVATION  /  NORTH TO THE RIGHT", 12, bold=True)
    label(643, 548, "PLAN  /  NORTH TO THE RIGHT", 12, bold=True)

    yscale = 1.83
    sy = lambda y: 61 + (y - SOUTH) * yscale
    for front, title, z0 in ((FRONT_DEPLOYED, "DEPLOYED", 444),
                              (FRONT_STOWED, "STOWED", 291)):
        rear, heel, tip, hook = stations(front)
        sz = lambda z: z0 + (z - 205) * .82
        label(35, z0 + 67, title, 10, gray, bold=True)
        line(sy(SOUTH), sz(SOFFIT), sy(NORTH), sz(SOFFIT), rail, 4)
        line(sy(NORTH_FACE), sz(120), sy(NORTH_FACE), sz(245), gray, .8, True)
        box(sy(FASCIA_INSIDE), sz(SOFFIT), 6.5 * yscale, 7.93 * .82, gray)
        label(sy(SOUTH) + 5, sz(SOFFIT) + 8, "Cross W / Cross E runway soffit +230.32", 9, rail)
        box(sy(SOUTH), sz(FLOOR) - 3, sy(NORTH) - sy(SOUTH), 3, light)
        label(sy(SOUTH) + 5, sz(FLOOR) + 5, "Loft deck +119.25", 9, gray)
        line(sy(INNER_DOOR), sz(OLD_HEAD), sy(NORTH_FACE) + 5, sz(OLD_HEAD), gray, .8, True)
        for y in (rear, front):
            box(sy(y - 4), sz(215), 8 * yscale, sz(SOFFIT) - sz(215), orange)
            line(sy(y), sz(215), sy(y), sz(BOOM_TOP), orange, 2)
        box(sy(heel), sz(BOOM_BOTTOM), BOOM_LENGTH * yscale, (BOOM_TOP - BOOM_BOTTOM) * .82, red)
        box(sy(hook) - 5, sz(184), 10, sz(BOOM_BOTTOM) - sz(184), green)
        line(sy(hook), sz(184), sy(hook), sz(RAISED_HOOK), green, 1.6)
        if front == FRONT_DEPLOYED:
            dim(sy(NORTH_FACE), sy(hook), sz(141), f"{hook - NORTH_FACE:g} hook reach")
            arrow(sy(hook), sz(175), sz(151), green)
            label(sy(hook) + 8, sz(167), "Lift line", 8, green)
            label(sy(NORTH_FACE) + 5, sz(241), "North post face", 8, gray)
            dim(sy(rear), sy(front), sz(249), "60 trolley spacing")
            label(sy(rear), sz(169), "Rear pair", 8, orange, centered=True)
            label(sy(front), sz(169), "Front pair", 8, orange, centered=True)
        else:
            dim(sy(heel), sy(tip), sz(169), "120 overall boom")
            label(sy(NORTH_FACE) + 6, sz(206), "5.5 to inner leaf", 8, gray)
            line(sy(INNER_DOOR), sz(121), sy(INNER_DOOR), sz(SOFFIT), gray, 2)

    px = lambda y: 655 + (y - 185) * 1.61
    py = lambda x: 385 + (x - XW) * 1.85
    rear, heel, tip, hook = stations(FRONT_DEPLOYED)
    for name, x in (("Cross W", XW), ("Cross E", XE)):
        line(px(185), py(x), px(NORTH), py(x), rail, 3)
        label(px(185), py(x) + 8, name, 9, rail)
    for y in (rear, FRONT_DEPLOYED):
        line(px(y), py(XW), px(y), py(XE), orange, 4)
        for x in (XW, XE):
            box(px(y) - 4, py(x) - 4, 8, 8, orange)
    for a, b in ((XW - 30, LEFT), (RIGHT, XE + 22)):
        line(px(NORTH_FACE), py(a), px(NORTH_FACE), py(b), gray, 4)
    line(px(heel), py(XC), px(tip), py(XC), red, 6)
    dot_x, dot_y = px(hook), py(XC)
    c.setFillColor(green)
    c.circle(dot_x, dot_y, 4.5, fill=1, stroke=0)
    label(dot_x + 7, dot_y + 6, "Hook", 8, green)
    label(798, 518, "83.01 clear upper opening", 9, gray)
    label(663, 339, "48.5 runway gauge", 9, rail)
    label(663, 323, "Four trolley envelopes", 9, orange)
    label(663, 307, "Boom on centerline x = 88.75", 9, red)

    line(34, 187, 902, 187, light)
    label(35, 164, "OUTBOARD LOAD PATH", 11, bold=True)
    label(35, 145, "Per 1,000 lb of vertical load at the outer hook position", 9, gray)
    label(35, 124, "Front pair  +1,800 lb downward onto runways", 10, orange)
    label(35, 106, "Rear pair      800 lb upward onto runways", 10, red)
    label(35, 84, "Live-load increment only. Gear weight, dynamics and lateral loads are separate.", 8.5, gray)

    label(562, 164, "DOOR AND HEADROOM", 11, bold=True)
    label(562, 145, "Existing opening head +225.75  /  trial head to steel +230.32", 9, gray)
    label(562, 126, "Boom top +210  /  raised hook +178 (equipment envelopes)", 9, gray)
    label(562, 107, "The trial retains the loft edge beam and the lower doors.", 9, gray)
    label(562, 86, "A continuous ground-to-roof opening would interrupt the loft edge.", 9, gray)

    line(34, 60, 902, 60, light)
    label(35, 38, "Basis: accepted garage geometry, release 20261209.13-upper-north-brace. Carriage and hoist dimensions are illustrative.", 9, gray)
    c.showPage()
    c.save()


if __name__ == "__main__":
    check_geometry()
    build_viewer()
    build_sheet()
