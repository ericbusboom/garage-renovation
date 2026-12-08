"""Draw the compared roof plans, profiles, and governing gravity bearings."""
from io import StringIO
import json

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from compare import HERE, cap_bearing_pairs, concept, lean_to_rafters


if __name__ == '__main__':
    results = json.loads((HERE / 'comparison.json').read_text())
    frame, _, _ = lean_to_rafters.build()
    nodes, _, _ = concept.geometry()
    pairs = cap_bearing_pairs(frame)
    sw, ne = (nodes[name][:2]/12 for name in ('SW','NE'))
    fig, axes = plt.subplots(2, 2, figsize=(11,7.1), layout='constrained')
    fig.suptitle('Two ways to frame the upper hip cap', fontsize=15, fontweight='bold')
    plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'garage-tapered-roof-comparison'})
    for ax in axes[0]:
        ax.plot([sw[0],ne[0],ne[0],sw[0],sw[0]], [sw[1],sw[1],ne[1],ne[1],sw[1]], color='#8795a4')
        ax.set(aspect='equal', xlim=(sw[0]-2,ne[0]+2), ylim=(sw[1]-2.8,ne[1]+2.8))
        ax.axis('off')
    blue, orange, gray = '#256783', '#a6472d', '#748297'
    left, right = axes[0]
    for a,b in pairs:
        p,q = np.array([frame.xyz(a)[:2],frame.xyz(b)[:2]])/12
        left.plot([p[0],q[0]], [p[1],q[1]], color=blue, linewidth=1.6)
        left.scatter([p[0],q[0]], [p[1],q[1]], color=orange, s=15, zorder=4)
    for a,b in concept.HIP_PAIRS+[('RW','RE')]:
        p,q = nodes[a][:2]/12,nodes[b][:2]/12
        right.plot([p[0],q[0]], [p[1],q[1]], color=blue, linewidth=2.4)
    for a,b in [('SW','NE'),('NW','SE')]:
        p,q = nodes[a][:2]/12,nodes[b][:2]/12
        right.plot([p[0],q[0]], [p[1],q[1]], color=gray, linewidth=1, linestyle='--')
    selected = next(opt for opt in results['hip_trusses'] if opt['worst'][0]['utilisation']<=1)
    for name in concept.CORNER_POSTS:
        x,y = nodes[name][:2]/12
        force = selected['corner_reactions_lb'][name][2]/1000
        dz = 8 if name.startswith('N') else -8
        right.scatter(x,y,color=orange,s=24,zorder=4)
        right.annotate(f'{force:.1f} kip', (x,y), xytext=(0,dz), textcoords='offset points', ha='center',
                       va='bottom' if dz>0 else 'top')
    for label,y,dz in [('North eave',ne[1],8),('Clerestory',sw[1],-8)]:
        left.annotate(label, ((sw[0]+ne[0])/2,y), xytext=(0,dz), textcoords='offset points',
                      ha='center',va='bottom' if dz>0 else 'top',color=orange)
    left.set_title('Tapered webs · bearings on two lines')
    right.set_title('Hip trusses · four corner bearings')
    right.legend(handles=[Line2D([0],[0],color=gray,linestyle='--',label='Lower-plane diagonal ties')],
                 loc='lower center',bbox_to_anchor=(.5,-.14),frameon=False,fontsize=8)
    rafter = results['tapered_rafters']['typical']
    span = rafter['span_in']/12
    ends, crown = rafter['depth_in']
    ax = axes[1,0]
    ax.fill([0,span/2,span,span,0],[-ends,-crown,-ends,0,0],color='#d4e3eb',edgecolor=blue)
    ax.set(xlim=(-.6,span+.6),ylim=(-13,3),title='Typical north–south primary member',xlabel='Along span (ft)',ylabel='Depth below top (in.)')
    ax.set_yticks([-10,-4,0],['10','4','0'])
    ax.annotate('4 in.',(0,-ends),xytext=(9,-10),textcoords='offset points',color=blue)
    ax.annotate('10 in.',(span/2,-crown),xytext=(0,-11),textcoords='offset points',ha='center',color=blue)
    a,b = nodes['SW'], nodes['RW']
    length = np.linalg.norm((b-a)[:2])/12
    z0,z1 = nodes['SW+'][2]-a[2], nodes['RW+'][2]-b[2]
    ax=axes[1,1]
    ax.plot([0,0,length,length,0],[0,z0,z1,0,0],color=blue,linewidth=2)
    ax.plot([0,length],[0,z1],color=gray,linewidth=1.4)
    ax.set(xlim=(-.6,length+.6),ylim=(-4,28),title='One hip truss · eave to ridge',xlabel='Along hip (ft)',ylabel='Above bearing (in.)')
    for ax in axes[1]:
        ax.spines[['top','right']].set_visible(False)
    svg=StringIO()
    fig.savefig(svg,format='svg',metadata={'Date':None})
    (HERE/'roof-options.svg').write_text('\n'.join(line.rstrip() for line in svg.getvalue().splitlines())+'\n')
