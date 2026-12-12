"""Screen section families and the N2 connection at fixed garage work points."""
import argparse
import json
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'20261211.06-coordinated-frame'
ROOT = HERE.parents[1]
sys.path.insert(0, str(BASE))
import coordinated as c
from shapes import catalogue

SHAPES = catalogue(c.sections)
RAILS = ('Cross W girder','Cross E girder')
RIM = ('E.top','W.top','CT.top','R-W4')
ROOF = RIM+RAILS
COMMON = {'BE':'W12X16', 'R-W1':'W12X19'}
FIVE = dict.fromkeys(ROOF[1:],'W8X18')
SCHEDULE=json.loads((ROOT/'viz/20261211.07-accepted-frame/geometry.json').read_text())['sections']
POSTS=tuple(n for n,v in SCHEDULE.items() if v=='HSS5X5X1/4')
assert len(POSTS)==15
for b,t in ((5,3/16),(4,1/4),(5,1/4)):
    section=c.sections.hss_square(b,t)
    SHAPES[section.name]=section
THIN=dict.fromkeys(POSTS,'HSS5X5X3/16')
SELECT={n:s for n,s in THIN.items() if n not in ('N2','E.clerestory','E.W3')}
THREE=dict.fromkeys(RIM[1:],'W8X18')
CHANGES = {'base': {}, 'east': {'BE':'W12X16'}, 'south': {'R-W1':'W12X16'},
           'both': {'BE':'W12X16','R-W1':'W12X16'}, 'common':COMMON,
           'all21':dict.fromkeys(ROOF,'W8X21'),'all18':dict.fromkeys(ROOF,'W8X18'),
           'cross18':dict.fromkeys(RAILS,'W8X18'),'cross15':dict.fromkeys(RAILS,'W8X15'),
           'five18':FIVE,'five15':dict.fromkeys(ROOF[1:],'W8X15'),
           'package':{**COMMON,**FIVE}, 'three18':THREE,
           'thin':THIN, 'select':SELECT, 'four':dict.fromkeys(POSTS,'HSS4X4X1/4'),
           'head':{},'upper':{},'split':{},'double':{},
           'fixedRails':{**SELECT,**THREE},
           'lean':{**SELECT,**FIVE},'integrated':{**SELECT,**FIVE,**COMMON}}

PINS={'upper':('foot',),'split':('lower','foot'),'head':('roof',),'double':('foot','roof')}
ENDS={'lower':('N2#0',6,'@211.5,268'),'foot':('N2#1',0,'@211.5,268'),
      'roof':('N2#3',6,'Fascia at 211.5,268 underside')}


def run(folder, option, state, deck, mode, openscad):
    original = c.layout
    modify = c.modify
    def build(cap, mode):
        f = original(cap, mode)
        for name,shape in CHANGES[option].items():
            assert f.section_of[name].name == SCHEDULE[name]
            f.section_of[name] = SHAPES[shape]
        return f

    def release(b,mode):
        modify(b,mode)
        # A member/node pin would release BOTH adjacent N2 segments at the
        # loft. Set the exact faces so B-N and the lower post can stay rigid.
        for tag in PINS.get(option,()):
            key,i,node=ENDS[tag]
            e=b.model.members[key]
            assert not any(e.Releases)
            assert (e.i_node if i==0 else e.j_node).name==node
            if i: b.model.def_releases(key,Ryj=True,Rzj=True)
            else: b.model.def_releases(key,Ryi=True,Rzi=True)

    def record(state, deck, mode, b, result, f):
        from checks import recovery
        result.update(recovery(b,f))
        result.update(audit=b.model.study.audit,variant=option)
        if option in PINS:
            result['n2_ends']={}
            for tag,(key,i,node) in ENDS.items():
                parts=list(b.model.members[key].sub_members.values())
                end=parts[-1] if i else parts[0]
                pinned=tag in PINS[option]
                assert list(end.Releases[i:i+6])==[False]*4+[pinned]*2
                actions={case:end.f(case)[i:i+6,0].tolist() for case in b.model.load_combos if case.startswith('C')}
                if pinned: assert max(abs(t) for a in actions.values() for t in a[4:])<.05
                result['n2_ends'][tag]=actions
        spans = {}
        for name, start, end, along_y in [('BE',2.5,268.,True),('R-W1',-34.,211.5,False),
                                            ('B-1A',3.75,247.5,False),('B-2',3.75,247.5,False)]:
            # Reuse the coordinated study's sampling, aligned to the long span
            # between actual supports. BWI uses the north-south local axis.
            key = 'BWI' if along_y else name
            for k in b.index[name]:
                el=b.model.members[k]
                assert abs(el.T()[1,1]-1)<1e-6, (name,el.T()[1,:3])
            for case in ('S2 D+L','S6 L+H'):
                with patch.dict(b.index,{key:b.index[name]}), patch.object(c.old,'SERVICE',case):
                    sample=c.old.sample(b,key,start,end)
                    if case=='S6 L+H': sample['limit_in']=(end-start)/360
                    spans.setdefault(name,{})[case] = sample
        result['checks']=spans
        path=folder/f'{option}-{state}-{deck}-{mode}.json'
        path.write_text(json.dumps(result,default=float,allow_nan=False)+'\n')
        print(path, result['members']['BE']['dcr'],result['members']['R-W1']['dcr'],flush=True)

    with patch.object(c,'layout',build),patch.object(c,'modify',release),patch.object(c,'save',record):
        c.run(state,deck,mode,openscad)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('option',choices=CHANGES)
    p.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    p.add_argument('--cases',nargs='+',default=['stowed-5-review','deployed-20-review','stowed-20-review','deployed-5-review'])
    args=p.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    for tag in args.cases:
        run(args.folder,args.option,*tag.split('-'),args.openscad)
