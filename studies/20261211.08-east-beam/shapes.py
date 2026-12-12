"""Read only US customary properties from the project's saved AISC shapes database."""
import zipfile, xml.etree.ElementTree as ET
from pathlib import Path
def shapes(book):
    with zipfile.ZipFile(book) as z:
        strings=[''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        with z.open('xl/worksheets/sheet2.xml') as source:
            for _,r in ET.iterparse(source,events=['end']):
                if not r.tag.endswith('}row'): continue
                row={}
                for v in r:
                    if 'r' not in v.attrib: continue
                    col=v.attrib['r'].rstrip('0123456789')
                    s=v.findtext('{*}v')
                    row[col]=strings[int(s)] if v.get('t')=='s' else s
                yield row
                r.clear()

def catalogue(sections):
    book=Path(__file__).resolve().parents[1]/'20260908.03-structural-analysis-v3/sources/aisc-v16.xlsx'
    rows=shapes(book)
    labels=next(rows)
    props='W A d bf tw tf Ix Iy Zx Zy Sx Sy J rx ry'.split()
    columns=[next(k for k,v in labels.items() if v==label) for label in props]
    wanted={'W8X24','W8X21','W8X18','W8X15','W8X13','W12X16','W14X22','W12X19'}
    values={}
    for row in rows:
        name=row.get('B')
        if name not in wanted: continue
        data={key:float(row[col]) for key,col in zip(props,columns)}
        data['wt']=data.pop('W')
        values[name]=sections.wide_flange(name,**data)
        if len(values)==len(wanted):break
    assert set(values)==wanted
    for key in ('W8X24','W12X16','W14X22'):
        assert values[key]==sections.get(key),key
    return values
