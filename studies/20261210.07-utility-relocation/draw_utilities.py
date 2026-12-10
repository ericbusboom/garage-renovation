"""Plan views of the accepted shed and loft utility locations."""
import json
import math
from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "20261210.05-shed-wall-clearance"))
from draw_plan import (EAST, FLOOR, GRAY, HINGE, INK, JAMB, PANEL_FILL, PW_FILL,
                       ROOT, SOUTH, TEAL, WALL, WALL_FILL, box, dim, part, text)

DATA = json.loads((ROOT / "data/model/accepted-utility-layout.json").read_text())


def shed(ax):
    c, s, h, r = (DATA[key] for key in ("counter", "sink", "heater", "server"))
    x, y, _ = c["east_origin"]
    west = c["return_origin"][0]
    east = x + c["east_size"][0]
    front = y + c["return_size"][1]
    end = y + c["east_size"][1]
    wall_start = west - WALL
    inset = DATA["shed_west_wall_inset"]
    assert math.isclose(wall_start - HINGE, inset)
    box(ax, HINGE, SOUTH, inset, -SOUTH, "#f3e8d9", z=0)
    box(ax, wall_start, SOUTH, EAST - wall_start, -SOUTH, FLOOR, z=0)
    box(ax, JAMB - 9, 0, EAST - JAMB + 9, 35, "#f5f7fa", z=0)
    box(ax, JAMB - 9, 0, 9, WALL, WALL_FILL)
    box(ax, HINGE, 0, inset, WALL, "#cbd5e0", edge=GRAY)
    box(ax, wall_start, SOUTH, WALL, -SOUTH + WALL, WALL_FILL)
    box(ax, wall_start, SOUTH, EAST - wall_start, WALL, WALL_FILL)
    box(ax, HINGE, SOUTH - WALL / 2, WALL, WALL, WALL_FILL, z=4)
    ax.plot([HINGE + WALL]*2, [SOUTH + WALL/2, 0], color=GRAY, linestyle=":", linewidth=1)
    dim(ax, HINGE+WALL, west, -73, TEAL)
    text(ax, (HINGE+WALL+west)/2, -80, "Wall inset", TEAL, size=8)
    box(ax, east, SOUTH, WALL, 98, WALL_FILL)
    radius = HINGE - JAMB
    ax.add_patch(Arc((HINGE, 0), 2*radius, 2*radius, theta1=180, theta2=270,
                     color=GRAY, linestyle="--", linewidth=1))
    ax.plot([HINGE]*2, [0, -radius], color=GRAY, linewidth=1)
    ax.add_patch(Polygon([(west, y), (east, y), (east, end), (x, end), (x, front), (west, front)],
                         facecolor="#f5e5d4", edgecolor=GRAY, linewidth=1.2, zorder=3))
    part(ax, "LC laundry cabinet", "#d3e5ee")
    text(ax, 227.5, 18, "Washer\n/ dryer", size=9)
    sx, sy, _ = s["origin"]
    sw, sd, _ = s["size"]
    box(ax, sx, sy, sw, sd, "#dce6e9", edge=GRAY, z=4)
    text(ax, sx + sw/2, sy + sd/2, "Sink", size=10)
    hx, hy, _ = h["center"]
    rad = h["diameter"]/2
    ax.add_patch(Circle((hx, hy), rad, facecolor="#fff8ef", edgecolor=GRAY,
                        linestyle="--", linewidth=1, zorder=4))
    cx, cy, _ = r["center"]
    width, depth, _ = r["size"]
    angle = math.radians(r["angle_degrees"] - 180)

    def rotate(u, v):
        return (cx + u*math.cos(angle) - v*math.sin(angle),
                cy + u*math.sin(angle) + v*math.cos(angle))

    a, b, d, e = [rotate(u, v) for u, v in ((-width/2, -depth/2), (width/2, -depth/2),
                                           (width/2, depth/2), (-width/2, depth/2))]
    assert all(west < px < east and y < py < end for px, py in (a, b, d, e))
    ax.add_patch(Polygon([a, b, d, e], facecolor="#dbe4ed", edgecolor=GRAY, alpha=.8, zorder=5))
    ax.plot([a[0], b[0]], [a[1], b[1]], color=TEAL, linewidth=2.2, zorder=6)
    ax.annotate("Open front", rotate(0, -depth/2), (225, -26), fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color=TEAL), color=TEAL, zorder=10)
    ax.annotate("Server cabinet at 45°\nWater heater below", (cx, cy), (231, -74),
                fontsize=8.5, ha="center", va="center", color=INK,
                arrowprops=dict(arrowstyle="-", color=GRAY))
    dim(ax, west, x, -15, TEAL)
    text(ax, 132, 13, "South entry")
    text(ax, sx + sw/2, 18, "From shop", TEAL, "bold", size=9)
    ax.annotate("", (sx + sw/2, front+2), (sx + sw/2, 11),
                arrowprops=dict(arrowstyle="-|>", color=TEAL, linestyle="--"), zorder=6)
    ax.set(xlim=(99, 255), ylim=(-84, 40), aspect="equal")
    ax.axis("off")


def loft(ax):
    l = DATA["loft"]
    x, stop, depth = l["wall_x"], l["wall_north_y"], l["working_depth"]
    box(ax, x, 60, 68, 89, FLOOR, z=0)
    box(ax, -31.5, 60, 35.25, 68, "#f3f1ed", z=0)
    box(ax, -31.5, 128, 35.25, 21, FLOOR, z=0)
    box(ax, x-2, 60, 2, stop-60, WALL_FILL)
    box(ax, x, 60, 60, 11, "#e7ecf1", edge=GRAY)
    text(ax, 34, 65, "CNC gantry")
    text(ax, -13, 92, "Stairwell", size=10)
    text(ax, -13, 139, "Landing")
    text(ax, 54.5, 138, "Main room", size=9, weight="bold")
    text(ax, -0.5, 97, "Partition", GRAY, rotation=90, size=8)
    for key, label, color in (("panel", "Panel", PANEL_FILL), ("powerwall", "Powerwall", PW_FILL)):
        r = l[key]
        _, y, _ = r["origin"]
        thickness, width, _ = r["size"]
        lo, hi = r["workspace_y"]
        box(ax, x+thickness, lo, depth, hi-lo, "none", edge=TEAL, style="--", z=2)
        box(ax, x, y, thickness, width, color, edge=GRAY, z=4)
        text(ax, x+thickness/2, y+width/2, label, size=7, rotation=90)
        dim(ax, x+thickness, x+thickness+depth, y+width/2, TEAL)
        assert lo >= 71 and x+thickness+depth < 64.5
    assert l["panel"]["workspace_y"][1] < l["powerwall"]["origin"][1]
    assert l["panel"]["origin"][1] + l["panel"]["size"][1] < l["powerwall"]["workspace_y"][0]
    ax.set(xlim=(-35, 73), ylim=(57, 150), aspect="equal")
    ax.axis("off")


def main():
    fig = plt.figure(figsize=(12, 6.9), facecolor="white")
    fig.text(.054, .921, "Shed and loft utilities", fontsize=27, weight="bold", color=INK)
    fig.text(.055, .875, "Accepted layout  /  December 10, 2026  /  North up", fontsize=10.5, color=GRAY)
    fig.text(.055, .803, "First floor · Southeast shed", fontsize=15, weight="bold", color=INK)
    fig.text(.574, .803, "Second floor · Stairwell partition", fontsize=15, weight="bold", color=INK)
    shed(fig.add_axes((.042, .147, .49, .64)))
    loft(fig.add_axes((.559, .147, .40, .64)))
    clear_width = DATA["counter"]["return_size"][0]
    fig.text(.056, .083, f"{clear_width:g}″ clear from inset west wall to east counter.", fontsize=10, color=TEAL)
    fig.text(.574, .083, "Dashed outlines show the 36″ plan allowance.", fontsize=10, color=TEAL)
    fig.text(.056, .044, "Equipment envelopes and working areas are for coordination.", fontsize=8.5, color=GRAY)
    fig.savefig(ROOT / "plans/shed-and-loft-utilities.png", dpi=160)


if __name__ == "__main__":
    main()
