// Use the same camera, cuts and selectable items for before and after.
const detailViews = {
  j78:[[3.75,128,112.5],[.8,1,.28],990,'b1a bwi tabs fasteners',
      'B-1A stops on both sides of continuous blue BWI. Gold plates connect the webs. There is no post here.'],
  j97:[[3.75,185,110.6],[.8,1,-.40],1100,'b2 bwi west-post tabs fasteners',
      'B-2 ends on both sides of BWI. The cap and four ribs show where the engineer must restrain roll.'],
  b1:[[3.75,71,112.5],[.55,1,.28],980,'b1 bwi tabs fasteners',
      'The same plate concept fits the one-sided B-1 connection. The holes and bolts are placeholders.'],
  north:[[3.75,268,112.5],[-1,-.72,.29],940,'bwi opening tabs fasteners',
      'Here the blue beam ends at the north header. The south end uses the same concept.'],
  seat:[[42.4,264.8,113.5],[.70,-1,-.52],1450,'opening joists seats',
      'Joist 5 keeps its accepted line. Its short seat bears at column N1. Timber tops meet the deck.'],
  shed:[[199.47,-63,54.71],[.52,-1,.08],1650,'shed-x gussets',
      'The blue diagonal continues through. The orange one stops each side. Turn off the gold gussets to see the gap.'],
  floor:[[109,138,112],[.16,-.45,1],16400,'bwi b1a b1 b2 west-post frame west-frame opening joists seats tabs fasteners',
      'All 54 joists meet the loft underside. The stair opening is kept clear. Select a crossing to inspect the cuts.'],
  east:[[247.5,-28,59],[1,.33,.19],7370,'east-beam east-posts braced-east east-gussets tabs',
      'One continuous blue beam. The new rust diagonal ties the outside post head to the next base. The walls are ghosted.'],
  bases:[[104,102,0],[.021,-.09,1],21400,'west-post west-frame east-posts opening braced-east north-d',
      'Peak uplift in thousands of pounds. A dash means no uplift in the main runs. Peak compression at the pink post is 27,277 lb.'],
  w4:[[-31,259,14],[1,-1,.48],2170,'west-frame north-d gussets',
      'Both brace planes meet at W4. A tied foundation must resist uplift and shear together. The base and soil remain unverified.'],
  solar:[[88.75,2.5,162],[1,-1,.38],1420,'frame slope-d shoes',
      'Gold transition pieces let the rafters bear on the intact beam. The supplier must verify the joints and roof clearances.'],
  roof:[[90,170,239],[1,-1,.53],14600,'roof-check',
      'Red shows unresolved intersections on and around the trial roof. Replace the trial assembly with supplier-engineered products.'],
  clash:[[51,140,121],[-1,-.42,.6],15300,'clear-check',
      'Red marks intersections with glazing, walkway, mural, crate and shelving envelopes. The layout is unchanged. Verify in the field.'],
  wall:[[3.75,133,103],[1,-.16,.17],7600,'west-post glazing wall-check',
      'Red marks where the solid wall envelope meets the revised framing. Field-check header and installation access at both crossings.']
};
const wholeText = 'Pink marks the B-2 post. Rust marks the east and north braces. Compare Before and Revision from this angle.';
const note = $('review-note');
const j78Label = postLabel.cloneNode(true);
j78Label.textContent = 'J078';
j78Label.style.borderColor = '#e87225';
$('joint-markers').append(j78Label);
const pins=Object.values(VIEW.bases).map(b=>{
  const el=postLabel.cloneNode(true);
  el.style.cssText='transform:translate(-50%,-50%);font-size:11px;line-height:1.25;text-align:center;padding:3px 5px;border-radius:5px;color:white;background:'+(b.up>10000?'#a63123':b.up>0?'#824507':'#155c66');
  el.innerHTML=b.label+'<br>'+(b.up>0?(b.up/1000).toFixed(1)+' ↑':'—');
  $('joint-markers').append(el);
  return {el,b};
});
const eastLabel = j78Label.cloneNode(true);
eastLabel.style.cssText = 'transform:translate(-50%,-50%);border:3px solid #c03b28;border-radius:50%;height:42px;width:42px;background:transparent';
eastLabel.textContent = '';
$('joint-markers').append(eastLabel);
function placeJ78() {
  for(const {el,b} of pins){
    const v=new THREE.Vector3(...b.position).multiplyScalar(25.4).project(camera);
    el.hidden=focusKey!=='bases'||measuring||Math.abs(v.z)>1||Math.abs(v.x)>.95||Math.abs(v.y)>.9;
    el.style.left=(1+v.x)*50+'%';
    el.style.top=(1-v.y)*50+'%';
  }
  const e = new THREE.Vector3(247.5,-30,56).multiplyScalar(25.4).project(camera);
  eastLabel.hidden = focusKey!=='east' || measuring || Math.abs(e.z)>1 || Math.abs(e.x)>.92 || Math.abs(e.y)>.84;
  eastLabel.style.left = (1+e.x)*50+'%';
  eastLabel.style.top = (1-e.y)*50+'%';
  const v = new THREE.Vector3(3.75,128,118.5).multiplyScalar(25.4).project(camera);
  j78Label.hidden = !$('post-overlay').checked || measuring || cutAxis !== 'none' ||
    !postItems[2].group.visible || Math.abs(v.z)>1 || Math.abs(v.x)>.92 || Math.abs(v.y)>.84;
  j78Label.style.left = (1+v.x)*50+'%';
  j78Label.style.top = (1-v.y)*50+'%';
}
const versionBar = $('versions');
const detailButtons = [...document.querySelectorAll('[data-detail]')];
const updated = new Set(['tabs','fasteners','seats','gussets','wall-check','shoes','braced-east','east-gussets','roof-check','clear-check']);
const originals = [];
for (const item of ITEMS) for (const p of item.parts) {
  const original = VIEW.prior[p.mesh.userData.label];
  if (!original) continue;
  const old = geometry(original);
  originals.push({p, current:p.mesh.geometry, edges:p.edges.geometry,
    old, oldEdges:new THREE.EdgesGeometry(old,28)});
}
let focusKey;
function version(prior) {
  for (const {p,old,current,edges,oldEdges} of originals) {
    p.mesh.geometry = p.back.geometry = p.front.geometry = prior ? old : current;
    p.edges.geometry = prior ? oldEdges : edges;
  }
  for (const o of outlines) {
    o.mesh.geometry = o.part.mesh.geometry;
    o.edges.geometry = o.part.edges.geometry;
  }
  const detail = detailViews[focusKey];
  if (detail || focusKey==='whole') {
    for (const it of ITEMS) if (updated.has(it.id)) {
      it.mode = !prior && (detail ? detail[3].split(' ').includes(it.id) : !it.id.endsWith('-check')) ? 'on' : 'off';
      applyItem(it);
    }
    note.textContent = prior ? 'Accepted assembly before this revision. Several connection envelopes overlap.' : (detail ? detail[4] : wholeText);
  }
  $('before').setAttribute('aria-pressed',String(prior));
  $('after').setAttribute('aria-pressed',String(!prior));
  clearPts(); syncPresets(); queueDraw();
}
function selectFrame(key) {
  focusKey = key;
  if (location.protocol.startsWith('http')) history.replaceState(null,'',location.pathname+(key==='whole'?'':'#'+key));
  const detail = detailViews[key];
  versionBar.style.display = !['wall','bases','roof','clash','bay'].includes(key) ? 'flex' : 'none';
  for (const b of detailButtons) b.setAttribute('aria-pressed',String(b.dataset.detail===key));
  for (const mode of ['whole','bay']) $(mode+'-post').setAttribute('aria-pressed',String(mode===key));
  if (detail) {
    postView('head');
    const [target, eye, dist, show] = detail;
    for (const it of ITEMS) {
      it.mode = show.split(' ').includes(it.id) ? 'on' : (key==='bases' && ['walls','frame'].includes(it.id) || key==='clash' && ['glazing','equipment','cabinets','walkways','opening','frame','walls'].includes(it.id) || key==='roof' && ['frame','roofs'].includes(it.id) || key==='east' && ['frame','walls','shed-x'].includes(it.id) ? 'ghost' : key==='wall' && ['walls','b1a','b2','b1','bwi','tabs','fasteners'].includes(it.id) ? 'ghost' : 'off');
      applyItem(it);
    }
    controls.target.set(...target).multiplyScalar(25.4);
    camera.position.copy(controls.target).addScaledVector(new THREE.Vector3(...eye).normalize(),
      dist/Math.min(1,Math.max(.25,camera.aspect*1.09)));
    controls.update();
    readout.textContent = 'Concept only  ·  Drag to orbit, scroll to zoom, click a part for its name.';
  } else {
    postView(key);
    note.textContent = key==='whole' ? wholeText : 'One west post under B-2, at the wall end. The window opening is unchanged for reference.';
  }
  version(false);
}
for (const b of detailButtons) b.onclick = () => selectFrame(b.dataset.detail);
for (const key of ['whole','bay']) $(key+'-post').onclick = () => selectFrame(key);
$('reset').addEventListener('click',()=>selectFrame('whole'));
$('before').onclick = () => version(true);
$('after').onclick = () => version(false);
$('post-panel').prepend($('changes-rows').parentElement);
for (const b of [...presetButtons,$('shed-view'),$('loft-utilities'),$('crane-view')])
  b.addEventListener('click',()=>selectFrame('whole'),true);
