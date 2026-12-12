// Use the same camera, cuts and selectable items for before and after.
const detailViews = {
  j78:[[3.75,128,112.5],[.8,1,.28],990,'b1a bwi tabs fasteners',
      'B-1A stops on both sides of continuous blue BWI. Gold plates connect the webs. There is no post here.'],
  j97:[[3.75,185,110.6],[.8,1,-.40],1100,'b2 bwi west-post tabs fasteners',
      'Green B-2 frames into blue BWI above the pink post. The gold cap bears under BWI. Rotate up to see the flange cuts.'],
  b1:[[3.75,71,112.5],[.55,1,.28],980,'b1 bwi tabs fasteners',
      'The same plate concept fits the one-sided B-1 connection. The holes and bolts are placeholders.'],
  north:[[3.75,268,112.5],[-1,-.72,.29],940,'bwi opening tabs fasteners',
      'Here the blue beam ends at the north header. The south end uses the same concept.'],
  seat:[[44.69,264.8,113.5],[.70,-1,-.52],1450,'opening joists seats',
      'Three joists shift to clear the north post. Teal seats support the timber. Joist tops now meet the deck.'],
  shed:[[199.47,-63,54.71],[.52,-1,.08],1650,'shed-x gussets',
      'The blue diagonal continues through. The orange one stops each side. Turn off the gold gussets to see the gap.'],
  floor:[[109,138,112],[.16,-.45,1],16400,'bwi b1a b1 b2 west-post frame opening joists seats tabs fasteners',
      'All 54 joists meet the loft underside. The stair opening is kept clear. Select a crossing to inspect the cuts.'],
  east:[[247.5,-16,85],[1,-.36,.20],5600,'east-beam east-posts shed-x gussets',
      'The ring marks a test location over E-S3. Letting the short south span rotate here reduces uplift at the outer post. Analysis only. The beam is still shown continuous.'],
  wall:[[3.75,133,103],[1,-.16,.17],7600,'west-post glazing wall-check',
      'Red marks where the solid wall envelope meets the revised framing. Field-check header and installation access at both crossings.']
};
const wholeText = 'Pink marks the accepted post. Choose a detail, then compare Before and Proposed from the same angle.';
const note = $('review-note');
const j78Label = postLabel.cloneNode(true);
j78Label.textContent = 'J078';
j78Label.style.borderColor = '#e87225';
$('joint-markers').append(j78Label);
const eastLabel = j78Label.cloneNode(true);
eastLabel.style.cssText = 'transform:translate(-50%,-50%);border:3px solid #c03b28;border-radius:50%;height:42px;width:42px;background:transparent';
eastLabel.textContent = '';
$('joint-markers').append(eastLabel);
function placeJ78() {
  const e = new THREE.Vector3(247.5,2.5,112.5).multiplyScalar(25.4).project(camera);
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
const updated = new Set(['tabs','fasteners','seats','gussets','wall-check']);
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
  if (detail) {
    for (const it of ITEMS) if (updated.has(it.id)) {
      it.mode = !prior && detail[3].split(' ').includes(it.id) ? 'on' : 'off';
      applyItem(it);
    }
    note.textContent = prior ? 'Accepted geometry before detailing. The bounding shapes overlap at the joint.' : detail[4];
  }
  $('before').setAttribute('aria-pressed',String(prior));
  $('after').setAttribute('aria-pressed',String(!prior));
  clearPts(); syncPresets(); queueDraw();
}
function selectFrame(key) {
  focusKey = key;
  const detail = detailViews[key];
  versionBar.style.display = detail && !['wall','east'].includes(key) ? 'flex' : 'none';
  for (const b of detailButtons) b.setAttribute('aria-pressed',String(b.dataset.detail===key));
  for (const mode of ['whole','bay']) $(mode+'-post').setAttribute('aria-pressed',String(mode===key));
  if (detail) {
    postView('head');
    const [target, eye, dist, show] = detail;
    for (const it of ITEMS) {
      it.mode = show.split(' ').includes(it.id) ? 'on' : (key==='east' && ['frame','walls'].includes(it.id) ? 'ghost' : key==='wall' && ['walls','b1a','b2','b1','bwi','tabs','fasteners'].includes(it.id) ? 'ghost' : 'off');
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
