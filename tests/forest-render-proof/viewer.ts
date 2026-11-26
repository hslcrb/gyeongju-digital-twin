import {AmbientLight,Color,DirectionalLight,Group,PerspectiveCamera,Scene,Vector3,WebGLRenderer} from 'three';
import {readForest} from '../../src/gyeongju-forest-data';
const variant=new URL(location.href).searchParams.get('variant');
const loader=variant==='base'?await import('./forest-baseline'):await import('../../src/gyeongju-forest');
const scene=new Scene(),root=new Group(),camera=new PerspectiveCamera(58,innerWidth/innerHeight,.001,150);
scene.background=new Color('#adc3d1');scene.add(root,new AmbientLight(0xe8e8e7,1.40));
const light=new DirectionalLight(0xffdfa0,2.3);light.position.set(-2,4,1);scene.add(light);
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);document.body.append(renderer.domElement);
const pending=new Map<string,Promise<ArrayBuffer>>();
const load=(f:string)=>{let p=pending.get(f);if(!p){p=fetch('/'+f).then(r=>{if(!r.ok)throw Error(f);return r.arrayBuffer()});pending.set(f,p)}return p};
const field=readForest(await load('gyeongju-forest.bin'));
const forest=await loader.createGyeongjuForest({root,renderer,load,draw:()=>{},report:(x:string)=>{document.body.dataset.tier=x}});
const entry=(()=>{
  const target=[12500,-3600];let best:[number,number,number]=[0,0,Infinity];
  for(let i=44;i<field.cols-40;i+=5)for(let j=45;j<field.rows-40;j+=5){
    if(!field.covered(i,j)||!field.covered(i+4,j)||!field.covered(i,j-4))continue;
    const x=field.x0+(i+.5)*field.cell,y=field.y0+(j+.5)*field.cell;
    const d=Math.hypot(x-target[0],y-target[1]);
    if(d<best[2])best=[x,y,d];
  }
  return best;
})();
const cameraAt=(dx:number,h:number,turn:number)=>{
  const [x,y]=entry;
  camera.position.set((x+dx)*.001,(field.height(x+dx,y)+h)*.001,-y*.001);
  camera.lookAt(camera.position.clone().add(new Vector3(Math.sin(turn),-.19,-Math.cos(turn))));
  camera.updateMatrixWorld();
};
cameraAt(0,22,0);forest.update(camera);renderer.render(scene,camera);
const frame=()=>new Promise(requestAnimationFrame);
const gl=renderer.getContext();
(globalThis as any).probe=async(type:string)=>{
  const updates:number[]=[],draws:number[]=[],triangles:number[]=[],calls:number[]=[],joins:string[]=[];
  for(let i=0;i<16;i++){
    const turns=.19*i;
    cameraAt(type==='move'?25*i:0,type==='aerial'?850:22,turns);
    await frame();
    const a=performance.now();forest.update(camera);const b=performance.now();
    renderer.render(scene,camera);gl.finish();const c=performance.now();
    if(i>3){updates.push(b-a);draws.push(c-b);triangles.push(renderer.info.render.triangles);calls.push(renderer.info.render.calls);
      joins.push(Object.values(forest.stats).join('/'))}
  }
  cameraAt(0,type==='aerial'?850:22,0);forest.update(camera);renderer.render(scene,camera);gl.finish();
  return {updates,draws,triangles,calls,joins,entry};
};
