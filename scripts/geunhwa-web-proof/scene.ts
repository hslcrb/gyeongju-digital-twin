import{Scene,Color,WebGLRenderer,Mesh,MeshStandardMaterial,Vector4,AmbientLight,DirectionalLight,OrthographicCamera}from'three';
import{GLTFLoader}from'three/addons/loaders/GLTFLoader.js';
import{MeshoptDecoder}from'three/addons/libs/meshopt_decoder.module.js';
const after=new URL(location.href).searchParams.has('after');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const scene=new Scene();scene.background=new Color(.59,.71,.83);
const load=async (name:string)=>(await loader.loadAsync('/assets/'+name)).scene;
const [world,school,road,inlay]=await Promise.all([load('gyeongju.glb'),load('geunhwa-middle-exterior.glb'),load('road-network-northeast.glb'),after?load('geunhwa-continuous-grade.glb'):null]);
const cut=after?new Vector4(1.31025,-4.44975,1.52975,-4.26525):new Vector4(1.333,-4.424,1.517,-4.295);
world.traverse(o=>{
 if(o instanceof Mesh&&/^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|footway|service|pedestrian|living_street)/.test(o.name)){
   o.visible=false;return
 }
 if(o instanceof Mesh&&/Copernicus.?DSM/.test(o.name)){
  if(!(o.material instanceof MeshStandardMaterial))throw Error('Unexpected school terrain material');
  const m=o.material.clone();o.material=m;
  m.onBeforeCompile=s=>{
   s.uniforms.inlay={value:cut};
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 gx;').replace('#include <worldpos_vertex>','#include <worldpos_vertex>\ngx=(modelMatrix*vec4(transformed,1.)).xz;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 gx;uniform vec4 inlay;').replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(gx.x>inlay.x&&gx.x<inlay.z&&gx.y>inlay.y&&gx.y<inlay.w)discard;');
  };m.needsUpdate=true;
 }
});
scene.add(world,school,road);if(inlay)scene.add(inlay);
scene.add(new AmbientLight(0xb6c3d8,1.8));const light=new DirectionalLight(0xffefd9,2.4);light.position.set(1.2,1,1.6);scene.add(light);
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.appendChild(renderer.domElement);
const aspect=innerWidth/innerHeight;const h=.17*Math.max(1,1/aspect);
const camera=new OrthographicCamera(-h*aspect/2,h*aspect/2,h/2,-h/2,.01,2);
camera.position.set(1.49,.210,-4.59);camera.lookAt(1.427,.090,-4.378);
renderer.setSize(innerWidth,innerHeight);renderer.render(scene,camera);
window.geunhwaGradeProof={after,verifiedSchoolVisible:school.visible,verifiedNortheastVisible:road.visible,continuousInlayVisible:!!inlay};
