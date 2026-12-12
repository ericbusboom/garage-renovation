"""Coordinated study, isolated from the previously selected layout and solver."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import json
import argparse
import numpy as np
import lateral
from iterate import Analysis, step

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'20261211.05-frame-review'))
import analysis_review as old
from analysis_review import accepted_crane, roof_fascia, loads, change_for_test, Finished, snapshot, JOINTS
import sections
from post import SOURCE
from solve_review import frame

USGS = json.loads((HERE/'usgs-screen.json').read_text())['response']['data']
original_combos = loads.strength_combos
original_coefficient = loads.seismic_coefficient
EAST = 'EF@-6'
CORNERS = ['@-34,185','@-34,268','N1.top','@211.5,268','EF@185','EF@-63']
TRIAL = {'BR-N-1':(3.,.1875), 'E.slope':(3.,.1875)}
old_service = loads.service_combos


def service(case='L100'):
    return {**old_service(case),'S6 L+H':{case:1.,'H':1.}}


def coefficient():
    # Retain the project's R and Ie for comparison only. No system qualification inferred.
    v = original_coefficient()
    s = loads.SEISMIC
    a,b = USGS['sds'],USGS['sd1']
    upper = b*s['Ie']/(v['Ta']*s['R'])
    lower = max(.044*a*s['Ie'],.01)
    v.update(SDS=a,SD1=b,Cs=min(upper,max(lower,a*s['Ie']/s['R'])),Cs_min=lower,Cs_max=upper)
    return v


def combos(case='L100'):
    res = original_combos(case)
    # Explicit sign permutations, no claim that these bound the permit combinations.
    for axis,other in [('X','Y'),('Y','X')]:
        for primary in '+-':
            for secondary in '+-':
                for twist in (-1,1):
                    for tag,gravity in [('C6+',{'D':1.2+.2*USGS['sds'],case:1.}),
                                        ('C7+',{'D':.9-.2*USGS['sds']})]:
                        res[f'{tag} [E{axis}{primary} 0.3{other}{secondary} T{twist:+}]'] = {
                            **gravity,'E'+axis+primary:1.,'E'+other+secondary:.3,'T'+axis:twist}
    return res


def seismic(b):
    original = b.seismic
    def with_torsion(axis,sign,weights):
        v,w = original(axis,sign,weights)
        if sign==1:
            # Separate in-plane force couples at the loft and eave. Solver +Z is south.
            heights = [(max(b.model.nodes[n].Y,0)*weight,b.model.nodes[n].Y)
                       for n,weight in weights.items()]
            fraction = sum(wt for wt,h in heights if h<=165)/sum(wt for wt,h in heights)
            if axis=='X':
                pairs = [('@-34,3','@-34,268'),('Fascia at -34,71 underside','Fascia at -34,268 underside')]
                direction,width = 'FX',331.
            else:
                pairs = [('@-34,185','EF@185'),('Fascia at -34,185 underside','Fascia at 211.5,185 underside')]
                direction,width = 'FZ',281.5
            for (a,z),part in zip(pairs,(fraction,1-fraction)):
                na,nz = b.model.nodes[a],b.model.nodes[z]
                arm = abs(na.Z-nz.Z) if axis=='X' else abs(na.X-nz.X)
                assert abs(na.Y-nz.Y)<.01 and arm>150
                force = .05*width*v*part/arm
                b._point(a,direction,force,'T'+axis)
                b._point(z,direction,-force,'T'+axis)
        return v,w
    b.seismic = with_torsion


def layout(cap,mode):
    # Keep accepted joist X positions. Resolve N1 with a local seat instead.
    with patch.object(old,'XJOIST',{}):
        f = old.layout(cap,'far')
    # Positive roll restraint at the head. Keep the footing rotationally free.
    f.pinned_ends.remove(('West wall post','West post.bearing'))
    for m in TRIAL if mode!='original' else ():
        size,t = TRIAL[m]
        f.section_of[m] = sections.hss_square(size,t)
    for m,n in [('B-1A','BW@128'),('B-2','@-34,185')]:
        f.pinned_ends.append((m,n))
    # The shed's short west beam stops at the flange edges.
    for n in f.members['Shed west beam']['nodes']:
        f.pinned_ends.append(('Shed west beam',n))
    if mode in lateral.SHELL and mode not in ('plain','minimal'):
        lateral.brace(f,sections)
    if mode in lateral.FINAL and mode not in ('unspliced','minimal'):
        from completion import _split
        assert _split(f,'BE',(247.5,lateral.SPLICE_Y,112.5),lateral.SPLICE)==lateral.SPLICE
        cap.update_incidence()
    return f


def modify(b,mode):
    m=b.model
    def pair(e):
        return frozenset((e.i_node.name,e.j_node.name))
    bars = {pair(e) for e in m.members.values() if e.material.name!='link'}
    duplicates = [k for k,e in m.members.items() if e.material.name=='link' and pair(e) in bars]
    assert len(duplicates)==8 and all(k.startswith('Fascia contact ') for k in duplicates)
    for k in duplicates:
        m.delete_member(k)
    for name in ('BR-N-2','BR-S-1','BR-S-2',lateral.EAST_DIAGONAL):
        if name not in b.index: continue
        for key in b.index[name]:
            e = m.members[key]
            count = int(np.ceil(e.L()/(6 if mode=='fine' else 12)))
            for k in range(1,count):
                m.add_node(f'{key} check {k}', *[(1-k/count)*getattr(e.i_node,c)+k/count*getattr(e.j_node,c) for c in 'XYZ'])
    assert sum(s.kind=='floor' for s in b.surfaces.values())==5
    old.detail_weight(b,'review')
    # Allowance only for partition, panel, battery and backing at the BWI stair wall.
    for n,w in [('@3.75,71',190.),('@3.75,128',410.)]:
        b._point(n,'FY',-w,'D')
    # Additional connection material, before credit for any cuts.
    for n in ('@-34,185','@-34,268','N1.top','EF@-63',EAST,'EF@71','EF@128','EF@185',
              'EF@268','@211.5,185','@211.5,71','@3.75,268'):
        b._point(n,'FY',-50.,'D')
    change_for_test(b,'floor_wind_off')
    if mode not in ('continuous','unspliced','minimal'):
        station = lateral.SPLICE if mode in lateral.FINAL else EAST
        key, = [k for k in b.index['BE'] if pair(m.members[k])=={station,'EF@-63'}]
        assert m.members[key].j_node.name==station
        m.def_releases(key,Ryj=True,Rzj=True)
    for option in ('runway_pins','brace_pins','storage_mass'):
        change_for_test(b,option)
    if mode=='deck':
        old.loft_springs(b)
    if mode in lateral.SHELL:
        if mode not in ('plain','minimal'):
            for node in ('EF@-6.base','EF@-63'):
                b._point(node,'FY',-24.,'D')
        if mode not in ('bare','no_floor'):
            lateral.sheets(m,mode)
    if mode=='partial':
        # Sensitivity to a compliant 6.5 inch head zone in place of the rigid arm.
        from post import NAME, HEAD
        section=b.frame.section_of[NAME]
        m.add_section('soft head',section.A,.1*section.Iy,.1*section.Iz,.1*section.J)
        arm, = [e for e in m.members.values() if pair(e)=={HEAD,'@3.75,185'}]
        arm.section=m.sections['soft head']
    if mode in ('wind','exposed','coastal'):
        b.exposure = 'C'
    seismic(b)


def run(state,deck,mode,openscad):
    real = roof_fascia.solve
    def combination_set(*args,**kw):
        res=combos(*args,**kw)
        if mode=='lift':
            for name,factors in res.items():
                if name.startswith(('C6','C7')):
                    factors['H']=1.
        return res
    factors=dict(loads.SEISMIC)
    if mode=='reduced':
        factors['R']=2.
    def instrument(cap,*,load_builder,**kw):
        f=layout(cap,mode)
        def factory(*args,**opts):
            b=load_builder(*args,**opts)
            modify(b,mode)
            factory.b=b
            return b
        r=real(cap,load_builder=factory,**kw)
        b=factory.b
        eq=max(abs(x) for v in r['force_balance_residual_lb_pynite_xyz'].values() for x in v)
        print('force',eq,'stability',min(d['elastic_factor'] for d in b.model.study.audit.values() if d['elastic_factor']),
              'flags',r['deflection_violations'][:2],flush=True)
        print('DCR', sorted([(round(v['dcr'],4),k,v['combo']) for k,v in r['members'].items()],reverse=True)[:12],flush=True)
        print('base',r['reactions']['W4.base'],r['reactions']['EF@-63.base'],r['seismic'],flush=True)
        save(state,deck,mode,b,r,f)
        raise Finished
    with TemporaryDirectory() as temp, patch.object(Analysis,'_PDelta',step), \
         patch.object(loads,'SEISMIC',factors),patch.object(loads,'strength_combos',combination_set),patch.object(loads,'service_combos',service), patch.object(loads,'seismic_coefficient',coefficient), \
         patch.object(roof_fascia,'solve',instrument):
        try:
            accepted_crane.run_state(Path(temp),openscad,state,['second' if deck=='20' else 'soft-second'])
        except Finished:
            return
    raise RuntimeError('Solver hook did not run')


def save(state,deck,mode,b,r,f):
    folder = HERE/'cases'
    folder.mkdir(exist_ok=True)
    target=folder/f'{state}-{deck}-{mode}'
    r['frame_version']=HERE.name
    r['audit']=b.model.study.audit
    r['span']={k:old.sample(b,k,3.75,247.5) for k,_ in JOINTS}
    r['span']['BWI south']=old.sample(b,'BWI',2.5,185)
    r['span']['BWI north']=old.sample(b,'BWI',185,268)
    r['live_span']={}
    with patch.object(old,'SERVICE','S6 L+H'):
        for k,_ in JOINTS:
            r['live_span'][k]=old.sample(b,k,3.75,247.5)
        r['live_span']['BWI south']=old.sample(b,'BWI',2.5,185)
        r['live_span']['BWI north']=old.sample(b,'BWI',185,268)
    for v in r['live_span'].values():
        v['limit_in']=v['span_in']/360
    from checks import recovery
    r.update(recovery(b,f))
    r['springs']={k:dict(start=s.i_node.name,end=s.j_node.name,k_lb_in=s.ks,
                         envelope_lb=max((float(abs(s.axial(c))),c) for c in b.model.load_combos))
                  for k,s in b.model.springs.items()}
    target.with_suffix('.json').write_text(json.dumps(r,allow_nan=False,default=float)+'\n')
    if mode=='review':
        snapshot(b,target.with_suffix('.npz'))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('state',choices=('deployed','stowed'))
    p.add_argument('deck',choices=('20','5'))
    p.add_argument('mode',choices=('original','design','continuous','deck','wind',*lateral.SHELL))
    p.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    run(**vars(p.parse_args()))
