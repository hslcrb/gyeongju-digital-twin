export type Point=[number,number,number];
export type CircuitSource={version:number;closed:boolean;stationIndex:number;points:number[][];ups?:number[][]};
type Phase='docked'|'countdown'|'running'|'arrived';
export const COUNTDOWN_MS=4000;
export function createCircuit(input:CircuitSource){
  const {points,stationIndex}=input;
  if(input.version!==1||!input.closed||points.length<4||!Number.isInteger(stationIndex)||stationIndex<0||
    stationIndex>=points.length||points.some(p=>p.length!==3||!p.every(Number.isFinite)))throw Error('Invalid Draken loop');
  const normals=input.ups;
  if(normals&&(normals.length!==points.length||normals.some(v=>v.length!==3||
    !v.every(Number.isFinite)||Math.abs(Math.hypot(...v)-1)>.03)))throw Error('Invalid Draken cross sections');
  const ups=normals?[...normals.slice(stationIndex),...normals.slice(0,stationIndex)] as Point[]:undefined;
  if(ups)ups.push(ups[0]);
  const loop=[...points.slice(stationIndex),...points.slice(0,stationIndex)] as Point[];
  loop.push(loop[0]);
  const marks=[0];
  for(let i=1;i<loop.length;i++){
    const [x,y,z]=loop[i], prev=loop[i-1];
    const gap=Math.hypot(x-prev[0],y-prev[1],z-prev[2]);
    if(gap<.00000001)throw Error('Duplicate Draken rail sample');
    marks.push(marks[i-1]+gap);
  }
  const length=marks[marks.length-1];
  function interpolate(distance:number,field:Point[],out:Point){

    // Wrap both locomotive and the following coach at the same seam, without a second end node.
    const s=distance===length?0:((distance%length)+length)%length;
    let lo=0,hi=marks.length-1;
    while(hi-lo>1){const mid=(lo+hi)>>>1;if(marks[mid]<=s)lo=mid;else hi=mid;}
    const t=(s-marks[lo])/(marks[hi]-marks[lo]);
    for(let k=0;k<3;k++)out[k]=field[lo][k]+(field[hi][k]-field[lo][k])*t;
    return out;
  }
  return {length,sample(distance:number,out:Point=[0,0,0]){return interpolate(distance,loop,out);},
    sampleUp(distance:number,out:Point){if(ups)return interpolate(distance,ups,out);out[0]=0;out[1]=1;out[2]=0;return out;}};

}
export function createRideClock(length:number){
  if(!Number.isFinite(length)||length<=0)throw Error('Invalid Draken ride distance');
  // Visual pace in scene units; it is not real ride operating data.
  const acceleration=.005, ramp=Math.min(.027/acceleration,Math.sqrt(length/acceleration));
  const speed=acceleration*ramp, rampDistance=speed*ramp/2;
  const cruise=Math.max(0,(length-2*rampDistance)/speed);
  const finish=2*ramp+cruise;
  let startTime:number|undefined;
  function snapshot(now:number):{phase:Phase;distance:number;remaining:number}{
    if(startTime===undefined)return {phase:'docked',distance:0,remaining:0};
    const time=(now-startTime-COUNTDOWN_MS)/1000;
    if(time<0)return {phase:'countdown',distance:0,remaining:Math.min(4,Math.ceil(-time))};
    if(time>=finish)return {phase:'arrived',distance:length,remaining:0};
    const distance=time<ramp?acceleration*time*time/2:time<ramp+cruise?
      rampDistance+speed*(time-ramp):length-acceleration*(finish-time)**2/2;
    return {phase:'running',distance,remaining:0};
  }
  return {snapshot,start(now:number){
    const phase=snapshot(now).phase;
    if(phase!=='docked'&&phase!=='arrived')return false;
    startTime=now;return true;
  }};
}
