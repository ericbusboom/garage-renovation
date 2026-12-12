"""Single shed diagonal and explicit in-plane shear sensitivities on occupied panels."""
from math import hypot

EAST_DIAGONAL = 'East shed diagonal'
EAST_ENDS = ('EF@-6.base','EF@-63')
SPLICE_Y = -5.5
SPLICE = 'BE shed web splice'
FINAL = ('review','low','high','bare','coastal','partial','fine','reduced','lift','plain','unspliced','minimal')
SHELL = FINAL + ('coupled','flex','stiff','no_floor','exposed','spring')


def brace(f,sections):
    f.members[EAST_DIAGONAL]=dict(nodes=list(EAST_ENDS),group='Bracing',material='steel')
    f.segments.append((EAST_DIAGONAL,*EAST_ENDS))
    f.section_of[EAST_DIAGONAL]=sections.hss_square(3.,.1875)
    for n in EAST_ENDS:
        f.nodes[n]['members'].append(EAST_DIAGONAL)


def sheets(m,mode):
    # Panel shear idealization. k is the equivalent axial stiffness of each diagonal.
    # For small shear at the top of a W by H panel, 2 k (W/d)^2 = G_eff W/H.
    G={'flex':2000.,'stiff':20000.,'low':2000.,'high':20000.}.get(mode,10000.)
    def pair(name,a,b,c,d):
        u,v,w,x=[m.nodes[n] for n in (a,b,c,d)]
        width=v.X-u.X
        depth=hypot(w.Z-u.Z,w.Y-u.Y)
        assert width>0 and depth>0 and abs(x.X-v.X)<1e-4 and abs(w.X-u.X)<1e-4
        assert abs(v.Y-u.Y)+abs(x.Y-w.Y)+abs(v.Z-u.Z)+abs(x.Z-w.Z)<1e-4
        k=G*(width**2+depth**2)/(2*width*depth)
        m.add_spring(name+' A',a,d,k)
        m.add_spring(name+' B',b,c,k)
    loft=[('@3.75,'+y,'@211.5,'+y) for y in ['3','71','128','185','268']]
    west=[('BW@128','@3.75,128'),('@-34,185','@3.75,185'),('@-34,268','@3.75,268')]
    for i,(south,north) in enumerate(list(zip(loft,loft[1:]))+list(zip(west,west[1:]))):
        pair(f'Loft {i+1}',*south,*north)
    # Diaphragm edge path, independent of the existing wall.
    for i,(south,north) in enumerate(zip(loft,loft[1:])):
        m.add_spring(f'Rim {i+1}',south[1],north[1],G*5.)
    # Sloped roof bays between bearing lines. No added member restraint in steel capacities.
    pair('Solar south','SW0.top','S2.top','W1.top','S3.top')
    pair('Solar north','W1.top','S3.top','@-34,71,194.365','@211.5,71,194.365')
