import {Scene,Color,WebGLRenderer,Mesh,Vector3,AmbientLight,DirectionalLight,OrthographicCamera} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {setNogokRailReplacement,type NogokProof} from '../../src/nogok-rail-ownership.ts';
const q=new URL(location.href).searchParams;const after=q.has('after'),track=q.has('track');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [world,roads,bridge,proof]=await Promise.all([
 loader.loadAsync('/assets/gyeongju.glb'),loader.loadAsync('/assets/road-network-southwest.glb'),
 after?loader.loadAsync('/assets/nogok-rail-bridge.glb'):null,fetch('/data/nogok-rail-bridge-metrics.json').then(async r=>{if(!r.ok)throw Error('Missing Nogok metrics');const raw:unknown=await r.json();return parseProof(raw);})
]);
const rail=world.scene.getObjectByName('rail');
if(!(rail instanceof Mesh))throw Error('Missing rail fixture mesh');
world.scene.traverse(o=>{if(o instanceof Mesh&&!/Copernicus.?DSM|^rail$/.test(o.name))o.visible=false});
const success=setNogokRailReplacement(world.scene,proof,after);
const scene=new Scene();scene.background=new Color(0xb8c9d0);
scene.add(world.scene,roads.scene);if(bridge)scene.add(bridge.scene);
scene.add(new AmbientLight(0xaebcd5,1.05));
const sun=new DirectionalLight(0xffedcc,2.75);sun.position.set(-1.1,1,10.26);scene.add(sun);
const render=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});render.setSize(innerWidth,innerHeight);document.body.appendChild(render.domElement);
const h=track?.16:.101;
const width=h*innerWidth/innerHeight,camera=new OrthographicCamera(-width/2,width/2,h/2,-h/2,.001,2);
if(track){camera.position.set(-.585,.235,10.169);camera.lookAt(new Vector3(-.636,.137,10.073));}
else {camera.position.set(-.638,.188,10.176);camera.lookAt(new Vector3(-.651,.135,10.070));}
render.render(scene,camera);
window.nogokProof={after,success,roadVisible:roads.scene.visible,railIndexCount:rail.geometry.getIndex()?.count??0,bridgeVisible:bridge?.scene.visible===true};

function parseProof(value:unknown):NogokProof {
 if(!value||typeof value!=='object')throw Error('Invalid Nogok proof');
 const o=value as Record<string,unknown>;
 const ints=(x:unknown):x is number[]=>Array.isArray(x)&&x.every((i:unknown)=>Number.isInteger(i));
 if(typeof o.regionalRailName!=='string'||typeof o.regionalRailVertexCount!=='number'||
    typeof o.regionalIndexCount!=='number'||!ints(o.replacedFaceIds)||!ints(o.replacedIndices))throw Error('Invalid Nogok proof');
 return {regionalRailName:o.regionalRailName,regionalRailVertexCount:o.regionalRailVertexCount,
  regionalIndexCount:o.regionalIndexCount,replacedFaceIds:o.replacedFaceIds,replacedIndices:o.replacedIndices};
}
