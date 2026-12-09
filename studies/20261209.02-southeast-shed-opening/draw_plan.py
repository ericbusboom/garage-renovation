"""Draw a north-up concept plan from the accepted frame and layout (inches)."""

import json
from pathlib import Path
import re

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Rectangle


ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "viz" / Path(__file__).resolve().parent.name
MODEL = ROOT / "viz/20261207.09-accepted-decked-garage"
geometry = json.loads((MODEL / "geometry.json").read_text())
parameters = json.loads((ROOT / "data/model/parameters.json").read_text())
layout_source = (ROOT / "src/garage-openscad/layout.scad").read_text()

INK = "#192d39"
MUTED = "#485e69"
WALL = "#50616c"
STEEL = "#627e95"
NEW = "#086765"
CUT = "#c25837"
PAGE = "#f6f5f0"


def footprint(name):
    row = re.search(r'^\s*(\["' + re.escape(name) + r'",[^\n]+?\]),?$', layout_source, re.M)
    _, _, _, (x, y, _), (width, depth, _), cylinder = json.loads(row[1])
    return x, y, width, depth, cylinder


def frame_xy(node):
    point = geometry["nodes"][node]
    return point["x"], point["y"]


def beam_ends(member):
    points = sorted({frame_xy(node) for name, start, end in geometry["segments"]
                     if name == member for node in (start, end)})
    return points[0], points[-1]


def rectangle(ax, x, y, w, h, **style):
    ax.add_patch(Rectangle((x, y), w, h, **style))


def equipment(ax, name, label, *, faded=False, label_offset=(0, 0),
              fill="#dce7e8", text_color=INK, size=9):
    x, y, w, h, cylinder = footprint(name)
    center = (x + w / 2, y + h / 2)
    style = dict(facecolor=fill if not faded else "#f9ede5",
                 edgecolor=MUTED if not faded else CUT, linewidth=0.9,
                 linestyle="--" if faded else "-", zorder=3)
    if cylinder:
        ax.add_patch(Circle(center, w / 2, **style))
    else:
        rectangle(ax, x, y, w, h, **style)
    if label:
        dx, dy = label_offset
        ax.text(center[0] + dx, center[1] + dy, label, ha="center", va="center",
                color=CUT if faded else text_color, fontsize=size, zorder=8)


def callout(ax, label, point, text, *, align="left", color=MUTED):
    ax.annotate(label, point, text, ha=align, va="center", fontsize=9,
                color=color, zorder=8,
                arrowprops=dict(arrowstyle="-", color=color, lw=0.8,
                                shrinkA=3, shrinkB=2))


def post(ax, node, width=5, depth=5):
    x, y = frame_xy(node)
    rectangle(ax, x - width/2, y - depth/2, width, depth, color=INK, zorder=7)


def dimension(ax, start, end, y):
    for x in (start, end):
        ax.plot([x, x], [y - 2.5, y + 2.5], color=CUT, lw=0.8)
    ax.plot([start, end], [y, y], color=CUT, lw=0.8)
    ax.text((start + end)/2, y, f'{end - start:g}″ wall cut',
            ha="center", va="center", fontsize=9, color=CUT, zorder=8,
            bbox=dict(facecolor="#fffdfa", edgecolor="none", pad=2))


width = parameters["width"]
east_inside = width - parameters["wall_east"]
south_thickness = 5  # Accepted OpenSCAD assembly value, in build.py.
door = next(item for item in parameters["openings"] if item["name"] == "South entry door")
door_east = width - door["offset"]
door_west = door_east - door["width"]
s1_x, shed_south = frame_xy("S1.base")
east_post, bs_y = frame_xy("EF@-6.base")
assert bs_y == south_thickness / 2 and door_east < s1_x < east_inside
assert door_east == frame_xy("DOOR-E.base")[0] - 1
assert frame_xy("EF@-63.base") == (east_post, shed_south)


def draw(ax, removal_start):
    trial = removal_start is not None
    xmin, xmax = 96, 258
    ymin, ymax = -78, 108
    ax.set(xlim=(xmin, xmax), ylim=(ymin, ymax), aspect="equal")
    ax.axis("off")
    rectangle(ax, xmin, 0, width-xmin, ymax, facecolor="#fffdfa", edgecolor="none")
    rectangle(ax, s1_x, shed_south, east_post-s1_x, -shed_south,
              facecolor="#eaf0f0", edgecolor="none")
    ax.plot([s1_x, s1_x], [shed_south, 0], color="#a6b5b8", lw=0.9, ls=":")

    for bounds in ((east_inside, 0, width-east_inside, ymax),
                   (east_post-5, shed_south, 2, -shed_south),
                   (s1_x, shed_south+3, east_post-s1_x, 2),
                   (xmin, 0, door_west-xmin, south_thickness),
                   (door_east, 0, (removal_start if trial else east_inside)-door_east,
                    south_thickness)):
        rectangle(ax, *bounds, facecolor=WALL, edgecolor="none", zorder=2)
    ax.plot([door_west, door_east], [1, 1], color="#a4885d", lw=2, zorder=6)
    callout(ax, "South entry\ndoor", ((door_west + door_east)/2, 3), (114, 21))

    equipment(ax, "B-S · south-wall bench top", "", fill="#e9e5db")
    equipment(ax, "WOOD", "", fill="#e9e5db")
    equipment(ax, "METAL", "Metal bench", fill="#e9e5db")
    equipment(ax, "GF-C1 lower", "GF-C1", fill="#e5e9ed")
    equipment(ax, "LC laundry cabinet", "LC laundry\ncurrent footprint" if trial else
              "LC laundry\ncabinet", faded=trial, fill="#dce7ef", size=9)
    equipment(ax, "shed EP", "", faded=trial)
    equipment(ax, "shed RACK", "Rack", faded=trial, label_offset=(-4, 0), size=8)
    equipment(ax, "shed WH", "WH", size=8)
    equipment(ax, "shed PW", "", fill="#d4e3ed")
    callout(ax, "Powerwall", (235, -47), (230, -50), align="right")
    callout(ax, "Panel", (195, -4), (190, -13), align="right",
            color=CUT if trial else MUTED)

    if trial:
        rectangle(ax, removal_start, 0, east_inside-removal_start, south_thickness,
                  facecolor="#f7d8c8", edgecolor=CUT, linestyle="--",
                  linewidth=0.9, zorder=4)
        dimension(ax, removal_start, east_inside, 46)

    for member in ("B-S", "B-SO", "BE", "B-1"):
        (x0, y0), (x1, y1) = beam_ends(member)
        ax.plot([x0, x1], [y0, y1], lw=1.45, ls=(0, (4, 3)), color=STEEL, zorder=5)
    ax.text(109, 74, "B-1", color=STEEL, size=8, ha="left")
    ax.text(104, -8, "B-S", color=STEEL, size=8, ha="left")
    ax.text(207, -70, "B-SO", color=STEEL, size=8, ha="center")
    ax.text(252, 36, "BE", color=STEEL, size=8, rotation=90)

    for node in ("S1.base", "EF@-63.base", "EF@-6.base"):
        post(ax, node)
    for node in ("DOOR-W.base", "DOOR-E.base"):
        post(ax, node, width=2, depth=5)
    callout(ax, "S1", (s1_x, shed_south), (150, -67), align="right", color=INK)
    if trial:
        ax.plot([s1_x, s1_x], [shed_south, bs_y], color=NEW, lw=2.6,
                ls=(0, (5, 2)), zorder=6)
        rectangle(ax, s1_x-2.5, bs_y-2.5, 5, 5, facecolor=NEW,
                  edgecolor="white", lw=0.65, zorder=7)
        callout(ax, "New post", (s1_x, bs_y), (153, -20), align="right", color=NEW)
        callout(ax, "New beam\noverhead", (s1_x, -41), (152, -42),
                align="right", color=NEW)
    else:
        callout(ax, "Shared\nshed wall", (164, 2.5), (154, -26), align="right")
    ax.text(214, -28, "SHED", ha="center", color=MUTED, size=9, weight="bold")
    ax.text(104, 57, "GARAGE", color=MUTED, size=9, weight="bold")


fig = plt.figure(figsize=(15.6, 8.8), facecolor=PAGE)
fig.text(.047, .943, "Southeast corner · shed wall opening", color=INK, size=29, weight="bold")
fig.text(.049, .900, "Ground-floor plan with overhead steel  /  December 9, 2026",
         color=MUTED, size=12)
fig.text(.950, .943, "CONCEPT STUDY", ha="right", color=NEW, size=10, weight="bold")

panels = [
    ("Accepted layout", "LC and shed equipment on opposite faces", None),
    ("A  /  Shed-width opening", "Keep the wall between the door and new post", s1_x),
    ("B  /  Opening to the door", "Remove the extra wall west of the new post", door_east),
]
for i, (title, subtitle, start) in enumerate(panels):
    left = .048 + i * .306
    fig.text(left, .844, title, size=16, color=INK, weight="bold")
    fig.text(left, .809, subtitle, size=10, color=MUTED)
    draw(fig.add_axes([left, .229, .281, .554]), start)

# Scale bar uses the same 1:1 transformation as the three plan axes.
ax = fig.axes[0]
ax.plot([104, 128], [-61, -61], color=INK, lw=1.2)
for x in (104, 116, 128):
    ax.plot([x, x], [-62.4, -59.6], color=INK, lw=1.2)
ax.text(116, -70, "2 ft", ha="center", va="center", color=INK, size=8)
ax.annotate("N", (255, 102), (255, 90), ha="center", va="center",
            color=INK, fontsize=10, weight="bold",
            arrowprops=dict(arrowstyle="-|>", lw=1, color=INK, shrinkA=2, shrinkB=0))

legend = [
    Patch(facecolor=WALL, label="Wall"),
    Line2D([], [], color=STEEL, ls="--", label="Existing beam above"),
    Line2D([], [], color=NEW, ls="--", lw=2, label="New beam above"),
    Line2D([], [], color=NEW, marker="s", ls="", label="New vertical post"),
    Patch(facecolor="#f7d8c8", edgecolor=CUT, ls="--", label="Wall to remove"),
    Patch(facecolor="#f9ede5", edgecolor=CUT, ls="--", label="Item to relocate"),
]
fig.legend(handles=legend, loc="center left", bbox_to_anchor=(.049, .199),
           frameon=False, ncol=6, fontsize=10, labelcolor=INK, borderaxespad=0,
           columnspacing=1.9, handletextpad=0.6)
fig.add_artist(Line2D([.048, .951], [.166, .166], transform=fig.transFigure,
                      color="#c8d0cd", lw=0.8))
fig.text(.049, .131, "Framing to study", color=INK, size=11, weight="bold")
fig.text(.049, .066, "Keep B-S over the opening. Study a new north–south beam\nfrom S1 to a new post on the B-S line. The post stays in option B.",
         color=MUTED, size=10.5, linespacing=1.5)
fig.text(.507, .131, "Equipment to relocate", color=INK, size=11, weight="bold")
fig.text(.507, .066, "The rack and panel lose their mounting wall. LC needs a new home.\nPowerwall and WH (water heater) stay in their model positions.",
         color=MUTED, size=10.5, linespacing=1.5)
fig.text(.049, .023, "Concept geometry only. Beam, connections, post bearing and lateral load path require engineering.",
         color=NEW, size=9)

fig.savefig(RELEASE / "southeast-shed-plan.png", dpi=160, facecolor=PAGE)
plt.close(fig)
