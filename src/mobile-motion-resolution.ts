import type { Camera, WebGLRenderer } from 'three';

export const mobileMotionPixelRatio = 1.20;
export const idleMaxPixelRatio = 1.65;
export const mobileMotionSettleMs = 250;
export const localIdlePixelRatio = 1.25;
export const localMotionPixelRatio = 1.0;

/** Change only backing pixels; CSS, projection, and native AA remain intact. */
export function createMobileMotionResolution(renderer:Pick<WebGLRenderer,'getPixelRatio'|'setPixelRatio'>, opts:{
  coarse:()=>boolean; deviceRatio:()=>number; draw:()=>void;
  constrained?:boolean;
  setWake?:(run:()=>void,delay:number)=>ReturnType<typeof setTimeout>;
  cancelWake?:(timer:ReturnType<typeof setTimeout>)=>void; getNow?:()=>number;
}){
  const setWake=opts.setWake??setTimeout,cancelWake=opts.cancelWake??clearTimeout;
  const low=opts.constrained===true;
  const idleLimit=low?localIdlePixelRatio:idleMaxPixelRatio;
  const motionLimit=low?localMotionPixelRatio:mobileMotionPixelRatio;
  const motionEnabled=()=>low||opts.coarse();
  const clock=opts.getNow??(()=>performance.now());
  let lastPose=false,x=0,y=0,z=0,qx=0,qy=0,qz=0,qw=1,until=0;
  let wake:ReturnType<typeof setTimeout>|undefined;
  function arm(){
    if(wake!==undefined)return;
    wake=setWake(()=>{
      wake=undefined;
      if(clock()<until&&motionEnabled())arm();
      else {
        // requestAnimationFrame may provide a timestamp from just before the wake.
        // Clear the completed motion window instead of leaving one stale low frame.
        until=0;
        opts.draw();
      }
    },Math.max(0,until-clock()));
  }
  function sync(now=clock()){
    const idle=Math.min(idleLimit,opts.deviceRatio()||1);
    const during=motionEnabled()&&idle>motionLimit&&now<until;
    const ratio=during?motionLimit:idle;
    if(renderer.getPixelRatio()!==ratio)renderer.setPixelRatio(ratio);
    return during?'mobile-motion':'idle-quality';
  }
  function frame(pose:Pick<Camera,'position'|'quaternion'>,now=clock()){
    const p=pose.position,q=pose.quaternion;
    const moved=lastPose&&(Math.abs(p.x-x)+Math.abs(p.y-y)+Math.abs(p.z-z)>1e-7
      ||1-Math.abs(qx*q.x+qy*q.y+qz*q.z+qw*q.w)>1e-9);
    lastPose=true;x=p.x;y=p.y;z=p.z;qx=q.x;qy=q.y;qz=q.z;qw=q.w;
    if(moved&&motionEnabled()&&opts.deviceRatio()>motionLimit){
      until=now+mobileMotionSettleMs;
      arm();
    }
    return sync(now);
  }
  return {frame,sync,dispose(){if(wake!==undefined)cancelWake(wake);wake=undefined;}};
}
