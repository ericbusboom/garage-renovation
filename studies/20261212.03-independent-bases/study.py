"""Independent foundation layout study. Plan envelopes and equilibrium only."""
from collections import defaultdict
from pathlib import Path
import csv
import json
import math
import re
import subprocess

import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VIZ = ROOT / 'viz'
OUT = VIZ / HERE.name
SOURCE = VIZ / '20261212.01-accepted-w12'
G = json.loads((SOURCE / 'geometry.json').read_text())
PARAM = json.loads((ROOT / 'data/model/parameters.json').read_text())
BOUND = json.loads((ROOT / 'studies/20260915.04-floor-plan-setbacks/basis.json').read_text())
W, L = PARAM['width'], PARAM['length']
XE, YN = BOUND['east_property_x'], BOUND['north_property_y']
WALL = [PARAM['wall_'+k] for k in ('west', 'south', 'east', 'north')]
P = {name: [G['nodes'][k][i] for i in 'xy'] for name, k in G['support_locations'].items()}
assert len(P) == 12 and [W, L, XE, YN] == [249.5, 249, 261.5, 331]
assert G['selection']['option'] == 'clearance' and WALL == [7.5, 6, 6, 8]
lookup = {v:k for k,v in G['support_locations'].items()}
events = defaultdict(dict)
with (VIZ / G['selection']['source'] / 'clearance-supports.csv').open() as f:
    for row in csv.DictReader(f):
        key = row['run'], row['combo']
        station = lookup[row['node']]
        assert station not in events[key]
        # Forces applied to concrete in kip. Positive Z is uplift.
        events[key][station] = [-float(row[k])/1000 for k in ['east','north','up']]
assert len(events) == 340 and all(e.keys() == P.keys() for e in events.values())
ids = list(events)
V = {p:np.array([e[p] for e in events.values()]) for p in P}
assert all(np.isfinite(v).all() for v in V.values())
I = np.arange(len(ids))
primary = np.array([r.endswith('-review') for r,c in ids])
strength = np.array([c.startswith('C') for r,c in ids])
gravity = np.array([c.split()[0] in ('S1','S2','S3','S4') for r,c in ids])
assert primary.sum() == 272 and gravity.sum() == 20 and strength.sum() == 295
assert math.isclose(max(V['W4'][primary,2]), 20.8036)
# Areas are plan reservations, not footing or excavation dimensions.
# All new bearing stays on one side of the original wall strips.
ZONES = {
    'W':[-55,163,-20,207], 'NW':[-56,246,-20,292], 'N':[16,269,64,310],
    'NE':[182,269,255,315], 'SW':[-52,-81,-16,-45],
    'D':[89,-66,131,-20], 'S':[136,-87,255,-20],
    'IW':[28,162,68,208], 'IN':[171,174,222,219],
    'ID':[89,27,168,65], 'IE':[174,27,222,75],
}
GROUPS = {
    'NW': ('W4 W3 N1 J097', 'W NW N IW'),
    'NE': ('N2 E-N2', 'NE IN'),
    'SW': ('SW0', 'SW'),
    'South': ('DOOR-W Hinge S1 E-S2 E-S3', 'D S ID IE')
}
# Each link connects the given pin or new bearing center to a new bearing center.
# These lines are paths to resolve in elevation. They never provide soil contact.
PATHS = [('W4','NW'),('W3','W'),('N1','N'),('J097','W'),('J097','IW'),
         ('W','NW'),('NW','N'),('N2','NE'),('E-N2','NE'),('N2','IN'),
         ('SW0','SW'),('DOOR-W','D'),('DOOR-W','ID'),('Hinge','ID'),('Hinge','S'),
         ('S1','S'),('E-S2','S'),('E-S3','S'),('E-S3','IE'),('D','S'),('ID','IE')]


def strips(b):
    w,s,e,n = WALL
    return [[-b,-b,w+b,L+b],[-b,-b,W+b,s+b],[W-e-b,-b,W+b,L+b],[-b,L-n-b,W+b,L+b]]


def hit(a,b):
    return all(min(a[i+2],b[i+2]) > max(a[i],b[i])+1e-8 for i in (0,1))


def area(box):
    a,b,c,d = box
    return (c-a)*(d-b)/144


def center(box):
    a,b,c,d = box
    return [(a+c)/2,(b+d)/2]


def conflicts(boxes, b):
    return [k for k,r in boxes.items() if any(hit(r,j) for j in strips(b))]


def corners(r):
    return [[x,y] for x in r[0::2] for y in r[1::2]]


def loads(posts,h):
    # N (kip) and first moments N*x and N*y (kip-in) at z=-h.
    # A lateral load at z=0 shifts the compressive resultant by +h*F/N.
    force = sum(V[p] for p in posts)
    m = sum(-V[p][:,2,None]*np.array(P[p]) for p in posts) + h*force[:,:2]
    return np.column_stack((-force[:,2],m)),force


def tie_bound(load, boxes):
    # Allow unlimited compression anywhere in the convex hull of the new zones.
    # T is total downward restraint, C=N+T. For each hull normal u,
    # u.M <= (N+T) max(u.x) - T min(u.x). Include both signs of u.
    xy = np.array([p for r in boxes for p in corners(r)])
    u = ConvexHull(xy).equations[:,:2].T
    u = np.hstack((u,-u))
    support = xy @ u
    hi,lo = support.max(axis=0),support.min(axis=0)
    by_edge = (load[:,1:]@u - load[:,0,None]*hi)/(hi-lo)
    return np.maximum.reduce([np.zeros(len(load)), -load[:,0], by_edge.max(axis=1)])


def surface(boxes,div):
    # Patch grid makes no stiffness claim. Each equal subdivision of each
    # rectangle has constant compression, with independent pressures.
    cells = []
    for a,b,c,d in boxes:
        dx,dy = (c-a)/div,(d-b)/div
        cells.extend((dx*dy/144, a+(i+.5)*dx, b+(j+.5)*dy)
                     for i in range(div) for j in range(div))
    a,x,y = np.array(cells).T
    return np.vstack([a,a*x,a*y])


def pressure(m, support):
    # Minimize peak average cell pressure subject to force and both first moments.
    from scipy.sparse import eye, hstack
    n = support.shape[1]
    A = hstack([eye(n),-np.ones((n,1))], format='csr')
    eq = np.column_stack([support,np.zeros(3)])
    result = linprog(np.r_[np.zeros(n),1.], A_ub=A,b_ub=np.zeros(n),A_eq=eq,
                     b_eq=m, bounds=(0,None),method='highs')
    if result.status == 2:
        return None
    assert result.success, result.message
    assert np.max(np.abs(eq@result.x-m)) < 1e-5
    return float(result.fun*1000)


def pick(x, mask):
    idx = I[mask][np.argmax(x[mask])]
    return dict(value=round(float(x[idx]),4),run=ids[idx][0],case=ids[idx][1])


def gravity_fit(m,boxes,div=6):
    sup = surface(boxes,div)
    vals = [(pressure(m[i],sup),i) for i in I[gravity & primary]]
    bad = [i for v,i in vals if v is None]
    v,i = (None,bad[0]) if bad else max(vals)
    return dict(value=round(v,1) if v is not None else None, misses=len(bad),
                run=ids[i][0],case=ids[i][1])


def group(posts, boxes, h=24, div=6):
    m,f = loads(posts,h)
    t = tie_bound(m,boxes)
    return dict(posts=posts,gravity=gravity_fit(m,boxes,div),
                lateral=pick(np.linalg.norm(f[:,:2],axis=1),strength&primary),
                uplift=pick(f[:,2].clip(0),strength&primary),
                restraint=pick(t,strength&primary),sensitivity=pick(t,strength&~primary),
                gravityTie=pick(t,gravity&primary),
                otherServiceTie=pick(t,~gravity&~strength&primary)),t


def evaluate(zones,groups,h=24,div=6):
    stats = {}
    total = np.zeros(len(ids))
    for name,(marks,parts) in groups.items():
        keys = parts.split()
        data,t = group(marks.split(),[zones[z] for z in keys],h,div)
        data['zones'] = keys
        stats[name] = data
        total += t
    assert sorted(' '.join(g[0] for g in groups.values()).split()) == sorted(P)
    assert sorted(' '.join(g[1] for g in groups.values()).split()) == sorted(zones)
    assert not any(hit(a,b) for n,a in zones.items() for k,b in zones.items() if n!=k)
    return dict(groups=stats,boxes=zones,area=round(sum(map(area,zones.values())),2),
                inside=round(sum(area(z) for n,z in zones.items() if n.startswith('I')),2),
                peak=pick(total,primary&strength),sensitivity=pick(total,~primary&strength))

def compression_fit(m, boxes, div=10, mask=gravity & primary):
    """Rigid cap, compression-only uniform springs per unit area."""
    grid = surface(boxes,div)
    # Shift and scale the moment equations for consistent residuals in kip.
    T = np.eye(3)
    T[1:,0] = -grid[1:].sum(axis=1)/grid[0].sum()
    T[1:] /= 60
    grid = T@grid
    directions = (grid/grid[0]).T
    results = []
    for i in I[mask]:
        b = T@m[i]
        active = np.ones(grid.shape[1],dtype=bool)
        # Active set for a plane on vertical springs. Reject singular contact.
        for _ in range(30):
            A = grid[:,active]@directions[active]
            if np.linalg.matrix_rank(A) != 3:
                return None
            u = np.linalg.solve(A,b)
            q = directions@u
            use = q>0
            if np.array_equal(use,active):
                assert np.max(np.abs(grid@np.maximum(q,0)-b))<1e-6
                results.append((float(max(q))*1000, i, float(grid[0,use].sum()/grid[0].sum())))
                break
            active = use
        else:
            return None
    peak,i,frac = max(results)
    return dict(value=round(peak,1),run=ids[i][0],case=ids[i][1],fraction=round(frac,3))


def trim(r, scale):
    a,b,c,d=r
    dx,dy=(c-a)*(1-scale)/2,(d-b)*(1-scale)/2
    return [round(j,3) for j in (a+dx,b+dy,c-dx,d-dy)]

def choice(zones,group_name,keys,ratios):
    ps = GROUPS[group_name][0].split()
    areas = {z:trim(zones[z],s) for z,s in zip(keys,ratios)}
    boxes = list(areas.values())
    fits = []
    for h in (0,24,48):
        q = compression_fit(loads(ps,h)[0],boxes,8)
        if not q:
            return None
        fits.append(q['value'])
    tie = tie_bound(loads(ps,24)[0],boxes)
    return dict(name=group_name,area=round(sum(map(area,boxes)),3),
                ratios=','.join(map(str,ratios)),zones=' '.join(keys),
                q=max(fits),restraint=round(float(max(tie[primary&strength])),4),
                reduced=round(float(max(tie[~primary&strength])),4), boxes=areas)


def optimize():
    from itertools import product
    results = []
    for k,(ps,keys) in GROUPS.items():
        parts = keys.split()
        # Vary network topology only at the south. Compare keeping the door
        # strip, keeping the outside landing or losing both.
        drop_sets = [[],['ID'],['D'],['ID','D'],['IE']] if k=='South' else [[]]
        for drops in drop_sets:
            use = [z for z in parts if z not in drops]
            for scales in product([1,.9,.8,.7],repeat=len(use)):
                row = choice(ZONES,k,use,scales)
                if row:
                    results.append(row)
    return results


def select(rows,limit,remove):
    selected = {}
    for k in GROUPS:
        # Each omission list defines a separate southern transfer layout.
        keys = [z for z in GROUPS[k][1].split() if z not in remove]
        alts = [r for r in rows if r['name']==k and r['zones'].split()==keys]
        reference = max(alts,key=lambda r:r['area'])
        feasible = [r for r in alts if r['q']<=limit and
                    all(r[t] <= 1.15*reference[t]+.01 for t in ('restraint','reduced'))]
        # Check the shortlist against a finer mesh.
        for r in sorted(feasible,key=lambda t:(t['area'],t['q'])):
            m = [loads(GROUPS[k][0].split(),h)[0] for h in (0,24,48)]
            q = [compression_fit(f,list(r['boxes'].values()),20) for f in m]
            if all(x and x['value']<=limit for x in q):
                selected.update(r['boxes'])
                break
        else:
            return None
    return selected


def network(zones):
    return {k:(ps,' '.join(z for z in zs.split() if z in zones))
            for k,(ps,zs) in GROUPS.items()}


def write_csv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        wr = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)


# Repeated 36/42 in square reservation families and two shared strips.
# Equipment is removable. No pressure or anchor capacity is assigned by the sizes.
REPEAT = {
    'W':[-69,164,-27,206], 'NW':[-63,250,-27,286], 'N':[22,276,58,312],
    'IW':[34,164,76,206], 'NE':[182,276,254,312], 'IN':[180,177,216,213],
    'SW':[-52,-81,-16,-45], 'S':[98,-75,254,-27], 'IE':[174,33,216,75]
}

# Same templates, more separation from all four original wall strips.
SHIFT = {'W':(-6,0),'NW':(-6,0),'IW':(6,0),'N':(0,6),'NE':(0,6),
         'IN':(-6,-6),'S':(0,-6),'IE':(-6,6),'SW':(0,0)}
WIDER = {z:[x+SHIFT[z][i%2] for i,x in enumerate(rect)] for z,rect in REPEAT.items()}


def floor_items():
    import base64
    models = json.loads((SOURCE/'garage-3d.html').read_text().split('; const MESHES=')[1].split(';</script>')[0])
    obstacles = {}
    for name,p in models.items():
        if p['category'] not in ('equipment','cabinets','workbenches'):
            continue
        v = np.frombuffer(base64.b64decode(p['p']),dtype='<i4').reshape(-1,3)/2540
        if min(v[:,2])<5:
            obstacles[name] = np.r_[v[:,:2].min(axis=0),v[:,:2].max(axis=0)].round(3).tolist()
    return obstacles


def assemble(title,note,zones,items):
    groups = network(zones)
    r = evaluate(zones,groups,24,8)
    r.update(title=title,note=note,conflicts={str(b):conflicts(zones,b) for b in (0,6,12,18,24,30)},
             overlaps={z:[name for name,b in items.items() if hit(a,b)] for z,a in zones.items()},
             limits=[k for k,b in zones.items() if b[2]>XE or b[3]>YN])
    r['paths'] = [[p,q] for p,q in PATHS if (p in zones or p in P) and q in zones]
    if 'D' not in zones:
        r['paths'].append(['DOOR-W','S'])
    if 'ID' not in zones and 'IE' in zones:
        r['paths'].append(['S','IE'])
    # Every post and bearing in each rigid block is connected in the route sketch.
    for group_name,g in r['groups'].items():
        component = set(g['zones']+g['posts'])
        seen = {g['posts'][0]}
        while True:
            extended = seen | {p for edge in r['paths'] if seen.intersection(edge) for p in edge}
            if extended == seen:
                break
            seen = extended
        assert seen==component, (seen,component)
        boxes = [zones[z] for z in g['zones']]
        g['depths'] = {}
        for h in (0,24,48):
            m,_ = loads(g['posts'],h)
            t = tie_bound(m,boxes)
            g['depths'][h] = dict(contact=compression_fit(m,boxes,24),
                                   allService=compression_fit(m,boxes,24,primary & ~strength),
                                   primary=pick(t,primary&strength),reduced=pick(t,~primary&strength))
        g['contact'] = g['depths'][24]['contact']
    r['depths'] = {}
    for h in (0,24,48):
        total = sum(tie_bound(loads(g['posts'],h)[0],[zones[z] for z in g['zones']])
                    for g in r['groups'].values())
        r['depths'][h] = [pick(total,primary&strength),pick(total,~primary&strength)]
    points = dict(P,**{k:center(rect) for k,rect in zones.items()})
    def end(a,b):
        x,y = points[a]
        if a in ('S','NE','N','D') and b in P:
            x = min(max(P[b][0],zones[a][0]),zones[a][2])
        if a=='S' and b=='IE':
            x = points[b][0]
        return [x,y]
    r['lines'] = [[end(a,b), end(b,a)] for a,b in r['paths']]
    return r


def verify():
    # Symmetric patch, a resultant outside an edge, biaxial eccentricity,
    # pure uplift, pure couple and a zero case. Cross-check against a direct LP.
    boxes = [[-12,-12,12,12]]
    loads_test = np.array([[4,0,0],[4,96,0],[4,96,96],[-5,0,0],[0,120,0],[0,0,0]])
    np.testing.assert_allclose(tie_bound(loads_test,boxes),[0,2,2,5,5,0],atol=1e-8)
    assert abs(pressure(loads_test[0],surface(boxes,5))-1000)<1e-6
    assert pressure(loads_test[1],surface(boxes,5)) is None
    for name,(ps,_) in GROUPS.items():
        shapes = [REPEAT[z] for z in network(REPEAT)[name][1].split()]
        verts = np.array([p for a in shapes for p in corners(a)])
        A = np.vstack([np.ones(len(verts)),verts.T])
        m,f = loads(ps.split(),24)
        bound = tie_bound(m,shapes)
        sample = set([*range(0,len(ids),25),int(np.argmax(bound)),int(I[primary][np.argmax(bound[primary])])])
        for i in sample:
            out = linprog(np.r_[np.zeros(len(verts)),np.ones(len(verts))],
                          A_eq=np.hstack((A,-A)),b_eq=m[i],bounds=(0,None),method='highs')
            assert out.success and abs(bound[i]-out.fun)<1e-6
        coarse = compression_fit(m,shapes,12)['value']
        fine = compression_fit(m,shapes,24)['value']
        assert abs(coarse-fine) < .035*fine
    assert not conflicts(REPEAT,24) and not conflicts(WIDER,30)
    assert len(conflicts(REPEAT,30)) == 8
    assert all(r[2]<XE and r[3]<YN for r in REPEAT.values())
    assert sum(z.startswith('I') for z in REPEAT)==3


def export_groups(options):
    records = []
    for k,o in options.items():
        if k=='direct':
            continue
        for block,g in o['groups'].items():
            m,f = loads(g['posts'],24)
            zones = [o['boxes'][z] for z in g['zones']]
            t = tie_bound(m,zones)
            # Equivalent moment of the delivered loads at (x0,y0,-24).
            # Use an area-weighted origin per block, preserve torsion too.
            origin = np.average([center(r) for r in zones],axis=0,weights=[area(r) for r in zones])
            mx = -m[:,2]+origin[1]*m[:,0]
            my = m[:,1]-origin[0]*m[:,0]
            mz = sum((P[p][0]-origin[0])*V[p][:,1]-(P[p][1]-origin[1])*V[p][:,0] for p in g['posts'])
            for i,(run,case) in enumerate(ids):
                records.append(dict(layout=k,block=block,run=run,combo=case,
                        x0_in=round(origin[0],5),y0_in=round(origin[1],5),z0_in=-24,
                        east_kip=round(f[i,0],6),north_kip=round(f[i,1],6),up_kip=round(f[i,2],6),
                        Mx_kipft=round(mx[i]/12,5),My_kipft=round(my[i]/12,5),Mz_kipft=round(mz[i]/12,5),
                        ideal_tension_bound_kip=round(t[i],5)))
    write_csv('block-cases.csv',records)
    print('Exported',len(records),'block cases')


def build():
    verify()
    items = floor_items()
    results = optimize()
    assert len(results) == 732
    write_csv('search.csv',[{k:v for k,v in r.items() if k!='boxes'} for r in results])
    compact = select(results,1250,['ID'])
    # Match the preferred exterior areas exactly to isolate the effect of the interior.
    outside = {z:r for z,r in REPEAT.items() if not z.startswith('I')}
    direct = {z:[x-18,y-18,x+18,y+18] for z,(x,y) in P.items()}
    opts = dict(
        repeat=assemble('Three interior cuts','Preferred study. Seven repeated square zones and two shared strips. Shop items can move. The bridges across the old walls still need vertical clearance and engineering.',REPEAT,items),
        wider=assemble('Wider clearance','Same area with new supports set farther from the original walls. Test a 30 in reserve. This increases the west span to 115 in and reduces available north clearance.',WIDER,items),
        compact=assemble('Split south strip','Area search with a separate outside door landing. Exclusion space around the old walls is tighter.',compact,items),
        full=assemble('Four interior cuts','An extra interior bearing area near the door, plus larger reservations. Compare peak pressures against the smaller layouts.',ZONES,items),
        outside=assemble('Outside only','Remove the three inside areas from the preferred layout, keeping the same exterior zones. Gravity equilibrium fails in some blocks without additional restraint.',outside,items),
        direct=dict(title='Centered pads',note='Rejected geometry check. Equal 36 in squares show the problem with centering a base on every post. No capacity is implied.',boxes=direct,paths=[],limits=[k for k,r in direct.items() if r[2]>XE or r[3]>YN],
              conflicts={str(b):conflicts(direct,b) for b in (0,6,12,18,24,30)},
              overlaps={k:[name for name,item in items.items() if hit(r,item)] for k,r in direct.items()}))
    assert len(opts['repeat']['boxes']) == 9
    assert opts['outside']['groups']['South']['gravity']['misses'] == 16
    # Each interior patch belongs to one independent group. Removing just
    # that patch leaves the affected group's exterior-only free body.
    for name,count in [('NW',12),('NE',36),('South',36)]:
        g = opts['outside']['groups'][name]
        assert len(set(opts['repeat']['groups'][name]['zones'])-set(g['zones'])) == 1
        m,_ = loads(g['posts'],24)
        t = tie_bound(m,[outside[z] for z in g['zones']])
        assert np.count_nonzero((t > 1e-7) & primary & ~strength) == count
        assert opts['repeat']['groups'][name]['depths'][24]['allService']
    export_groups(opts)
    options = []
    for limit in (1000,1250,1500,2000):
        for removed in ([],['ID'],['ID','D']):
            z = select(results,limit,removed)
            options.append(dict(pressure_target=limit,omit=' '.join(removed) or 'none',
                                area_sqft=round(sum(area(b) for b in z.values()),2) if z else None))
    write_csv('targets.csv',options)
    payload = dict(posts=P,items=items,options=opts,wall=WALL,dimensions=[W,L,XE,YN],
                   screened=len(results),tiers=options,west=west_span(REPEAT),
                   westWider=west_span(WIDER),eccentric=offsets())
    (OUT/'layouts.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    for k,o in opts.items():
        print(k,o.get('area'),o.get('inside'),o.get('peak',{}).get('value'),
              o.get('sensitivity',{}).get('value'),o['conflicts']['24'])
        print({j:v for j,v in o['overlaps'].items() if v})
        print({j:((v['contact'] or {}).get('value'),v['gravity']['misses']) for j,v in o.get('groups',{}).items()})
    return payload

def west_span(areas):
    # A separate two-bearing free body. No load sharing with the other groups.
    x0,y = center(areas['W'])
    x1,y1 = center(areas['IW'])
    assert y==y1==P['W3'][1]==P['J097'][1]
    span = x1-x0
    w,j = -V['W3'][:,2],-V['J097'][:,2]
    right = (j*(P['J097'][0]-x0)+w*(P['W3'][0]-x0))/span
    left = w+j-right
    M1 = left*(P['W3'][0]-x0)/12
    M2 = right*(x1-P['J097'][0])/12
    np.testing.assert_allclose(M2,(left*(P['J097'][0]-x0)-w*(P['J097'][0]-P['W3'][0]))/12)
    worst = np.maximum(abs(M1),abs(M2))
    return dict(span=span,gravity=pick(worst,gravity&primary),factored=pick(worst,strength&primary),
                tension=pick(-left,strength&primary),reduced=pick(worst,strength&~primary))


def offsets():
    out = {}
    for post,(x,y) in P.items():
        d,k = min((math.hypot(max(a-x,0,x-c),max(b-y,0,y-e)),z)
                  for z,(a,b,c,e) in REPEAT.items())
        out[post] = dict(distance=d,box=k,
                         moment=pick(abs(V[post][:,2])*d/12,primary&strength))
    return out


def output(data):
    from context_view import render
    render(data,SOURCE,OUT)
    page = (HERE/'plan.html').read_text().replace('__DATA__',json.dumps(data,allow_nan=False))
    subprocess.run(['node','--check'],input=re.search('<script>(.*?)</script>',page,re.S)[1],text=True,check=True)
    (OUT/'index.html').write_text(page)
    meta = dict(release=OUT.name,status='Unselected layout study. No foundation sizing or excavation approval.',
                entrypoint='index.html',context='garage-3d.html',data='layouts.json',
                basis='../'+SOURCE.name+'/garage-3d.html',analysis='../../studies/'+HERE.name+'/README.md',
                generator='../../studies/'+HERE.name+'/study.py',
                tables=['search.csv','targets.csv','block-cases.csv'])
    (OUT/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    output(build())
