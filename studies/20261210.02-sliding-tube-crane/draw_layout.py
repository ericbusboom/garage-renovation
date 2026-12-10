#!/usr/bin/env python3
"""Draw the moving tube positions and compare the two nose reaches."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/"viz"/HERE.name
INK, BLUE, RED, PURPLE, GRAY="#182a35","#38657b","#ba4730","#805096","#657a85"
plt.rcParams.update({"font.family":"DejaVu Sans","svg.hashsalt":"sliding-garage-tubes"})


def read(reach):
    return json.loads((OUT/f"{reach}-static-first-order.json").read_text())["sliding_frame_basis"]


def dim(ax,a,b,text,y):
    ax.annotate("",(a,y),(b,y),arrowprops=dict(arrowstyle="<->",lw=1,color=GRAY))
    ax.text((a+b)/2,y+.075,text,ha="center",fontsize=8.4,color=GRAY)


def main():
    d36,d48=(read(reach) for reach in (36,48))
    fig, axs=plt.subplots(3,1,figsize=(10.8,7.2))
    fig.subplots_adjust(left=.08,right=.95,top=.80,bottom=.135,hspace=.65)
    fig.text(.07,.94,"Sliding tube crane through the north door",fontsize=20,color=INK,weight="bold")
    fig.text(.07,.892,"Two 96 in square tubes · parked beam trolleys · north to the right",
             fontsize=10,color=BLUE)
    for ax, reach, d in ((axs[0],36,d36),(axs[1],48,d48)):
        rear,front,tail,tip=(d[k] for k in ("rear_y_in","front_y_in","tail_y_in","tip_y_in"))
        ax.set_title(f"{reach} in nose projection",loc="left",fontsize=10.5,fontweight="bold",color=INK)
        ax.plot([180,268],[1,1],lw=5,c=BLUE,solid_capstyle="butt")
        ax.plot([tail,tip],[.38,.38],lw=6,c=RED,solid_capstyle="butt")
        ax.plot([d["stowed_tip_y_in"]-96,d["stowed_tip_y_in"]],[.05,.05],lw=2,color="#b3bfc4",ls="--")
        ax.axvline(270.5,c="#9babb2",ls="--",lw=.75)
        ax.text(271.4,.95,"North post face",color=GRAY,fontsize=8,va="top")
        for x, label, color, travel in ((rear,f'{d["rear_pair_up_lb"]:,.0f} lb up',PURPLE,True),
                                (front,f'{d["front_pair_down_lb"]:,.0f} lb down',RED,False),
                                (tip,"2,000 lb",RED,False)):
            target=(x,.48 if x==tip else 1.08)
            ax.annotate("",target,(x,.52 if travel else 1.58),
                        arrowprops=dict(arrowstyle="-|>",color=color,lw=1.8))
            ax.text(x,1.68 if not travel else 1.31,label,ha="center",fontsize=8.8,color=color,weight="bold")
        dim(ax,rear,front,f'{d["wheelbase_in"]:g} in between guides',-.22)
        ax.text(184,-.25,"Stowed",fontsize=8,color=GRAY)
        ax.set(xlim=(178,331),ylim=(-.40,1.93))
        ax.axis("off")

    ax=axs[2]
    ax.set_title("Plan · 36 in study",loc="left",fontsize=10.5,fontweight="bold",color=INK)
    for x, name in ((64.5,"Cross W"),(113,"Cross E")):
        ax.plot([180,268],[x,x],c=BLUE,lw=3)
        ax.plot([d36["tail_y_in"],d36["tip_y_in"]],[x,x],c=RED,lw=5,solid_capstyle="butt")
        for y,c in ((d36["rear_y_in"],PURPLE),(d36["front_y_in"],BLUE)):
            ax.scatter(y,x,s=40,color=c,edgecolor="white",zorder=5)
        ax.text(180,x+4,name,fontsize=8,color=BLUE)
    ax.plot([304.5,304.5],[64.5,113],c=RED,lw=5)
    ax.plot([212.5,212.5],[64.5,113],c=GRAY,lw=1.5,ls="--")
    ax.text(209,87,"Optional rear tie",fontsize=8,color=GRAY,ha="right")
    ax.text(307,87,"Front crosshead",fontsize=8,color=RED)
    ax.axvline(270.5,c="#9babb2",ls="--",lw=.75)
    ax.set(xlim=(178,331),ylim=(54,126))
    ax.axis("off")
    fig.text(.07,.058,"Forces are totals on the two trolleys in each row. Load is applied at the outer nose for the comparison.",
             fontsize=8.9,color=GRAY)
    f=OUT/"tube-layout.svg"
    fig.savefig(f,metadata={"Date":None})
    f.write_text("\n".join(line.rstrip() for line in f.read_text().splitlines())+"\n")


if __name__=="__main__":
    main()
