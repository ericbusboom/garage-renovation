// Use the real selectable meshes in a second pass, without changing their CAD coordinates.
const postItems = GROUPS.find(g => g.id === 'post').items;
const highlighted = new THREE.Scene();
const outlines = postItems.map(item => {
  const part = item.parts[0];
  const mesh = new THREE.Mesh(part.mesh.geometry, part.mat.clone());
  const edges = part.edges.clone();
  highlighted.add(mesh, edges);
  return {mesh, edges, item, part};
});
const sun = new THREE.DirectionalLight(0xffffff, 1);
sun.position.set(-.4, .5, 1);
highlighted.add(new THREE.HemisphereLight(0xffffff, 0x989898, .83), sun);
function drawPost() {
  if (!$('post-overlay').checked || measuring) return;
  for (const {mesh, edges, item, part} of outlines) {
    mesh.visible = item.mode === 'on' && item.group.visible;
    edges.visible = mesh.visible && edgesOn;
    mesh.position.copy(item.group.position);
    edges.position.copy(item.group.position);
    mesh.material.emissive.copy(mesh.material.color).multiplyScalar(hover === item ? .7 : .15);
    mesh.material.clippingPlanes = planes;
  }
  renderer.autoClear = false;
  renderer.clearDepth();
  renderer.render(highlighted, camera);
  renderer.autoClear = true;
}
$('post-overlay').onchange = queueDraw;
$('post-panel').append($('post-rows').parentElement);
const postLabel = document.createElement('span');
postLabel.className = 'joint-marker';
postLabel.style.cssText = 'transform:translate(-50%,-100%) translateY(-12px);border:2px solid #ce297c;padding:3px 7px;font-weight:600';
postLabel.textContent = 'J078';
$('joint-markers').appendChild(postLabel);
function locatePost() {
  const v = new THREE.Vector3(...VIEW.postAxis).multiplyScalar(25.4).project(camera);
  postLabel.hidden = !$('post-overlay').checked || measuring || cutAxis !== 'none' ||
    !postItems[0].group.visible || Math.abs(v.z)>1 || Math.abs(v.x)>.92 || Math.abs(v.y)>.84;
  postLabel.style.left = (1+v.x)*50+'%';
  postLabel.style.top = (1-v.y)*50+'%';
}
function postView(mode) {
  const whole = mode === 'whole', head = mode === 'head';
  $('post-overlay').checked = !head;
  $('cut').value = cutAxis = 'none';
  explode = 0;
  $('explode').value = 0;
  $('explodeVal').textContent = '0 mm';
  applyPreset('assembly');
  if (!whole) for (const it of ITEMS) {
    if (['equipment','cabinets','workbenches','walls','roofs','floors','doors'].includes(it.id))
      it.mode = head ? 'off' : 'ghost';
    applyItem(it);
  }
  applyCut();
  syncPresets();
  const [x,y] = VIEW.postAxis;
  const target = whole ? [104,102,118] : [x,y+1,head ? VIEW.bearing : 57];
  const eye = whole ? [-1.65,1.22,.73] : head ? [1,-.8,-.7] : [1,-.13,-.07];
  const dist = whole ? 24100 : head ? 2180 : 7150;
  controls.target.set(...target).multiplyScalar(25.4);
  camera.position.copy(controls.target).addScaledVector(new THREE.Vector3(...eye).normalize(),
    dist/Math.min(1,Math.max(.25,camera.aspect*1.09)));
  controls.update();
  readout.textContent = whole ? 'Pink marks the west wall post. Drag to orbit or scroll to zoom.' :
    head ? 'Looking up at the bearing. Both original beam solids remain. The head connection is open.' :
    'From the shop looking west. The lathe is in front of the wall.';
  queueDraw();
}
for (const mode of ['whole','bay','head']) $(mode+'-post').onclick = () => postView(mode);
$('reset').addEventListener('click', () => postView('whole'));
