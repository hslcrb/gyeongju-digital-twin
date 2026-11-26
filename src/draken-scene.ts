import {Group,Matrix4,Object3D,PerspectiveCamera,Vector3} from 'three';
import {createCircuit,createRideClock,type CircuitSource,type Point} from './draken-ride';
import vehicle from './draken-vehicle.json';

type Mode='cab'|'chase'|null;
export function createDrakenScene({
  root,camera,load,draw,freeCamera,returnCamera,panel,
}:{
  root:Group; camera:PerspectiveCamera; load:()=>Promise<[CircuitSource,Group]>; draw:()=>void;
  freeCamera:(free:boolean)=>void; returnCamera:()=>void; panel:HTMLElement;
}){
  const status=panel.querySelector<HTMLElement>('[data-draken-status]')!;
  const commands=[...panel.querySelectorAll<HTMLButtonElement>('button')];
  let selected=false, pending=false, mode:Mode=null, frame=0, lastStatus='';
  const front=new Vector3(), rear=new Vector3(), tangent=new Vector3(), up=new Vector3(0,1,0);
  const eye=new Vector3(), aim=new Vector3(), right=new Vector3(), vertical=new Vector3(), basis=new Matrix4();
  const a:Point=[0,0,0], b:Point=[0,0,0], n:Point=[0,0,0];
  const scale=vehicle.scale/1000;
  let packet:{route:ReturnType<typeof createCircuit>;ride:ReturnType<typeof createRideClock>;
    locomotive:Object3D;coach:Object3D;previous?:number}|undefined;
  function report(phase:string,message:string,locked:boolean){
    if(!selected)return;
    panel.dataset.phase=phase;
    if(message!==lastStatus){status.textContent=lastStatus=message;}
    for(const btn of commands)btn.disabled=btn.dataset.action==='retry'?phase!=='error':
      !packet||(locked&&(btn.dataset.action==='board'||btn.dataset.action==='release'));
    commands.find(btn=>btn.dataset.action==='retry')!.hidden=phase!=='error';
  }
  function place(car:Object3D,distance:number,bogie:number){
    if(!packet)return;
    front.fromArray(packet.route.sample(distance+bogie*scale,a));
    rear.fromArray(packet.route.sample(distance-bogie*scale,b));
    car.position.addVectors(front,rear).multiplyScalar(.5);
    tangent.subVectors(front,rear).normalize();
    // Use the car's local vertical to keep the imported wheel tread close to the rail on a grade.
    up.fromArray(packet.route.sampleUp(distance,n));
    right.crossVectors(up,tangent);
    if(right.lengthSq()<1e-8)right.set(1,0,0).cross(tangent);
    right.normalize();
    vertical.crossVectors(tangent,right);
    car.position.addScaledVector(vertical,-vehicle.wheelTreadMetres*scale);
    car.quaternion.setFromRotationMatrix(basis.makeBasis(right,vertical,tangent));
  }
  function queue(){if(!frame)frame=requestAnimationFrame(tick);}
  function tick(now:number){
    frame=0;
    if(!packet)return;
    const s=packet.ride.snapshot(now);
    if(s.distance!==packet.previous){
      const d=s.distance+vehicle.stationLeadMetres/1000;
      place(packet.locomotive,d,vehicle.engineHalfBogieMetres);
      place(packet.coach,d-vehicle.gapMetres/1000,vehicle.coachHalfBogieMetres);
      packet.previous=s.distance;
    }
    if(selected&&mode){
      if(mode==='cab'){
        packet.locomotive.localToWorld(eye.set(-.60,3.05,8.21));
        packet.locomotive.localToWorld(aim.set(-.46,2.45,21));
        camera.near=.00006;
      }else{
        const fit=Math.max(1,1.12/camera.aspect);
        packet.locomotive.localToWorld(eye.set(23*fit,15*fit,-25*fit));
        packet.locomotive.localToWorld(aim.set(0,1.8,-10));
        camera.near=.00014;
      }
      camera.up.set(0,1,0);
      if(mode==='cab')camera.up.applyQuaternion(packet.locomotive.quaternion);
      camera.position.copy(eye);camera.lookAt(aim);camera.updateProjectionMatrix();
    }
    if(selected){
      if(s.phase==='countdown')report(s.phase,s.remaining+'초 뒤 출발',true);
      else if(s.phase==='running')report(s.phase,'드라켄 선로 주행 중',true);
      else if(s.phase==='arrived')report(s.phase,'출발한 승강장에 도착',false);
      else report(s.phase,'승강장 대기 · 탑승 또는 빈 열차 출발',false);
    }
    draw();
    if(s.phase==='countdown'||s.phase==='running')queue();
  }
  function follow(next:Mode){
    mode=next;panel.dataset.view=next??'map';
    if(!next)camera.up.set(0,1,0);
    freeCamera(!next);
    for(const btn of commands)if(['cab','chase'].includes(btn.dataset.action??''))
      btn.setAttribute('aria-pressed',String(btn.dataset.action===next));
    queue();
  }
  function enable(){
    if(!selected||pending||packet)return;
    pending=true;
    report('loading','승강장으로 무궁화호를 불러오는 중',true);
    void load().then(([source,train])=>{
      const route=createCircuit(source);
      const locomotive=train.getObjectByName('DrakenLocomotive');
      const coach=train.getObjectByName('DrakenCoach');
      if(!locomotive||!coach)throw Error('Draken train parts missing');
      for(const car of [locomotive,coach]){root.add(car);car.scale.setScalar(scale);}
      packet={route,ride:createRideClock(route.length),locomotive,coach};
      queue();
    }).catch(()=>report('error','무궁화호를 읽지 못했어요. 다시 시도해 주세요.',false)).finally(()=>{pending=false;});
  }
  for(const button of commands)button.addEventListener('click',()=>{
    if(!selected)return;
    switch(button.dataset.action){
      case 'retry':enable();break;
      case 'board':case 'release':
        if(packet?.ride.start(performance.now()))follow(button.dataset.action==='board'?'cab':'chase');
        break;
      case 'cab':follow('cab');break;
      case 'chase':follow('chase');break;
      case 'leave':follow(null);returnCamera();break;
    }
  });
  return {select(value:boolean){
    if(selected===value)return;
    selected=value;panel.hidden=!value;
    if(value){if(packet)queue();else enable();}
    else follow(null);
  }};
}
