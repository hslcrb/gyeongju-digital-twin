import{Scene,Color,WebGLRenderer,Mesh,MeshStandardMaterial,AmbientLight,DirectionalLight,PerspectiveCamera}from'three';
import{GLTFLoader}from'three/addons/loaders/GLTFLoader.js';
import{MeshoptDecoder}from'three/addons/libs/meshopt_decoder.module.js';
import{createFlightTerrain}from'../../src/flight-terrain.ts';
import{createFlightSolids}from'../../src/flight-solids.ts';
import{createFreeFlight}from'../../src/free-flight.ts';
const map=document.querySelector<HTMLElement>('#map');
const canvas=map?.querySelector('canvas'),button=map?.querySelector('button'),hint=map?.querySelector<HTMLElement>('#hint');
if(!map||!canvas||!button||!hint)throw Error('Missing flight fixture controls');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const scene=new Scene();scene.background=new Color('#9ab1ba');
const [base,grade,school]=await Promise.all(['gyeongju.glb','geunhwa-continuous-grade.glb','geunhwa-middle-exterior.glb'].map(async n=>(await loader.loadAsync('/assets/'+n)).scene));
base.traverse(o=>{
 if(!(o instanceof Mesh))return;
 if(!/Copernicus.?DSM/.test(o.name)){o.visible=false;return;}
 if(!(o.material instanceof MeshStandardMaterial))throw Error('Unexpected flight terrain material');
 const mat=o.material.clone();o.material=mat;
 mat.onBeforeCompile=s=>{
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 gx;').replace('#include <worldpos_vertex>','#include <worldpos_vertex>\ngx=(modelMatrix*vec4(transformed,1.)).xz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 gx;').replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(gx.x>1.31025 && gx.x<1.52975 && gx.y>-4.44975 && gx.y<-4.26525) discard;');
 };
});
scene.add(base,school,grade,new AmbientLight('#b5c9db',1.5));
const key=new DirectionalLight('#ffebcc',2.25);key.position.set(1.45,.25,-4.62);scene.add(key);
const terrain=createFlightTerrain(),solids=createFlightSolids();terrain.add(base);terrain.add(grade,{asset:'geunhwa-continuous-grade.glb'});terrain.add(school,{asset:'geunhwa-middle-exterior.glb'});solids.add(school);
const camera=new PerspectiveCamera(50,innerWidth/innerHeight,.00035,30);camera.position.set(1.430,.101,-4.417);camera.lookAt(1.430,.101,-4.385);
const renderer=new WebGLRenderer({canvas,antialias:true});renderer.setSize(innerWidth,innerHeight);
const draw=()=>renderer.render(scene,camera);
const flight=createFreeFlight({camera,canvas,map,button,hint,terrain,solids,draw,orbit(){}});
flight.sync();draw();map.dataset.ready='true';
