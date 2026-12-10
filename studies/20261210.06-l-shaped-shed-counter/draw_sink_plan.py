"""Draw the proposed south-facing approach to the L-shaped shed counter."""
from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "20261210.05-shed-wall-clearance"))
from draw_plan import (COUNTER, EAST, FLOOR, GRAY, HINGE, INK, ITEMS, JAMB, PANEL_FILL,
                       PW_DEPTH, PW_FILL, RACK_DEPTH, RACK_PROJECTION, SOUTH, SOUTH_FACE,
                       TARGET_WALL, TEAL, WALL, WALL_FILL, box, dim, part, text)

WEST_FACE = TARGET_WALL.inside
PW_FRONT = WEST_FACE + TARGET_WALL.projection
SINK_X = (PW_FRONT + COUNTER) / 2
EAST_FACE = EAST - WALL
RETURN_DEPTH = 24
RETURN_FRONT = SOUTH_FACE + RETURN_DEPTH
BASIN_LONG, BASIN_SHORT = ITEMS["shed sink"][1][:2]
HEATER_DIAMETER = ITEMS["shed WH"][1][0]
HEATER_EDGE_GAP = 2
HEATER_X = EAST_FACE - HEATER_EDGE_GAP - HEATER_DIAMETER / 2
HEATER_Y = SOUTH_FACE + HEATER_EDGE_GAP + HEATER_DIAMETER / 2
COUNTER_FILL = "#f5e5d4"


def draw_plan(ax):
    west = WEST_FACE - WALL
    box(ax, west, SOUTH, EAST - west, -SOUTH, FLOOR, z=0)
    box(ax, JAMB - 9, 0, EAST - JAMB + 9, 35, "#f6f8fa", z=0)
    box(ax, JAMB - 9, 0, 9, WALL, WALL_FILL)
    box(ax, HINGE, 0, west - HINGE, WALL, "#cbd5e0", edge=GRAY)
    box(ax, west, SOUTH, WALL, -SOUTH + WALL, WALL_FILL)
    box(ax, west, SOUTH, EAST - west, WALL, WALL_FILL)
    box(ax, EAST_FACE, SOUTH, WALL, 98, WALL_FILL)
    radius = HINGE - JAMB
    ax.add_patch(Arc((HINGE, 0), radius * 2, radius * 2, theta1=180, theta2=270,
                    color=GRAY, linestyle="--", linewidth=1))
    ax.plot([HINGE] * 2, [0, -radius], color=GRAY, linewidth=1)

    (_, counter_y, _), (_, counter_length, _) = ITEMS["shed sink bench"]
    assert counter_y == SOUTH_FACE
    counter_end = counter_y + counter_length
    outline = [(WEST_FACE, SOUTH_FACE), (EAST_FACE, SOUTH_FACE), (EAST_FACE, counter_end),
               (COUNTER, counter_end), (COUNTER, RETURN_FRONT), (WEST_FACE, RETURN_FRONT)]
    ax.add_patch(Polygon(outline, facecolor=COUNTER_FILL, edgecolor=GRAY, linewidth=1.2, zorder=3))
    part(ax, "LC laundry cabinet", "#d3e5ee")
    text(ax, 227.5, 18, "Washer\n/ dryer", size=10)
    basin_y = SOUTH_FACE + (RETURN_DEPTH - BASIN_SHORT) / 2
    box(ax, SINK_X - BASIN_LONG / 2, basin_y, BASIN_LONG, BASIN_SHORT,
        "#dce6e9", edge=GRAY, z=4)
    text(ax, SINK_X, basin_y + BASIN_SHORT / 2, "Sink", size=10, weight="bold")

    ax.add_patch(Circle((HEATER_X, HEATER_Y), HEATER_DIAMETER / 2, facecolor="#fff8ef",
                       edgecolor=GRAY, linewidth=1.3, linestyle="--", zorder=4))
    text(ax, HEATER_X, HEATER_Y, "Water\nheater", size=8.5)
    (_, pw_y, _), (_, pw_width, _) = ITEMS["shed PW"]
    box(ax, WEST_FACE - TARGET_WALL.recess, pw_y, PW_DEPTH, pw_width, PW_FILL, edge=GRAY, z=4)
    (_, rack_y, _), (_, rack_w, _) = ITEMS["shed RACK"]
    box(ax, WEST_FACE + RACK_PROJECTION - RACK_DEPTH, rack_y, RACK_DEPTH, rack_w,
        "none", edge=TEAL, style="--", z=5)
    text(ax, WEST_FACE - 9, -17, "Powerwall", size=8.5, rotation=90)

    _, (panel_depth, panel_width, _) = ITEMS["shed EP"]
    panel_left = TARGET_WALL.panel_left
    box(ax, panel_left, SOUTH_FACE - panel_depth, panel_width, panel_depth,
        PANEL_FILL, edge="#a04322", style="--", z=5)
    ax.annotate("Trial panel bay", (panel_left + panel_width / 2, SOUTH - .1), (panel_left - 1, SOUTH - 9),
                ha="center", va="center", fontsize=9, color="#a04322",
                arrowprops=dict(arrowstyle="-", color="#a04322", linewidth=.9))

    ax.annotate("", (SINK_X, RETURN_FRONT + 1), (SINK_X, 14), arrowprops=dict(
        arrowstyle="-|>", color=TEAL, linewidth=1.8, linestyle=(0, (3, 4)), mutation_scale=13), zorder=6)
    text(ax, SINK_X, 21, "From shop", TEAL, "bold", size=10)
    dim(ax, PW_FRONT, COUNTER, -14, TEAL)
    text(ax, JAMB + radius / 2, 12, "South entry", size=9.5)
    ax.annotate("", (152, 32), (152, 21), arrowprops=dict(arrowstyle="-|>", color=GRAY))
    text(ax, 152, 36, "N", GRAY, "bold", size=8)
    ax.set(xlim=(100, 251), ylim=(-78, 39), aspect="equal")
    ax.axis("off")


def main():
    assert abs(COUNTER - PW_FRONT - 36) < 1e-9
    assert RETURN_FRONT < ITEMS["shed PW"][0][1]
    assert WEST_FACE < SINK_X - BASIN_LONG / 2 < SINK_X + BASIN_LONG / 2 < COUNTER
    assert COUNTER < HEATER_X - HEATER_DIAMETER / 2
    assert HEATER_Y + HEATER_DIAMETER / 2 < RETURN_FRONT

    fig = plt.figure(figsize=(12, 7.1), facecolor="white")
    fig.text(.055, .914, "L-shaped shed counter", color=INK, fontsize=27, weight="bold")
    fig.text(.056, .864, "First-floor plan  /  December 10, 2026  /  Layout study", color=GRAY, fontsize=11)
    draw_plan(fig.add_axes((.05, .11, .64, .70)))
    for heading, note, y in (
        ("Sink faces the shop", "The 24″-deep counter return\nputs the sink at the end of the\nstraight south approach.", .725),
        ("Heater moves into the corner", "The 20″ heater envelope sits\nbeneath the southeast worktop.\nAllow for service and removal.", .527),
        ("Panel bay needs a new location", "The sink cabinet occupies the\nspace in front of the trial\nsouth-wall panel bay.", .329),
    ):
        fig.text(.71, y, heading, color=INK, fontsize=12, weight="bold")
        fig.text(.71, y - .108, note, color=GRAY, fontsize=10, linespacing=1.45)
    fig.text(.056, .067, "36″ shown at the Powerwall face uses the earlier recessed-Powerwall wall option.",
             color=GRAY, fontsize=9.5)
    fig.savefig(HERE / "l-shaped-shed-counter.png", dpi=160)


if __name__ == "__main__":
    main()
