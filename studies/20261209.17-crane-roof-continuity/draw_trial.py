#!/usr/bin/env python3
"""Draw the roof connection being tested without changing the garage geometry."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "viz" / Path(__file__).resolve().parent.name
GEOMETRY = ROOT / "viz/20261209.13-upper-north-brace/geometry.json"
LOAD_CASE = ROOT / "viz/20261209.16-crane-tip-load"
INK, BLUE, GREEN, RED = "#182d37", "#557681", "#237550", "#ba4433"

members = json.loads(GEOMETRY.read_text())["members"]


def draw_roof(ax, *, continuous):
    for member in ("west end rafter rafter 01", "east end rafter rafter 01",
                   "west end rafter deck post 01", "east end rafter deck post 01"):
        points = [members[member][end] for end in ("start", "end")]
        ax.plot([p[0] for p in points], [p[2] for p in points],
                color=BLUE, lw=4, solid_capstyle="butt")
    for member in ("Cross W web 02", "Cross E web 02"):
        x, _, z = members[member]["start"]
        top = members[member]["end"][2]
        ax.plot([x, x], [z, top], color=GREEN if continuous else BLUE, lw=5)
        ax.plot(x, 239.75, "o", color=GREEN if continuous else RED, markeredgecolor="white",
                markersize=6 if continuous else 9, zorder=3)
    for member in ("W.top", "Cross W girder", "Cross E girder", "E.top"):
        data = members[member]
        x, _, z = data["start"]
        ax.add_patch(plt.Rectangle((x-data["width"]/2, z-data["depth"]/2), data["width"], data["depth"],
                                   facecolor="#c6d3d8", edgecolor=BLUE, lw=.8))
    ax.plot([-34, 88.75, 211.5], [238.25, 260, 238.25], "--", lw=1, color="#92a8b0")
    ax.set(xlim=(-52, 228), ylim=(226, 271))
    ax.axis("off")
    x, label, color = ((113, "Tube stays continuous\nthrough the joint", GREEN) if continuous
                       else (64.5, "Interior hinge in\nthe solver model", RED))
    ax.annotate(label, xy=(x, 239.75), xytext=(x, 267), color=color, fontsize=9,
                arrowprops={"arrowstyle": "-|>", "color": color, "lw": 1}, ha="center")
    ax.text(-33, 228, "West fascia", color=BLUE, fontsize=8, ha="center")
    ax.text(64.5, 228, "Cross W", color=BLUE, fontsize=8, ha="center")
    ax.text(113, 228, "Cross E", color=BLUE, fontsize=8, ha="center")
    ax.text(211.5, 228, "East fascia", color=BLUE, fontsize=8, ha="center")


def factor(folder, tag):
    result = json.loads((folder / f"{tag}.json").read_text())
    return min(result["elastic_buckling_factors"].values())


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.hashsalt": "garage-roof-continuity"})
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 6.0))
    fig.subplots_adjust(left=.073, right=.94, top=.82, bottom=.12, hspace=.66)
    fig.text(.07, .945, "Keep the roof kingposts continuous", fontsize=21, weight="bold", color=INK)
    fig.text(.07, .899, "Section across the level end rafters · looking north · schematic", fontsize=10, color=BLUE)
    for ax, title, continuous in zip(axes, ("Accepted connection model", "Continuous-kingpost trial"), (False, True)):
        ax.set_title(title, loc="left", fontsize=11, color=INK, weight="bold", pad=10)
        draw_roof(ax, continuous=continuous)
        folder = OUT if continuous else LOAD_CASE
        ax.text(-47, 222, f'Loaded buckling factor  {factor(folder, "first-order"):.3f} at 20 kip/in  /  '
                          f'{factor(folder, "soft-first-order"):.3f} at 5 kip/in',
                fontsize=9, color=GREEN if continuous else RED, clip_on=False)
    fig.text(.07, .05, "The level rafters connect to the sides of the posts. Both posts retain their outer end releases in the trial.",
             fontsize=8.5, color=BLUE)
    path = OUT / "roof-connection.svg"
    fig.savefig(path, metadata={"Date": None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    main()
