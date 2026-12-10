"""Draw the first-floor clearance check from the accepted OpenSCAD layout."""
import json
from pathlib import Path
import re

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FRAME = json.loads((ROOT / "viz/20261209.10-level-end-rafters/geometry.json").read_text())
PARAMS = json.loads((ROOT / "data/model/parameters.json").read_text())
LAYOUT = (ROOT / "src/garage-openscad/layout.scad").read_text()
SELECTED = {row[0]: (row[4], row[5]) for row in FRAME["southeast"]["layout"]}

INK = "#182b36"
WALL = "#445461"
PAPER = "#ffffff"
SHED = "#eef8f5"
TEAL = "#086158"
ORANGE = "#984716"
CONTEXT = "#e7ecf1"
METAL = "#fae6d0"


def footprint(name, original=False):
    if name in SELECTED and not original:
        origin, size = SELECTED[name]
    else:
        match = re.search(r'^\s*(\["' + re.escape(name) + r'",[^\n]+?\]),?$', LAYOUT, re.M)
        _, _, _, origin, size, _ = json.loads(match[1])
    x, y, _ = origin
    width, depth, _ = size
    return x, y, x + width, y + depth


def member_xy(name):
    return FRAME["members"][name]["start"][:2]


def box(ax, bounds, fill, *, edge=None, style="-", z=2):
    x, y, east, north = bounds
    ax.add_patch(Rectangle((x, y), east - x, north - y, facecolor=fill,
                           edgecolor=edge or "none", linewidth=0.9, linestyle=style, zorder=z))


def label(ax, x, y, text, *, color=INK, size=8, weight="normal", ha="center", rotation=0):
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
            weight=weight, rotation=rotation, linespacing=1.12, zorder=9)


def fixture(ax, name, text=None, *, fill=CONTEXT):
    b = footprint(name)
    box(ax, b, fill, edge=WALL)
    if text:
        label(ax, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, text)


def dimension(ax, start, end, *, color):
    x1, y1 = start
    x2, y2 = end
    ax.annotate("", end, start, arrowprops=dict(arrowstyle="<->", color=color,
                linewidth=1.3, shrinkA=0, shrinkB=0), zorder=6)
    horizontal = y1 == y2
    ax.text((x1 + x2) / 2, (y1 + y2) / 2,
            f"{abs(x2 - x1) + abs(y2 - y1):.4g}″",
            ha="center", va="center", fontsize=9.5, color=color, weight="bold",
            rotation=0 if horizontal else 90, zorder=8,
            bbox=dict(facecolor=PAPER, edgecolor="none", pad=1.5))


DOOR = FRAME["southeast"]["door"]
JAMB_W, JAMB_E = DOOR["west_jamb"], DOOR["east_jamb"]
WALL_T = FRAME["southeast"]["shed"]["wall_thickness"]
SHED_WEST = JAMB_E + WALL_T
SHED_SOUTH = member_xy("B-SO")[1]
SHED_EAST = member_xy("E-S2")[0]
SHED_SOUTH_INSIDE = SHED_SOUTH + WALL_T
SHED_WALL_END = FRAME["shed_framing"]["north_y_in"] + WALL_T / 2
WEST = member_xy("BW")[0]
WEST_STEP = member_xy("W3")[1]
NORTH = member_xy("B-N")[1]
EAST = PARAMS["width"] - PARAMS["wall_east"]
METAL_B = footprint("METAL")
SAW = footprint("SAW")
CABINET = footprint("GF-C1 lower")
OLD_LAUNDRY = footprint("LC laundry cabinet", original=True)
LAUNDRY = footprint("LC laundry cabinet")
WORKTOP = footprint("shed sink bench")
PW = footprint("shed PW")
PANEL = footprint("shed EP")
RACK = footprint("shed RACK")
SINK = footprint("shed sink")


def shell(ax):
    box(ax, (0, 0, EAST, NORTH), "#f8fafb", z=0)
    box(ax, (WEST + 2.5, WEST_STEP, 0, NORTH), "#f8fafb", z=0)
    box(ax, (JAMB_E, SHED_SOUTH, SHED_EAST, 0), SHED, z=0)
    box(ax, (0, 0, PARAMS["wall_west"], WEST_STEP), WALL)
    box(ax, (WEST + 0.5, WEST_STEP, WEST + 2.5, NORTH - 0.5), WALL)
    box(ax, (WEST + 0.5, WEST_STEP + 0.5, 0, WEST_STEP + 2.5), WALL)
    box(ax, (EAST, 0, EAST + PARAMS["wall_east"], PARAMS["length"]), WALL)
    box(ax, (SHED_EAST - 2.5, PARAMS["length"], SHED_EAST - 0.5, NORTH), WALL)
    box(ax, (0, 0, JAMB_W, SHED_WALL_END), WALL)
    box(ax, (JAMB_E, SHED_SOUTH, SHED_WEST, SHED_WALL_END), WALL)
    box(ax, (JAMB_E, SHED_SOUTH + 3, SHED_EAST, SHED_SOUTH_INSIDE), WALL)
    box(ax, (SHED_EAST - WALL_T, SHED_SOUTH, SHED_EAST - WALL_T + 2, 0), WALL)
    for name in ("S1", "E-S2", "E-S3", "W3", "W4", "E-N2", "N1", "N2"):
        x, y = member_xy(name)
        box(ax, (x - 2.5, y - 2.5, x + 2.5, y + 2.5), WALL, z=4)
    opening = FRAME["north_doors"]
    for x1, x2 in ((WEST, opening["lower_left_in"]), (opening["lower_right_in"], SHED_EAST)):
        box(ax, (x1, NORTH - 2.5, x2, NORTH - 0.5), WALL)
    ax.plot([opening["lower_left_in"], opening["lower_right_in"]], [NORTH - 2.5] * 2,
            color=WALL, linewidth=1, linestyle="--")
    radius = JAMB_E - JAMB_W
    ax.add_patch(Arc((JAMB_E, 0), 2 * radius, 2 * radius, theta1=180, theta2=270,
                     color=WALL, linewidth=0.85, linestyle="--"))
    ax.plot([JAMB_E] * 2, [0, -radius], color=WALL, linewidth=1.2)


def utility(ax):
    fixture(ax, "LC laundry cabinet", fill="#c8eae8")
    fixture(ax, "shed sink bench", fill="#f5e6d9")
    fixture(ax, "shed sink", fill="#e1e9ee")
    fixture(ax, "shed EP", fill="#c2ced9")
    fixture(ax, "shed PW", fill="#c2ced9")
    box(ax, RACK, "none", edge=WALL, style="--", z=5)


def overview(ax):
    shell(ax)
    utility(ax)
    for name, text in (
        ("GF-C1 lower", "GF-C1"), ("GF-C2 lower", "GF-C2"), ("GF-C3 lower", "GF-C3"),
        ("CHEST", None), ("HUSKY", "Husky"), ("D1-T", None), ("D1", "Mill"),
        ("LATHE envelope", "Lathe"), ("TORMACH 440 envelope", "Tormach"),
        ("SAW", "Saw"), ("SIDE", "Side"),
        ("B-S · south-wall bench top", "South-wall bench"), ("WOOD", "Wood bench"),
    ):
        fixture(ax, name, text)
    fixture(ax, "METAL", "Metal bench\n48″ × 36″", fill=METAL)
    dimension(ax, (160, METAL_B[3]), (160, SAW[1]), color=ORANGE)
    dimension(ax, (METAL_B[2], 96), (CABINET[0], 96), color=ORANGE)
    # The southeast wall and hinge post share the same north edge.
    dimension(ax, (154, SHED_WALL_END), (154, METAL_B[1]), color=ORANGE)
    label(ax, 129, 24, "Entry", color=WALL)
    label(ax, 188, -35, "Shed", color=TEAL, weight="bold")
    label(ax, 97, 255, "North garage doors", color=WALL)
    ax.annotate("", (16, 252), (16, 231), arrowprops=dict(arrowstyle="-|>", color=INK))
    label(ax, 16, 258, "N", weight="bold")
    ax.set(xlim=(-43, 257), ylim=(-67, 278), aspect="equal")
    ax.axis("off")


def shed_detail(ax):
    shell(ax)
    utility(ax)
    fixture(ax, "GF-C1 lower")
    label(ax, 227, 64, "GF-C1")
    dimension(ax, (SHED_WEST, 1), (LAUNDRY[0], 1), color=TEAL)
    dimension(ax, (PW[2], -16), (WORKTOP[0], -16), color=TEAL)
    dimension(ax, (PANEL[2], -45), (WORKTOP[0], -45), color=TEAL)
    label(ax, 227.5, 30, "Washer /\ndryer", size=9, weight="bold")
    label(ax, 227.5, -16, "Counter", size=8)
    label(ax, 227.5, -46, "Sink", size=8)
    ax.annotate("Powerwall", (PW[0], -16), (143, -12), fontsize=8, ha="right", va="center",
                color=INK, arrowprops=dict(arrowstyle="-", color=WALL, lw=0.8))
    ax.annotate("Panel", (PANEL[0], -45), (143, -45), fontsize=8, ha="right", va="center",
                color=INK, arrowprops=dict(arrowstyle="-", color=WALL, lw=0.8))
    label(ax, 131, 15, "Entry", color=WALL)
    label(ax, 184, 38, "Open to shop", color=TEAL, size=9, weight="bold")
    ax.set(xlim=(109, 252), ylim=(-67, 72), aspect="equal")
    ax.axis("off")


def main():
    previous = METAL_B[1] - OLD_LAUNDRY[3]
    current = METAL_B[1] - SHED_WALL_END
    assert OLD_LAUNDRY[0] <= 154 <= min(OLD_LAUNDRY[2], METAL_B[2])
    assert METAL_B[0] == footprint("WOOD")[2]
    assert PANEL[1] <= -45 <= min(PANEL[3], SINK[3])
    assert PW[1] <= -16 <= PW[3]

    fig = plt.figure(figsize=(12.3, 8.8), facecolor=PAPER)
    fig.text(.045, .945, "Garage first-floor clearances", color=INK, fontsize=26, weight="bold")
    fig.text(.046, .907, "Accepted layout   /   December 9, 2026   /   Model dimensions in inches",
             color=WALL, fontsize=10.5)
    fig.text(.046, .852, "First-floor plan", color=INK, fontsize=15, weight="bold")
    fig.text(.545, .852, "Southeast shed detail", color=INK, fontsize=15, weight="bold")
    overview(fig.add_axes((.035, .075, .48, .76)))
    shed_detail(fig.add_axes((.535, .30, .43, .54)))
    fig.text(.545, .267, "Laundry and sink", color=TEAL, fontsize=12, weight="bold")
    rack_gap = WORKTOP[0] - RACK[2]
    fig.text(.545, .190, "The laundry face opens directly to the shop north of the jamb.\n"
             f"The overhead rack (dashed) starts {SELECTED['shed RACK'][0][2]:g}″ above the floor.\n"
             f"Its front edge is {rack_gap:g}″ from the counter in plan.",
             color=INK, fontsize=9.5, linespacing=1.5)
    fig.text(.545, .142, "Metal workbench", color=ORANGE, fontsize=12, weight="bold")
    fig.text(.545, .084, f"South clearance at the jamb grew from {previous:g}″ to {current:g}″.\n"
             "The wood bench meets the metal bench on its west side.",
             color=INK, fontsize=9.5, linespacing=1.5)
    fig.text(.046, .035, "Clearances are between modeled faces with appliance doors closed.",
             color=WALL, fontsize=9)
    fig.savefig(HERE / "first-floor-clearances.png", dpi=165)


if __name__ == "__main__":
    main()
