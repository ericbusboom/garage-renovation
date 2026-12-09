"""Check isolated corner stiffness before crediting the completed infill."""
import argparse
from math import hypot
from pathlib import Path
from types import SimpleNamespace
import warnings

from Pynite import FEModel3D
from scipy.sparse.linalg import MatrixRankWarning

import run as study

POSTS = dict(SE=study.SHED, NW=study.NW, NE=study.NE)
BRACES = dict(SE={'BR-S-1', 'BR-S-2', 'Shed east diagonal'},
              NW={'BR-N-1', 'BR-N-2', 'BR-W-2', 'W.rear.brace'},
              NE={'NE lower north diagonal', 'NE upper east diagonal'})


def isolated(full, index, frame, region):
    model = FEModel3D()
    ids = []
    for name, parts in index.items():
        for part in parts:
            m = full.members[part]
            a, b = m.i_node, m.j_node
            if name in POSTS[region] | BRACES[region] or study.panel_regions(frame, name, a.name, b.name) == region:
                ids.append(part)
    for part in ids:
        source = full.members[part]
        for node in (source.i_node, source.j_node):
            if node.name not in model.nodes:
                model.add_node(node.name, node.X, node.Y, node.Z)
                if node.name in frame.supports:
                    model.def_support(node.name, True, True, True, False, False, False)
        mat, section = source.material, source.section
        if mat.name not in model.materials:
            model.add_material(mat.name, mat.E, mat.G, mat.nu, mat.rho)
        if section.name not in model.sections:
            model.add_section(section.name, section.A, section.Iy, section.Iz, section.J)
        model.add_member(part, source.i_node.name, source.j_node.name, mat.name, section.name)
        model.def_releases(part, *source.Releases)
    return model


def load_test(model, region):
    tips = [n for n in model.nodes.values() if abs(n.Y-112.5) < .01] if region == 'SE' else [
            n for n in model.nodes.values() if n.Y > 232]
    x, z = (sum(getattr(n,k) for n in tips)/len(tips) for k in ('X','Z'))
    radius = sum((n.X-x)**2+(n.Z-z)**2 for n in tips)
    for n in tips:
        model.add_node_load(n.name,'FX',1000/len(tips),case='East')
        model.add_node_load(n.name,'FZ',-1000/len(tips),case='North')
        model.add_node_load(n.name,'FX',12000*(n.Z-z)/radius,case='Twist')
        model.add_node_load(n.name,'FZ',-12000*(n.X-x)/radius,case='Twist')
    for c in ('East','North','Twist'):
        model.add_load_combo(c,{c:1.})
    with warnings.catch_warnings():
        warnings.simplefilter('error',MatrixRankWarning)
        model.analyze_linear(check_stability=True, check_statics=False)
    return {c: round(max(hypot(n.DX[c],n.DZ[c]) for n in tips),4) for c in ('East','North','Twist')}


def compare(openscad):
    table = {}
    for name in ('01-three-corners','03-braced-shed','05-ne-braced','06-nw-braced'):
        spec=study.specs()[name]
        cap, _, _ = study.make_frame(openscad,spec)
        model,index=study.roof.frame.build(cap.frame,omit=cap.removed)
        cap.add_to(model,spec['deck']*1000)
        study.configure(SimpleNamespace(model=model,index=index),cap,spec)
        table[name]={}
        for region in ('SE','NW','NE'):
            m=isolated(model,index,cap.frame,region)
            try:
                audit=study.stiffness_audit(m)
                if audit['scaled_low_mode'] < 1e-10:
                    result=dict(solved=False, mode=audit['dominant_near_zero_mode'])
                else:
                    result=dict(solved=True, displacements_in=load_test(m,region))
            except (ValueError, MatrixRankWarning) as exc:
                result=dict(solved=False,message=str(exc))
            table[name][region]=result
    return table


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args=p.parse_args()
    study.write_json(args.output,compare(args.openscad))
