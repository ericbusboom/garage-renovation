#!/usr/bin/env python3
"""Create an interactive loft-door frame and two-hoist motion study."""

import json
import re
from runpy import run_path

from kinematics import ANGLE, LENGTH, OUT, PIVOT, ROOT, SHEAVE, SPAN, WINCH, X, Y, Z

PREVIOUS="20261209.18-crane-steel-and-docks"
BRIDGE="20261209.15-bridge-end-truck-hoist"
Mesh=run_path(str(ROOT/"studies"/BRIDGE/"build.py"))["Mesh"]


def main():
    page=(ROOT/"viz"/PREVIOUS/"garage-3d.html").read_text()
    data=re.search(r"const MESH_Q=([^;]+); const VIEW=(.*?); const MESHES=(.*?);</script>",page)
    quant,config,packed=data.groups()
    quantum,config,packed=float(quant),json.loads(config),json.loads(packed)
    remove={"carriage-trolleys","crossmembers","boom","boom-joints","dock-mounts",
            "dock-tongues","dock-receivers","dock-pins","hoist"}
    meshes={n:v for n,v in packed.items() if v["category"] not in remove}

    def add(name,group,color,mesh):
        meshes[name]=mesh.pack(quantum,group,color)

    u,hinges,pulley,motor,hoist,load=(Mesh() for _ in range(6))
    for x,jamb in ((X-SPAN/2,40.35),(X+SPAN/2,127.3625)):
        u.box(x-2,Y-2,Z,x+2,Y+2,Z+LENGTH)
        lo,hi=sorted((x,jamb))
        hinges.box(lo-1,Y-1.35,Z-2.5,hi+1,Y+2.5,Z+2.5)
        hinges.cylinder("x",x-2.7,x+2.7,Y,Z,.70)
    u.box(X-SPAN/2-2,Y-2,Z+LENGTH-2,X+SPAN/2+2,Y+2,Z+LENGTH+2)
    pulley.cylinder("x",X-.8,X+.8,SHEAVE[1],SHEAVE[2],2.7)
    for x in (X-1.5,X+1.5):
        pulley.box(x-.14,SHEAVE[1]-3.3,SHEAVE[2]-2.0,x+.14,268,SHEAVE[2]+5.4)
    motor.box(X-3.0,WINCH[1]-2.8,WINCH[2]-7.0,X+3,WINCH[1]+2.8,WINCH[2]-.7)
    hoist.box(X-2.6,Y-1.8,Z+LENGTH-11,X+2.6,Y+1.8,Z+LENGTH-2)
    load.box(X-10,Y-10,Z+LENGTH-36-18,X+10,Y+10,Z+LENGTH-36)
    add("Pivoting U frame envelope","swing-frame","#bf5538",u)
    add("Pivot brackets at N1 and N-M","pivots","#676185",hinges)
    add("Grooved frame line sheave below R-W4","sheave","#7756ad",pulley)
    add("Frame-control winch at CT.top","sheave","#7756ad",motor)
    add("Independent payload hoist at crown","payload-hoist","#1882a1",hoist)
    add("Illustrative payload envelope","payload","#728155",load)

    config.update(title="Pivoting loft door hoist",
                  sub="Floor-pivoted U frame · independent frame-control and payload lines",
                  dims="Swing through upright to compare pickup and landing positions.",
                  initialCamera="docks",
                  models=[dict(label="Accepted model",href="../20261209.13-upper-north-brace/garage-3d.html"),
                          dict(label="Three positions and line geometry",href="frame-sequence.svg"),
                          dict(label="Sliding tubes",href="../20261210.02-sliding-tube-crane/garage-3d.html")])
    payload=f"const MESH_Q={quant}; const VIEW={json.dumps(config)}; const MESHES={json.dumps(meshes)};"
    page=page[:data.start()]+payload.replace("</","<\\/")+page[data.end()-len("</script>"):]
    page=page.replace("<title>Crane steel and docking receivers</title>","<title>Pivoting loft door hoist</title>")
    a=page.index('    <div class="ctl" role="group" aria-label="Crane travel">')
    b=page.index('    <div class="shortcuts">',a)
    page=page[:a]+f'''    <div class="ctl" role="group" aria-label="Frame and hoist motion">
      <label for="frameAngle">Frame angle</label>
      <div class="inline"><input type="range" id="frameAngle" min="-{ANGLE:g}" max="{ANGLE:g}" value="{ANGLE:g}">
        <output class="val" id="angleVal" for="frameAngle">28° out</output></div>
      <label for="hoistDrop">Payload drop</label>
      <div class="inline"><input type="range" id="hoistDrop" min="14" max="68" value="36">
        <output class="val" id="dropVal" for="hoistDrop">36 in</output></div>
    </div>
    <div id="frameControl" class="legend" aria-live="polite"></div>
'''+page[b:]
    a=page.index("      {id: 'runways',")
    b=page.index("    ]},",a)
    page=page[:a]+"""      {id: 'swing-frame', label: 'Swinging U frame', move: -.18},
      {id: 'pivots', label: 'Loft sill pivots', move: -.2},
      {id: 'sheave', label: 'Frame winch and sheave', move: .16},
      {id: 'payload-hoist', label: 'Payload hoist', move: -.32},
      {id: 'payload', label: 'Example load envelope', move: -.45},
      {id: 'runways', label: 'Cross W and Cross E roof girders'},
      {id: 'opening', label: 'North opening and steel'},
      {id: 'old-head', label: 'Existing head infill', mode: 'on'},
      {id: 'kingposts', label: 'Continuous roof kingpost trial', move: .05},
"""+page[b:]
    page=page.replace("    const dockedComponent = it.id === 'dock-receivers' || it.id === 'dock-pins';\n"
                      "    it.group.visible = on && (!dockedComponent || $('dockEngaged').checked);","    it.group.visible = on;")
    page=page.replace("    it.group.position.z = explode * (it.move || 0);","    posePart(it);")
    a=page.index("  const moving = new Set")
    b=page.index("  $('explode').addEventListener",a)
    page=page[:a]+f"""  const pivot = new THREE.Vector3(...{list(PIVOT)}).multiplyScalar(25.4);
  const sheave = new THREE.Vector3(...{list(SHEAVE)}).multiplyScalar(25.4);
  const winch = new THREE.Vector3(...{list(WINCH)}).multiplyScalar(25.4);
  const height = {LENGTH:g} * 25.4;
  let angle = {ANGLE:g} * Math.PI / 180, drop = 36 * 25.4;
  const crown = () => pivot.clone().add(new THREE.Vector3(0, height*Math.sin(angle), height*Math.cos(angle)));
  const makeLine = color => new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({{color}}));
  const frameLine = makeLine(0xa56ad2);
  const liftLine = makeLine(0x1687ac);
  scene.add(frameLine, liftLine);

  function posePart(it) {{
    const lift = explode * (it.move || 0);
    const group = it.group;
    group.rotation.x = 0;
    group.position.set(0, 0, lift);
    if (it.id === 'swing-frame') {{
      const c = Math.cos(angle), s = Math.sin(angle);
      group.rotation.x = -angle;
      group.position.y = pivot.y - (c*pivot.y+s*pivot.z);
      group.position.z = pivot.z - (-s*pivot.y+c*pivot.z) + lift;
    }} else if (it.id === 'payload-hoist' || it.id === 'payload') {{
      group.position.y = height*Math.sin(angle);
      group.position.z = height*(Math.cos(angle)-1) + lift;
      if (it.id === 'payload') group.position.z -= drop - 36*25.4;
    }}
  }}

  function updateSwing() {{
    const degrees = +$('frameAngle').value;
    angle = degrees * Math.PI / 180;
    const requestedDrop = +$('hoistDrop').value * 25.4;
    const top = crown();
    const clearOfDoor = top.y + 10*25.4 <= pivot.y;
    const deckLimit = top.z - (119.25+18)*25.4;
    const landed = clearOfDoor && requestedDrop >= deckLimit;
    drop = landed ? deckLimit : requestedDrop;
    $('angleVal').value = degrees === 0 ? 'Upright' : Math.abs(degrees) + '° ' + (degrees > 0 ? 'out' : 'in');
    $('dropVal').value = landed ? 'On loft' : $('hoistDrop').value + ' in';
    $('frameControl').textContent = degrees === 0
      ? 'Dead center. The upper line has no turning leverage.'
      : 'Frame line to sheave  ' + (crown().distanceTo(sheave)/25.4).toFixed(1) + ' in';
    ITEMS.forEach(posePart);
    clearPts();
  }}

  function drawLines() {{
    const top = crown();
    for (const [line, points] of [
      [frameLine,[winch,sheave,top]],
      [liftLine,[top.clone().add(new THREE.Vector3(0,0,-11*25.4)),top.clone().add(new THREE.Vector3(0,0,-drop))]],
    ]) {{
      line.geometry.dispose();
      line.geometry = new THREE.BufferGeometry().setFromPoints(points);
    }}
    frameLine.visible = !explode && ITEMS.find(i=>i.id==='sheave').mode!=='off'
      && ITEMS.find(i=>i.id==='swing-frame').mode!=='off';
    liftLine.visible = !explode && ITEMS.find(i=>i.id==='payload-hoist').mode!=='off'
      && ITEMS.find(i=>i.id==='payload').mode!=='off';
  }}
  $('frameAngle').addEventListener('input', updateSwing);
  $('hoistDrop').addEventListener('input', updateSwing);
"""+page[b:]
    # Refresh ropes only when controls or part visibility change.
    page=page.replace("    clearPts();\n  }\n\n  function drawLines()", "    drawLines(); clearPts();\n  }\n\n  function drawLines()")
    page=page.replace("    it.group.visible = on;","    it.group.visible = on;\n    drawLines();")
    a=page.index("    $('carriage').value =")
    b=page.index("    explode = 0;",a)
    page=page[:a]+f"""    $('frameAngle').value = {ANGLE:g};
    $('hoistDrop').value = 36;
    updateSwing();
"""+page[b:]
    page=page.replace("  applyColor(VIEW.initialColor", "  updateSwing();\n  applyColor(VIEW.initialColor")
    page=page.replace('data-view="docks">Docks','data-view="docks">Door frame')
    page=page.replace("docks: [-1.35, -1.1, -0.34]", "docks: [-.70, 1.55, .10]")
    page=page.replace("'docks' ? 5100","'docks' ? 8500")
    page=page.replace("new THREE.Vector3(2254.25, 5791.20, 5791.20)",
                      f"new THREE.Vector3({X*25.4:.2f}, {Y*25.4:.2f}, {179*25.4:.2f})")
    assert "dockEngaged" not in page and "hoistPos" not in page and "carriage" not in page
    (OUT/"garage-3d.html").write_text(page)


if __name__=="__main__":
    main()
