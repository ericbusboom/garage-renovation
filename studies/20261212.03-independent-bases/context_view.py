"""Display flat planning marks with normal depth testing in the accepted assembly."""
from base64 import b64encode
import json
import math
import re
import struct
import subprocess


def tile(points,z,color,kind):
    # Close each thin graphic so the section stencil cancels below the cut.
    verts = [round(2540*v) for height in (z-.03,z) for x,y in points for v in [x,y,height]]
    idx = [0,2,1,0,3,2,4,5,6,4,6,7]
    for i in range(4):
        j = (i+1)%4
        idx.extend([i,j,j+4,i,j+4,i+4])
    return dict(category=kind,color=color,opacity=1,
                p=b64encode(struct.pack('<24i',*verts)).decode(),
                i=b64encode(struct.pack('<36H',*idx)).decode(),w=2)


def render(data,source,out):
    html = (source/'garage-3d.html').read_text()
    head,rest = html.split('const VIEW=',1)
    view,rest = rest.split('; const MESHES=',1)
    raw,tail = rest.split(';</script>',1)
    v,m = json.loads(view),json.loads(raw)
    accepted = '../'+source.name+'/'
    v.update(title='Independent bases',sub='Foundation study · 12 fixed posts',
             dims='Flat plan marks only. Red protects the old wall lines plus 24 in. Orange routes must span clear of old concrete.',
             models=[dict(label='Accepted model',href=accepted+'garage-3d.html')],
             initialPreset='frame',initialColor='white')
    scheme = data['options']['repeat']
    for k,(a,b,c,d) in scheme['boxes'].items():
        inside = k.startswith('I')
        m['New bearing area '+k+' · plan only'] = tile([(a,b),(c,b),(c,d),(a,d)],.04,
                '#16886d' if inside else '#4389ba','inside' if inside else 'outside')
    w,l,_,_ = data['dimensions']
    west,south,east,north = data['wall']
    for name,(a,b,c,d) in zip(['south','north','west','east'],[
            [-24,-24,w+24,south+24],[-24,l-north-24,w+24,l+24],
            [-24,south+24,west+24,l-north-24],[w-east-24,south+24,w+24,l-north-24]]):
        m['Old '+name+' wall reserve · hypothetical'] = tile([(a,b),(c,b),(c,d),(a,d)],.04,'#e0a299','reserve')
    for (a,b),((x,y),(u,t)) in zip(scheme['paths'],scheme['lines']):
        length = math.hypot(u-x,t-y)
        if length<.5:
            continue
        dx,dy = 1.8*(y-t)/length,1.8*(u-x)/length
        m['Transfer route '+a+' to '+b+' · location only'] = tile(
            [(x-dx,y-dy),(u-dx,t-dy),(u+dx,t+dy),(x+dx,y+dy)],.12,'#d7730d','transfer')
    assert len(m)>len(json.loads(raw))+14
    head = head.replace('Garage · Accepted W12 frame','Garage · Independent foundations study')
    head = head.replace('href="footings.html">Footings and post loads ↗','href="index.html">Compare foundation layouts ↗')
    head = head.replace('data-inspect="corner"', 'data-inspect="bases">Base plan</button><button class="btn" data-inspect="westSpan">West bridge</button><button class="btn" data-inspect="entrySpan">Door bases</button><button class="btn" data-inspect="corner"')
    tail = tail.replace('footings.html#',accepted+'footings.html#')
    tail = tail.replace('const GROUPS = [',"""const GROUPS = [
    {id:'ground',name:'Foundation study',items:[
      {id:'inside',label:'Interior cuts',note:'New bearing through slab'},
      {id:'outside',label:'Exterior bearing'},
      {id:'reserve',label:'Old wall reserve'},
      {id:'transfer',label:'Transfer routes',note:'Elevation unresolved'},
    ]},""")
    tail = tail.replace('...VIEW.baseCameras,',"""...VIEW.baseCameras,
      bases: [92,112,5,985,-.18,-.55,1.55,'Three green areas inside the floor. Blue areas outside. These are plan reservations, with no excavation depth assigned.'],
      westSpan: [4,185,12,335,-.32,-.94,1.2,'B-2 at J097 · The proposed west transfer must bridge the entire red band. Check wall and window fit.'],
      entrySpan: [174,-5,5,400,.12,-.88,1.6,'Keep both jambs and the shed corner independent. Orange lines cross above the protected area in concept only.'],""")
    tail = tail.replace('    const [x,y,z,r,a,b,c,label]=views[key];',"""    if (['bases','westSpan','entrySpan'].includes(key)) {
      cutAxis='z'; cutFlip=false; cutPos=914; $('cut').value='z';
      applyCut();
    }
    const [x,y,z,r,a,b,c,label]=views[key];""")
    tail = tail.replace("    if (Object.hasOwn(VIEW.baseCameras,tag))", """    if (!tag || ['bases','westSpan','entrySpan'].includes(tag)) inspect(tag || 'bases');
    else if (Object.hasOwn(VIEW.baseCameras,tag))""")
    tail = tail.replace("Accepted assembly · Click a part for its check.", "Foundation study · Click a post for its load case.")
    tail = tail.replace('Accepted frame · Choose a joint or click a member','Foundation study · Entire accepted frame')
    assert 'inspect(tag ||' in tail and 'id:\'ground\'' in tail and 'Base plan' in head
    def pack(x):
        return json.dumps(x,separators=(',',':'),allow_nan=False).replace('</','<\\/')
    page = head+'const VIEW='+pack(v)+'; const MESHES='+pack(m)+';</script>'+tail
    subprocess.run(['node','--check'],input='\n'.join(re.findall('<script>(.*?)</script>',page,re.S)),text=True,check=True)
    (out/'garage-3d.html').write_text(page)
