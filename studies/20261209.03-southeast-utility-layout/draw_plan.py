"""Draw the southeast shed and utility layout study in model inches."""

import argparse
import json
from pathlib import Path
import re

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, Circle, Rectangle


STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]
VIZ = ROOT / "viz"
RELEASE = VIZ / STUDY.name
BASELINE = VIZ / "20261207.09-accepted-decked-garage"
FRAME = json.loads((BASELINE / "geometry.json").read_text())
PARAMS = json.loads((ROOT / "data/model/parameters.json").read_text())
LAYOUT = (ROOT / "src/garage-openscad/layout.scad").read_text()

PAPER = "#f7f6f0"
INK = "#182c36"
BLUE = "#55728a"
GRAY = "#50616c"
TEAL = "#096966"
CYAN = "#a0e8ed"
RED = "#f0b4a7"
UTILITY = "#d9e0ec"


def layout_row(name):
    match = re.search(r'^\s*(\["' + re.escape(name) + r'",[^\n]+?\]),?$', LAYOUT, re.M)
    return json.loads(match[1])


def footprint(name):
    _, _, _, (x, y, _), (w, h, _), _ = layout_row(name)
    return x, y, w, h


def xy(node):
    coord = FRAME["nodes"][node]
    return coord["x"], coord["y"]


def box(ax, bounds, color, edge="none", *, z=2, ls="-"):
    ax.add_patch(Rectangle(bounds[:2], *bounds[2:], facecolor=color,
                           edgecolor=edge, lw=1, linestyle=ls, zorder=z))


def label(ax, s, x, y, *, color=INK, size=10, align="center", weight="normal", rotation=0):
    ax.text(x, y, s, color=color, fontsize=size, ha=align, va="center",
            weight=weight, rotation=rotation, zorder=10)


def leader(ax, s, point, at, *, align="left", color=INK):
    ax.annotate(s, point, at, ha=align, va="center", fontsize=10, color=color,
                arrowprops=dict(arrowstyle="-", color=color, lw=0.85,
                                shrinkA=4, shrinkB=2), zorder=10)


def beam(ax, start, end, *, new=False):
    xs, ys = zip(start, end)
    ax.plot(xs, ys, color=TEAL if new else BLUE, lw=2.2 if new else 1.4,
            ls=(0, (5, 3)), zorder=5)


def post(ax, x, y, *, w=5, new=False):
    box(ax, (x-w/2, y-2.5, w, 5), TEAL if new else INK, z=7)


def dimension(ax, x0, x1, y, s, color=INK):
    ax.plot([x0, x1], [y, y], color=color, lw=0.8, zorder=8)
    for x in (x0, x1):
        ax.plot([x, x], [y-1.7, y+1.7], color=color, lw=0.8, zorder=8)
    ax.text((x0+x1)/2, y, s, ha="center", va="center", color=color, fontsize=10,
            bbox=dict(facecolor=PAPER, edgecolor="none", pad=2.5), zorder=9)


WIDTH = PARAMS["width"]
EAST_INSIDE = WIDTH - PARAMS["wall_east"]
EXISTING_DOOR = next(op for op in PARAMS["openings"] if op["name"] == "South entry door")
OLD_DOOR_EAST = WIDTH - EXISTING_DOOR["offset"]
DOOR_WEST = OLD_DOOR_EAST - EXISTING_DOOR["width"]
OLD_AXIS, SOUTH_Y = xy("S1.base")
EAST_AXIS, BS_Y = xy("EF@-6.base")
BENCH = footprint("B-S · south-wall bench top")
GF_C1 = footprint("GF-C1 lower")

SELECTED = json.loads((ROOT / "data/model/accepted-southeast-layout.json").read_text())
DOOR = SELECTED["door"]
WEST_JAMB, EAST_JAMB = DOOR["west_jamb"], DOOR["east_jamb"]
DOOR_WIDTH = EAST_JAMB - WEST_JAMB
WALL_T = SELECTED["shed"]["wall_thickness"]
NEW_AXIS = EAST_JAMB + WALL_T / 2
WEST_INSIDE = EAST_JAMB + WALL_T
SHIFT = OLD_AXIS - NEW_AXIS

ITEMS = {row[0]: (row[4], row[5]) for row in SELECTED["layout"]}


def selected_footprint(name):
    (x, y, _), (w, h, _) = ITEMS[name]
    return x, y, w, h


LC = selected_footprint("LC laundry cabinet")
UTILITY_FRONT, UTILITY_JOIN, LC_D, LC_W = LC
LC_NORTH = UTILITY_JOIN + LC_W
WORKTOP = selected_footprint("shed sink bench")
SINK = selected_footprint("shed sink")
SINK_NORTH = SINK[1] + SINK[3]
heater_x, heater_y, heater_d, _ = selected_footprint("shed WH")
HEATER_R = heater_d / 2
HEATER_XY = (heater_x + HEATER_R, heater_y + HEATER_R)
PW, PANEL, RACK = map(selected_footprint, ("shed PW", "shed EP", "shed RACK"))
PW_D, PW_W = PW[2:]
EP_D, EP_W = PANEL[2:]
RACK_D, RACK_W = RACK[2:]
PW_BOTTOM, PANEL_BOTTOM, RACK_BOTTOM = (ITEMS[name][0][2]
                                     for name in ("shed PW", "shed EP", "shed RACK"))
PW_H, EP_H, RACK_H = (ITEMS[name][1][2] for name in ("shed PW", "shed EP", "shed RACK"))
CONTROL_LOW, CONTROL_HIGH = SELECTED["shed"]["panel_control_heights"]
EAST_SHED_FACE = EAST_AXIS - 5
SOUTH_FACE = SOUTH_Y + 5
BEAM_SOFFIT = 106.5  # Schematic, at the existing door-post top in build.py.

assert SHIFT == 15.5 and EAST_JAMB - OLD_DOOR_EAST == 8
assert UTILITY_JOIN == -3.5 and LC_NORTH < GF_C1[1]
assert SINK_NORTH < HEATER_XY[1] - HEATER_R < HEATER_XY[1] + HEATER_R < UTILITY_JOIN
assert SOUTH_FACE < PANEL[1] and PANEL[1] + EP_W < PW[1]
assert PW[1] <= RACK[1] and RACK[1] + RACK_W <= PW[1] + PW_W
assert PW_BOTTOM + PW_H < RACK_BOTTOM < RACK_BOTTOM + RACK_H < BEAM_SOFFIT
assert PANEL_BOTTOM <= CONTROL_LOW < CONTROL_HIGH <= PANEL_BOTTOM + EP_H
assert UTILITY_FRONT - (PW[0] + PW[2]) >= 36
assert NEW_AXIS - WALL_T/2 == EAST_JAMB and WEST_JAMB > BENCH[0] + BENCH[2]


def plan(ax):
    ax.set(xlim=(92, 269), ylim=(-81, 91), aspect="equal")
    ax.axis("off")
    box(ax, (92, 0, WIDTH-92, 91), "#fffdfa", z=0)
    box(ax, (NEW_AXIS, SOUTH_Y, EAST_AXIS-NEW_AXIS, -SOUTH_Y), "#ecf1ef", z=0)
    box(ax, (EAST_INSIDE, 0, WIDTH-EAST_INSIDE, 91), GRAY)
    box(ax, (EAST_SHED_FACE, SOUTH_Y, 2, -SOUTH_Y), GRAY)
    box(ax, (EAST_JAMB, SOUTH_Y+3, EAST_AXIS-EAST_JAMB, 2), GRAY)
    box(ax, (92, 0, DOOR_WEST-92, 5), GRAY)
    box(ax, BENCH, "#e8e3d7", GRAY)
    box(ax, footprint("METAL"), "#e8e3d7", GRAY)
    box(ax, GF_C1, "#e2e8ec", GRAY)
    label(ax, "GF-C1", 226.5, 82)
    label(ax, "Metal bench", 151, 84)
    label(ax, "GARAGE", 101, 56, align="left", color=GRAY, weight="bold", size=9)
    beam(ax, (92, BS_Y), (EAST_AXIS, BS_Y))
    beam(ax, (92, SOUTH_Y), (EAST_AXIS, SOUTH_Y))
    beam(ax, (EAST_AXIS, SOUTH_Y), (EAST_AXIS, 91))
    beam(ax, (92, 71), (EAST_AXIS, 71))
    label(ax, "B-1", 100, 75, color=BLUE, size=9)
    label(ax, "B-SO", 222, -68, color=BLUE, size=9)
    label(ax, "BE", 254, 33, color=BLUE, size=9, rotation=90)
    post(ax, *xy("DOOR-W.base"), w=2)
    post(ax, EAST_AXIS, BS_Y)
    post(ax, EAST_AXIS, SOUTH_Y)

    box(ax, (EAST_JAMB, SOUTH_Y, WALL_T, 5-SOUTH_Y), "#b3d9d2", TEAL)
    # Place the hinge on the exterior edge of the new east jamb.
    hinge_y = DOOR["hinge_y"]
    ax.plot([WEST_JAMB, EAST_JAMB], [hinge_y, hinge_y], color="#a4885d", lw=1.4, zorder=6)
    ax.add_patch(Arc((EAST_JAMB, hinge_y), 2*DOOR_WIDTH, 2*DOOR_WIDTH,
                     theta1=180, theta2=270, lw=1, ls=":", color=GRAY, zorder=6))
    ax.plot([EAST_JAMB, EAST_JAMB], [hinge_y, hinge_y-DOOR_WIDTH],
            color=INK, lw=2, zorder=6)
    ax.plot(EAST_JAMB, hinge_y, marker="o", color=INK, markersize=4, zorder=9)
    dimension(ax, WEST_JAMB, EAST_JAMB, 17, "40″ opening")
    label(ax, "Outward\nswing", 131, -18, size=9)
    leader(ax, "B-S above", (208, BS_Y), (187, 43), color=BLUE)

    box(ax, LC, CYAN, TEAL)
    label(ax, "LC laundry", UTILITY_FRONT+LC_D/2, 25, weight="bold")
    label(ax, "58″ × 30″", UTILITY_FRONT+LC_D/2, 17, size=9)
    box(ax, WORKTOP, RED, "#9c5048")
    box(ax, SINK, "#fff3ed", "#9c5048", z=4)
    label(ax, "Sink", UTILITY_FRONT+LC_D/2, SINK[1]+SINK[3]/2, size=9, weight="bold")
    ax.add_patch(Circle(HEATER_XY, HEATER_R, facecolor="#f8ddce", edgecolor="#80473f",
                        linestyle="--", zorder=4))
    label(ax, "WH", *HEATER_XY, size=9)
    leader(ax, "Bench", (EAST_SHED_FACE, -10), (252, -7))

    for bounds in (PW, PANEL):
        box(ax, bounds, UTILITY, BLUE, z=4)
    box(ax, RACK, "none", BLUE, ls="--", z=5)
    leader(ax, "Powerwall\n+ rack above", (168, -16), (177, -16), color=BLUE)
    leader(ax, "Panel", (160, -45), (177, -45), color=BLUE)
    leader(ax, "West shed wall\n+ beam above", (NEW_AXIS, -56), (146, -54),
           align="right", color=TEAL)
    beam(ax, (NEW_AXIS, SOUTH_Y), (NEW_AXIS, BS_Y), new=True)
    post(ax, NEW_AXIS, BS_Y, new=True)
    post(ax, NEW_AXIS, SOUTH_Y, new=True)
    leader(ax, "New hinge post", (EAST_JAMB, hinge_y), (165, 13), color=TEAL)
    leader(ax, "S1 moved", (NEW_AXIS, SOUTH_Y), (144, -71), align="right", color=TEAL)
    for x in (NEW_AXIS, OLD_AXIS):
        ax.plot([x, x], [SOUTH_Y-11, SOUTH_Y], color=TEAL, lw=0.8, zorder=8)
    ax.annotate("", xy=(NEW_AXIS, -73), xytext=(OLD_AXIS, -73),
                arrowprops=dict(arrowstyle="<->", color=TEAL, lw=0.9))
    label(ax, "15½″ west", (NEW_AXIS+OLD_AXIS)/2, -78, color=TEAL, size=9)

    ax.annotate("N", (259, 88), (259, 74), ha="center", va="center",
                color=INK, fontsize=11, weight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=1, color=INK))
    dimension(ax, 99, 123, -67, "2 ft", BLUE)


def west_wall_elevation(ax):
    """Look west at the equipment from the shed aisle, south on the left."""
    ax.set(xlim=(-89, 62), ylim=(-15, 123), aspect="equal")
    ax.axis("off")
    wall_end = BS_Y + WALL_T/2
    box(ax, (SOUTH_Y, 0, wall_end-SOUTH_Y, BEAM_SOFFIT), "#eaf2ed", TEAL)
    box(ax, (SOUTH_Y, 0, WALL_T/2, BEAM_SOFFIT), "#b3d9d2")
    box(ax, (BS_Y-WALL_T/2, 0, WALL_T, BEAM_SOFFIT), "#b3d9d2")
    box(ax, (SOUTH_Y, BEAM_SOFFIT, wall_end-SOUTH_Y, 12), TEAL)
    label(ax, "Overhead beam", (SOUTH_Y+wall_end)/2, 112, color="white", size=9)
    ax.plot([SOUTH_Y-9, wall_end+8], [0, 0], color=INK, lw=1.2)

    box(ax, (PANEL[1]-1.5, CONTROL_LOW, EP_W+3, CONTROL_HIGH-CONTROL_LOW),
        "#f5e9c8", z=3)
    for height, mark in ((CONTROL_LOW, "4 ft"), (CONTROL_HIGH, "6 ft")):
        ax.plot([SOUTH_Y-5, PANEL[1]+EP_W+1.5], [height, height],
                color="#8b651e", lw=1, ls=":", zorder=5)
        label(ax, mark, SOUTH_Y-7, height, color="#745313", align="right", size=9)

    for y, z, width, height in (
        (PANEL[1], PANEL_BOTTOM, EP_W, EP_H),
        (PW[1], PW_BOTTOM, PW_W, PW_H),
        (RACK[1], RACK_BOTTOM, RACK_W, RACK_H),
    ):
        box(ax, (y, z, width, height), UTILITY, BLUE, z=4)

    leader(ax, "Rack · high", (RACK[1]+RACK_W, RACK_BOTTOM+RACK_H/2), (14, 91))
    leader(ax, "Panel · controls\n4–6 ft above floor", (PANEL[1]+EP_W, 60), (14, 65))
    leader(ax, "Powerwall · low", (PW[1]+PW_W, PW_BOTTOM+PW_H/2), (14, 28))
    label(ax, "S1", SOUTH_Y, -6, color=TEAL, size=9)
    label(ax, "Hinge post", BS_Y, -6, color=TEAL, size=9)
    label(ax, "SOUTH", SOUTH_Y, -12, color=GRAY, size=8)
    label(ax, "NORTH", BS_Y, -12, color=GRAY, size=8)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accepted", action="store_true", help="Write the accepted drawing")
    args = parser.parse_args()
    if args.accepted:
        output = ROOT / "plans/southeast-entry-utility.png"
        status = "ACCEPTED DESIGN LAYOUT"
    else:
        output = RELEASE / "southeast-utility-plan.png"
        status = "CONCEPT STUDY"

    fig = plt.figure(figsize=(14, 8.4), facecolor=PAPER)
    fig.text(.055, .929, "Southeast shed · entry and equipment", size=27, color=INK, weight="bold")
    fig.text(.057, .882, "December 9, 2026", size=12, color=GRAY)
    fig.text(.945, .937, status, size=10, weight="bold", ha="right", color=TEAL)

    fig.text(.055, .818, "Ground-floor plan", size=17, weight="bold", color=INK)
    fig.text(.055, .784, "40-inch south entry and east-side utility run", size=11, color=GRAY)
    plan(fig.add_axes([.055, .18, .49, .585]))
    fig.text(.59, .818, "Inside face of west shed wall", size=17, weight="bold", color=INK)
    fig.text(.59, .784, "Looking west from the shed aisle", size=11, color=GRAY)
    west_wall_elevation(fig.add_axes([.57, .23, .395, .49]))

    fig.add_artist(Line2D([.055, .945], [.155, .155], transform=fig.transFigure,
                          color="#c8d0cd", lw=0.8))
    fig.text(.055, .114, "Door", size=11, color=INK, weight="bold")
    fig.text(.055, .052, "The new east post carries the hinge. The leaf swings south,\nwith B-S remaining over the entry.", size=10, color=GRAY)
    fig.text(.59, .114, "Equipment mounts", size=11, color=INK, weight="bold")
    fig.text(.59, .052, "The panel is nearer S1. Verify the rack installation\nabove the Powerwall with the installer.", size=10, color=GRAY)
    fig.savefig(output, dpi=160, facecolor=PAPER)
    plt.close(fig)


if __name__ == "__main__":
    main()
