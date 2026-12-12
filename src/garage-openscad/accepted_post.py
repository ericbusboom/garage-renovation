"""Freeze the selected B-2 geometry without the alternate B-1A pocket or study selector."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT/'viz/20261211.03-b2-post'
OUT = ROOT/'viz/20261211.04-accepted-b2-post'


def build():
    g = json.loads((OLD/'geometry.json').read_text())
    assert g['west_post']['station'] == 'J097'
    assert g['members']['West wall post']['end'] == [3.75, 185, 106.5]
    assert g['links'][-1][1] == '@3.75,185'
    g['status'] = 'Accepted B-2 post location. Trial section, crossing details and embedded base remain open.'
    g['selection'] = dict(date='2026-12-11', station='J097', scope='One west wall post at B-2')
    page = (OLD/'garage-3d.html').read_text()
    a = page.index('const VIEW=')+len('const VIEW=')
    b = page.index('; const MESHES=', a)
    view = json.loads(page[a:b])
    for key in ('alternate', 'alternateAxis'):
        del view[key]
    view.update(title='Accepted garage', sub='West wall post at B-2 · J097',
                models=[dict(label='Accepted model', href='garage-3d.html', current=True)],
                dims='Post location selected. The 4 in square tube is provisional. Concrete embedment is schematic.')
    page = page[:a]+json.dumps(view).replace('</','<\\/')+page[b:]
    page = page[:page.index('// Reuse the earlier study')] + page[page.index('  resize(); applyTheme();'):]
    page = page[:page.index('<section aria-label="Compare one post')] + '<section aria-label="Post at B-2">\n  ' + page[page.index('<svg style="display:block;width:100%;max-width:340px;'):]
    page = page.replace('<title>West wall post · Garage study</title>', '<title>Accepted garage · West wall post at B-2</title>')
    page = page.replace('    <button class="btn" id="jamb-view">Window edge</button>\n','')
    page = page.replace('aria-live="polite"></div>','aria-live="polite">The post straddles the wall end, 1 in from the north window opening.</div>',1)
    assert all(key not in page for key in ('chooseEnd(', 'alternateAxis', 'id="at-b1a"', 'id="jamb-view"'))
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/'garage-3d.html').write_text(page)
    (OUT/'geometry.json').write_text(json.dumps(g, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    build()
