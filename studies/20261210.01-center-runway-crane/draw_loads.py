#!/usr/bin/env python3
"""Plot the four cradle loads and the center-rail end reactions from the solver."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1]/"viz"/HERE.name
BLUE, RED, PURPLE, INK = "#315d73", "#b23e2d", "#80509b", "#182b36"
plt.rcParams.update({"font.family":"DejaVu Sans","svg.hashsalt":"center-runway-crane"})


def main():
    result = json.loads((OUT/"static-first-order.json").read_text())
    case, ends = result["crane_load_basis"], result["crane_only"]["center_runway_end_vertical_lb"]
    fig, (ax, plan) = plt.subplots(2, 1, figsize=(10.8, 6.4), gridspec_kw={"height_ratios":[1.6,1]})
    fig.subplots_adjust(left=.07,right=.94,top=.785,bottom=.14,hspace=.58)
    fig.text(.065,.928,"One runway takes all four trolley forces",fontsize=21,weight="bold",color=INK)
    fig.text(.065,.878,"Three-girder study · 2,000 lb static load at the physical tip",fontsize=10,color=BLUE)
    tip, heel = case["tip_y_in"],case["tail_y_in"]
    ax.set_title("Elevation along center runway",loc="left",fontweight="bold",fontsize=11,color=INK)
    ax.plot([71,268],[1,1],color=BLUE,lw=7,solid_capstyle="butt")
    ax.plot([heel,tip],[.30,.30],color=RED,lw=6,solid_capstyle="butt")
    for name, station in case["reactions_on_building"]["Cross Center girder"].items():
        y,f = station["y"],station["force_z_lb"]
        ax.plot([y,y],[.31,.98],color="#b67e24",lw=2)
        ax.annotate("", (y,1.08) if f>0 else (y,1.03),
                    (y,.66) if f>0 else (y,1.65),
                    arrowprops=dict(arrowstyle="-|>",color=PURPLE if f>0 else RED,lw=1.7))
    ax.text(case["front_y_in"],1.74,"1,900 lb down each",ha="center",color=RED,fontsize=9,weight="bold")
    ax.text(case["rear_y_in"],1.34,"900 lb up each",ha="center",color=PURPLE,fontsize=9,weight="bold")
    ax.annotate("",(tip,.39),(tip,1.35),arrowprops=dict(arrowstyle="-|>",color=RED,lw=2))
    ax.text(tip,1.52,"2,000 lb tip",ha="center",fontsize=9,color=RED,weight="bold")
    ax.text(71,.79,f'South · CT.top\n{ends["CT.top"]:,.0f} lb up',va="top",color=BLUE,fontsize=9)
    ax.text(268,.06,f'North · R-W4\n{abs(ends["R-W4"]):,.0f} lb down',va="top",ha="center",color=BLUE,fontsize=9)
    ax.set(xlim=(64,329),ylim=(-.52,2.0))
    ax.axis("off")

    plan.set_title("Plan at roof girder level",loc="left",fontweight="bold",fontsize=11,color=INK,pad=9)
    for x,name in ((64.5,"Cross W"),(case["x_in"],"Cross Center"),(113,"Cross E")):
        plan.plot([71,268],[x,x],color=BLUE if x==case["x_in"] else "#8da1ab",lw=4)
        plan.text(70,x+5,name,fontsize=8.5,color=BLUE)
    plan.plot([268,268],[50,128],ls="--",color="#9aaab2",lw=.7)
    plan.plot([heel,tip],[case["x_in"]]*2,ls="--",color=RED,lw=2)
    for row in case["reactions_on_building"]["Cross Center girder"].values():
        plan.scatter(row["y"],row["x"],c=PURPLE if row["force_z_lb"]>0 else RED,s=28,zorder=5)
    plan.text(273,112,"North fascia",fontsize=8.5,color=BLUE)
    plan.set(xlim=(64,329),ylim=(51,130))
    plan.axis("off")

    fig.text(.065,.063,"End reactions are the crane increment. Existing roof and garage loads are included in the building analysis.",
             fontsize=8.8,color=BLUE)
    p=OUT/"center-load-diagram.svg"
    fig.savefig(p,metadata={"Date":None})
    p.write_text("\n".join(line.rstrip() for line in p.read_text().splitlines())+"\n")


if __name__ == "__main__":
    main()
