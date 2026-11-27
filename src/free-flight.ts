import {Vector3,type PerspectiveCamera} from 'three';
import {sweepFlight,type createFlightTerrain} from './flight-terrain';
import {flightCameraNear,type createFlightSolids} from './flight-solids';
const motion=new Set(['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','KeyC','Space','ShiftLeft','ShiftRight','ArrowUp','ArrowDown','ArrowLeft','ArrowRight']);
const editable=(event:KeyboardEvent)=>event.target instanceof HTMLElement&&(/^(INPUT|SELECT|TEXTAREA)$/.test(event.target.tagName)||event.target.isContentEditable);
const left=(e:PointerEvent)=>e.pointerType==='touch'||e.button===0;

type Input={camera:PerspectiveCamera;canvas:HTMLCanvasElement;map:HTMLElement;button:HTMLButtonElement;hint:HTMLElement;
terrain:ReturnType<typeof createFlightTerrain>;solids?:ReturnType<typeof createFlightSolids>;draw:()=>void;orbit:(enabled:boolean)=>void};
export function createFreeFlight({camera,canvas,map,button,hint,terrain,solids,draw,orbit}:Input){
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
  let enabled=false,locked=false,frame=0,previous=0,pointer=-1,px=0,py=0,yaw=0,pitch=0;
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
  function wake(){if(enabled&&!frame)frame=requestAnimationFrame(tick);}
  function resetInput(){
    down.clear();previous=0;
    if(frame)cancelAnimationFrame(frame);
    frame=0;
    if(pointer>=0&&canvas.hasPointerCapture(pointer))canvas.releasePointerCapture(pointer);
    pointer=-1;
  }
  function tick(now:number){
    frame=0;
    if(!enabled)return;
    const dt=previous?Math.min(.065,(now-previous)/1000):0;
    previous=now;
    const f=+has('KeyW','ArrowUp')-+has('KeyS','ArrowDown'),r=+has('KeyD','ArrowRight')-+has('KeyA','ArrowLeft');
    const up=+has('KeyE','Space')-+has('KeyQ','KeyC');
    const p=camera.position,surface=terrain.height(p.x,p.z);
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
    if(enabled)camera.near=flightCameraNear(camera.fov,camera.aspect,camera.zoom);
    camera.updateProjectionMatrix();
  }
  function set(next:boolean){
    if(next===enabled||next&&(locked||!terrain.ready))return;
    resetInput();
    enabled=next;
    map.dataset.flight=next?'active':'off';
    button.setAttribute('aria-pressed',String(next));
    button.textContent=next?'비행 종료':'자유 비행';
    if(next){
      camera.getWorldDirection(heading);
      yaw=Math.atan2(heading.x,heading.z);
      pitch=Math.asin(Math.max(-.995,Math.min(.995,heading.y)));
      orbit(false);
      fitProjection();
      const floor=sweepFlight(camera.position,0,0,0,terrain.height,options);
      look();display(floor);canvas.focus({preventScroll:true});
    }else{
      hint.textContent=defaultHint;
      delete map.dataset.flightAgl;delete map.dataset.flightFloor;delete map.dataset.flightPosition;delete map.dataset.flightObstacle;delete map.dataset.flightObstacleMesh;
      orbit(true);
    }
    draw();
  }
  button.addEventListener('click',()=>set(!enabled));
  window.addEventListener('keydown',e=>{
    if(editable(e)||e.metaKey||e.ctrlKey||e.altKey)return;
    if((e.code==='KeyF'&&!e.repeat)||e.code==='Escape'&&enabled){
      if(locked||!terrain.ready)return;
      e.preventDefault();set(e.code!=='Escape'&&!enabled);return;
    }
    if(!enabled||!motion.has(e.code))return;
    e.preventDefault();down.add(e.code);wake();
  });
  window.addEventListener('keyup',e=>{if(enabled&&motion.has(e.code)){down.delete(e.code);wake();}});
  window.addEventListener('blur',resetInput);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)resetInput();});
  canvas.addEventListener('pointerdown',e=>{
    if(!enabled||pointer>=0||!left(e))return;
    pointer=e.pointerId;px=e.clientX;py=e.clientY;
    canvas.setPointerCapture(pointer);
    canvas.focus({preventScroll:true});
  });
  canvas.addEventListener('pointermove',e=>{
    if(!enabled||e.pointerId!==pointer)return;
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
    get active(){return enabled;},
    exit:()=>set(false),
    fitProjection,
    sync(){
      button.disabled=locked||!terrain.ready;
      if(enabled)wake();
    },
    ride(ownsCamera:boolean){
      locked=ownsCamera;
      if(ownsCamera&&enabled)set(false);
      button.disabled=locked||!terrain.ready;
    }
  };
}
