import {CylinderGeometry,Group,Matrix4,Mesh,MeshStandardMaterial,PerspectiveCamera,Vector3,type Object3D} from 'three';
import {createCircuit,createRideClock,type CircuitSource,type Point} from './draken-ride';
import {canChangeStock,carSpacing,createStockCache,stockNames,type StockId} from './draken-stock';
import vehicle from './draken-vehicle.json';
import ktx from './draken-ktx.json';

type Mode='cab'|'chase'|null;
export type DrakenStockLoader=(id:StockId)=>Promise<Group[]>;
type Car={node:Object3D;behindMetres:number;halfBogieMetres:number;bodyMetres?:number};
type Train={cars:Car[];links?:Mesh[];scale:number;stationLeadMetres:number;wheelTreadMetres:number;cabEye:Point;cabAim:Point;chaseEye:Point;chaseAim:Point};
function trainFor(id:StockId,model:Group[]):Train{
  if(id==='mugunghwa'){
    const locomotive=model[0]?.getObjectByName('DrakenLocomotive');
    const coach=model[0]?.getObjectByName('DrakenCoach');
    if(!locomotive||!coach)throw Error('Draken train parts missing');
    return {
      cars:[{node:locomotive,behindMetres:0,halfBogieMetres:vehicle.engineHalfBogieMetres},
        {node:coach,behindMetres:vehicle.gapMetres,halfBogieMetres:vehicle.coachHalfBogieMetres}],
      scale:vehicle.scale, stationLeadMetres:vehicle.stationLeadMetres, wheelTreadMetres:vehicle.wheelTreadMetres,
      cabEye:[-.60,3.05,8.21],cabAim:[-.46,2.45,21],chaseEye:[23,15,-25],chaseAim:[0,1.8,-10],
    };
  }
  const [power,coach]=model;
  if(!power||!coach)throw Error('KTX-Sancheon train parts missing');
  const specs=[
    {source:power,length:ktx.powerMetres,bogie:ktx.powerHalfBogieMetres,reversed:false},
    {source:coach,length:ktx.coachMetres,bogie:ktx.coachHalfBogieMetres,reversed:false},
    {source:coach,length:ktx.coachMetres,bogie:ktx.coachHalfBogieMetres,reversed:false},
    {source:power,length:ktx.powerMetres,bogie:ktx.powerHalfBogieMetres,reversed:true},
  ];
  let behindMetres=0;
  const cars=specs.map(({source,length,bogie,reversed},index)=>{
    if(index)behindMetres+=carSpacing(specs[index-1].length,length,ktx.coupledClearanceMetres,ktx.scale);
    const wrapper=new Group(),copy=source.clone(true);wrapper.name='DrakenKTXCar'+(index+1);
    if(reversed)copy.rotation.y+=Math.PI;
    wrapper.add(copy);
    return {node:wrapper,behindMetres,halfBogieMetres:bogie,bodyMetres:length};
  });
  const connection=new CylinderGeometry(.20,.20,1,8);
  const rubber=new MeshStandardMaterial({color:0x252a31,roughness:.91});
  const links=cars.slice(1).map((_,i)=>{
    const link=new Mesh(connection,rubber);link.name='DrakenKTXLink'+(i+1);return link;
  });
  return {
    cars,links,scale:ktx.scale,stationLeadMetres:0,wheelTreadMetres:0,
    cabEye:[-.50,3.55,8.10],cabAim:[-.43,2.90,22],chaseEye:[67,34,-51],chaseAim:[0,3,-28],
  };
}
export function createDrakenScene({
  root,camera,loadRoute,loadStock,ktxAvailable,draw,freeCamera,returnCamera,panel,
}:{
  root:Group;camera:PerspectiveCamera;loadRoute:()=>Promise<CircuitSource>;loadStock:DrakenStockLoader;
  ktxAvailable:boolean;draw:()=>void;freeCamera:(free:boolean)=>void;returnCamera:()=>void;panel:HTMLElement;
}){
  const status=panel.querySelector<HTMLElement>('[data-draken-status]')!;
  const chooser=panel.querySelector<HTMLSelectElement>('[data-draken-stock]')!;
  chooser.querySelector<HTMLOptionElement>('option[value="ktx-sancheon"]')!.disabled=!ktxAvailable;
  chooser.parentElement!.hidden=!ktxAvailable;
  const commands=[...panel.querySelectorAll<HTMLButtonElement>('button')];
  const cabCommand=commands.find(btn=>btn.dataset.action==='cab')!;
  let selected=false,pending=false,mode:Mode=null,frame=0,lastStatus='',requested:StockId='mugunghwa';
  const front=new Vector3(),rear=new Vector3(),tangent=new Vector3(),up=new Vector3(0,1,0);
  const eye=new Vector3(),aim=new Vector3(),right=new Vector3(),vertical=new Vector3(),basis=new Matrix4();
  const linkA=new Vector3(),linkB=new Vector3(),linkDelta=new Vector3(),worldUp=new Vector3(0,1,0);
  const a:Point=[0,0,0],b:Point=[0,0,0],n:Point=[0,0,0];
  let routeRequest:Promise<ReturnType<typeof createCircuit>>|undefined;
  const cachedTrain=createStockCache(async id=>trainFor(id,await loadStock(id)));
  let packet:{id:StockId;route:ReturnType<typeof createCircuit>;ride:ReturnType<typeof createRideClock>;
    train:Train;previous?:number}|undefined;
  function report(phase:string,message:string,locked:boolean){
    if(!selected)return;
    panel.dataset.phase=phase;
    chooser.disabled=phase==='loading'||locked;
    if(message!==lastStatus){status.textContent=lastStatus=message;}
    for(const btn of commands)btn.disabled=btn.dataset.action==='retry'?phase!=='error':
      !packet||phase==='loading'||phase==='error'||(locked&&(btn.dataset.action==='board'||btn.dataset.action==='release'));
    commands.find(btn=>btn.dataset.action==='retry')!.hidden=phase!=='error';
  }
  function place(car:Car,distance:number,train:Train){
    if(!packet)return;
    const scale=train.scale/1000,bogie=car.halfBogieMetres,node=car.node;
    front.fromArray(packet.route.sample(distance+bogie*scale,a));
    rear.fromArray(packet.route.sample(distance-bogie*scale,b));
    node.position.addVectors(front,rear).multiplyScalar(.5);
    tangent.subVectors(front,rear).normalize();
    up.fromArray(packet.route.sampleUp(distance,n));
    right.crossVectors(up,tangent);
    if(right.lengthSq()<1e-8)right.set(1,0,0).cross(tangent);
    right.normalize();
    vertical.crossVectors(tangent,right);
    node.position.addScaledVector(vertical,-train.wheelTreadMetres*scale);
    node.quaternion.setFromRotationMatrix(basis.makeBasis(right,vertical,tangent));
  }
  function queue(){if(!frame)frame=requestAnimationFrame(tick);}
  function tick(now:number){
    frame=0;
    if(!packet)return;
    const s=packet.ride.snapshot(now),{train,id}=packet,name=stockNames[id];
    if(s.distance!==packet.previous){
      const d=s.distance+train.stationLeadMetres/1000;
      for(const car of train.cars)place(car,d-car.behindMetres/1000,train);
      if(train.links)for(const [i,link] of train.links.entries()){
        const [lead,trail]=[train.cars[i],train.cars[i+1]];
        lead.node.localToWorld(linkA.set(0,1.13,-lead.bodyMetres!/2+.20));
        trail.node.localToWorld(linkB.set(0,1.13,trail.bodyMetres!/2-.20));
        linkDelta.subVectors(linkB,linkA);
        link.position.addVectors(linkA,linkB).multiplyScalar(.5);
        const length=linkDelta.length();
        link.scale.set(train.scale/1000,Math.max(length,.000001),train.scale/1000);
        if(length>1e-8)link.quaternion.setFromUnitVectors(worldUp,linkDelta.normalize());
      }
      packet.previous=s.distance;
    }
    if(selected&&mode){
      const lead=train.cars[0].node;
      if(mode==='cab'){
        lead.localToWorld(eye.fromArray(train.cabEye));
        lead.localToWorld(aim.fromArray(train.cabAim));
        camera.near=.00006;
      }else{
        const fit=Math.max(1,1.12/camera.aspect);
        const [x,y,z]=train.chaseEye;
        lead.localToWorld(eye.set(x*fit,y*fit,z*fit));
        lead.localToWorld(aim.fromArray(train.chaseAim));
        camera.near=.00014;
      }
      camera.up.set(0,1,0);
      if(mode==='cab')camera.up.applyQuaternion(lead.quaternion);
      camera.position.copy(eye);camera.lookAt(aim);camera.updateProjectionMatrix();
    }
    if(selected&&!pending&&id===requested){
      if(s.phase==='countdown')report(s.phase,name+' · '+s.remaining+'초 뒤 출발',true);
      else if(s.phase==='running')report(s.phase,name+' · 드라켄 선로 주행 중',true);
      else if(s.phase==='arrived')report(s.phase,name+' · 출발한 승강장에 도착',false);
      else report(s.phase,name+' · 승강장 대기 · 탑승 또는 빈 열차 출발',false);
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
    if(!selected||pending)return;
    if(packet?.id===requested){queue();return;}
    pending=true;
    const id=requested,name=stockNames[id];
    report('loading','승강장으로 '+name+'를 불러오는 중',true);
    routeRequest??=Promise.resolve().then(loadRoute).then(createCircuit).catch(error=>{routeRequest=undefined;throw error;});
    void Promise.all([routeRequest,cachedTrain(id)]).then(([route,train])=>{
      for(const {node} of packet?.train.cars??[])root.remove(node);
      for(const link of packet?.train.links??[])root.remove(link);
      for(const {node} of train.cars){root.add(node);node.scale.setScalar(train.scale/1000);}
      for(const link of train.links??[])root.add(link);
      cabCommand.textContent=id==='ktx-sancheon'?'전두부 시점':'운전석';
      packet={id,route,ride:createRideClock(route.length),train};
      panel.dataset.stock=id;
      queue();
    }).catch(()=>report('error',name+'를 읽지 못했어요. 다시 시도해 주세요.',false)).finally(()=>{pending=false;});
  }
  chooser.addEventListener('change',()=>{
    const next=chooser.value as StockId;
    if(!selected||pending||!canChangeStock(packet?.ride.snapshot(performance.now()).phase)||
        (next!=='mugunghwa'&&(next!=='ktx-sancheon'||!ktxAvailable))){chooser.value=requested;return;}
    if(next===requested)return;
    requested=next;
    if(mode){follow(null);returnCamera();}
    enable();
  });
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
    if(value)enable();
    else follow(null);
  }};
}
