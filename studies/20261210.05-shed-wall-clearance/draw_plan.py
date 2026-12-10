"""Draw same-scale shed wall options and screen the south panel against bracing."""
from dataclasses import dataclass
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = "20261210.04-accepted-sliding-tube-crane"
FRAME = json.loads((ROOT / "viz" / MODEL / "geometry.json").read_text())
ITEMS = {row[0]: (row[4], row[5]) for row in FRAME["southeast"]["layout"]}
JAMB, HINGE = (FRAME["southeast"]["door"][key] for key in ("west_jamb", "east_jamb"))
WALL = FRAME["southeast"]["shed"]["wall_thickness"]
SOUTH = FRAME["shed_framing"]["south_y_in"]
SOUTH_FACE = SOUTH + WALL
EAST = FRAME["members"]["E-S2"]["start"][0]
WEST_FACE = HINGE + WALL
COUNTER = ITEMS["shed sink bench"][0][0]
PW_DEPTH = ITEMS["shed PW"][1][0]
MOVE = TARGET = 36
RACK_DEPTH, RACK_PROJECTION = 11, 5
# Concept set-out, dependent on net cavity depth and equipment approval.
RECESS = RACK_DEPTH - RACK_PROJECTION
PANEL_OFFSET = 2

INK = "#182d39"
GRAY = "#536774"
TEAL = "#006c60"
RED = "#a04322"
FLOOR = "#eef6f4"
WALL_FILL = "#435762"
ORIGINAL = "#cbd5e0"
PW_FILL = "#89a6c5"
PANEL_FILL = "#edb478"


@dataclass(frozen=True)
class Option:
    shift: float
    recess: float
    color: str

    @property
    def inside(self):
        return WEST_FACE + self.shift

    @property
    def projection(self):
        return PW_DEPTH - self.recess

    @property
    def gap(self):
        return COUNTER - self.inside - self.projection

    @property
    def pad_lost(self):
        return self.shift * -SOUTH / 144

    @property
    def inside_area_lost(self):
        return self.shift * -SOUTH_FACE / 144

    @property
    def panel_left(self):
        return self.inside + PANEL_OFFSET


EXISTING = Option(0, 0, GRAY)
LITERAL = Option(MOVE, RECESS, RED)
TARGET_WALL = Option(EXISTING.gap + RECESS - TARGET, RECESS, TEAL)


def box(ax, x, y, w, h, fill, *, edge="none", style="-", z=2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge,
                           linewidth=1, linestyle=style, zorder=z))


def part(ax, name, color):
    (x, y, _), (w, h, _) = ITEMS[name]
    box(ax, x, y, w, h, color, edge=GRAY, z=4)


def text(ax, x, y, value, color=INK, weight="normal", size=8.5, **kwargs):
    ax.text(x, y, value, color=color, weight=weight, fontsize=size,
            va="center", ha="center", zorder=10, **kwargs)


def dim(ax, x1, x2, y, color):
    ax.annotate("", (x2, y), (x1, y), arrowprops=dict(arrowstyle="<->",
                color=color, linewidth=1.25, shrinkA=0, shrinkB=0), zorder=8)
    label_y = y + 4.1 if x2 - x1 < 22 else y
    text(ax, (x1 + x2) / 2, label_y, f"{x2 - x1:g}″", color, "bold", size=10,
         bbox=dict(facecolor="white", edgecolor="none", pad=1))


def plan(ax, option):
    west = option.inside - WALL
    box(ax, HINGE, SOUTH, option.shift, -SOUTH, "#f3e8d9", z=0)
    box(ax, west, SOUTH, EAST - west, -SOUTH, FLOOR, z=0)
    box(ax, JAMB - 7, 0, EAST - JAMB + 7, 34, "#f6f8fa", z=0)
    box(ax, JAMB - 7, 0, 7, WALL, WALL_FILL)
    box(ax, west, SOUTH, WALL, -SOUTH + WALL, WALL_FILL)
    box(ax, west, SOUTH, EAST - west, WALL, WALL_FILL)
    box(ax, EAST - WALL, SOUTH, WALL, 97, WALL_FILL)
    radius = HINGE - JAMB
    ax.add_patch(Arc((HINGE, 0), radius * 2, radius * 2, theta1=180, theta2=270,
                     color=GRAY, linestyle="--", linewidth=.8))
    ax.plot([HINGE, HINGE], [-radius, 0], color=GRAY, linewidth=1)
    if option.shift:
        ax.plot([WEST_FACE] * 2, [SOUTH, 0], color=GRAY, linestyle=":", linewidth=1)
        box(ax, HINGE, 0, option.shift, WALL, ORIGINAL, edge=GRAY)
        dim(ax, WEST_FACE, option.inside, -70, option.color)
        text(ax, (WEST_FACE + option.inside) / 2, -77, "Wall shift", option.color)
        _, (panel_depth, panel_width, _) = ITEMS["shed EP"]
        box(ax, option.panel_left, SOUTH_FACE - panel_depth, panel_width,
            panel_depth, PANEL_FILL, edge=RED, z=4)
        rack_depth, rack_projection = RACK_DEPTH, RACK_PROJECTION
    else:
        part(ax, "shed EP", PANEL_FILL)
        rack_depth = rack_projection = ITEMS["shed RACK"][1][0]

    part(ax, "LC laundry cabinet", "#d3e5ee")
    part(ax, "shed sink bench", "#f5e5d4")
    part(ax, "shed sink", "#dce6e9")
    (_, pw_y, _), (_, pw_w, _) = ITEMS["shed PW"]
    box(ax, option.inside - option.recess, pw_y, PW_DEPTH, pw_w, PW_FILL, edge=GRAY, z=4)
    (_, rack_y, _), (_, rack_w, _) = ITEMS["shed RACK"]
    box(ax, option.inside + rack_projection - rack_depth, rack_y, rack_depth, rack_w,
        "none", edge=TEAL, style="--", z=7)
    dim(ax, option.inside + option.projection, COUNTER, -16, option.color)
    text(ax, 227.5, 18, "Washer\n/ dryer")
    text(ax, 227.5, -46, "Sink")
    text(ax, 131, 11, "South entry")
    if not option.shift:
        post_x, post_y, _ = FRAME["members"]["S1"]["start"]
        ax.plot([100, JAMB], [0, 0], color=GRAY, linewidth=.75)
        ax.plot([100, post_x], [post_y, post_y], color=GRAY, linewidth=.75)
        ax.annotate("", (101, post_y), (101, 0), arrowprops=dict(
            arrowstyle="<->", color=INK, linewidth=1.2, shrinkA=0, shrinkB=0))
        text(ax, 95, post_y / 2, f"{-post_y:g}″", INK, "bold", size=11, rotation=90)
        ax.plot(post_x, post_y, marker="o", markersize=3.5, color="white",
                markeredgecolor=INK, zorder=9)
        text(ax, post_x, -71, "S1 post center", size=8)
        text(ax, 120, 2.5, "Garage wall face", size=7.5,
             bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.set(xlim=(90, 254), ylim=(-80, 35), aspect="equal")
    ax.axis("off")


def south_elevation(ax, option):
    west_axis = option.inside - WALL / 2
    right_axis = EAST
    _, (_, panel_width, panel_height) = ITEMS["shed EP"]
    panel_bottom = ITEMS["shed EP"][0][2]
    box(ax, west_axis, 0, right_axis - west_axis, 106.5, "#f8f4ef", z=0)
    for x in (west_axis, right_axis):
        box(ax, x - WALL / 2, 0, WALL, 106.5, WALL_FILL)
    box(ax, option.panel_left, panel_bottom, panel_width, panel_height,
        PANEL_FILL, edge=RED, z=3)
    conflicts = set()
    for name in ("BR-S-1", "BR-S-2"):
        row = FRAME["members"][name]
        points = [(west_axis if x < EAST else right_axis, z) for x, y, z in (row["start"], row["end"])]
        (x0, z0), (x1, z1) = sorted(points)
        slope = (z1 - z0) / (x1 - x0)
        z_a = z0 + (option.panel_left - x0) * slope
        z_b = z_a + panel_width * slope
        half = row["depth"] / 2 * math.hypot(1, slope)
        if min(z_a, z_b) - half < panel_bottom + panel_height and max(z_a, z_b) + half > panel_bottom:
            conflicts.add(name)
        xs = [x0, x1]
        ax.fill_between(xs, [z0-half, z1-half], [z0+half, z1+half],
                        color=RED if name in conflicts else GRAY, alpha=.67, zorder=4)
    ax.set(xlim=(165, 253), ylim=(-5, 116), aspect="equal")
    ax.axis("off")
    return conflicts


def number_line(fig, x, y, message, *, color=INK, size=10):
    fig.text(x, y, message, color=color, fontsize=size, linespacing=1.5)


def main():
    assert math.isclose(LITERAL.gap, 18.4) and math.isclose(TARGET_WALL.gap, TARGET)
    assert math.isclose(TARGET_WALL.shift, 18.4) and math.isclose(LITERAL.pad_lost, 15.75)
    assert math.isclose(EXISTING.gap - TARGET, 12.4)
    fig = plt.figure(figsize=(14, 9.1), facecolor="white")
    fig.text(.044, .938, "Shed west wall and utility clearances", color=INK, size=26, weight="bold")
    number_line(fig, .045, .904, "December 10, 2026  /  First-floor plan, north up  /  Concept dimensions in inches", color=GRAY)
    for x, title, option in ((.045, "Current layout", EXISTING), (.354, "Move wall 36″ east", LITERAL),
                             (.663, "Set wall for 36″ clear", TARGET_WALL)):
        fig.text(x, .843, title, fontsize=16, weight="bold", color=option.color)
        plan(fig.add_axes((x, .46, .29, .37)), option)
        subtitle = ("Powerwall surface-mounted" if not option.shift else
                    f"{option.pad_lost:.2f} sq ft less pad  •  {option.inside_area_lost:.2f} sq ft less inside")
        number_line(fig, x, .441, subtitle, color=option.color)
    fig.text(.045, .377, "Proposed wall and equipment", color=INK, fontsize=13, weight="bold")
    number_line(fig, .045, .220, "Plywood and stucco outside. Open west-wall bay inside.\n"
                "Powerwall stays at the same north–south station.\n"
                "The Powerwall is drawn 6″ inset, projecting 1.6″.\n"
                "The 11″ rack projects 5″. Both insets need\n"
                "6″ usable depth behind the inside wall face.\n"
                "Gray return holds the south entry where it is.", size=9.5)
    number_line(fig, .045, .139, "With the current Powerwall mount, move only 12.4″\n"
                "for 36″ clear. A 36″ shift leaves 20″ wall-to-counter\n"
                "even with a flush Powerwall.", color=GRAY, size=9.5)
    for x, option, caption in (
        (.354, LITERAL, "Brace crosses the trial panel bay."),
        (.663, TARGET_WALL, "Trial panel bay clears the brace projection."),
    ):
        fig.text(x, .377, "South wall elevation", color=INK, fontsize=13, weight="bold")
        hits = south_elevation(fig.add_axes((x, .126, .29, .236)), option)
        assert bool(hits) == (option == LITERAL), hits
        number_line(fig, x, .105, caption, color=option.color, size=9.5)
    number_line(fig, .045, .041, "Blue = Powerwall  •  Amber = panel, flush in the trials  •  "
                "Tan strip = shed area released  •  Brace elevations are schematic.", color=GRAY, size=9)
    fig.savefig(HERE / "shed-wall-clearances.png", dpi=160)


if __name__ == "__main__":
    main()
