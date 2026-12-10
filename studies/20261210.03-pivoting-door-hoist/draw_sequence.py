#!/usr/bin/env python3
"""Draw the outboard pickup, dead center and inboard landing side by side."""

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

from kinematics import ANGLE, NORTH_FACE, OUT, PIVOT, SHEAVE, calculate

INK, RED, PURPLE, BLUE, GRAY="#192d38","#bf5538","#8c58ad","#197d99","#607782"
plt.rcParams.update({"font.family":"DejaVu Sans","svg.hashsalt":"garage-pivoting-door"})


def main():
    fig,axs=plt.subplots(1,3,figsize=(11.8,5.5))
    fig.subplots_adjust(left=.055,right=.97,top=.76,bottom=.17,wspace=.17)
    fig.text(.064,.943,"Pivoting U frame through the loft door",fontsize=21,weight="bold",color=INK)
    fig.text(.064,.889,"Side elevations at the same scale · north is right · independent frame and lift lines",
             fontsize=10,color=GRAY)
    for ax, angle, title in zip(axs,(ANGLE,0,-ANGLE),("Pick up outside","Cross upright","Set down inside")):
        case=calculate(angle,True)
        _,y,z=case["crown_in"]
        _,py,pz=PIVOT
        _,sy,sz=SHEAVE
        ax.set_title(title,loc="left",fontsize=11,weight="bold",color=INK)
        ax.plot([204,NORTH_FACE],[119.25,119.25],color=GRAY,lw=2)
        ax.plot([NORTH_FACE,NORTH_FACE],[112,237],ls="--",lw=.75,color="#9baab0")
        ax.plot([sy-3,sy+6],[230.32,230.32],lw=5,c=GRAY)
        ax.plot([py,y],[pz,z],color=RED,lw=5,solid_capstyle="round")
        ax.plot([205,sy,y],[228,sz,z],color=PURPLE,lw=1.8)
        ax.scatter([sy],[sz],s=38,c=PURPLE,zorder=5)
        ax.scatter([py],[pz],s=34,c=GRAY,zorder=5)
        lb=148 if angle>=0 else 137.25
        ax.plot([y,y],[z-6,lb],color=BLUE,lw=1.65)
        ax.add_patch(plt.Rectangle((y-8,lb-18),16,18,facecolor="#8a9c9c",edgecolor=BLUE,lw=.7))
        ax.text(208,113,"Loft deck",color=GRAY,fontsize=7.8)
        ax.text(205,220,"Frame winch line",color=PURPLE,fontsize=8)
        if angle==0:
            ax.annotate("9 in line span\nZero turning leverage",(sy,220),(286,209),color=RED,fontsize=8,
                        arrowprops=dict(arrowstyle="-",color=RED))
        else:
            ax.text(206,101,f'{case["closing_line_lb"]/1000:.2f} kip line tension',color=PURPLE,fontsize=8.5)
            ns=case["attachments"]["sheave"]["force_lb"]
            from math import hypot
            ax.text(206,93,f'{hypot(*ns)/1000:.2f} kip at sheave',color=GRAY,fontsize=8.5)
        ax.set(xlim=(201,324),ylim=(88,243),aspect="equal")
        ax.axis("off")
    fig.text(.065,.059,"Endpoint forces include 2,000 lb payload, hoist and rigging allowance, frame weight and vertical impact.",
             fontsize=8.7,color=GRAY)
    p=OUT/"frame-sequence.svg"
    fig.savefig(p,metadata={"Date":None})
    p.write_text("\n".join(line.rstrip() for line in p.read_text().splitlines())+"\n")


if __name__=="__main__":
    main()
