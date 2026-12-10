#!/usr/bin/env python3
"""Build the force diagram and the fixed-position study viewer from solver output."""

import argparse
import base64
import json
from math import cos, pi, sin
import re
from pathlib import Path
import struct
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from run import MODEL_FILES, OUT, ROOT, RUNS

PREVIOUS = ROOT / "viz/20261209.15-bridge-end-truck-hoist"
sys.path.insert(0, str(ROOT / "src/structural-analysis-v6"))
from visualize import util_color
from viewer import GOVERN_COLOR, _governing_family

DOWN, UP = "#b64032", "#79549d"


def read(path):
    return json.loads(path.read_text())


def marker(quantum, x, y, z, direction, color):
    """A load arrow with its point at the force application station."""
    shaft_start = z - direction * 32
    cone_base = z - direction * 9
    rings = [(shaft_start, 1.1), (cone_base, 1.1), (cone_base, 3.8)]
    points = [(x + r*cos(k*pi/6), y + r*sin(k*pi/6), h) for h, r in rings for k in range(12)]
    points += [(x, y, z), (x, y, shaft_start)]
    indices = []
    for k in range(12):
        j = (k+1) % 12
        indices.extend((37, j, k, k, j, j+12, k, j+12, k+12,
                        k+12, j+12, j+24, k+12, j+24, k+24, k+24, j+24, 36))
    if direction < 0:
        indices.reverse()
    coords = [round(a * 25.4 / quantum) for p in points for a in p]

    def encode(values, fmt):
        return base64.b64encode(struct.pack(f"<{len(values)}{fmt}", *values)).decode()

    return dict(p=encode(coords, "i"), i=encode(indices, "H"), w=2,
                category="loads", color=color, opacity=1)


def build_view(demand, result):
    page = (PREVIOUS / "garage-3d.html").read_text()
    match = re.search(r'const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>', page)
    quantum, config, packed = match.groups()
    view, meshes = json.loads(config), json.loads(packed)
    tip = demand["tip_y_in"]
    buckling = min(read(OUT / "first-order.json")["elastic_buckling_factors"].values())
    quantum = float(quantum)
    view.update(title="2,000 lb crane tip load",
                sub="Fully deployed · whole-garage demand from the 20 kip/in second-order model",
                dims="Arrows show the applied tip load and the equivalent runway forces.",
                hasResults=True,
                models=[dict(label="Accepted model", href="../20261209.13-upper-north-brace/garage-3d.html"),
                        dict(label="Moving crane", href="../20261209.15-bridge-end-truck-hoist/garage-3d.html"),
                        dict(label="Load diagram", href="load-diagram.svg")])
    meshes["Boom tip · 2,000 lb down"] = marker(quantum, demand["x_in"], tip, 228, -1, DOWN)
    for name, rows in demand["reactions_on_building"].items():
        for row, s in rows.items():
            force = s["force_z_lb"]
            direction, color = (1, UP) if force > 0 else (-1, DOWN)
            key = f'{name} · {row} · {abs(force):,.0f} lb {"up" if force > 0 else "down"}'
            meshes[key] = marker(quantum, s["x"], s["y"], 230.32, direction, color)
    for name, mesh in meshes.items():
        if name in result["members"] and "member" in mesh:
            check = result["members"][name]
            mesh["member"].update(dcr=check["dcr"], combo=check["combo"])
            mesh["colors"].update(utilisation=util_color(check["dcr"]),
                                  governing=GOVERN_COLOR[_governing_family(check["combo"])])
    payload = f'const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};'
    page = page[:match.start()] + payload.replace("</", "<\\/") + page[match.end()-len("</script>"):]
    page = page.replace("<title>Bridge end truck hoist</title>", "<title>2,000 lb crane tip load</title>")
    page = page.replace('    <div class="ctl" role="group" aria-label="Crane travel">', '    <div hidden><div class="ctl">')
    page = page.replace('    <div class="shortcuts">', f'''    </div>
    <div class="legend"><b>Load at boom tip</b> 2,000 lb down<br>
    <b>On each runway</b> 1,900 lb down front / 900 lb up rear<br>
    <b>Elastic buckling screen</b> {buckling:.2f}× at 20 kip/in</div>
    <div class="shortcuts">''', 1)
    page = page.replace('id="rearStops">', 'id="rearStops" checked>').replace("$('rearStops').checked = false;\n    moveCrane();",
                                                                                 "$('rearStops').checked = true;\n    moveCrane();")
    page = page.replace("    {id: 'crane',", """    {id: 'forces', name: 'Load diagram', items: [
      {id: 'loads', label: 'Tip and runway forces'},
    ]},
    {id: 'crane',""")
    page = page.replace("    frameItem.parts.forEach(part => {",
                        """    ['frame', 'runways', 'opening'].flatMap(id => ITEMS.find(item => item.id === id).parts).forEach(part => {""")
    (OUT / "garage-3d.html").write_text(page)


def draw_diagram(demand):
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.hashsalt": "garage-crane-tip"})
    fig, ax = plt.subplots(figsize=(10, 4.35), facecolor="white")
    fig.subplots_adjust(left=.07, right=.94, top=.78, bottom=.18)
    fig.text(.07, .92, "2,000 lb at the red boom tip", fontsize=20, weight="bold", color="#172b35")
    fig.text(.07, .85, "Fully deployed · side elevation · arrows are forces applied to each assembly",
             fontsize=10, color="#4b6470")
    tip, front, rear = (demand[key] for key in ("tip_y_in", "front_y_in", "rear_y_in"))
    rail, boom = 1.0, .35
    ax.plot([145, 268], [rail, rail], lw=8, solid_capstyle="butt", c="#517689")
    ax.plot([demand["tail_y_in"], tip], [boom, boom], lw=8, solid_capstyle="butt", c=DOWN)
    ax.plot([rear, front], [rail-.1, rail-.1], lw=3, c="#c68a2d")
    for y in (rear, front):
        ax.plot([y,y], [rail,boom], lw=3, c="#c68a2d", zorder=1)
    ax.axvline(270.5, ls="--", c="#9aaab2", lw=.9, ymin=0, ymax=.72)
    ax.text(270.5, -.45, "North post face", ha="center", fontsize=9, color="#4b6470")

    def arrow(y, start, end, color, text, tx, ty, align):
        ax.annotate("", (y,end), (y,start), arrowprops={"arrowstyle":"-|>", "lw":2.3, "color":color})
        ax.text(tx, ty, text, color=color, fontsize=10, ha=align, weight="bold")

    arrow(front, 2.02, 1.06, DOWN, "3,800 lb down", front, 2.13, "center")
    arrow(rear, .52, 1.30, UP, "1,800 lb up", rear, 1.46, "center")
    arrow(tip, 1.28, .40, DOWN, "2,000 lb down", tip, 1.43, "right")
    ax.text(145, 1.16, "Cross W and Cross E", fontsize=9, color="#517689")
    ax.annotate("", (front, -.12), (rear, -.12), arrowprops={"arrowstyle":"<->", "color":"#627884"})
    ax.annotate("", (tip, -.12), (front, -.12), arrowprops={"arrowstyle":"<->", "color":"#627884"})
    for a, b, text in ((rear, front, "60 in between rows"), (front, tip, "54 in to tip")):
        ax.text((a+b)/2, -.06, text, ha="center", fontsize=9, color="#4b6470")
    fig.text(.07, .075, "Runway arrows are row totals. Cross W and Cross E each carry half in the centered-load model.",
             fontsize=9, color="#4b6470")
    ax.set(xlim=(142, 320), ylim=(-.55, 2.44))
    ax.axis("off")
    path = OUT / "load-diagram.svg"
    fig.savefig(path, metadata={"Date": None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    plt.close(fig)


def write_buckling_audit(baseline_dir, refined_dir):
    rows = {}
    for key in ("first-order", "soft-first-order"):
        published = read(MODEL_FILES / RUNS[key][3])
        matched = read(baseline_dir / f"unloaded-{key}.json")
        loaded = read(OUT / f"{key}.json")
        refined = read(refined_dir / f"{key}.json")
        def governing(result):
            return min(result["elastic_buckling_factors"].values())
        assert abs(governing(published) - governing(matched)) < 1e-6
        assert abs(governing(loaded) - governing(refined)) < 1e-6
        rows[key] = dict(
            published_unloaded_multiplier=governing(published),
            same_stations_unloaded_multiplier=governing(matched),
            loaded_24_in_mesh=loaded["governing_elastic_mode"],
            loaded_12_in_mesh=refined["governing_elastic_mode"])
    (OUT / "buckling-audit.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--refined", type=Path)
    args = parser.parse_args()
    if bool(args.baseline) != bool(args.refined):
        parser.error("Supply both diagnostic output directories to write the buckling audit")
    if args.baseline:
        write_buckling_audit(args.baseline, args.refined)
    demand = read(OUT / "crane-load.json")
    result = read(OUT / "second-order.json")
    assert result["applied"]["H"]["fy"] == -demand["tip_load_lb"]
    build_view(demand, result)
    draw_diagram(demand)
