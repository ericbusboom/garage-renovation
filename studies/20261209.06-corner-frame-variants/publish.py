"""Build the corner-frame study viewers, inventory and figures from saved solves."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from html import escape
from itertools import groupby
import json
from math import dist
from pathlib import Path
import argparse
import shutil

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

import run as trial

RELEASE = trial.ROOT / 'viz' / trial.HERE.name
COLORS = dict(SE='#ae432e', NW='#795885', NE='#39778f', field='#687180')
CORNERS = dict(SE=trial.SHED, NW=trial.NW, NE=trial.NE)


def part_roles(frame, spec, reference):
    roles = defaultdict(set)
    for m, i, j in frame.segments:
        roles[m].add(trial.panel_regions(frame, m, i, j))
    classes = {}
    for m in frame.members:
        if frame.group(m) == 'Bracing' or m.endswith('diagonal') or m.startswith('Loft collector'):
            classes[m] = 'braced'
        elif (not reference and (any(m in posts for posts in CORNERS.values())
              or any(r != 'field' and trial.rigid_joint(spec, r, m, set().union(*CORNERS.values()))
                     for r in roles[m]))):
            region = next((r for r, posts in CORNERS.items() if m in posts), None)
            is_moment = region is None or trial.rigid_joint(spec, region, m, CORNERS[region])
            classes[m] = 'moment' if is_moment else 'simple'
        else:
            classes[m] = trial.roof.cad.moment_frames.classify(frame, m) if reference else 'simple'
    return classes


def split_rail_meshes(frame, cuts, spec, results):
    rows, info, overridden_results = [], {}, {}
    hidden = set()
    if not spec['splice']:
        return rows, info, hidden, overridden_results
    rails = defaultdict(list)
    for m, i, j in frame.segments:
        if m in trial.CUT_RAILS:
            rails[m].append((i,j))
    raw = {r[0]: r for r in trial.roof.cad.frame_data(frame,cuts)}
    for m, pieces in rails.items():
        order = trial.roof.frame._ordered(frame,pieces)
        spans = [(r,list(p)) for r,p in groupby(order,lambda ends: trial.panel_regions(frame,m,*ends))]
        if len(spans) < 2:
            continue
        hidden.add(m)
        for region, span in spans:
            name = f'{m} {region if region != "field" else "infill"}'
            a, b = span[0][0], span[-1][1]
            moment = region != 'field' and trial.rigid_joint(spec,region,m,CORNERS[region])
            rows.append([name,frame.xyz(a),frame.xyz(b),*raw[m][3:]])
            # Capacity data is for the parent solver run including all its elements.
            info[name] = dict(section=f'{frame.section_of[m].name} · {m} demand envelope',
                              classification='moment' if moment else 'simple',
                              color=trial.roof.cad.solid_view.BEAM_WHITE)
            if m in results:
                overridden_results[name]=results[m]
    return rows, info, hidden, overridden_results


def render_view(job):
    name, spec, openscad, source, out = job
    cap, layout, doors = trial.make_frame(openscad, spec)
    f = cap.frame
    cad = trial.roof.cad
    rows, roof_parts = trial.roof.display_frame(cap)
    summary = json.loads((source / f'{name}-linear-summary.json').read_text())
    results_path = source / f'{name}-linear.json'
    results = json.loads(results_path.read_text())['members'] if summary['solved'] else {}
    classes = part_roles(f, spec, name == '00-reference')
    split_rows, split_info, replaced, split_results = split_rail_meshes(f, cap.cuts, spec, results)
    hidden = cap.removed | replaced
    reference = json.loads((source / '00-reference-linear.json').read_text())['members']
    comparison = [dict(member=n, before=reference[n]['dcr'], after=results[n]['dcr'])
                  for n in ('E.slope', 'BE.upper', 'Cross W bottom chord 01')
                  if name != '00-reference' and n in results]
    audit = summary.get('stiffness_audit', {})
    joints = []
    if name != '00-reference':
        w3 = 'BW continuous through W3'
        if spec['splice']:
            w3 = 'South infill pin; NW knee restrained' if spec['northwest'] == 'moment' else 'Simple field and NW ends'
        for label, node, desc in (
            ('W3 / BW', '@-34,185', w3),
            ('Shed hinge', 'Shed hinge head', 'Shed west beam meets B-S at the new post'),
            ('E-S3 / BE', 'EF@-6', 'Shed east rail joins the east infill'),
            ('N2 / E-N2', '@211.5,268', 'Lower northeast return'),
            ('Upper NE return', '@211.5,185', 'E.W3 bears at loft level'),
        ):
            joints.append(dict(label=label, point=[v * 25.4 for v in f.xyz(node)],
                               release=desc, direction=[.8, 1., .65]))
    dest = out / name
    dest.mkdir(exist_ok=True, parents=True)
    model = dest / 'garage.scad'
    cad.write_scad(model, f, cap.cuts, added_frame=rows+split_rows, hidden_frame=hidden,
                   north_door=trial.north_doors.wall_dimensions(doors), southeast=layout)
    status = 'First-order structural screen' if summary['solved'] else 'First-order stiffness did not verify'
    cad.export_models(openscad, model, dest, f, cap.cuts, results={**results,**split_results},
                      added_info={**roof_parts,**split_info}, classes=classes, hidden_frame=hidden,
                      south_entry=layout['door'],
                      view_details=dict(sub=f"{spec['title']} · {status}", models=[],
                                        initialPreset='frame', initialColor='connection', joints=joints,
                                        comparison=comparison))
    page = dest / 'garage-3d.html'
    # The template has no model navigation outside accepted releases.
    html = page.read_text().replace('<th scope="col">Accepted</th>', '<th scope="col">Reference</th>', 1)
    link = '<p style="padding:0 16px"><a href="../index.html">Compare corner-frame variants</a></p>'
    page.write_text(html.replace('</aside>', link + '</aside>', 1))
    return name, page, len(audit.get('released_ends', []))


def inventory(openscad, path):
    cap, _, _ = trial.make_frame(openscad, trial.BASE)
    f = cap.frame
    groups = defaultdict(list)
    for m, spec in f.members.items():
        if m in cap.removed:
            continue
        segments = [(i, j) for key, i, j in f.segments if key == m]
        ordered = trial.roof.frame._ordered(f, segments)
        start, end = ordered[0][0], ordered[-1][1]
        groups[spec['group']].append((m, f.section_of[m].name, f.xyz(start), f.xyz(end), f.member_length(m)))
    for name, bar in cap.bars.items():
        groups['Decked cap'].append((name, cap.section(name)[0], bar.start, bar.end, dist(bar.start, bar.end)))
    lines = ['# Revised-layout structural inventory', '',
             'Model coordinates are in inches with X east, Y north and Z up. Sections include the existing project\'s trial sizes. The 5 in. shed hinge envelope is screened as HSS5×5×¼ and the added west rail as W12×16. The roof uses the decked-cap screen geometry for comparison.', '',
             '| Group | Members |', '|---|---:|']
    lines += [f'| {group} | {len(parts)} |' for group, parts in sorted(groups.items())]
    lines += ['', '## Supports', '', '| Node | Coordinates in. | Trial restraint |', '|---|---|---|']
    xyz = lambda p: ', '.join(f'{v:.2f}' for v in p)
    for n in sorted(f.supports):
        support = 'Vertical bearing' if f.nodes[n].get('bearing') else 'Three translations restrained; rotation free'
        lines.append(f'| `{n}` | {xyz(f.xyz(n))} | {support} |')
    for group, parts in sorted(groups.items()):
        lines += ['', f'## {group}', '', '| Member | Section | From | To | Axis length in. |', '|---|---|---|---|---:|']
        for m, sec, a, b, length in sorted(parts):
            lines.append(f'| `{m}` | {sec} | {xyz(a)} | {xyz(b)} | {length:.2f} |')
    path.write_text('\n'.join(lines)+'\n')


def corner_figure(openscad, path):
    spec = trial.specs()['01-three-corners']
    cap, _, _ = trial.make_frame(openscad, spec)
    f = cap.frame
    rail_segments = [(m, f.xyz(i), f.xyz(j)) for m,i,j in f.segments if f.group(m) in {'Beams','Truss','Roof'}
                     and m not in cap.removed and 'LT.' not in m]
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 5.3), layout='constrained')
    fig.suptitle('Three corner subassemblies and the field connections', x=.02, ha='left', fontsize=17, weight='bold')
    ax = axes[0]
    for m, a, b in rail_segments:
        if a[2] == b[2] == 112.5:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=COLORS['field'], alpha=.25, lw=.8)
    for region, (x,y,w,h) in {'SE':(154,-63,93.5,65.5), 'NW':(-34,185,74.35,83),
                               'NE':(211.5,185,36,83)}.items():
        ax.add_patch(Rectangle((x,y),w,h,facecolor=COLORS[region],alpha=.13,edgecolor='none'))
    for m, i, j in f.segments:
        a,b = f.xyz(i),f.xyz(j)
        region = trial.panel_regions(f,m,i,j)
        if region != 'field' and (a[2] == b[2] == 112.5 or m == 'E.top'):
            ax.plot([a[0],b[0]],[a[1],b[1]],color=COLORS[region],lw=2.5,
                    ls='--' if m=='E.top' else '-')
    for label, node, offset in (('W3', 'W3.base', (-3,-17)), ('W4', 'W4.base', (-7,8)),
             ('N1', 'N1.base', (0,8)), ('N2', 'N2.base', (-12,8)), ('E-N2', 'EF@268.base', (3,8)),
             ('E.W3 (loft)', '@211.5,185', (-34,-18)), ('S1', 'S1.base', (-12,-18)),
             ('Hinge', 'Shed hinge base', (-23,7)), ('E-S2', 'EF@-63.base', (-11,-18)),
             ('E-S3', 'EF@-6.base', (-5,7))):
        x,y,_=f.xyz(node)
        ax.scatter(x,y,c='#1f2028',s=10,zorder=10)
        ax.annotate(label,(x,y),xytext=offset,textcoords='offset points',fontsize=8)
    ax.scatter(-34,185,s=75,facecolor='none',edgecolor='#111111',linewidth=1.4,zorder=9)
    ax.text(-22,142,'BW field span\npins at W3',fontsize=8,va='center')
    ax.set(xlim=(-56,275),ylim=(-94,300),xlabel='X east (in.)',ylabel='Y north (in.)',title='Plan at loft level')
    ax.set_aspect('equal')

    def elevation(ax, axis, bounds, names, openings, title):
        for section in openings:
            x,z,w,h=section
            ax.add_patch(Rectangle((x,z),w,h,facecolor='#f1e5c3',edgecolor='#a8956e',lw=.8,alpha=.75))
        for n in names:
            group,color=names[n]
            for m,i,j in f.segments:
                if n!=m:
                    continue
                a,b=f.xyz(i),f.xyz(j)
                if not bounds(a,b):
                    continue
                ax.plot([a[axis],b[axis]],[a[2],b[2]],color=COLORS[color],lw=2 if group!='brace' else 1.5,
                        ls='--' if group=='brace' else '-')
        ax.set(xlabel=('X east (in.)' if axis==0 else 'Y north (in.)'),ylabel='Z up (in.)',title=title)
        ax.set_aspect('equal')
    elevation(axes[1],0,lambda a,b: a[1] == b[1] == 268,
              {m:('brace' if m in {'BR-N-1','BR-N-2','BR-NU-1','NE lower north diagonal'} else 'frame', c)
               for m,c in [('W4','NW'),('N1','NW'),('N2','NE'),('N-M','field'),('E-N2','NE'),('B-N','field'),('R-W4','field'),
                           ('BR-N-1','NW'),('BR-N-2','NW'),('BR-NU-1','field'),('NE lower north diagonal','NE')]},
              [(42.85,0,83.0125,106.5),(125.9875,0,83.0125,106.5),(42.85,119.25,83.0125,106.5)],
              'North wall · aligned doors')
    elevation(axes[2],1,lambda a,b: a[0] == b[0] == 211.5 and min(a[1],b[1])>=185,
              {m:('brace' if 'diagonal' in m else 'frame','NE') for m in ('E.W3','N2','E.top','BE.upper','NE upper east diagonal')},
              [], 'Northeast upper return')
    axes[2].set(xlim=(171,281),ylim=(-8,250))
    axes[2].annotate('Brace crosses BE.upper\n(connection detail open)',(216.2,159.2),xytext=(174,96),
                     arrowprops={'arrowstyle':'->','color':'#3b4148'},fontsize=8)
    for ax in axes:
        ax.grid(alpha=.2)
        ax.title.set_fontweight('bold')
    fig.legend([Line2D([],[],color=COLORS[k],lw=2.5) for k in ('SE','NW','NE','field')],
               ['SE shed','NW return','NE return','Field framing'],loc='outside lower center',ncol=4,frameon=False)
    fig.savefig(path,dpi=155,facecolor='white')
    plt.close(fig)


def results_figure(comparison, path):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.3), layout='constrained')
    rows = [(n[:2],r['linear'],r['pdelta']) for n,r in comparison.items()]
    y=np.arange(len(rows))
    fig.suptitle('Corner-frame comparison · same revised geometry and load basis',fontsize=16,x=.02,ha='left',weight='bold')
    for ax in axes:
        ax.set_yticks(y,[n for n,_,_ in rows]); ax.invert_yaxis(); ax.grid(axis='x',alpha=.24)
        ax.set_ylabel('Variant (00 is reference)')
    for label, key, color, shift in [('Loft','loft_drift_in','#39778f',-.14),('Roof high points','roof_drift_in','#ae432e',.14)]:
        xx=[d.get(key,0) or 0 for _,d,_ in rows]
        axes[0].barh(y+shift,xx,.25,label=label,color=color)
    axes[0].set_xlabel('Peak first-order wind displacement (in.)')
    axes[0].legend(frameon=False)
    for label,key,color in [('Retained frame','retained_ratio','#39778f'),('Decked roof','roof_ratio','#ae432e')]:
        xx=[d.get(key,np.nan) for _,d,_ in rows]
        axes[1].scatter(xx,y,label=label,color=color)
    axes[1].axvline(1,ls='--',lw=1,color='#555555')
    axes[1].set_xlabel('Demand/capacity ratio · first order')
    axes[1].legend(frameon=False)
    for i,(_,linear,_) in enumerate(rows):
        if not linear['solved']:
            for ax in axes:
                ax.text(.04,i,'Stiffness screen did not verify',transform=ax.get_yaxis_transform(),va='center',fontsize=8)
    fig.savefig(path,dpi=155,facecolor='white'); plt.close(fig)


def output_comparison(source, out):
    comparison = {}
    for name, spec in trial.specs().items():
        comparison[name] = dict(spec=spec)
        for order in ('linear','pdelta'):
            path = source / f'{name}-{order}-summary.json'
            summary = json.loads(path.read_text())
            if summary['solved']:
                residual = max(v['residual_lb'] for v in summary['force_balance'].values())
                summary['force_balance_screen_pass'] = residual <= 2.0
            comparison[name][order] = summary
    trial.write_json(out / 'comparison.json', comparison)
    return comparison


def html_index(out, comparison):
    e=escape
    def num(data,key,decimals=2):
        if not data['solved']:
            return '—'
        return f'{data[key]:.{decimals}f}' if data['force_balance_screen_pass'] else 'Balance failed'
    trs=[]; details=[]
    for name,case in comparison.items():
        p,q=case['linear'],case['pdelta']; spec=case['spec']
        cols=[num(p,'loft_drift_in',3),num(p,'roof_drift_in',3),num(p,'retained_ratio'),num(p,'roof_ratio'),
              num(q,'roof_ratio'),num(p,'uplift_lb',0)]
        title=f'{name[:2]} · {spec["title"]}'
        trs.append(f'<tr><th scope="row"><a href="{e(name)}/garage-3d.html">{e(title)}</a></th>'+''.join(f'<td>{v}</td>' for v in cols)+'</tr>')
        result = '' if p['solved'] else f'<p>First order: {e(p["message"])}</p>'
        result += '' if q['solved'] else f'<p>Second order: {e(q["message"])}</p>'
        if q['solved'] and not q['force_balance_screen_pass']:
            residual = max(row['residual_lb'] for row in q['force_balance'].values())
            result += f'<p>The second-order solve returned a result but missed force balance by {residual:.0f} lb.</p>'
        details.append(f'<details><summary>{e(title)}</summary><p>{e(spec["idea"])}</p><p>{e(spec["notes"])}</p>{result}</details>')
    css='''body{font:16px/1.55 system-ui,sans-serif;color:#182630;background:#fbfaf7;margin:0}main{max-width:1220px;margin:auto;padding:32px 20px 60px}h1{line-height:1.15}img{display:block;width:100%;background:white;border:1px solid #d8dae0}a{color:#225e76}table{border-collapse:collapse;width:100%;min-width:850px;font-variant-numeric:tabular-nums}th,td{border-bottom:1px solid #d8dae0;text-align:right;padding:8px 12px}th:first-child{text-align:left}thead{background:#ebeeef}.table{overflow-x:auto}details{margin:10px 0;padding:8px 12px;border:1px solid #d8dae0;border-radius:4px}summary{cursor:pointer}'''
    (out/'index.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Garage corner-frame study</title><style>{css}</style><main>
<h1>Garage corner-frame study</h1><p>Three localized frame regions with simple-connected infill. Select any row to open its 3D model.</p>
<img src="frame-layout.png" alt="Plan and elevations showing the shed, northwest return, northeast return, and W3 splice">
<h2>Structural screens</h2><div class="table"><table><thead><tr><th scope="col">Variant</th><th scope="col">Loft wind<br>in.</th><th scope="col">Roof wind<br>in.</th><th scope="col">Frame ratio<br>first order</th><th scope="col">Roof ratio<br>first order</th><th scope="col">Roof ratio<br>P–Delta</th><th scope="col">Peak uplift<br>lb, first order</th></tr></thead><tbody>{''.join(trs)}</tbody></table></div>
<p>Ratios above 1 exceed the study's member screen. These are comparative elastic models. The roof, permanent connections, foundations, and temporary erection restraint require engineering.</p>
<img src="frame-results.png" alt="First-order wind displacements and peak member demand to capacity ratios for all variants">
<h2>Trial assumptions</h2>{''.join(details)}<p><a href="comparison.json">Results and release schedules</a> · <a href="../latest/garage-3d.html">Accepted garage</a></p></main></html>''')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solves',type=Path)
    parser.add_argument('work',type=Path)
    parser.add_argument('--openscad',default=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--skip-viewers',action='store_true',help='Refresh the charts and index only')
    args=parser.parse_args(); args.work.mkdir(parents=True,exist_ok=True)
    if not args.skip_viewers:
        jobs=[(name,spec,args.openscad,args.solves,args.work) for name,spec in trial.specs().items()]
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            for name,page,count in pool.map(render_view,jobs):
                dest=RELEASE/name; dest.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(page,dest/page.name); print(name,count,flush=True)
    inventory(args.openscad, trial.HERE/'inventory.md')
    corner_figure(args.openscad,RELEASE/'frame-layout.png')
    comparison=output_comparison(args.solves,RELEASE)
    results_figure(comparison,RELEASE/'frame-results.png')
    html_index(RELEASE,comparison)


if __name__=='__main__':
    main()
