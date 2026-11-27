import type { Camera, WebGLRenderer } from 'three';

export const mobileMotionPixelRatio = 1.20;
export const idleMaxPixelRatio = 1.65;
export const mobileMotionSettleMs = 250;

/** Change only backing pixels; CSS, projection, and native AA remain intact. */
export function createMobileMotionResolution(renderer:Pick<WebGLRenderer,'getPixelRatio'|'setPixelRatio'>, opts:{
  coarse:()=>boolean; deviceRatio:()=>number; draw:()=>void;
  setWake?:(run:()=>void,delay:number)=>ReturnType<typeof setTimeout>;
  cancelWake?:(timer:ReturnType<typeof setTimeout>)=>void; getNow?:()=>number;
}){
  const setWake=opts.setWake??setTimeout,cancelWake=opts.cancelWake??clearTimeout;
  const clock=opts.getNow??(()=>performance.now());
  let lastPose=false,x=0,y=0,z=0,qx=0,qy=0,qz=0,qw=1,until=0;
  let wake:ReturnType<typeof setTimeout>|undefined;
  function arm(){
    if(wake!==undefined)return;
    wake=setWake(()=>{
      wake=undefined;
      if(clock()+1<until&&opts.coarse())arm();
      else opts.draw();
    },Math.max(0,until-clock()));
  }
  function sync(now=clock()){
    const idle=Math.min(idleMaxPixelRatio,opts.deviceRatio()||1);
    const during=opts.coarse()&&idle>mobileMotionPixelRatio&&now<until;
    const ratio=during?mobileMotionPixelRatio:idle;
    if(renderer.getPixelRatio()!==ratio)renderer.setPixelRatio(ratio);
    return during?'mobile-motion':'idle-quality';
  }
  function frame(pose:Pick<Camera,'position'|'quaternion'>,now=clock()){
    const p=pose.position,q=pose.quaternion;
    const moved=lastPose&&(Math.abs(p.x-x)+Math.abs(p.y-y)+Math.abs(p.z-z)>1e-7
      ||1-Math.abs(qx*q.x+qy*q.y+qz*q.z+qw*q.w)>1e-9);
    lastPose=true;x=p.x;y=p.y;z=p.z;qx=q.x;qy=q.y;qz=q.z;qw=q.w;
    if(moved&&opts.coarse()&&opts.deviceRatio()>mobileMotionPixelRatio){
      until=now+mobileMotionSettleMs;
      arm();
    }
    return sync(now);
  }
  return {frame,sync,dispose(){if(wake!==undefined)cancelWake(wake);wake=undefined;}};
}
