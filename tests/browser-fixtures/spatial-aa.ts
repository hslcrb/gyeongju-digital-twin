import {
  BoxGeometry, Color, Mesh, MeshBasicMaterial, OrthographicCamera, PlaneGeometry, Scene, WebGLRenderer
} from 'three';
import {createSpatialAA} from '../../src/spatial-aa.ts';

const w=288,h=196;
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(1.65,devicePixelRatio));
renderer.setSize(w,h);
document.body.append(renderer.domElement);
const gl=renderer.getContext();
const aa=createSpatialAA(renderer,true);
const scene=new Scene();
scene.background=new Color(0xa8bed2);
const camera=new OrthographicCamera(-w/2,w/2,h/2,-h/2,.1,100);
camera.position.z=20;
const rect=(x:number,y:number,width:number,height:number,color:number,r=0,z=0)=>{
 const o=new Mesh(new PlaneGeometry(width,height),new MeshBasicMaterial({color}));
 o.position.set(x,y,z);o.rotation.z=r;scene.add(o);return o;
};
rect(-16,-136,450,177,0x48545e);
rect(-37,-5,87,87,0x173935,.34,1);
rect(-34,-5,79,4,0xe9b46e,.34,1.1);
rect(62,43,105,56,0x383e46,-.32,1);
rect(72,41,87,1.1,0xd9d8cb,-.32,2);
rect(81,33,80,.8,0xd9d8cb,-.32,2);
rect(-100,65,54,24,0xc6ab79,0,1);
for(let j=0;j<8;j++) rect(-119+j*5.6,65,1.4,15,0xf4f1d5,0,2);
// Equal Rec.601 luminance at display precision, but a clear red-green boundary.
rect(85,-49,98,61,0x368627,0,1);
rect(86,-49,61,29,0xc5414d,.44,2);
const moving=rect(90,-42,30,24,0xf4e6b1,.49,2);
const setup=(ratio:number)=>{renderer.setPixelRatio(ratio);renderer.setSize(w,h);};
function pixels(){
 const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight;
 const p=new Uint8Array(W*H*4);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,p);
 return p;
}
const capture=()=>renderer.domElement.toDataURL('image/png').split(',')[1];
const run=(mode:'edge'|'native')=>mode==='edge'?aa.render(scene,camera):(renderer.render(scene,camera),'native');
function area(p:Uint8Array,q:Uint8Array,W:number,H:number,where=(x:number,y:number)=>true){
 let max=0,changed=0,pixels=0,mae=0;
 for(let j=0;j<H;j++)for(let i=0;i<W;i++)if(where(i,j)){
    const k=(j*W+i)*4;let d=0;
    for(let c=0;c<3;c++)d=Math.max(d,Math.abs(p[k+c]-q[k+c]));
    changed+=Number(d>0);max=Math.max(d,max);mae+=d;pixels++;
 }
 return {max,changed,pixels,mae:mae/Math.max(1,pixels)};
}
function reference(high:Uint8Array,fw:number,fh:number,W:number,H:number){
 const down=new Uint8Array(W*H*4);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const a=Math.floor(x*fw/W),b=Math.ceil((x+1)*fw/W);
  const c=Math.floor(y*fh/H),d=Math.ceil((y+1)*fh/H);
  const sums=[0,0,0,0];
  let weight=0;
  for(let j=c;j<d;j++)for(let i=a;i<b;i++){
   const wt=(Math.min(i+1,(x+1)*fw/W)-Math.max(i,x*fw/W))*(Math.min(j+1,(y+1)*fh/H)-Math.max(j,y*fh/H));
   for(let channel=0;channel<4;channel++)sums[channel]+=wt*high[(j*fw+i)*4+channel];
   weight+=wt;
  }
  for(let ch=0;ch<4;ch++)down[(y*W+x)*4+ch]=Math.round(sums[ch]/weight);
 }
 return down;
}
const timeMedian=(n:number[])=>[...n].sort((a,b)=>a-b)[Math.floor(n.length/2)];
export const runSpatialProof=async()=>{
 const ratio=renderer.getPixelRatio();
 const readUI=()=>{
   const d=document.getElementById('ui')!;
   const {x,y,width,height}=d.getBoundingClientRect();
   return {x,y,width,height,text:d.textContent};
 };
 const uiNative=readUI(),projectionNative=camera.projectionMatrix.toArray();
 const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight;
 moving.visible=false;
 run('native');const baseline=pixels(), nativePNG=capture(),nativeCalls=renderer.info.render.calls;
 const mode=run('edge');const filtered=pixels(),edgePNG=capture(),extraCalls=renderer.info.render.calls;
 const uiEdge=readUI(),projectionEdge=camera.projectionMatrix.toArray();
 setup(ratio*4);run('native');const gt=reference(pixels(),gl.drawingBufferWidth,gl.drawingBufferHeight,W,H);
 setup(ratio);
 const detail=(x:number,y:number)=>x>=17*ratio&&x<=68*ratio&&y>159*ratio&&y<166*ratio;
 const flat=(x:number,y:number)=>x>=1&&x<14*ratio&&y>=18*ratio&&y<32*ratio;
 const quality={native:area(baseline,gt,W,H),edge:area(filtered,gt,W,H)};
 const chromaROI=(x:number,y:number)=>x>192*ratio&&x<262*ratio&&y>31*ratio&&y<64*ratio;
 const chromaQuality={native:area(baseline,gt,W,H,chromaROI),edge:area(filtered,gt,W,H,chromaROI),changed:area(baseline,filtered,W,H,chromaROI)};
 const unchanged={detail:area(baseline,filtered,W,H,detail),flat:area(baseline,filtered,W,H,flat)};
 // Render identical current state first with one AA service, and after two
 // radically different earlier frames with the same AA service.
 const states=[{x:82,y:-37,turn:0},{x:-99,y:-34,turn:-.18},{x:40,y:-47,turn:.22}];
 const apply=(i:number)=>{
   moving.visible=true;moving.position.set(states[i].x,states[i].y,2); camera.position.x=states[i].turn;
 };
 const motion=[];
 for(let i=0;i<states.length;i++){
   apply(i);run('edge');const withoutTrail=pixels();
   apply((i+1)%3);run('edge');apply((i+2)%3);run('edge');
   apply(i);run('edge');const afterTrail=pixels();
   motion.push(area(withoutTrail,afterTrail,W,H));
 }
 apply(1);run('native'); const motionNativePNG=capture();run('edge');const motionEdgePNG=capture();
 const measure=(m:'edge'|'native')=>{const t=performance.now();run(m);gl.finish();return performance.now()-t;};
 const durations={native:[] as number[],edge:[] as number[]};
 for(let i=0;i<8;i++){measure('native');measure('edge');}
 for(let i=0;i<25;i++)for(const m of (i%2?(['edge','native'] as const):(['native','edge'] as const)))durations[m].push(measure(m));
 // Force an in-budget copy error; native image must survive and next pass
 // remains disabled until the renderer signals context restoration.
 const copy=renderer.copyFramebufferToTexture;
 run('native');const desired=pixels();
 renderer.copyFramebufferToTexture=()=>{throw new Error('fixture copy failure');};
 const fallback=run('edge'),fallbackDiff=area(desired,pixels(),W,H);
 renderer.copyFramebufferToTexture=copy;
 const remains=run('edge');
 const context=gl.getExtension('WEBGL_lose_context');
 let restored='unavailable';
 if(context){
   const wait=(event:string)=>new Promise<void>((resolve,reject)=>{
     const timeout=setTimeout(()=>reject(Error(event+' not observed')),10000);
     renderer.domElement.addEventListener(event,()=>{clearTimeout(timeout);resolve()},{once:true});
   });
   const lost=wait('webglcontextlost');
   context.loseContext();await lost;
   await new Promise(r=>setTimeout(r,160));
   const ready=wait('webglcontextrestored');
   context.restoreContext();await ready;
   restored=run('edge');
 }
 // The resize gate is measured using the real drawing buffer, not just a
 // mocked device; a viewport shrink should retry without a page reload.
 setup(1);renderer.setSize(1500,1300);
 const largePixels=gl.drawingBufferWidth*gl.drawingBufferHeight;
 const largeMode=run('edge');
 setup(ratio);
 const resizedMode=run('edge');
 // Parent can consume modes without exposing renderer internals.
 return {
   requestedDevicePixelRatio:devicePixelRatio, ratio,W,H,mode,
   nativeMSAASamples:gl.getParameter(gl.SAMPLES),nativeCalls,extraCalls,
   quality,chromaQuality,unchanged,motion,fallback,fallbackDiff,remains,restored,
   ui:uiEdge,uiNative,projectionNative,projectionEdge,largePixels,largeMode,resizedMode,
   durations,median:{native:timeMedian(durations.native),edge:timeMedian(durations.edge)},
   captures:{nativePNG,edgePNG,motionNativePNG,motionEdgePNG},
 };
};

Object.assign(window,{runSpatialProof});
