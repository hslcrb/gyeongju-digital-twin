import {InstancedMesh,BoxGeometry,Color,DirectionalLight,Group,HemisphereLight,Mesh,MeshLambertMaterial,PerspectiveCamera,Scene,Vector3,WebGLRenderer} from 'three';
import {createWalkGrass} from '../../src/walk-grass';
const canvas=document.querySelector<HTMLCanvasElement>('canvas')!,r=new WebGLRenderer({canvas,antialias:true,logarithmicDepthBuffer:true,preserveDrawingBuffer:true});
r.setSize(900,540);
const scene=new Scene();scene.background=new Color(0x90a9b9);
const root=new Group();scene.add(root);
const cam=new PerspectiveCamera(45,900/540,.00006,.08);cam.position.set(.00104,.00183,.00324);cam.lookAt(0,0,-.00014);
function plane(w:number,d:number,x:number,hex:number){const m=new Mesh(new BoxGeometry(w,.00012,d),new MeshLambertMaterial({color:hex}));m.position.set(x,-.00006,0);scene.add(m);}
plane(.011,.021,-.0055,0x53633b);
plane(.011,.021,.0055,0x525657);
const sun=new DirectionalLight(0xffeed1,2.25);sun.position.set(-.001,.008,.006);scene.add(sun,new HemisphereLight(0xdfedff,0x65532c,1.05));
const effect=createWalkGrass(root,()=>{});
const surface=(x:number,z:number)=>x<0&&z>-.005&&z<.005?0:undefined;
effect.setSurface(surface);
function picture(){
 r.render(scene,cam);const b=root.children[0];if(!(b instanceof InstancedMesh))throw Error('Grass batch missing');
 const m=new Vector3(),v=b.instanceMatrix.array;let asphalt=0;
 for(let k=0;k<b.count;k++)if(v[k*16+12]>=0)asphalt++;
 return {draws:r.info.render.calls,triangles:r.info.render.triangles,batchCount:root.children.length,count:b.count,asphalt,img:canvas.toDataURL('image/png').split(',')[1]};
}
export const runGrass=()=>{
 const before=picture();
 effect.step(.00035,0,.00070,0,-.00045);const onRoad=picture();
 effect.step(-.00045,0,.00060,0,-.00043);
 effect.step(-.00038,0,.00020,0,-.00043);
 effect.step(-.00033,0,-.00023,0,-.00043);
 effect.step(-.00019,0,-.00058,0,-.00043);
 const t=performance.now(),touching=effect.frame(t+75),press=picture(),relaxing=effect.frame(t+340),relax=picture(),
    done=effect.frame(t+1050),after=picture();
 return {before,onRoad,press,relax,after,touching,relaxing,done,samples:r.getContext().getParameter(r.getContext().SAMPLES)};
};

Object.assign(window,{runGrass});
