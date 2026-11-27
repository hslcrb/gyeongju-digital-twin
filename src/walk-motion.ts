import {Vector3} from 'three';

export const walkEye=.00162;
export const walkRadius=.00027;
const leg=.00034, torso=.00088, head=.00157;
const maxStep=.00027,maxDrop=.00042,maxSegment=.00013;
const gradeDistance=.0005,maximumGrade=.80;
export type WalkBlock='water'|'unmapped'|'protected'|'steep'|'drop'|'solid';
export type WalkSample={height:number;blocked?:WalkBlock;grass?:boolean};
export type WalkSupport=(x:number,z:number,maxGround?:number)=>WalkSample|undefined;
export type WalkSolid=(from:Vector3,delta:Vector3,radius?:number)=>number;

export function walkCameraNear(fov:number,aspect:number,zoom=1){
  const v=Math.tan(fov*Math.PI/360)/Math.max(zoom,1e-3);
  return Math.min(.00014,.97*walkRadius/Math.hypot(1,v,v*aspect));
}
const from=new Vector3(),delta=new Vector3();
function sweepBody(x:number,z:number,ground:number,dx:number,dy:number,dz:number,stop?:WalkSolid){
  if(!stop)return true;
  for(const offset of [leg,torso,head]){
    if(stop(from.set(x,ground+offset,z),delta.set(dx,dy,dz),walkRadius)<1)return false;
  }
  return true;
}
/** Bounded ground movement, not a path/name allowlist. The world height is in display km. */
export function advanceWalk(eye:Vector3,dx:number,dz:number,support:WalkSupport,stop?:WalkSolid){
  if(!Number.isFinite(dx+dz))return {moved:false,obstacle:'unmapped' as WalkBlock};
  const initialX=eye.x,initialZ=eye.z;
  let obstacle:WalkBlock|undefined;
  const distance=Math.hypot(dx,dz);
  const n=Math.max(1,Math.ceil(distance/maxSegment));
  const sx=dx/n,sz=dz/n;
  function move(x:number,z:number,stepX:number,stepZ:number,g:number){
    const start=support(x,z,g+maxStep);
    if(!start)return {block:'unmapped' as WalkBlock};
    if(start.blocked)return {block:start.blocked};
    if(Math.abs(start.height-g)>maxStep)return {block:(start.height>g?'steep':'drop') as WalkBlock};
    const floor=start.height;
    const target=support(x+stepX,z+stepZ,floor+maxStep);
    if(!target)return {block:'unmapped' as WalkBlock};
    if(target.blocked)return {block:target.blocked};
    if(target.height-floor>maxStep)return {block:'steep' as WalkBlock};
    if(floor-target.height>maxDrop)return {block:'drop' as WalkBlock};
    const d=Math.hypot(stepX,stepZ);
    if(d>0){
      const tx=x+stepX/d*gradeDistance,tz=z+stepZ/d*gradeDistance;
      const ahead=support(tx,tz,floor+gradeDistance);
      if(ahead&&!ahead.blocked&&ahead.height-floor>gradeDistance*maximumGrade&&target.height-floor>.000015)
        return {block:'steep' as WalkBlock};
    }
    const high=Math.max(g,floor,target.height);
    if(!sweepBody(x,z,g,0,high-g,0,stop)||
       !sweepBody(x,z,high,stepX,0,stepZ,stop)||
       !sweepBody(x+stepX,z+stepZ,high,0,target.height-high,0,stop))
      return {block:'solid' as WalkBlock};
    eye.set(x+stepX,target.height+walkEye,z+stepZ);
    return {floor:target};
  }
  let floor:WalkSample|undefined;
  for(let i=0;i<n;i++){
    const x=eye.x,z=eye.z,g=eye.y-walkEye;
    const a=move(x,z,sx,sz,g);
    if(a.floor){floor=a.floor;continue;}
    obstacle=a.block;
    if((a.block==='solid'||a.block==='steep')&&sx&&sz){
      const slide=Math.abs(sx)>Math.abs(sz)?[[sx,0],[0,sz]]:[[0,sz],[sx,0]];
      for(const [dx,dz] of slide){
        const hit=move(x,z,dx,dz,g);
        if(hit.floor){floor=hit.floor;break;}
      }
    }
    break;
  }
  return {moved:eye.x!==initialX||eye.z!==initialZ,obstacle,floor};
}

/** Only snap to an exposed patch reachable from above, never inside a closed shell. */
export function walkStart(origin:Vector3,support:WalkSupport,stop?:WalkSolid){
  const rings=[0,.002,.005,.010,.018,.030,.055,.095,.16];
  for(const r of rings)for(let i=0;i<(r?8:1);i++){
    const t=i*Math.PI/4;
    const x=origin.x+Math.cos(t)*r,z=origin.z+Math.sin(t)*r;
    const floor=support(x,z,origin.y+.001);
    if(!floor||floor.blocked||!Number.isFinite(floor.height))continue;
    // A 2m dry patch avoids spawning on a steep mast, edge, or thin ledge.
    if([[.0004,0],[-.0004,0],[0,.0004],[0,-.0004]].some(([dx,dz])=>{
      const other=support(x+dx,z+dz,floor.height+.0005);
      return !other||!!other.blocked||Math.abs(other.height-floor.height)>.00043;
    }))continue;
    // The flight eye may already be just under a bridge. Do not cross a
    // roof descending from a city/landmark orbit view to enter walking mode.
    const start=origin.y>=floor.height+walkEye?origin.y:floor.height+walkEye+.004;
    const eyeY=floor.height+walkEye;
    if(stop&&stop(from.set(x,start,z),delta.set(0,eyeY-start,0),walkRadius)<1)continue;
    if(!sweepBody(x,z,floor.height,0,.00008,0,stop))continue;
    return new Vector3(x,eyeY,z);
  }
}
