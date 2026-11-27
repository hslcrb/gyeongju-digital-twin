import { Mesh,type Camera,HemisphereLight, DirectionalLight, Box3, PerspectiveCamera, Scene, Sphere, Vector3, WebGLRenderer } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { batchStaticWorldMeshRepeats } from '../../src/static-world-batches.ts';
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setClearColor(0xdde2eb);
renderer.setPixelRatio(1);
document.body.append(renderer.domElement);
const gl=renderer.getContext();
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const axes={ 'cheomseongdae.glb':[.72,.45,.7], 'hwangnam-sand-storefront.glb':[.8,.42,.65], 'road-streetscape.glb':[.55,1,1] };
const lighting=(s:Scene)=>{s.add(new HemisphereLight(0xe5eeff,0xffdfbc,2.0)); const sun=new DirectionalLight(0xffedd1,2.0);sun.position.set(.4,1,.3);s.add(sun);};
const read=()=>{const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight;const b=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,b);return b;};
const differences=(a:Uint8Array,b:Uint8Array)=>{
 let different=0,meaningful=0,max=0;
 for(let i=0;i<a.length;i+=4){
   const delta=Math.max(...[0,1,2].map(j=>Math.abs(a[i+j]-b[i+j])));
   if(delta)different++;
   if(delta>3)meaningful++;
   max=Math.max(max,delta);
 }
 return {different,meaningful,max,pixels:a.length/4};
};
const measure=(s:Scene,c:Camera)=>{
 const t=performance.now();renderer.render(s,c);gl.finish();
 return {ms:performance.now()-t,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles};
};
const piloted=(m:{camera:PerspectiveCamera;right:Vector3;scene:Scene;at:Vector3},scale:number,step:number)=>{const pos=m.camera.position.clone(); m.camera.position.addScaledVector(m.right,scale);m.camera.lookAt(m.at);const r=measure(m.scene,m.camera);m.camera.position.copy(pos);m.camera.lookAt(m.at);return {step,...r};};
export const proof=async()=>{
 const samples=[];
 for(const [asset,direction] of Object.entries(axes)){
   const {scene:root}=await loader.loadAsync('/assets/'+asset);
   const scene=new Scene();scene.add(root);lighting(scene);
   if(asset==='road-streetscape.glb')root.traverse(node=>{if(node instanceof Mesh){node.receiveShadow=true;if(/Kit|glyph|signal|plaque/i.test(node.name))node.castShadow=true;}});
   const extent=new Box3().setFromObject(root).getBoundingSphere(new Sphere());
   const bRoot=root.clone(true), bScene=new Scene();
   bScene.add(bRoot);lighting(bScene);
   const stats=batchStaticWorldMeshRepeats(asset,bRoot,{experimentalRoad:true});
   for(const [width,height] of [[390,300],[900,520]]){
     renderer.setSize(width,height);
     const camera=new PerspectiveCamera(43,width/height,Math.max(.000005,extent.radius*.001),extent.radius*30);
     const at=extent.center.clone(),distance=extent.radius*2.9;
     camera.position.copy(at).addScaledVector(new Vector3(...direction).normalize(),distance);
     camera.lookAt(at);camera.updateMatrixWorld(true);
     const right=new Vector3().setFromMatrixColumn(camera.matrix,0);
     const scenes={plain:scene,batch:bScene};
     for(let j=0;j<12;j++){measure(scene,camera);measure(bScene,camera);}
     const plain=measure(scene,camera);const pixels=read();
     const batched=measure(bScene,camera);const diff=differences(pixels,read());
     const repeated={plain:[] as ReturnType<typeof piloted>[],batch:[] as ReturnType<typeof piloted>[]};
     for(let j=0;j<15;j++){
       const order=j%2===0?(['plain','batch'] as const):(['batch','plain'] as const);
       for(const mode of order){
         const obj={camera,at,scene:scenes[mode],right};
         repeated[mode].push(piloted(obj,Math.sin(j*2.1)*extent.radius*.12,j));
       }
     }
     samples.push({asset,width,height,stats,plain,batched,diff,repeated});
   }
 }
 return {gpu:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')!.UNMASKED_RENDERER_WEBGL),samples};
};

Object.assign(window,{proof});
