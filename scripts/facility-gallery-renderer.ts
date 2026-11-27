import {AmbientLight, Box3, Color, Group, HemisphereLight, DirectionalLight, Mesh, MeshStandardMaterial,
  PerspectiveCamera, PlaneGeometry, Scene, ShaderMaterial, SphereGeometry, Vector3, WebGLRenderer,
  ACESFilmicToneMapping, PCFSoftShadowMap, BackSide, InstancedMesh, Texture, type Material, type BufferGeometry, type Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';

const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'low-power'});
renderer.setPixelRatio(1);
renderer.setSize(innerWidth,innerHeight);
renderer.toneMapping=ACESFilmicToneMapping;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=PCFSoftShadowMap;
document.body.append(renderer.domElement);

const scene=new Scene(),world=new Group();
scene.add(world);
const camera=new PerspectiveCamera(38,innerWidth/innerHeight,.02,130);
const a=new AmbientLight(0xffffff,.52),h=new HemisphereLight(0xdfe9ff,0x918775,1.7);
const key=new DirectionalLight(0xffe2be,3.28),fill=new DirectionalLight(0x9bbbe3,.9);
scene.add(a,h,key,key.target,fill,fill.target);
key.position.set(-6.6,8,-3.5);fill.position.set(5,6,6);
key.castShadow=true;
Object.assign(key.shadow.camera,{left:-4.9,right:4.9,top:4.9,bottom:-4.9,near:.1,far:30});
key.shadow.mapSize.set(1024,1024);
key.shadow.bias=-.0003;key.shadow.normalBias=.014;

const material=new MeshStandardMaterial({color:0xb0aaa0,roughness:.96});
material.onBeforeCompile=shader=>{
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 floorWorld;')
  .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nfloorWorld=(modelMatrix*vec4(transformed,1.)).xyz;');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 floorWorld;')
  .replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=1.075-.19*smoothstep(1.8,18.,length(floorWorld.xz));');
};
const floor=new Mesh(new PlaneGeometry(150,150),material);
floor.rotation.x=-Math.PI/2;floor.position.y=-.018;floor.receiveShadow=true;scene.add(floor);

const skyUniform={top:{value:new Color()},horizon:{value:new Color()},low:{value:new Color()},night:{value:0}};
const sky=new Mesh(new SphereGeometry(80,28,20),new ShaderMaterial({
 side:BackSide,depthWrite:false,uniforms:skyUniform,
 vertexShader:`varying vec3 vDir;void main(){vDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
 fragmentShader:`varying vec3 vDir;uniform vec3 top,horizon,low;uniform float night;
  float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453123);}
  float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);}
  void main(){vec3 d=normalize(vDir);float up=d.y;vec3 c=mix(horizon,top,smoothstep(-.02,1.,up));
  c=mix(c,low,1.-smoothstep(-.31,-.04,up));
  vec2 p=d.xz*14./max(.26,d.y+.7);
  float haze=pow(max(0.,noise(p)+.25*noise(p*2.13)-.57),1.28);
  c=mix(c,c+.40*(1.-night)*haze,smoothstep(.02,.18,up));
  gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`}));
scene.add(sky);

const ktx2=new KTX2Loader().setTranscoderPath('/basis/').detectSupport(renderer);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(ktx2);
type FacilityMode='day'|'night';
type FacilitySpec={asset:string;family?:string;node?:string;nodes?:string;fitBox?:[number,number,number,number,number,number];direction?:[number,number,number];distance?:number;floor?:boolean};
type FrameStats={calls:number;triangles:number};
type ModelStats={dimensions:[number,number,number];triangles:number;meshes:number};
declare global { interface Window {
  loadFacility:(spec:FacilitySpec)=>Promise<ModelStats>;
  captureFacility:(mode:FacilityMode)=>FrameStats;
} }
let current:Object3D|undefined;
function eachMaterial(root:Object3D,fn:(m:Material,o:Mesh)=>void){root.traverse(o=>{
 if(o instanceof Mesh)for(const m of Array.isArray(o.material)?o.material:[o.material]){if(m)fn(m,o);}
});}
function release(){
 if(!current)return;
 const materials=new Set<Material>(),textures=new Set<Texture>(),geometries=new Set<BufferGeometry>();
 eachMaterial(current,(m,o)=>{
  materials.add(m);geometries.add(o.geometry);
  for(const property of Object.values(m))if(property instanceof Texture)textures.add(property);
 });
 current.removeFromParent();
 for(const x of textures)x.dispose();for(const x of materials)x.dispose();for(const x of geometries)x.dispose();
 current=undefined;
}
function fit(root:Object3D,spec:FacilitySpec){
 root.updateMatrixWorld(true);
 let fitObject:Object3D=root;
 if(spec.nodes){
  const rx=new RegExp(spec.nodes,'i'),nodes:Mesh[]=[];
  root.traverse(o=>{if(o instanceof Mesh&&rx.test(o.name))nodes.push(o);});
  if(!nodes.length)throw Error('Missing authored mesh selection '+spec.nodes);
  const clones=nodes.map(o=>{const p=o.clone(false);p.matrix.copy(o.matrixWorld);p.matrixAutoUpdate=false;return p;});
  root.clear();root.add(...clones);root.updateMatrixWorld(true);
 }else if(spec.node){
  const rx=new RegExp(spec.node,'i');
  root.traverse(o=>{if(fitObject===root&&rx.test(o.name))fitObject=o;});
  if(fitObject===root)throw Error('Missing exact focus node '+spec.node);
  // Selected storefront is a single GLB child; no hidden neighbors included.
  const p=fitObject.clone(true);
  p.matrix.copy(fitObject.matrixWorld);p.matrixAutoUpdate=false;
  root.clear();root.add(p);root.updateMatrixWorld(true);
 }
 const box=new Box3().setFromObject(root);
 if(spec.fitBox){
  const [x0,y0,z0,x1,y1,z1]=spec.fitBox;box.min.set(x0,y0,z0);box.max.set(x1,y1,z1);
 }
 const dims=box.getSize(new Vector3()),center=box.getCenter(new Vector3()),span=Math.max(dims.x,dims.y,dims.z);
 if(!Number.isFinite(span)||span<1e-8)throw Error('Asset has no finite renderable bounds');
 const scale=5.7/span;
 world.scale.setScalar(scale);
 // Elevation datum may be below or above the artwork; never alter the model.
 world.position.set(-center.x*scale,-box.min.y*scale,-center.z*scale);
 const wideX=dims.x*scale,wideZ=dims.z*scale,high=dims.y*scale;
 const look=new Vector3(0,high*(spec.family==='landscape'?.22:.47),0);
 const given:[number,number,number]=spec.direction??[.98,spec.family==='landscape'?.72:.51,1.37];
 const direction=new Vector3(...given).normalize();
 let distance=Math.max(9.45,(wideX+wideZ)*.85,high*1.82+1.7);
 const corners=[-1,1].flatMap(i=>[0,1].flatMap(j=>[-1,1].map(k=>new Vector3(i*wideX/2,j*high,k*wideZ/2))));
 const set=()=>{camera.position.copy(direction).multiplyScalar(distance).add(look);camera.lookAt(look);camera.updateMatrixWorld(true);};
 for(let i=0;i<4;i++){
  set();
  const ndc=corners.map(p=>p.clone().project(camera));
  const edge=Math.max(...ndc.map(v=>Math.max(Math.abs(v.x)/.90,Math.abs(v.y)/.86)));
  distance=Math.max(4.55,distance*Math.min(1.6,Math.max(.75,edge)));
 }
 distance*=spec.distance??1;
 set();
 return {dimensions:dims.toArray()};
}
window.loadFacility=async spec=>{
 release();
 world.position.set(0,0,0);world.scale.setScalar(1);world.updateMatrixWorld(true);
 const {scene:root}=await loader.loadAsync('/asset/'+encodeURIComponent(spec.asset));
 current=root;world.add(root);
 const metrics=fit(root,spec);
 let faces=0,meshes=0;
 eachMaterial(root,(_m,o)=>{
  if(o.userData.galleryViewCounted)return;
  o.userData.galleryViewCounted=true;meshes++;const n=o instanceof InstancedMesh?o.count:1;
  faces+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3*n;
  o.receiveShadow=true;o.castShadow=n<180;
 });
 if(!meshes)throw Error('GLB loaded, but no visible mesh primitives');
 if(faces>190000)key.castShadow=false;else key.castShadow=true;
 // Showcase floor is a studio surface, not a claim of cadastral survey.
 floor.visible=spec.floor!==false;
 return {...metrics,triangles:faces,meshes};
};
window.captureFacility=mode=>{
 const night=mode==='night';
 material.color.set(night?0x3f4754:0x9ba7a4);
 renderer.toneMappingExposure=night?1.08:.94;
 a.color.set(night?0x728dc1:0xffffff);a.intensity=night?.30:.5;
 h.color.set(night?0x8aa5d6:0xe3ebf7);h.groundColor.set(night?0x253446:0xb4ae94);h.intensity=night?1.12:1.9;
 key.color.set(night?0xf7c697:0xffead0);key.intensity=night?2.0:3.1;
 key.position.set(night?-4.6:-7,night?5:8,night?6.8:-3.5);
 fill.color.set(night?0x9cb9ff:0xb1cbed);fill.intensity=night?1.6:.82;
 skyUniform.top.value.set(night?0x10182c:0x6086ac);
 skyUniform.horizon.value.set(night?0x63718b:0xbac9cc);
 skyUniform.low.value.set(night?0x394350:0x99a6a3);skyUniform.night.value=Number(night);
 renderer.render(scene,camera);
 renderer.getContext().finish();
 return {calls:renderer.info.render.calls,triangles:renderer.info.render.triangles};
};
