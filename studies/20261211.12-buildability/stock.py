"""Nominal stock experiments. Assumed lengths, never vendor quotes."""
from trial import *
from functools import lru_cache
from math import ceil
from collections import defaultdict
def pack(group,sizes):
    # Keep the shortest total purchase, then fewest pieces of stock.
    keys=sorted(group,key=lambda k:-group[k])
    ns=len(keys)
    @lru_cache(None)
    def cut(mask):
        if not mask:return 0,0,()
        first=mask&-mask
        subset=mask-first
        best=None
        while True:
            take=first|subset
            need=1.+sum(group[keys[i]]+.125 for i in range(ns) if take>>i&1)
            length=next((s for s in sizes if s*12>=need),None)
            if length:
                cost,n,prior=cut(mask-take)
                score=cost+length,n+1,((length,take),)+prior
                if best is None or score<best:best=score
            if not subset:break
            subset=(subset-1)&(mask-first)
        return best
    total,_,pieces=cut(2**ns-1)
    bars=[]
    for length,mask in pieces:
        cuts={keys[i]:group[keys[i]] for i in range(ns) if mask>>i&1}
        remain=length*12-1.-sum(q+.125 for q in cuts.values())
        assert remain>=0
        bars.append(dict(ft=length,cuts=cuts,spare=round(remain,3)))
    return total,bars

def study(objects,rim):
    def extent(k,axis):
        b=objects[k].bounding_box()
        return round(b[3+axis]-b[axis],3)
    parts={k:extent(k,2) for k in POSTS}
    floor=sorted(round(v.bounding_box()[3]-v.bounding_box()[0],3) for v in objects['B-2'].decompose())
    assert len(floor)==2
    beams={U:extent(U,1),RW:extent(RW,0),'B-2 west':floor[0],'B-2 east':floor[1]}
    roof={k:extent(k,1 if k in ('E.top','W.top') else 0) for k in RIM}
    out={}
    for k,x in [(W,beams),(rim,roof)]:
        out[k]=pack(x,(20,24,30,40))[1]
    for sizes in ((20,),(20,24),(20,24,30,40)):
        runs={}
        for option in ('equal','repeat'):
            groups=defaultdict(dict)
            for k,x in parts.items():
                groups[TRIALS[option].overrides().get(k,HEAVY)][k]=x
            total=0.
            plans={}
            for section,group in groups.items():
                ft,bars=pack(group,sizes)
                total+=ft*SHAPES[section].weight
                plans[section]=bars
            runs[option]=dict(lb=round(total,2),plan=plans)
        out['-'.join(map(str,sizes))]=runs
    return out
