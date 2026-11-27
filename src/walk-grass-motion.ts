/** Display world uses km. Samples are positive permission, not just a DSM. */
export type WalkGrassSurface=(x:number,z:number)=>number|undefined;
export type GrassTuft={x:number;y:number;z:number;yaw:number;size:number;drive:number;phase:number;start:number};
export const walkGrassLife=930;
export const walkGrassCapacity=56;
const spacing=.00037;
const finite=(n:number|undefined):n is number=>typeof n==='number'&&Number.isFinite(n);
const footprintSamples=Array.from({length:8},(_,i)=>[Math.cos(i*Math.PI/4),Math.sin(i*Math.PI/4)] as const);
const scatter=[
  [-.10,-.04], [.12,-.11], [-.23,-.23], [.24,-.26], [.03,-.30], [-.12,.21], [.16,.17]
] as const;
export function grassContactLife(ageMs:number){
  const t=Math.min(1,Math.max(0,ageMs/walkGrassLife));
  return (1-t)**2;
}
export function createGrassTrail(){
  let distance=0,sequence=0;
  const active:GrassTuft[]=[];
  function expire(now:number){
    const remove=active.findIndex(v=>now-v.start<walkGrassLife);
    const count=remove<0?active.length:remove;
    if(count)active.splice(0,count);
    return count>0;
  }
  function add(x:number,y:number,z:number,dx:number,dz:number,now:number,surface?:WalkGrassSurface){
    const amount=Math.hypot(dx,dz);
    // No footsteps for teleports, vertical movement, or invalid coordinates.
    if(!Number.isFinite(x+y+z+amount+now)||amount>.002){distance=0;return false;}
    if(!surface||amount<.000001)return false;
    distance+=amount;
    if(distance<spacing)return false;
    distance%=spacing;
    const center=surface(x,z);
    if(!finite(center)||Math.abs(center-y)>.00032)return false;
    const ux=dx/amount,uz=dz/amount,baseAngle=Math.atan2(ux,uz);
    const index=++sequence,left=index%2===0;
    const m=left?1:-1;
    let changed=expire(now),k=0;
    for(const [off,along] of scatter){
      const across=(off+m*.076)*.001;
      const step=along*.001;
      const px=x+ux*step+uz*across,pz=z+uz*step-ux*across;
      const py=surface(px,pz),salt=(index*13+k*23)%19/18,size=.70+salt*.32;
      // Confirm the approximate swept blade silhouette near an edge, not
      // just where the root goes. Roads/water need not host visual tips.
      const radius=.00034*size;
      if(!finite(py)||Math.abs(py-center)>.00019||footprintSamples.some(([a,b])=>{
        const h=surface(px+a*radius,pz+b*radius);
        return !finite(h)||Math.abs(h-py)>.00019;
      })){k++;continue;}
      if(active.length===walkGrassCapacity)active.shift();
      active.push({x:px,y:py+.000009,z:pz,yaw:baseAngle+(salt-.5)*1.16,
        size,drive:(.76+salt*.22)*(off>=0?1:-1),phase:salt, start:now});
      changed=true;k++;
    }
    return changed;
  }
  function clear(){distance=0;active.length=0;}
  return {active,add,expire,clear};
}
