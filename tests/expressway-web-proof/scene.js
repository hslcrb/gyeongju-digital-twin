import {Scene,Color,WebGLRenderer,AmbientLight,DirectionalLight,PerspectiveCamera,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {installExpresswayAsphalt} from './expressway-furniture-materials';
const q=new URL(location.href).searchParams, route=q.get('route')||'1', after=q.has('after');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [district,host,detailed,views]=await Promise.all([
 loader.loadAsync('gyeongju.glb'),loader.loadAsync('gyeongju-expressways.glb'),
 after?loader.loadAsync('gyeongju-expressway-furniture.glb'):undefined,
 fetch('expressway-sample-views.json').then(r=>r.json())
]);
const view=views[route];
district.scene.traverse(o=>{if(o.isMesh&&!/Copernicus.?DSM/.test(o.name))o.visible=false;});
const matRoot=host.scene.getObjectByName('Expressway_Marking_'+route);if(after){
 host.scene.traverse(o=>{if(/^Expressway_Marking_(?:1|20|65)$/.test(o.name))o.visible=false;});
 installExpresswayAsphalt(host.scene);
}
const scene=new Scene();scene.background=new Color(.45,.62,.77);
scene.add(district.scene,host.scene,new AmbientLight(0xe4edff,1.8));
if(detailed)scene.add(detailed.scene);
const light=new DirectionalLight(0xfff2d7,2.5);light.position.set(.7,2,-1);scene.add(light);
const camera=new PerspectiveCamera(49,innerWidth/innerHeight,.00025,20);
const [x,n,z]=view.target,[a,b]=view.axis;
const origin=new Vector3(x/1000,z/1000,-n/1000);
const look=origin.clone().add(new Vector3(18*a/1000,0,-18*b/1000));
camera.position.copy(origin).add(new Vector3((-31*a-23*b)/1000,.023,(31*b-23*a)/1000));
camera.lookAt(look);
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);
document.body.appendChild(renderer.domElement);renderer.render(scene,camera);
window.expresswayProof={route,after,hostMarkVisible:matRoot.visible,delta:detailed?.scene.visible===true,nativePaintParents:detailed?.scene.children.filter(x=>/^Expressway_Marking_/.test(x.name)).length};
