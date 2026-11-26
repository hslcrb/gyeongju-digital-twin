export type PlanarPoint=readonly [eastMetres:number,northMetres:number];
export type BoundarySnapshot={
  city:ReadonlyArray<ReadonlyArray<PlanarPoint>>;
  divisions:ReadonlyArray<ReadonlyArray<PlanarPoint>>;
  units:ReadonlyArray<{id:string;name:string}>;
};

export function makeBoundaryPositions(data:Pick<BoundarySnapshot,'city'|'divisions'>,
  ground:(x:number,z:number)=>number,step=120) {
  const points=new Map<string,readonly [number,number,number]>();
  const point=(a:number,b:number,lift:number)=>{
    const key=Math.round(a*1000)+','+Math.round(b*1000)+','+lift;
    let p=points.get(key);
    if(!p){
      const x=a/1000,z=b===0?0:-b/1000;
      p=[x,ground(x,z)+lift,z];points.set(key,p);
    }
    return p;
  };
  const project=(lines:BoundarySnapshot['city'],lift:number)=>{
    const positions:number[]=[];
    for(const line of lines)for(let i=1;i<line.length;i++){
      const [x,y]=line[i-1],[X,Y]=line[i],length=Math.hypot(X-x,Y-y);
      if(!length)continue;
      const parts=Math.ceil(length/Math.max(1,step));
      let prior=point(x,y,lift);
      for(let j=1;j<=parts;j++){
        const v=j/parts, next=point(x+(X-x)*v,y+(Y-y)*v,lift);
        positions.push(...prior,...next);prior=next;
      }
    }
    return positions;
  };
  return {city:project(data.city,.010),divisions:project(data.divisions,.008)};
}

export type BoundaryStatus='off'|'loading'|'ready'|'error';
export function createBoundaryVisibility<T>(
  load:()=>Promise<T>,visibility:(thing:T,on:boolean)=>void,
  report:(status:BoundaryStatus)=>void,
){
  let requested=false,cached:T|undefined,pending:Promise<void>|undefined;
  return {
    get requested(){return requested;},
    async show(on:boolean){
      requested=on;
      if(cached!==undefined){visibility(cached,on);report(on?'ready':'off');return;}
      if(!on){report('off');return;}
      report('loading');
      if(!pending)pending=Promise.resolve().then(load).then(thing=>{
        cached=thing;
        visibility(thing,requested);report(requested?'ready':'off');
      },()=>{
        if(requested){requested=false;report('error');}
      }).finally(()=>{pending=undefined;});
      await pending;
    },
  };
}
