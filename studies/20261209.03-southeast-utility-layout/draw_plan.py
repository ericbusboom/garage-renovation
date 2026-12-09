"""Draw the southeast shed and utility layout study in model inches."""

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


def footprint(name):
    match = re.search(r'^\s*(\["' + re.escape(name) + r'",[^\n]+?\]),?$', LAYOUT, re.M)
    _, _, _, (x, y, _), (w, h, _), _ = json.loads(match[1])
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

DOOR_WIDTH = 40  # Owner request, represented as a modeled opening.
WEST_JAMB = DOOR_WEST  # Hold the jamb beside the existing B-S bench.
EAST_JAMB = WEST_JAMB + DOOR_WIDTH
WALL_T = 5  # Concept wall/post envelope, consistent with the study's shed pad offset.
NEW_AXIS = EAST_JAMB + WALL_T / 2
WEST_INSIDE = EAST_JAMB + WALL_T
SHIFT = OLD_AXIS - NEW_AXIS

# Fit concept footprints to the owner's cyan and red zones.
EAST_SHED_FACE = EAST_AXIS - 5
LC_W, LC_D = footprint("LC laundry cabinet")[2:]
LC_NORTH = GF_C1[1] - 2  # Layout allowance between cabinets.
UTILITY_FRONT = EAST_SHED_FACE - LC_D
UTILITY_JOIN = LC_NORTH - LC_W
SOUTH_FACE = SOUTH_Y + 5
SINK_NORTH = SOUTH_FACE + 22  # Illustrative sink bay.
LC = (UTILITY_FRONT, UTILITY_JOIN, LC_D, LC_W)
WORKTOP = (UTILITY_FRONT, SOUTH_FACE, LC_D, UTILITY_JOIN - SOUTH_FACE)
HEATER_XY = (UTILITY_FRONT + LC_D/2, -17)
HEATER_R = footprint("shed WH")[2] / 2
PW_D, PW_W = footprint("shed PW")[2:]
EP_W, EP_D = footprint("shed EP")[2:]
RACK_W, RACK_D = footprint("shed RACK")[2:]
PW = (WEST_INSIDE, -41, PW_D, PW_W)
PANEL = (WEST_INSIDE, -11, EP_D, EP_W)
RACK = (181, SOUTH_FACE, RACK_W, RACK_D)

assert SHIFT == 15.5 and EAST_JAMB - OLD_DOOR_EAST == 8
assert UTILITY_JOIN == -3.5 and LC_NORTH < GF_C1[1]
assert SINK_NORTH < HEATER_XY[1] - HEATER_R < HEATER_XY[1] + HEATER_R < UTILITY_JOIN
assert PW[1] + PW[3] < PANEL[1] and RACK[1] + RACK[3] < PW[1]
assert UTILITY_FRONT - (PW[0] + PW[2]) >= 36
assert NEW_AXIS - WALL_T/2 == EAST_JAMB and WEST_JAMB > BENCH[0] + BENCH[2]


def context(ax, shed_axis, wall_start):
    ax.set(xlim=(92, 269), ylim=(-81, 91), aspect="equal")
    ax.axis("off")
    box(ax, (92, 0, WIDTH-92, 91), "#fffdfa", z=0)
    box(ax, (shed_axis, SOUTH_Y, EAST_AXIS-shed_axis, -SOUTH_Y), "#ecf1ef", z=0)
    box(ax, (EAST_INSIDE, 0, WIDTH-EAST_INSIDE, 91), GRAY)
    box(ax, (EAST_SHED_FACE, SOUTH_Y, 2, -SOUTH_Y), GRAY)
    box(ax, (wall_start, SOUTH_Y+3, EAST_AXIS-wall_start, 2), GRAY)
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


def previous(ax):
    context(ax, OLD_AXIS, OLD_AXIS)
    ax.plot([DOOR_WEST, OLD_DOOR_EAST], [1, 1], color="#a4885d", lw=2, zorder=6)
    post(ax, *xy("DOOR-E.base"), w=2)
    beam(ax, (OLD_AXIS, SOUTH_Y), (OLD_AXIS, BS_Y), new=True)
    post(ax, OLD_AXIS, BS_Y, new=True)
    post(ax, OLD_AXIS, SOUTH_Y)
    old_laundry = footprint("LC laundry cabinet")
    box(ax, old_laundry, "#e9edeb", "#8b9999", ls="--")
    label(ax, "Former LC\nfootprint", 178.5, 20, color=GRAY)
    box(ax, footprint("shed EP"), UTILITY, GRAY)
    box(ax, footprint("shed RACK"), UTILITY, GRAY)
    box(ax, footprint("shed PW"), UTILITY, GRAY)
    hx, hy, hw, hh = footprint("shed WH")
    ax.add_patch(Circle((hx+hw/2, hy+hh/2), hw/2, facecolor=UTILITY,
                        edgecolor=GRAY, zorder=4))
    leader(ax, "32″ entry", (126, 1), (109, 24))
    leader(ax, "S1", (OLD_AXIS, SOUTH_Y), (151, -72), align="right")
    leader(ax, "B-S", (211, BS_Y), (221, 36), color=BLUE)
    leader(ax, "Panel", (196, -3), (198, -16), align="right")
    label(ax, "Rack", 215, -7, size=9)
    label(ax, "WH", hx+hw/2, hy+hh/2, size=9)
    leader(ax, "Powerwall", (237, -47), (229, -43), align="right")
    label(ax, "SHED", 208, -30, color=GRAY, weight="bold", size=9)
    ax.annotate("N", (259, 88), (259, 74), ha="center", va="center",
                color=INK, fontsize=11, weight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=1, color=INK))
    dimension(ax, 99, 123, -67, "2 ft", BLUE)


def proposed(ax):
    context(ax, NEW_AXIS, EAST_JAMB)
    box(ax, (EAST_JAMB, SOUTH_Y, WALL_T, 5-SOUTH_Y), "#b3d9d2", TEAL)
    # The west jamb is the hinge, with the leaf shown at 90° into the garage.
    ax.plot([WEST_JAMB, WEST_JAMB], [BS_Y, BS_Y + DOOR_WIDTH],
            color=INK, lw=2, zorder=6)
    ax.add_patch(Arc((WEST_JAMB, BS_Y), 2*DOOR_WIDTH, 2*DOOR_WIDTH,
                     theta1=0, theta2=90, lw=1, ls=":", color=GRAY, zorder=6))
    ax.plot([WEST_JAMB, EAST_JAMB], [BS_Y, BS_Y], color="#a4885d", lw=1.4, zorder=6)
    dimension(ax, WEST_JAMB, EAST_JAMB, -10, "40″ opening")
    label(ax, "Inward swing", 120, 48, align="left", size=9)
    leader(ax, "B-S above", (188, BS_Y), (186, 34), color=BLUE)

    box(ax, LC, CYAN, TEAL)
    label(ax, "LC laundry", UTILITY_FRONT+LC_D/2, 25, weight="bold")
    label(ax, "58″ × 30″", UTILITY_FRONT+LC_D/2, 17, size=9)
    box(ax, WORKTOP, RED, "#9c5048")
    box(ax, (UTILITY_FRONT+5, SOUTH_FACE+4, LC_D-10, 15), "#fff3ed", "#9c5048", z=4)
    label(ax, "Sink", UTILITY_FRONT+LC_D/2, SOUTH_FACE+11.5, size=9, weight="bold")
    ax.add_patch(Circle(HEATER_XY, HEATER_R, facecolor="#f8ddce", edgecolor="#80473f",
                        linestyle="--", zorder=4))
    label(ax, "WH", *HEATER_XY, size=9)
    leader(ax, "Bench", (EAST_SHED_FACE, -10), (252, -7))

    for bounds in (PW, PANEL, RACK):
        box(ax, bounds, UTILITY, BLUE, z=4)
    leader(ax, "Panel", (159, -3), (175, -8), color=BLUE)
    leader(ax, "Powerwall", (161, -29), (174, -29), color=BLUE)
    label(ax, "Rack", RACK[0]+RACK_W/2, SOUTH_FACE+RACK_D/2, size=9)
    leader(ax, "West shed wall\n+ beam above", (NEW_AXIS, -35), (146, -35),
           align="right", color=TEAL)
    beam(ax, (NEW_AXIS, SOUTH_Y), (NEW_AXIS, BS_Y), new=True)
    post(ax, NEW_AXIS, BS_Y, new=True)
    post(ax, NEW_AXIS, SOUTH_Y, new=True)
    leader(ax, "New post", (NEW_AXIS, BS_Y), (165, 10), color=TEAL)
    leader(ax, "S1 moved", (NEW_AXIS, SOUTH_Y), (144, -71), align="right", color=TEAL)
    for x in (NEW_AXIS, OLD_AXIS):
        ax.plot([x, x], [SOUTH_Y-11, SOUTH_Y], color=TEAL, lw=0.8, zorder=8)
    ax.annotate("", xy=(NEW_AXIS, -73), xytext=(OLD_AXIS, -73),
                arrowprops=dict(arrowstyle="<->", color=TEAL, lw=0.9))
    label(ax, "15½″ west", (NEW_AXIS+OLD_AXIS)/2, -78, color=TEAL, size=9)


fig = plt.figure(figsize=(14, 8.4), facecolor=PAPER)
fig.text(.055, .929, "Southeast shed · 40-inch entry", size=28, color=INK, weight="bold")
fig.text(.057, .882, "Garage and utility layout  /  December 9, 2026", size=12, color=GRAY)
fig.text(.945, .937, "CONCEPT STUDY", size=10, weight="bold", ha="right", color=TEAL)
for left, title, subtitle, draw in (
    (.055, "Previous option B", "32-inch entry and original S1 line", previous),
    (.52, "Revised layout", "Wider entry and utility run along the east wall", proposed),
):
    fig.text(left, .818, title, size=17, weight="bold", color=INK)
    fig.text(left, .784, subtitle, size=11, color=GRAY)
    draw(fig.add_axes([left, .18, .424, .585]))

fig.add_artist(Line2D([.055, .945], [.155, .155], transform=fig.transFigure,
                      color="#c8d0cd", lw=0.8))
fig.text(.055, .114, "Door and framing", size=11, color=INK, weight="bold")
fig.text(.055, .052, "The west jamb stays by the south-wall bench. B-S stays overhead\nand the shared wall is removed east of the new jamb.", size=10, color=GRAY)
fig.text(.52, .114, "Utility layout", size=11, color=INK, weight="bold")
fig.text(.52, .052, "The sink sits at B-SO, with the water heater under the bench.\nEquipment mounts and service clearances need verification.", size=10, color=GRAY)
fig.savefig(RELEASE / "southeast-utility-plan.png", dpi=160, facecolor=PAPER)
plt.close(fig)
