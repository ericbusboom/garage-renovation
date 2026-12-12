"""One check record per work point, including offsets, shells and analytical splits."""
from collections import defaultdict
from handoff import OUT,csvfile


def generate(g,ref):
    by_node=defaultdict(list)
    for e in ref['ends']:
        by_node[e['node']].append(e)
    notes=[]
    tie_nodes={node for s in g['springs'].values() for node in (s['start'],s['end'])}
    quads={node for verts in g['quads'].values() for node in verts}
    for node,n in sorted(g['nodes'].items()):
        ends=by_node[node]
        names=n['members']
        tasks=[]
        if n['support']:
            tasks.append('foundation, anchor group or embedment, soil and tie forces')
        if node in tie_nodes or node in quads:
            tasks.append('panel edge, chord and collector force transfer')
        if any(t['member'] is None or not t['member'] for t in ends):
            tasks.append('justify offset length and stiffness')
        if any('joist' in m for m in names):
            tasks.append('joist end seat, blocking, fasteners and vertical eccentricity')
        if 'BWI' in names or 'West wall post' in names:
            tasks.append('continuous BWI, shear transfer, web and flange limits')
        if node in ('@3.75,185','West post.bearing'):
            tasks.append('positive roll restraint and post cap moment path')
        if any(m.startswith(('BR-','W.rear','East shed')) for m in names) and (len(names)>1 or n['support']):
            tasks.append('brace / gusset, reversal, net section and rotation')
        if any(m.startswith(('Hip ','Cross ','Cap ','Lower ridge','Center ridge','west end','east end')) for m in names):
            tasks.append('roof supplier connection and reaction reconciliation')
        if any(m.startswith(('RS @','LT.','CT.','E.slope','W.slope')) for m in names):
            tasks.append('roof shoe or truss interface and lateral support')
        if 'crane' in node or any('girder' in m for m in names):
            tasks.append('runway torsion, guide forces and lifting service')
        if len(names)>1 and not any('joist' in m for m in names):
            tasks.append('check connected faces, local transfer and modeled restraint')
        if not tasks:
            tasks.append('check continuity at analytical split' if len(ends)>1 else 'check termination')
        released=[t['element']+'.'+t['side'] for t in ends if all(t['released'][4:])]
        twist=[t['element']+'.'+t['side'] for t in ends if t['released'][3]]
        notes.append([node,n['x'],n['y'],n['z'],' | '.join(names),' | '.join(released),' | '.join(twist),
                      ' | '.join(tasks)])
    assert len(notes)==len(g['nodes'])
    csvfile(OUT/'stations.csv','node east_in north_in elevation_in connected_members bending_released torsion_released open_verification',notes)
