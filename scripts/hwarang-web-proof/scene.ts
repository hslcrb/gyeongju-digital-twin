import{Scene,Color,Mesh,Material,WebGLRenderer,Vector3,Vector4,AmbientLight,DirectionalLight,OrthographicCamera}from'three';
import{GLTFLoader}from'three/addons/loaders/GLTFLoader.js';
import{MeshoptDecoder}from'three/addons/libs/meshopt_decoder.module.js';
const after=new URL(location.href).searchParams.has('after');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const scene=new Scene();scene.background=new Color(.59,.71,.83);
const [world,roads,hall]=await Promise.all(['gyeongju.glb','road-network-central.glb',after?'hwarang-village-hall-grade.glb':'hwarang-village-hall.glb'].map(async s=>(await loader.loadAsync(s)).scene));
const cut=after?new Vector4(-3.110,-3.405,-2.715,-3):new Vector4(-2.981,-3.248,-2.863,-3.143);
world.traverse(o=>{
 if(!(o instanceof Mesh))return;
 if(/^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|footway|service|pedestrian|living_street)/.test(o.name)){
   o.visible=false;return
 }
 if(/Copernicus.?DSM/.test(o.name)){
  const clone=(material:Material)=>{const m=material.clone();
  m.onBeforeCompile=s=>{
   s.uniforms.inlay={value:cut};
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 gx;').replace('#include <worldpos_vertex>','#include <worldpos_vertex>\ngx=(modelMatrix*vec4(transformed,1.)).xz;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 gx;uniform vec4 inlay;').replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(gx.x>inlay.x&&gx.x<inlay.z&&gx.y>inlay.y&&gx.y<inlay.w)discard;');
  };m.needsUpdate=true;return m;};
  o.material=Array.isArray(o.material)?o.material.map(clone):clone(o.material);
 }
});
const approach=hall.getObjectByName('Hwarang_Mapped_VisitorApproach_971088526');
if(!approach)throw Error('Missing authored Hwarang road approach');
if(after)approach.visible=false;
scene.add(world,roads,hall,new AmbientLight(0xd3e5ff,.8));
const sun=new DirectionalLight(0xffe5c8,2.2);sun.position.set(-2.5,.68,-3.5);scene.add(sun);
const render=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
render.setSize(innerWidth,innerHeight);document.body.append(render.domElement);
const w=.265,h=w*innerHeight/innerWidth;if(innerWidth<550){/* narrower reference height; keeps immersive room */}
const largest=innerWidth<550?.254:h,ww=largest*innerWidth/innerHeight;
const c=new OrthographicCamera(-ww/2,ww/2,largest/2,-largest/2,.001,2);
c.position.set(-2.711,.298,-3.066);c.lookAt(new Vector3(-2.927,.181,-3.197));
render.render(scene,c);
window.hwarangGradeProof={after,verifiedRoadVisible:roads.visible,approximateLocalRoadVisible:approach.visible};

declare global { interface Window { hwarangGradeProof?: { after:boolean;verifiedRoadVisible:boolean;approximateLocalRoadVisible:boolean } } }
