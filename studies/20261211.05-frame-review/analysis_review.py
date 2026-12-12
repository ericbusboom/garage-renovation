"""Rebuild the selected support and test new framing without changing historic runs."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'20261211.02-west-wall-post'))
from post import B1A, B2, NAME, BASE_NODE, HEAD, add_to_frame, accepted_crane, roof_fascia, SOURCE
from solve import Finished, patch, TemporaryDirectory
from solve_review import change_for_test, snapshot, loads

XJOIST = {f'loft bay 3 joist {i}': 12.6875 + (i-3)*16 for i in range(3, 6)}
CROSS = 'Shed brace crossing'
SERVICE = 'S2 D+L'
JOINTS = [(c.beam,c.joint) for c in (B1A,B2)] + [('B-1','@3.75,71')]
FAR = [('B-1A','EF@128'),('B-2','EF@185'),('B-1','EF@71')]


def detail_weight(b, test):
    # Rounded up from the packed solids. No credit for material removed.
    for name,data in b.frame.members.items():
        if data['material']=='wood':
            for node in data['nodes']:
                b._point(node,'FY',-1.14,'D')
    for node,count in [('@3.75,3',1),('@3.75,71',1),(B1A.joint,2),(B2.joint,2),('@3.75,268',1)]:
        b._point(node,'FY',-3.45*count,'D')
    if test!='without':
        b._point(HEAD,'FY',-2.28,'D')
    b._point(CROSS,'FY',-20.45,'D')


def loft_springs(b):
    # In-plane sensitivity only. No vertical support, no extra mass.
    panel = [('@3.75,3','@211.5,3'), ('@3.75,71','@211.5,71'),
             (B1A.joint,'@211.5,128'),(B2.joint,'@211.5,185'),('@3.75,268','@211.5,268')]
    west = [('BW@128',B1A.joint),('@-34,185',B2.joint),('@-34,268','@3.75,268')]
    for i,((a,b0),(d,c)) in enumerate(list(zip(panel,panel[1:]))+list(zip(west,west[1:]))):
        for j,(start,end) in enumerate([(a,c),(b0,d)]):
            b.model.add_spring(f'Floor {i}.{j}',start,end,10000.)


def layout(cap, test):
    f = cap.frame
    if test!='without':
        add_to_frame(f,B2)
        f.nodes[HEAD]['z'] -= .5  # trial plate thickness
    f.pinned_ends.extend([('BWI','@3.75,3'), ('BWI','@3.75,268')])
    f.pinned_ends.extend(JOINTS)
    if test=='far':
        f.pinned_ends.extend(FAR)
    for mem in ('W3','E.W3'):
        top = f.members[mem]['nodes'][-1]
        old, = [i for m,i,j in f.segments if m==mem and j==top]
        assert f.xyz(old)[2] > f.xyz(top)[2]
        f.segments = [(m,i,top if m==mem and j==old else j)
                      for m,i,j in f.segments if not (m==mem and i==old)]
    for mem in ('BE.upper','W.rear.brace'):
        g = SOURCE['members'][mem]
        _,y0,z0 = g['start']
        _,y1,z1 = g['end']
        for n in {n for m,i,j in f.segments if m==mem for n in (i,j)}:
            f.nodes[n]['z'] = z0 + (z1-z0)*(f.xyz(n)[1]-y0)/(y1-y0)
    for mem,x in XJOIST.items():
        for n in f.members[mem]['nodes']:
            f.nodes[n]['x'] = x
    # The three bearing offsets already lie along posts.
    old = len(f.links)
    f.links = [l for l in f.links if l[0] not in ('W1.top','S3.top','SW0.top')]
    assert len(f.links) == old-3
    # Common work point with through brace and connected opposing halves.
    # Do not shorten the compression buckling lengths at this point.
    t = 106.5/(112.5+106.5)
    f.nodes[CROSS] = dict(x=154+93.5*t,y=-63.,z=112.5*t,support=False,free_end=False,members=[])
    for m in ('BR-S-1','BR-S-2'):
        a,b = f.members[m]['nodes']
        f.unbraced_length_overrides[m] = f.member_length(m)
        f.segments.remove((m,a,b))
        f.segments.extend([(m,a,CROSS),(m,CROSS,b)])
    cap.update_incidence()
    return f


def sample(b, name, low, high):
    north = name=='BWI'
    samples = []
    for key in b.index[name]:
        el = b.model.members[key]
        x,y = [(-n.Z if north else n.X) for n in (el.i_node,el.j_node)]
        for frac in np.linspace(0,1,65):
            u = x+(y-x)*frac
            if low-1e-6 <= u <= high+1e-6:
                d = (el.i_node.DY[SERVICE] if frac==0 else el.j_node.DY[SERVICE] if frac==1
                     else el.deflection('dy',float(frac*el.L()),SERVICE))
                samples.append((u,float(d)))
    left,right = [next(v for u,v in samples if abs(u-p)<1e-5) for p in (low,high)]
    chord = [v-left-(right-left)*(u-low)/(high-low) for u,v in samples]
    return dict(span_in=high-low, sag_in=round(-min(chord),5), rise_in=round(max(chord),5),
                absolute_down_in=round(-min(d for _,d in samples),5), limit_in=(high-low)/240)


def check(state, variant, test, openscad, linear):
    solve = roof_fascia.solve
    label = '-'.join([state,variant,test])+('-linear' if linear else '')
    def instrument(cap, *, load_builder, **options):
        f = layout(cap, test)
        def factory(*args, **kwargs):
            b = load_builder(*args,**kwargs)
            model = b.model
            def pair(m):
                return frozenset((m.i_node.name,m.j_node.name))
            steel = {pair(m) for m in model.members.values() if m.material.name!='link'}
            duplicates = [k for k,m in model.members.items() if m.material.name=='link' and pair(m) in steel]
            print('Duplicate links',duplicates, flush=True)
            assert len(duplicates)==8 and all(k.startswith('Fascia contact ') for k in duplicates)
            for k in duplicates:
                model.delete_member(k)
            # Refine the single long north diagonal like BR-NU-1. No bracing credit.
            key, = b.index['BR-N-2']
            brace = model.members[key]
            div = int(np.ceil(brace.L()/(6 if test=='fine' else 12)))
            for k in range(1,div):
                model.add_node(f'{key} check {k}', *[(1-k/div)*getattr(brace.i_node,c)
                    + k/div*getattr(brace.j_node,c) for c in 'XYZ'])
            assert sum(s.kind=='floor' for s in b.surfaces.values()) == 5
            detail_weight(b,test)
            if test=='deck':
                loft_springs(b)
            change_for_test(b,'floor_wind_off')
            if test in ('shed','east'):
                el = next(k for k in b.index['BE'] if {model.members[k].i_node.name,
                          model.members[k].j_node.name} == {'EF@-6','EF@-63'})
                end = 'i' if model.members[el].i_node.name=='EF@-6' else 'j'
                model.def_releases(el,**{'Ry'+end:True,'Rz'+end:True})
            if test in ('shed','west'):
                el, = b.index['Shed west beam']
                model.def_releases(el,Ryi=True,Rzi=True,Ryj=True,Rzj=True)
            change_for_test(b,'runway_pins')
            change_for_test(b,'brace_pins')
            if test=='storage':
                change_for_test(b,'storage_mass')
            factory.b = b
            return b
        if linear:
            options['second_order'] = False
        result = solve(cap,load_builder=factory,**options)
        b = factory.b
        model = b.model
        residual = max(abs(v) for row in result['force_balance_residual_lb_pynite_xyz'].values() for v in row)
        print('balance',residual, 'keys',result.keys(),flush=True)
        spans = {m:sample(b,m,3.75,247.5) for m,_ in JOINTS}
        spans.update({m+' west':sample(b,m,-34,3.75) for m,_ in JOINTS[:2]})
        if test=='without':
            spans['BWI overall'] = sample(b,'BWI',2.5,268)
        else:
            spans.update({'BWI south':sample(b,'BWI',2.5,185),'BWI north':sample(b,'BWI',185,268)})
        print(spans,flush=True)
        cases = list(loads.strength_combos('L100'))
        base = model.nodes.get(BASE_NODE)
        edges = {}
        for node in ('@-34,185','N1.top','@3.75,185','EF@185','Fascia at -34,185 underside',
                     'Fascia at 211.5,185 underside','Fascia at -34,268 underside','Fascia at 211.5,268 underside'):
            n = model.nodes[node]
            edges[node] = {c:[round(float(n.DX[c]),6),round(-float(n.DZ[c]),6)] for c in cases if '[E' in c}
        print(result['members']['BR-N-2'], flush=True)
        gaps = result['gaps']
        print('GAPS',str(gaps)[:320], flush=True)
        row = dict(name=label, second_order=options['second_order'], deck=options['deck_shear'],
                   peak_residual_lb=round(residual,6), equilibrium_ok=residual < .2,
                   edges=edges, gaps=gaps, loads=result['applied'], north_brace=result['members']['BR-N-2'],
                   service_lb=None if base is None else round(float(base.RxnFY[SERVICE]),1),
                   post_max_lb=None if base is None else round(max(float(base.RxnFY[c]) for c in cases),1),
                   post_min_lb=None if base is None else round(min(float(base.RxnFY[c]) for c in cases),1),
                   crossing_DY_in={c.station:round(float(model.nodes[c.joint].DY[SERVICE]),5) for c in (B1A,B2)},
                   spans=spans, flags=result['deflection_violations'], seismic=result['seismic'],
                   dcr={m:round(float(v['dcr']),5) for m,v in sorted(result['members'].items())})
        print(sorted(row['dcr'].items(),key=lambda p:-p[1])[:6],row['seismic'],flush=True)
        if test in ('shed','east','west'):
            row['shed_reactions_lb'] = {n:{c:round(float(model.nodes[n].RxnFY[c]),2) for c in cases}
                                       for n in ('EF@-63.base','EF@-6.base','S1.base','Shed hinge base','W4.base')}
        (HERE/(label+'.json')).write_text(json.dumps(row,indent=2,allow_nan=False)+'\n')
        if test=='review' and not linear:
            snapshot(b, HERE/(label+'.npz'))
        raise Finished
    with TemporaryDirectory() as work, patch.object(roof_fascia,'solve',instrument):
        try:
            accepted_crane.run_state(Path(work),openscad,state,[variant])
        except Finished:
            return
    raise RuntimeError('Analysis did not run')


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('state',choices=['deployed','stowed'])
    p.add_argument('variant',choices=['second','soft-second'])
    p.add_argument('test',nargs='?',default='review',choices=['review','far','storage','fine','without','deck','shed','east','west'])
    p.add_argument('--linear',action='store_true')
    p.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    check(**vars(p.parse_args()))
