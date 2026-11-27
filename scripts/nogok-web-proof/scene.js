import {Scene,Color,WebGLRenderer,Vector3,AmbientLight,DirectionalLight,OrthographicCamera} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {setNogokRailReplacement} from './nogok-rail-ownership.ts';
const q=new URL(location.href).searchParams;const after=q.has('after'),track=q.has('track');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [world,roads,bridge,proof]=await Promise.all([
 loader.loadAsync('gyeongju.glb'),loader.loadAsync('road-network-southwest.glb'),
 after?loader.loadAsync('nogok-rail-bridge.glb'):null,fetch('nogok-rail-bridge-metrics.json').then(r=>r.json())
]);
const rail=world.scene.getObjectByName('rail');
world.scene.traverse(o=>{if(o.isMesh&&!/Copernicus.?DSM|^rail$/.test(o.name))o.visible=false});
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
window.nogokProof={after,success,roadVisible:roads.scene.visible,railIndexCount:rail.geometry.getIndex().count,bridgeVisible:bridge?.scene.visible===true};
