import {Group,PointLight} from 'three';

export const CENTRAL_MARKET_ASSET='gyeongju-central-market-city.glb';
export function createCentralMarketLighting(root:Group){
 const key=new PointLight(0xffd394,.0250,.022,2);
 const fill=new PointLight(0xffebc9,.0165,.018,2);
 key.name='Jungang public market warm fixtures';
 fill.name='Jungang public market neutral return';
 key.position.set(-.4323,.08088,-1.4012);
 fill.position.set(-.4198,.08092,-1.4012);
 key.visible=fill.visible=false;
 root.add(key,fill);
 return (placeId:string|undefined,hostReady:boolean,sunAltitude:number)=>{
  const active=hostReady&&(placeId==='central-market'||placeId==='central-night-market-arcade');
  const dusk=Math.min(1,Math.max(0,(1.4-sunAltitude)/8.5));
  key.visible=fill.visible=active&&dusk>0;
  key.intensity=.0250*dusk;fill.intensity=.0165*dusk;
 };
}
