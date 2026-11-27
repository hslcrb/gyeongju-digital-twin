import {advanceWalk,walkStart,walkCameraNear,walkEye,type WalkSupport} from './walk-motion';
import {Vector3,type PerspectiveCamera} from 'three';
import {sweepFlight,type createFlightTerrain} from './flight-terrain';
import {flightCameraNear,type createFlightSolids} from './flight-solids';
const motion=new Set(['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','KeyC','Space','ShiftLeft','ShiftRight','ArrowUp','ArrowDown','ArrowLeft','ArrowRight']);
const editable=(event:KeyboardEvent)=>event.target instanceof HTMLElement&&(/^(INPUT|SELECT|TEXTAREA)$/.test(event.target.tagName)||event.target.isContentEditable);
const left=(e:PointerEvent)=>e.pointerType==='touch'||e.button===0;

type Input={camera:PerspectiveCamera;canvas:HTMLCanvasElement;map:HTMLElement;button:HTMLButtonElement;hint:HTMLElement;
terrain:ReturnType<typeof createFlightTerrain>;solids?:ReturnType<typeof createFlightSolids>;draw:()=>void;orbit:(enabled:boolean)=>void;
walk?:{button:HTMLButtonElement;pad?:HTMLElement;support:WalkSupport;origin:()=>Vector3;
  step?:(x:number,y:number,z:number,dx:number,dz:number)=>void; clear?:()=>void};
};
type Mode='off'|'flight'|'walk';
export function createFreeFlight({camera,canvas,map,button,hint,terrain,solids,draw,orbit,walk}:Input){
  const options={peak:terrain.peak,maximum:terrain.maximum,stop:solids?.stop,collision(blocked:boolean){
    if(blocked){
      map.dataset.flightObstacle='solid';
      map.dataset.flightObstacleMesh=solids?.trace.obstacle??'';
    }else{
      delete map.dataset.flightObstacle;delete map.dataset.flightObstacleMesh;
    }
  }};
  const defaultHint=hint.textContent??'';
  const down=new Set<string>();
  const heading=new Vector3();
  let mode:Mode='off';
  let locked=false,frame=0,previous=0,pointer=-1,px=0,py=0,yaw=0,pitch=0;
  function look(){
    const cos=Math.cos(pitch);
    heading.set(Math.sin(yaw)*cos,Math.sin(pitch),Math.cos(yaw)*cos);
    camera.lookAt(camera.position.clone().add(heading));
  }
  const has=(...keys:string[])=>keys.some(k=>down.has(k));
  function display(floor:number){
    map.dataset.flightAgl=((camera.position.y-floor)*1000).toFixed(2);
    map.dataset.flightFloor=(floor*1000).toFixed(2);
    map.dataset.flightPosition=camera.position.toArray().map(n=>(n*1000).toFixed(2)).join(',');
    hint.textContent='WASD 이동 · Q/E 하강/상승 · Shift 가속 · 드래그 시야 · Esc 종료 · 지면 +'+Math.round((camera.position.y-floor)*1000)+'m'+(map.dataset.flightObstacle?' · 구조물에 막힘':'');
  }
  function displayWalk(floor:number,reason?:string){
    const pos=camera.position;
    map.dataset.walkFloor=(floor*1000).toFixed(2);
    map.dataset.walkPosition=pos.toArray().map(n=>(n*1000).toFixed(2)).join(',');
    if(reason)map.dataset.walkObstacle=reason;else delete map.dataset.walkObstacle;
    const label:Record<string,string>={water:'수면',steep:'급경사',drop:'낭떠러지',solid:'구조물',unmapped:'지면 없음',protected:'보호 지형'};
    hint.textContent='WASD 보행 · Shift 빠르게 · 드래그 시야 · F 비행 · Esc 종료'+(reason?' · 멈춤: '+(label[reason]??reason):'');
  }
  function wake(){if(mode!=='off'&&!frame)frame=requestAnimationFrame(tick);}
  function resetInput(){
    down.clear();previous=0;
    if(frame)cancelAnimationFrame(frame);
    frame=0;
    if(pointer>=0&&canvas.hasPointerCapture(pointer))canvas.releasePointerCapture(pointer);
    pointer=-1;
  }
  function tick(now:number){
    frame=0;
    if(mode==='off')return;
    const dt=previous?Math.min(.065,(now-previous)/1000):0;
    previous=now;
    const f=+has('KeyW','ArrowUp')-+has('KeyS','ArrowDown'),r=+has('KeyD','ArrowRight')-+has('KeyA','ArrowLeft');
    const up=+has('KeyE','Space')-+has('KeyQ','KeyC');
    const p=camera.position;
    if(mode==='walk'&&walk){
      const pace=(has('ShiftLeft','ShiftRight')?.00255:.00145)*dt/Math.max(1,Math.hypot(f,r));
      const x0=p.x,z0=p.z;
      const result=advanceWalk(p,(f*Math.sin(yaw)-r*Math.cos(yaw))*pace,(f*Math.cos(yaw)+r*Math.sin(yaw))*pace,walk.support,solids?.stop);
      if(result.moved&&result.floor?.grass)walk.step?.(p.x,result.floor.height,p.z,p.x-x0,p.z-z0);
      look();displayWalk(p.y-walkEye,result.obstacle);draw();
      if(down.size)wake();else previous=0;
      return;
    }
    const surface=terrain.height(p.x,p.z);
    const altitude=Math.max(0,p.y-surface);
    const fast=has('ShiftLeft','ShiftRight')?3.5:1;
    const speed=(.018+Math.min(4,altitude*.75))*fast*dt;
    const factor=speed/Math.max(1,Math.hypot(f,r,up));
    const vertical=(.024+Math.min(4,altitude*.83))*fast*dt/Math.max(1,Math.hypot(f,r,up));
    const floor=sweepFlight(p,(f*Math.sin(yaw)-r*Math.cos(yaw))*factor,up*vertical,
      (f*Math.cos(yaw)+r*Math.sin(yaw))*factor,terrain.height,options);
    look();display(floor);draw();
    if(down.size)wake();else previous=0;
  }
  function fitProjection(){
    if(mode==='flight')camera.near=flightCameraNear(camera.fov,camera.aspect,camera.zoom);
    if(mode==='walk')camera.near=walkCameraNear(camera.fov,camera.aspect,camera.zoom);
    camera.updateProjectionMatrix();
  }
  function set(next:Mode){
    if(next===mode||next!=='off'&&(locked||!terrain.ready))return;
    if(next==='walk'&&!walk)return;
    let start:Vector3|undefined;
    if(next==='walk'&&walk){
      start=walkStart(mode==='flight'?camera.position:walk.origin(),walk.support,solids?.stop);
      if(!start){
        if(mode==='off'){
          map.dataset.walk='unavailable';
          hint.textContent='근처에 안전한 지면을 찾지 못했어요. 마른 곳을 향한 뒤 다시 눌러 주세요.';
        }
        return;
      }
    }
    const old=mode;
    resetInput();mode=next;
    if(old==='walk')walk?.clear?.();
    map.dataset.flight=next==='flight'?'active':'off';
    map.dataset.walk=next==='walk'?'active':'off';
    button.setAttribute('aria-pressed',String(next==='flight'));
    button.textContent=next==='flight'?'비행 종료':'자유 비행';
    walk?.button.setAttribute('aria-pressed',String(next==='walk'));
    if(walk)walk.button.textContent=next==='walk'?'보행 종료':'보행';
    for(const k of ['flightAgl','flightFloor','flightPosition','flightObstacle','flightObstacleMesh','walkFloor','walkPosition','walkObstacle'])delete map.dataset[k];
    if(next!=='off'){
      if(old==='off'){
        camera.getWorldDirection(heading);
        yaw=Math.atan2(heading.x,heading.z);
        pitch=Math.asin(Math.max(-.995,Math.min(.995,heading.y)));
        orbit(false);
      }
      if(next==='walk'){
        camera.position.copy(start!);
        // Orbit tends to look sharply down; keep the heading but level that
        // view on entering pedestrian mode.
        if(old==='off')pitch=Math.max(-.35,Math.min(.30,pitch));
        displayWalk(camera.position.y-walkEye);
      }else{
        const floor=sweepFlight(camera.position,0,0,0,terrain.height,options);
        display(floor);
      }
      fitProjection();
      look();canvas.focus({preventScroll:true});
    }else{
      hint.textContent=defaultHint;
      orbit(true);
    }
    draw();
  }
  button.addEventListener('click',()=>set(mode==='flight'?'off':'flight'));
  walk?.button.addEventListener('click',()=>set(mode==='walk'?'off':'walk'));
  window.addEventListener('keydown',e=>{
    if(editable(e)||e.metaKey||e.ctrlKey||e.altKey)return;
    if((e.code==='KeyF'||e.code==='KeyG'&&walk)&&!e.repeat||e.code==='Escape'&&mode!=='off'){
      if(locked||!terrain.ready)return;
      const target=e.code==='KeyF'?'flight':e.code==='KeyG'?'walk':'off';
      e.preventDefault();set(mode===target?'off':target);return;
    }
    if(mode==='off'||!motion.has(e.code))return;
    e.preventDefault();down.add(e.code);wake();
  });
  window.addEventListener('keyup',e=>{if(mode!=='off'&&motion.has(e.code)){down.delete(e.code);wake();}});
  for(const ctrl of walk?.pad?.querySelectorAll<HTMLButtonElement>('button[data-key]')??[]){
    const code=ctrl.dataset.key!;
    ctrl.addEventListener('pointerdown',e=>{
      if(mode==='off'||!left(e))return;
      e.preventDefault();ctrl.setPointerCapture(e.pointerId);down.add(code);wake();
    });
    for(const kind of ['pointerup','pointercancel','lostpointercapture']){
      ctrl.addEventListener(kind,()=>{down.delete(code);wake();});
    }
  }
  window.addEventListener('blur',resetInput);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)resetInput();});
  canvas.addEventListener('pointerdown',e=>{
    if(mode==='off'||pointer>=0||!left(e))return;
    pointer=e.pointerId;px=e.clientX;py=e.clientY;
    canvas.setPointerCapture(pointer);
    canvas.focus({preventScroll:true});
  });
  canvas.addEventListener('pointermove',e=>{
    if(mode==='off'||e.pointerId!==pointer)return;
    yaw-=(e.clientX-px)*.0045;
    pitch=Math.max(-1.49,Math.min(1.49,pitch+(e.clientY-py)*.0045));
    px=e.clientX;py=e.clientY;
    look();draw();
  });
  const stop=(e:PointerEvent)=>{if(e.pointerId===pointer)pointer=-1;};
  canvas.addEventListener('pointerup',stop);
  canvas.addEventListener('pointercancel',stop);
  canvas.addEventListener('lostpointercapture',stop);
  return {
    get active(){return mode!=='off';},
    get walking(){return mode==='walk';},
    exit:()=>set('off'),
    fitProjection,
    sync(){
      button.disabled=locked||!terrain.ready;
      if(walk)walk.button.disabled=button.disabled;
      if(mode!=='off')wake();
    },
    ride(ownsCamera:boolean){
      locked=ownsCamera;
      if(ownsCamera&&mode!=='off')set('off');
      button.disabled=locked||!terrain.ready;
      if(walk)walk.button.disabled=button.disabled;
    }
  };
}
