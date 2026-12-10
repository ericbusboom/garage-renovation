#!/usr/bin/env python3
"""Interactive 36-inch sliding HSS frame on the two accepted W8×24 girders."""

import json
from pathlib import Path
import re
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"viz"/HERE.name
PREVIOUS = "20261209.18-crane-steel-and-docks"
helpers = run_path(str(ROOT/"studies/20261210.01-center-runway-crane/build_view.py"))
Mesh, force_arrow = helpers["Mesh"], helpers["force_arrow"]
SOFFIT=230.32
TOP, BOTTOM = 227.5,223.5
HALF = 1.5


def guide(x,y):
    trolley, frame, keeper = Mesh(),Mesh(),Mesh()
    for lo,hi in ((x-4.35,x-3.6),(x+3.6,x+4.35)):
        trolley.box(lo,y-HALF,228.9,hi,y+HALF,234.2)
    for lo,hi in ((x-3.7,x-1.2),(x+1.2,x+3.7)):
        trolley.cylinder("x",lo,hi,y,SOFFIT+1.85,1.45)
    trolley.box(x-4.32,y-1.15,228.3,x+4.32,y+1.15,229.0)
    frame.box(x-2.8,y-HALF,BOTTOM-.8,x-2.15,y+HALF,228.55)
    frame.box(x-2.8,y-HALF,BOTTOM-.7,x+2.8,y+HALF,BOTTOM-.10)
    keeper.box(x+2.15,y-HALF,BOTTOM-.8,x+2.8,y+HALF,228.55)
    keeper.box(x-2.80,y-HALF,TOP+.11,x+2.80,y+HALF,TOP+.52)
    for yy in (y-.95,y+.95):
        for zz in (BOTTOM-.37, TOP+.34):
            keeper.cylinder("x",x+2.67,x+3.15,yy,zz,.21)
    return trolley,frame,keeper


def wedge(x,y):
    mesh=Mesh()
    p=[(x-1.5,y-2,TOP), (x+1.5,y-2,TOP),
       (x+1.5,y+2,TOP), (x-1.5,y+2,TOP),
       (x-1.5,y-2,TOP+1.20), (x+1.5,y-2,TOP+1.20),
       (x+1.5,y+2,SOFFIT-.08), (x-1.5,y+2,SOFFIT-.08)]
    for indices in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        mesh.face(*(p[i] for i in indices))
    return mesh


def build():
    results=json.loads((OUT/"36-static-first-order.json").read_text())
    d=results["sliding_frame_basis"]
    xw,xe=[v["front"]["x"] for v in d["reactions_on_building"].values()]
    xc=d["x_in"]
    front,rear,tip,tail=(d[v] for v in ("front_y_in","rear_y_in","tip_y_in","tail_y_in"))
    pickup=d["nose_pickup_y_in"]
    travel=d["stroke_in"]
    page=(ROOT/"viz"/PREVIOUS/"garage-3d.html").read_text()
    data=re.search(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>",page)
    quant,config,packed=data.groups()
    quantum,config,packed=float(quant),json.loads(config),json.loads(packed)
    remove={"carriage-trolleys","crossmembers","boom","boom-joints","dock-mounts",
            "dock-tongues","dock-receivers","dock-pins","hoist"}
    meshes={n:v for n,v in packed.items() if v["category"] not in remove}

    def add(name,category,color,mesh):
        meshes[name]=mesh.pack(quantum,category,color)

    for side,x in (("west",xw),("east",xe)):
        leg=Mesh()
        leg.box(x-2,tail,BOTTOM,x+2,tip,TOP)
        add(f"{side.title()} 8 ft HSS4×4×¼ leg","tubes","#c44f31",leg)
        for row,y in (("front",front),("rear",rear)):
            trolley, shoe, keeper=guide(x,y)
            label=f"{side.title()} {row}"
            add(f"{label} parked beam trolley","trolleys","#c89429",trolley)
            add(f"{label} welded-side guide envelope","guide-bodies","#467c88",shoe)
            add(f"{label} bolt-on steel keeper envelope","keepers","#685f87",keeper)
            force=d["reactions_on_building"][f"Cross {side[0].upper()} girder"][row]["force_z_lb"]
            add(f"{label} · {abs(force):,.0f} lb {'up' if force>0 else 'down'}","forces",
                "#8356ab" if force>0 else "#ad392d",force_arrow(x,y,SOFFIT,1 if force>0 else -1))
        add(f"{side.title()} rear brass take-up wedge","wedges","#e2b850",wedge(x,rear-3.7))

    nose,back,hoist=Mesh(),Mesh(),Mesh()
    nose.box(xw,tip-4,BOTTOM,xe,tip,TOP)
    back.box(xw,tail,BOTTOM,xe,tail+4,TOP)
    add("HSS4×4×¼ nose crosshead","tubes","#c44f31",nose)
    add("Optional HSS4×4×¼ rear tie","rear-tie","#965b41",back)
    hoist.box(xc-2.4,pickup-2.1,210.5,xc+2.4,pickup+2.1,BOTTOM)
    hoist.cylinder("z",201.5,210.5,xc,pickup,.22)
    add("Centered nose hoist envelope","nose-hoist","#1f78a1",hoist)
    add("Physical nose · 2,000 lb down","forces","#ad392d",force_arrow(xc,tip,TOP,-1))
    config.update(title="Sliding square-tube crane",
                  sub="Two 8 ft tubes slide through four parked guides · 36 in nose projection",
                  dims="Steel rear capture carries uplift. Brass wedges take up play.",
                  models=[dict(label="Accepted model",href="../20261209.13-upper-north-brace/garage-3d.html"),
                          dict(label="36 and 48 in comparison",href="tube-layout.svg"),
                          dict(label="Center-runway crane",href="../20261210.01-center-runway-crane/garage-3d.html")])
    payload=f"const MESH_Q={quant}; const VIEW={json.dumps(config)}; const MESHES={json.dumps(meshes)};"
    page=page[:data.start()]+payload.replace("</","<\\/")+page[data.end()-len("</script>"):]
    page=page.replace("<title>Crane steel and docking receivers</title>","<title>Sliding square-tube crane</title>")
    page=page.replace("label for=\"carriage\">Carriage","label for=\"carriage\">Tube slide")
    a=page.index('        <label for="hoistPos">')
    b=page.index('    <div class="shortcuts">',a)
    page=page[:a]+'''    </div>
    <label class="check">
      <input type="checkbox" id="parked" checked> Show rear wedges and 2,000 lb case
    </label>
'''+page[b:]
    page=page.replace('id="carriage" min="0" max="52.0" value="52.0"',
                      f'id="carriage" min="0" max="{travel:g}" value="{travel:g}"')
    a=page.index("      {id: 'carriage-trolleys',")
    b=page.index("    ]},",a)
    page=page[:a]+"""      {id: 'trolleys', label: 'Four parked beam trolleys'},
      {id: 'guide-bodies', label: 'Welded-side guide bodies', move: -.12},
      {id: 'keepers', label: 'Bolt-on steel keepers', move: -.18},
      {id: 'wedges', label: 'Rear take-up wedges', move: -.23},
      {id: 'tubes', label: '8 ft sliding legs and front crosshead', move: -.32},
      {id: 'rear-tie', label: 'Optional rear tie', move: -.32, mode: 'off'},
      {id: 'nose-hoist', label: 'Centered nose hoist', move: -.45},
      {id: 'forces', label: '2,000 lb static nose and guide loads'},
      {id: 'kingposts', label: 'Continuous roof kingposts', move: .05},
"""+page[b:]
    page=page.replace("const dockedComponent = it.id === 'dock-receivers' || it.id === 'dock-pins';",
                      "const parkedOnly = it.id === 'wedges' || it.id === 'forces';")
    page=page.replace("!dockedComponent || $('dockEngaged').checked","!parkedOnly || $('parked').checked")
    a=page.index("  const moving = new Set")
    b=page.index("  $('explode').addEventListener",a)
    page=page[:a]+f"""  const moving = new Set(['tubes', 'rear-tie', 'nose-hoist']);
  function moveTubes() {{
    const travel = +$('carriage').value;
    const extended = travel === {travel:g};
    $('parked').disabled = !extended;
    if (!extended) $('parked').checked = false;
    $('carriageVal').value = travel === 0 ? 'Stowed' : extended ? 'Deployed' : travel + ' in';
    for (const item of ITEMS) {{
      if (moving.has(item.id)) item.group.position.y = (travel - {travel:g}) * 25.4;
      if (item.id === 'wedges' || item.id === 'forces') applyItem(item);
    }}
    clearPts();
  }}
  $('carriage').addEventListener('input', moveTubes);
  $('parked').addEventListener('change', moveTubes);
"""+page[b:]
    a=page.index("    $('carriage').value =")
    b=page.index("    explode = 0;",a)
    page=page[:a]+f"""    $('carriage').value = {travel:g};
    $('parked').checked = true;
    moveTubes();
"""+page[b:]
    page=page.replace('data-view="docks">Docks','data-view="docks">Guide detail')
    assert "dockEngaged" not in page and "hoistPos" not in page
    (OUT/"garage-3d.html").write_text(page)


if __name__=="__main__":
    build()
