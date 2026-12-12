
// Reuse the earlier study's wall and tube. Switch both, including the section stencils,
// so neither an extra post nor an empty pocket survives the location change.
const endAxis = VIEW.postAxis;
const variants = Object.entries(VIEW.alternate).map(([name, packed]) => {
  const mesh = meshList.find(m => m.userData.label === name);
  const part = mesh.userData.item.parts.find(p => p.mesh === mesh);
  const original = {solid:mesh.geometry, edges:part.edges.geometry};
  const solid = geometry(packed);
  const other = {solid, edges:new THREE.EdgesGeometry(solid, 28)};
  return {part, original, other, overlay:outlines.find(o => o.part === part)};
});
function chooseEnd(end) {
  const previous = VIEW.postAxis;
  const next = end ? endAxis : VIEW.alternateAxis;
  const closeToHead = controls.target.distanceTo(new THREE.Vector3(
    previous[0], previous[1], VIEW.bearing).multiplyScalar(25.4)) < 200;
  if (closeToHead) {
    const shift = (next[1] - previous[1]) * 25.4;
    controls.target.y += shift;
    camera.position.y += shift;
  }
  VIEW.postAxis = next;
  for (const {part, original, other, overlay} of variants) {
    const shape = end ? original : other;
    part.mesh.geometry = part.back.geometry = part.front.geometry = shape.solid;
    part.edges.geometry = shape.edges;
    if (overlay) {
      overlay.mesh.geometry = shape.solid;
      overlay.edges.geometry = shape.edges;
    }
  }
  postItems[0].mode = 'on';
  applyItem(postItems[0]);
  syncPresets();
  $('at-b2').setAttribute('aria-pressed', String(end));
  $('at-b1a').setAttribute('aria-pressed', String(!end));
  $('elevation-post').setAttribute('transform', end ? 'translate(241 0)' : 'translate(127 0)');
  $('title').textContent = end ? 'Post at B-2' : 'Post at B-1A';
  $('sub').textContent = end ? 'J097 · North end of the west wall' : 'J078 · Between the west windows';
  postLabel.textContent = end ? 'J097' : 'J078';
  $('clearance').textContent = end ?
    '1 in from steel to the north window opening. Half the post sits in the retained wall.' :
    '23¼ in from steel to the north window opening. The post sits inside the retained wall.';
  readout.textContent = end ? 'B-2 · The pink post straddles the wall end.' :
    'B-1A · The pink post sits behind the lathe.';
  clearPts();
  controls.update();
  queueDraw();
}
$('at-b2').onclick = () => chooseEnd(true);
$('at-b1a').onclick = () => chooseEnd(false);
$('reset').addEventListener('click', () => chooseEnd(true));
$('jamb-view').onclick = () => {
  postView('bay');
  for (const it of ITEMS) {
    if (['equipment','cabinets','walkways','workbenches'].includes(it.id)) it.mode = 'off';
    if (it.id === 'walls') it.mode = 'on';
    applyItem(it);
  }
  syncPresets();
  controls.target.set(endAxis[0], endAxis[1]-5, 60).multiplyScalar(25.4);
  camera.position.copy(controls.target).add(new THREE.Vector3(
    1960/Math.min(1,Math.max(.26,camera.aspect)),0,0));
  readout.textContent = 'North jamb from the shop. Toggle the post location to compare this wall edge.';
  controls.update();
  queueDraw();
};
chooseEnd(true);
