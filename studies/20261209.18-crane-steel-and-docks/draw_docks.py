#!/usr/bin/env python3
"""Draw the member selections and proposed dock arrangement from the sizing run."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle, Rectangle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "viz" / Path(__file__).resolve().parent.name
INK, BLUE, RED, GOLD, GREEN, VIOLET = "#162e3a", "#4d7388", "#b93f2d", "#b87d24", "#237557", "#77519a"
plt.rcParams.update({"font.family": "DejaVu Sans", "svg.hashsalt": "garage-crane-docks"})


def header(fig, title, subtitle):
    fig.text(.06, .93, title, fontsize=21, weight="bold", color=INK)
    fig.text(.06, .882, subtitle, fontsize=10, color=BLUE)


def save(fig, name):
    out = OUT / name
    fig.savefig(out, metadata={"Date": None})
    out.write_text("\n".join(line.rstrip() for line in out.read_text().splitlines()) + "\n")
    plt.close(fig)


def draw_plan(case):
    load = case["crane_load_basis"]
    targets = case["crane_sizing"]["docking_targets"]
    rails = list(load["reactions_on_building"].values())
    xw, xe = [beam["front"]["x"] for beam in rails]
    rear, front, tip, axis = (load[k] for k in ("rear_y_in", "front_y_in", "tip_y_in", "x_in"))
    fig, ax = plt.subplots(figsize=(10.4, 5.2))
    fig.subplots_adjust(left=.09, right=.94, top=.78, bottom=.17)
    header(fig, "Crane steel and dock layout", "Fully deployed plan · north is right · load targets shown per dock")
    for x, n in ((xw, "Cross W"), (xe, "Cross E")):
        ax.plot([145, 268], [x, x], c=BLUE, lw=7, solid_capstyle="butt")
        ax.plot([rear-5.5, front+5.5], [x, x], c=GOLD, lw=3, solid_capstyle="butt")
        ax.text(147, x+2.5, n+" · existing W8×24", color=BLUE, fontsize=9)
        for y, color in ((rear, VIOLET), (front, GREEN)):
            ax.add_patch(Rectangle((y-2.6, x-2.6), 5.2, 5.2, fc=color, ec="white", lw=1.2, zorder=4))
    for y in (rear,front):
        ax.plot([y, y], [xw, xe], c=GOLD, lw=6, zorder=2)
        ax.text(y + 2.8, axis+5, "W10×22", fontsize=9, color=GOLD)
    ax.plot([load["tail_y_in"], tip], [axis, axis], c=RED, lw=6, solid_capstyle="butt")
    ax.text(276, axis+3, "W8×24 boom", color=RED, fontsize=10, weight="bold")
    ax.plot([268, 268], [xw-5, xe+18], c="#9aabb3", ls="--", lw=1)
    ax.text(270, xe+7, "North wall work line", fontsize=8, color=BLUE)
    for y, color, text in (
            (rear, VIOLET, f'Two rear keepers\n{targets["minimum_rear_vertical_target_lb"]/1000:g} kip uplift each'),
            (front, GREEN, f'Two front seats\n{targets["minimum_front_vertical_target_lb"]/1000:g} kip down each')):
        ax.annotate(text, xy=(y, xw-2.5), xytext=(y, xw-15), va="top", ha="center",
                    fontsize=10, color=color, weight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1))
    ax.annotate("", (front, xe+12), (rear, xe+12), arrowprops=dict(arrowstyle="<->", color=BLUE))
    ax.text((rear+front)/2, xe+14, "60 in between rows", fontsize=9, color=BLUE, ha="center")
    ax.set(xlim=(144,322), ylim=(xw-27, xe+20))
    ax.axis("off")
    fig.text(.06, .07, "Both crossmembers brace the boom against twist. Dock loads pass through the receivers during a lift.",
             fontsize=9, color=BLUE)
    save(fig, "dock-plan.svg")


def draw_receiver():
    fig, (ax, pin) = plt.subplots(1, 2, figsize=(10.4, 6.0), gridspec_kw={"width_ratios":[1.2, 1]})
    fig.subplots_adjust(left=.06, right=.94, top=.79, bottom=.2, wspace=.15)
    header(fig, "Web-backed docking receiver", "Transverse section at a runway · schematic connection arrangement")
    ax.set_title("Attach the receiver above the wheel path", loc="left", fontsize=11, weight="bold", color=INK)
    ax.add_patch(Rectangle((-3.25, 1.9), 6.5, .4, color=BLUE))
    ax.add_patch(Rectangle((-.123,-5.25), .246, 7.15, color=BLUE))
    ax.add_patch(Rectangle((-3.25, -5.65), 6.5, .4, color=BLUE))
    for x in (-3.2, .15):
        ax.add_patch(Rectangle((x, .19), 3.05, 1.69, fc=GREEN, ec="white", lw=.6))
    for x in (-5.35, 4.93):
        ax.add_patch(Rectangle((x, -7.7), .42, 9.6, color=GREEN))
    ax.add_patch(Rectangle((-5.35, 1.28), 10.7, .62, color=GREEN, alpha=.8))
    ax.add_patch(Rectangle((-4.4, -6.55), 8.8, 5.45, fill=False, ls="--", lw=1.1, ec=GOLD))
    for x in (-2.13, 2.13):
        ax.add_patch(Circle((x, -3.68), 1.54, color=GOLD, alpha=.75))
    ax.add_patch(Rectangle((-5.35, -7.7), 10.7, .48, fc=GREEN, alpha=.67))
    ax.annotate("3/8 in upper-web\nreinforcement plates", (1.15,.85), (3.5,4.4), ha="center", fontsize=8.5,
                color=GREEN, arrowprops=dict(arrowstyle="-", color=GREEN))
    ax.text(0, -6.23, "Wheel and truck sweep", fontsize=8, color=GOLD, ha="center")
    ax.text(0, -8.7, "Load crosspiece swings clear for travel", fontsize=8.5, color=GREEN, ha="center")
    ax.set(xlim=(-6.7,6.7), ylim=(-9.7,6.0), aspect="equal")
    ax.axis("off")

    pin.set_title("Capture the rear crossmember in double shear", loc="left", fontsize=11, weight="bold", color=INK)
    for x in (0.5,2.525):
        pin.add_patch(Rectangle((x, .75), .675, 4.5, fc=GREEN))
    pin.add_patch(Rectangle((1.4, .15), .9, 4.7, fc=GOLD))
    pin.add_patch(Rectangle((.25, 2.55), 3.18, 1.0, fc=VIOLET, ec="white", lw=1))
    pin.annotate("1 in retained smooth pin", (2.75,3.17), (3.6,4.45), fontsize=8.5, color=VIOLET,
                 arrowprops=dict(arrowstyle="-",color=VIOLET))
    pin.annotate("1/2 in moving tongue", (1.75,1), (3.6,1.1), fontsize=8.5, color=GOLD,
                 arrowprops=dict(arrowstyle="-",color=GOLD))
    pin.annotate("Pair of 3/8 in fixed ears", (2.76,5), (3.6,5.7), fontsize=8.5, color=GREEN,
                 arrowprops=dict(arrowstyle="-",color=GREEN))
    pin.text(.25, -.65, "1.25 in maximum between ear bearing centers in the pin screen.", fontsize=8.5, color=BLUE)
    pin.set(xlim=(0,8), ylim=(-1.5,6.5))
    pin.axis("off")
    fig.text(.06,.103,"Use positive bearing keys for fore-aft and side loads. Close both rear keepers before lifting.",fontsize=9,color=INK)
    fig.text(.06,.061,"Concept plates and pin are sized for initial screening. Pin retention, ears, welds and upper-web load transfer need a fitted detail.",
             fontsize=8.4,color=BLUE)
    save(fig, "dock-detail.svg")


if __name__ == "__main__":
    case = json.loads((OUT / "center-first-order.json").read_text())
    draw_plan(case)
    draw_receiver()
