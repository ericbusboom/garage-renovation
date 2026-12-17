const $=id=>document.getElementById(id), V=(...p)=>new T.Vector3(...p)
const canvas=$('view'), stage=canvas.parentNode, scene=new T.Scene()
const renderer=new T.WebGLRenderer({canvas,antialias:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
renderer.outputEncoding=T.sRGBEncoding
scene.background=new T.Color(getComputedStyle(stage).backgroundColor).convertSRGBToLinear()
const camera=new T.OrthographicCamera(-100,100,100,-100,.1,2500)
camera.up.set(0,0,1)
const controls=new OrbitControls(camera,canvas)
controls.screenSpacePanning=true
scene.add(new T.HemisphereLight(0xffffff,0xb4c0c8,.85))
const sun=new T.DirectionalLight(0xfff8ed,.8)
sun.position.set(2,4,7)
scene.add(sun)
const fill=new T.DirectionalLight(0xe0efff,.4)
fill.position.set(-3,-4,2)
scene.add(fill)
const [X,Y,Z]=dims.pivot,[L,R]=dims.opening, rad=Math.PI/180
const rows={},targets=[],tags=[]
let firstPlay=true,view='iso',frameId,playing=false,dir=1,last
function draw(){
  if(!frameId) frameId=requestAnimationFrame(()=>{
    frameId=null
    renderer.render(scene,camera)
    for(const {element,group,position} of tags){
      const p=position().project(camera)
      element.hidden=(['B-2','B-N','Pivot'].includes(element.textContent)&&(stage.clientWidth<540||view==='iso'||view==='loft'||view==='north'||view==='east'))||!$('labels').checked||!rows[group].group.visible||Math.abs(p.x)>.95||Math.abs(p.y)>.9
      element.style.left=(p.x+1)*50+'%'
      element.style.top=(1-p.y)*50+'%'
    }
  })
}
controls.addEventListener('change',draw)
function tag(text,group,position){
  const element=document.createElement('div')
  element.className='tag';element.textContent=text;stage.append(element)
  tags.push({element,group,position})
}
function layer(id,label,color,shift=0,mode='On'){
  const group=new T.Group()
  scene.add(group)
  const row=document.createElement('div')
  row.className='row'
  row.innerHTML='<span class="sw" style="background:'+color+'"></span><span class="name">'+label+'</span><span class="seg"></span>'
  $('parts').append(row)
  rows[id]={group,color,label,shift,mode,initial:mode,row}
  for(const name of ['On','Ghost','Off']){
    const b=document.createElement('button')
    b.textContent=name
    b.ariaLabel=label+' '+name
    b.onclick=()=>{rows[id].mode=name;refresh()}
    row.lastChild.append(b)
  }
  return group
}
function refresh(){
  const amount=+$('explode').value/100
  $('explodeVal').textContent=Math.round(amount*100)+'%'
  for(const {group,mode,row,shift} of Object.values(rows)){
    for(const b of row.querySelectorAll('button')) b.setAttribute('aria-pressed',b.textContent===mode)
    group.visible=mode!=='Off'
    group.position.z=shift*amount
    group.traverse(o=>{
      if(o.isLineSegments) o.visible=$('edges').checked&&mode==='On'
      if(!o.isMesh)return
      const ghost=mode==='Ghost'
      o.material.transparent=ghost
      o.material.depthWrite=!ghost
      o.material.opacity=ghost?.17:1
      o.material.needsUpdate=true
    })
  }
  draw()
}
const tube=layer('tube','Steel tube','#008878',-8)
const plate=layer('plate','Mounting plate','#246080',5)
const post=layer('post','Mast & base','#ef671b',14)
const boom=layer('boom','Boom & hoist','#f47816',30)
const payload=layer('load','Load & rigging','#e1aa46',30)
const route=layer('route','Hook path','#147da0',30)
const deck=layer('deck','Loft deck','#d6c6ac',-3,'Ghost')
const frame=layer('frame','Building steel','#627b8b',-19)
const wood=layer('wood','Wood joists','#d8b17d',-19)
layer('seats','Joist seats','#81959e',-19)
const walls=layer('walls','Wall panels','#d7dfe2',-19)
const ink='#273a48',metal='#adbcc8',orange=rows.boom.color
function mesh(parent,geo,name,color,edges=true){
  const obj=new T.Mesh(geo,new T.MeshStandardMaterial({color:new T.Color(color).convertSRGBToLinear(),roughness:.74,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}))
  obj.name=name
  parent.add(obj);targets.push(obj)
  if(edges)obj.add(new T.LineSegments(new T.EdgesGeometry(geo,32),new T.LineBasicMaterial({color:0x17232e,transparent:true,opacity:.32})))
  return obj
}
function box(parent,name,c,at,size){
  const o=mesh(parent,new T.BoxGeometry(...size),name,c)
  o.position.set(...at)
  return o
}
function rod(parent,name,c,a,b,r,n=32){
  const v=V(...b).sub(V(...a))
  const o=mesh(parent,new T.CylinderGeometry(r,r,v.length(),n),name,c,r>.25)
  o.position.copy(V(...a).lerp(V(...b),.5))
  o.quaternion.setFromUnitVectors(V(0,1,0),v.normalize())
  return o
}
function child(parent,...pos){
  const g=new T.Group()
  parent.add(g);g.position.set(...pos)
  return g
}
// Reuse the source's quantized meshes in the same Z-up coordinate system.
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer
for(const [name,m] of Object.entries(packed)){
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.BufferAttribute(Float32Array.from(new Int32Array(bytes(m.p)),v=>v/2540),3))
  g.setIndex(new T.BufferAttribute(m.w===2?new Uint16Array(bytes(m.i)):new Uint32Array(bytes(m.i)),1))
  const flat=g.toNonIndexed()
  flat.computeVertexNormals()
  mesh(rows[m.kind].group,flat,name,rows[m.kind].color)
}
// Cutaway closure panels around the accepted clear opening. Leaf omitted.
function panel(parent,name,c,x1,x2,y1,y2,z1,z2){
  box(parent,name,c,[(x1+x2)/2,(y1+y2)/2,(z1+z2)/2],[x2-x1,y2-y1,z2-z1])
}
panel(walls,'West panel',rows.walls.color,-34,L-5,265.5,267.5,0,230.32)
panel(walls,'East panel',rows.walls.color,R+3,209,265.5,267.5,118.5,230.32)
panel(walls,'N-M return',rows.walls.color,R,R+3,265.5,266.5,118.5,225.75)
panel(walls,'Door head',rows.walls.color,L,R,265.5,267.5,225.75,230.32)
panel(walls,'Lower doors','#a6b6bd',L,209,265.5,267,0,106.5)
function floor(a,b,y1,y2){panel(deck,'Loft deck',rows.deck.color,a,b,y1,y2,118.5,Z)}
floor(-34,X-5.5,185,265.375);floor(X+5.5,211.5,185,265.375)
floor(X-5.5,X+5.5,185,Y-5.5);floor(X-5.5,X+5.5,Y+5.5,265.375)
floor(L+.125,R-.125,265.375,268)
// Schematic hollow replacement and end interfaces, without connection detailing.
const [w,h,t]=dims.trialTube
const profile=new T.Shape(),hole=new T.Path()
function rectangle(p,a,b){
  p.moveTo(-a,-b);p.lineTo(a,-b);p.lineTo(a,b);p.lineTo(-a,b);p.closePath()
}
rectangle(profile,w/2,h/2);rectangle(hole,w/2-t,h/2-t);profile.holes.push(hole)
const beam=mesh(tube,new T.ExtrudeGeometry(profile,{depth:78.5,bevelEnabled:false}),'Trial HSS 6 × 6 × ¼ in · joist 6',rows.tube.color)
beam.rotation.x=-Math.PI/2;beam.position.set(X,187.25,118.5-h/2)
for(const [a,b] of [[185.1175,187.25],[265.75,267.89]])
  panel(tube,'End connection envelope · unsized','#126858',X-3,X+3,a,b,112.5,118.1)
box(plate,'Flush steel plate · trial 11 × 11 × ¾ in',rows.plate.color,[X,Y,Z-.375],dims.trialPlate)
const mast=child(post,X,Y,Z)
box(mast,'HZ-10 base · 9.84 in square',rows.post.color,[0,0,.25],[dims.baseWidth,dims.baseWidth,.5])
for(const x of [-1,1])for(const y of [-1,1]){
  const b=dims.boltPitch/2
  rod(mast,'Base bolt location only',metal,[x*b,y*b,.5],[x*b,y*b,1.05],.62,6)
}
rod(mast,'Stationary mast',rows.post.color,[0,0,.5],[0,0,39],2.25)
for(let i=0;i<4;i++){
  const rib=new T.Shape()
  rib.moveTo(2,.5);rib.lineTo(4.65,.5);rib.lineTo(2,8);rib.closePath()
  const part=mesh(mast,new T.ExtrudeGeometry(rib,{depth:.32,bevelEnabled:false}),'Base rib',orange)
  part.rotation.order='ZXY';part.rotation.x=Math.PI/2;part.rotation.z=i*Math.PI/2
}
const arm=child(boom,X,Y,Z)
rod(arm,'Swivel collar',orange,[0,0,35],[0,0,43],3)
box(arm,'Swivel head',orange,[0,0,44],[6,6,7])
rod(arm,'Pivot pin',metal,[-3.5,0,45],[3.5,0,45],.74)
const pitch=20*rad, rail=child(arm,0,0,45)
rail.rotation.x=pitch
box(rail,'Outer boom',orange,[0,19,0],[4,42,4.6])
box(rail,'Sleeve',rows.post.color,[0,39,0],[4.6,3,5.2])
for(let i=0;i<3;i++) rod(rail,'Pin location',ink,[-2.1,23+i*6,0],[2.1,23+i*6,0],.34)
box(rail,'Hoist bracket',ink,[0,7,2.9],[7,10,1.1])
rod(rail,'Electric motor',metal,[-7,7,6.3],[-1,7,6.3],3.1)
for(let i=0;i<6;i++)rod(rail,'Motor fins',ink,[-7+i*.7,7,6.3],[-6.75+i*.7,7,6.3],3.17)
rod(rail,'Drum',ink,[-1,7,6.3],[5,7,6.3],2.95)
box(rail,'Hoist housing','#374a55',[5,7,5.65],[2.4,7,6])
const extension=box(rail,'Telescoping section','#f58b28',[0,0,0],[3.3,1,3.6])
const tip=child(rail,0,0,0)
rod(tip,'Sheave',ink,[-1.9,0,0],[1.9,0,0],2.2)
for(const x of [-2,2])rod(tip,'Sheave cheek',orange,[x-.15,0,0],[x+.15,0,0],2.65)
const lead=rod(arm,'Wire rope',ink,[0,0,0],[0,1,0],.12)
const cable=rod(payload,'Vertical line',ink,[0,0,0],[0,1,0],.14)
const load=child(payload,0,0,0)
rod(load,'Hook block',ink,[0,0,30],[0,0,34],1.1)
const hook=mesh(load,new T.TorusGeometry(1.15,.32,10,30),'Hook envelope',metal)
hook.rotation.x=Math.PI/2;hook.position.z=29
const drum=child(load,0,0,0)
rod(drum,'Round test load · 18 in tall',rows.load.color,[0,0,0],[0,0,18],11.93,64)
for(const z of [1.5,16.5])rod(drum,'Load band','#956131',[0,0,z],[0,0,z+.65],12,64)
for(let i=0;i<3;i++)rod(drum,'Sling',ink,[10*Math.cos(i*2.0944),10*Math.sin(i*2.0944),18],[0,0,28],.17)
// Compare the load envelope with the inside corner of the east return.
// During this arc the load stays east of the mast and clear of the west wall.
const near=Math.atan2(R-X,265.5-Y)
const arc=new T.Line(new T.BufferGeometry(),new T.LineDashedMaterial({color:0x18627a,dashSize:2,gapSize:1}))
route.add(arc)
const gapLine=new T.Line(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x006758}))
route.add(gapLine)
function span(o,a,b){
  o.position.copy(a).lerp(b,.5)
  o.scale.y=a.distanceTo(b)
  o.quaternion.setFromUnitVectors(V(0,1,0),b.sub(a).normalize())
}
function line(o,pts){
  o.geometry.dispose()
  o.geometry=new T.BufferGeometry().setFromPoints(pts)
  o.computeLineDistances()
}
let priorRadius
function update(){
  const a=+$('angle').value*rad,r=+$('radius').value,d=+$('diameter').value
  const x=X+r*Math.sin(a),y=Y+r*Math.cos(a)
  const bottom=Z+6,tipHeight=Z+45+r*Math.tan(pitch)
  arm.rotation.z=-a
  tip.position.y=r/Math.cos(pitch)
  extension.scale.y=tip.position.y-38
  extension.position.y=(38+tip.position.y)/2
  span(lead,V(0,7,53.8),V(0,r,tipHeight-Z+2))
  span(cable,V(x,y,bottom+34),V(x,y,tipHeight))
  load.position.set(x,y,bottom)
  drum.scale.set(d/24,d/24,1)
  const min=Math.hypot(R-X,265.5-Y)-r-d/2
  const closest=V(R,Math.max(265.5,Math.min(269.5,y)),bottom+9)
  const center=V(x,y,bottom+9),distance=closest.distanceTo(center)
  line(gapLine,[center.clone().lerp(closest,d/2/distance),closest])
  if(priorRadius!==r){
    priorRadius=r
    line(arc,Array.from({length:151},(_,i)=>V(X+r*Math.sin(i*rad),Y+r*Math.cos(i*rad),bottom+1)))
  }
  const gap=distance-d/2
  gapLine.material.color.set(gap<0?0xef2612:0x006758)
  drum.children[0].material.color.set(gap<0?'#db3820':rows.load.color).convertSRGBToLinear()
  $('angleVal').textContent=(a/rad).toFixed(1)+'°'
  for(const k of ['radius','diameter']) $(k+'Val').textContent=$(k).value+' in'
  $('position').textContent='Hook · '+Math.abs(y-270.5).toFixed(1)+' in '+(y>270.5?'outside':'inside')+' the post face'
  const describe=v=>Math.abs(v).toFixed(1)+' in '+(v>=0?'clear':'overlap')
  $('clearance').classList.toggle('bad',min<0)
  $('clearance').innerHTML='At N-M now · '+describe(gap)+'<br><b>Closest pass · '+describe(min)+'</b>'
  draw()
}
tag('N1','frame',()=>V(40.35,268,189+frame.position.z))
tag('N-M','frame',()=>V(127.36,268,189+frame.position.z))
tag('Joist 6 · HSS','tube',()=>V(X,219,116+tube.position.z))
tag('B-2','frame',()=>V(102,185,114+frame.position.z))
tag('B-N','frame',()=>V(73,268,111+frame.position.z))
tag('Pivot','post',()=>V(X,Y,130+post.position.z))
function pause(){
  playing=false
  $('play').textContent='Play swing'
}
function animate(now){
  if(!playing)return
  const next=+$('angle').value+dir*Math.min(now-last,80)*.018
  last=now
  $('angle').value=next
  update()
  if(next>=150||next<=0){dir*=-1;pause()}
  else requestAnimationFrame(animate)
}
$('play').onclick=()=>{
  if(playing)return pause()
  if(firstPlay){$('angle').value=0;firstPlay=false}
  if(+$('angle').value===150)dir=-1
  if(+$('angle').value===0)dir=1
  playing=true;last=performance.now()
  $('play').textContent='Pause'
  requestAnimationFrame(animate)
}
for(const [id,a] of [['out',0],['pass',near/rad],['in',150]]){
  $(id).onclick=()=>{pause();firstPlay=false;dir=a===150?-1:1;$('angle').value=a;update()}
}
for(const id of ['angle','radius','diameter'])$(id).oninput=()=>{pause();if(id==='angle')firstPlay=false;update()}
for(const id of ['edges','labels','explode'])$(id).oninput=refresh
const views={
  iso:[[84,264,145],[.37,-1,.71],148,163],
  plan:[[86,250,145],[0,-.00001,1],165,153],
  loft:[[85,259,157],[.27,-1,.35],148,170],
  north:[[85,265,154],[0,1,.04],155,160],
  east:[[77,254,148],[1,0,.09],150,175],
  base:[[68,252,127],[.72,.8,.91],92,132],
  below:[[X,226,113],[.6,-.35,-1],126,126]
}
function size(){
  const w=stage.clientWidth,h=stage.clientHeight
  renderer.setSize(w,h,false)
  const [,,height,width]=views[view]
  const half=Math.max(height,width*h/w)/2
  camera.top=half;camera.bottom=-half;camera.right=half*w/h;camera.left=-camera.right
  camera.updateProjectionMatrix();draw()
}
function setView(v){
  view=v
  const [center,offset]=views[v]
  controls.target.set(...center)
  camera.position.copy(controls.target).addScaledVector(V(...offset).normalize(),700)
  camera.zoom=1
  for(const b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===v)
  for(const id of ['walls','deck','frame','wood','seats']){
    rows[id].mode=rows[id].initial
    if(v==='base'||v==='below') rows.walls.mode=rows.deck.mode='Off'
    if(v==='plan') rows.frame.mode=rows.walls.mode='Ghost'
    if(v==='east'||v==='below')rows.walls.mode='Off'
    if(v==='east')rows.frame.mode='Ghost'
  }
  controls.update();size();refresh()
}
for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>setView(b.dataset.view)
$('reset').onclick=()=>{
  pause();firstPlay=true;dir=1
  for(const el of document.querySelectorAll('input')){el.value=el.defaultValue;el.checked=el.defaultChecked}
  for(const row of Object.values(rows))row.mode=row.initial
  $('pick').textContent='Drag to orbit · Scroll to zoom · Click a part'
  setView('iso');update()
}
let start
canvas.addEventListener('pointerdown',e=>start=[e.clientX,e.clientY])
canvas.addEventListener('pointerup',e=>{
  if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>4)return
  const rect=canvas.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera({x:2*(e.clientX-rect.left)/rect.width-1,y:1-2*(e.clientY-rect.top)/rect.height},camera)
  const hit=ray.intersectObjects(targets,false).find(({object})=>{
    for(let g=object;g;g=g.parent)if(!g.visible)return false
    return !object.material.transparent
  })
  $('pick').textContent=hit?hit.object.name:'Drag to orbit · Scroll to zoom · Click a part'
})
new ResizeObserver(size).observe(stage)
setView(Object.hasOwn(views,location.hash.slice(1))?location.hash.slice(1):'iso')
update()
