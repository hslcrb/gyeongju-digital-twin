import {test} from 'node:test';
import assert from 'node:assert/strict';
import {worldStreamOrder} from '../src/world-stream-priority.ts';
const layer=(a:string,priority:number,focusOnly=false)=>({asset:a+'.glb',priority,focusOnly});
const city=layer('city-detail',0),gampo=layer('gampo',1),local=layer('skunkworks-hanok-exterior',6),grass=layer('bomun-grass',2),focusOnly=layer('private-selected-envelope',9,true);
const d={city,gampo,local,grass,otherAlias:local,only:focusOnly};
const p=(id:string,x:number,y:number)=>({id,xy:[x,y] as const});
const places=[p('city',-100,500),p('gampo',26200,-3900),p('local',-95,401),p('grass',6200,-10),p('only',-85,410)];
test('city entry promotes the focus and city host ahead of distant early-priority assets',()=>{
 assert.deepEqual(worldStreamOrder(Object.values(d),d,places,places[2]).map(x=>x.asset),[local,city,gampo,grass].map(x=>x.asset));
 assert.deepEqual(worldStreamOrder(Object.values(d),d,places).map(x=>x.asset),[city,gampo,grass,local].map(x=>x.asset));
});
test('toll entry keeps all non-focus assets but starts required ownership inputs early',()=>{
 const toll=layer('gyeongju-dong-toll',6),approach=layer('dong-toll-approach',6),express=layer('gyeongju-expressways',8),context=layer('gampo-corridor',8),marks=layer('road-detail',12);
 const network=['northwest','northeast','southwest','southeast','central'].map(a=>layer('road-network-'+a,11));
 const source=[city,gampo,toll,approach,express,context,marks,...network];
 const order=worldStreamOrder(source,{...d,'dong-toll':toll},[...places,p('dong-toll',20251,-5972)],p('dong-toll',20251,-5972));
 assert.equal(order[0],toll);assert.equal(order.length,source.length);
 const i=order.indexOf(city);
 assert.ok(i>order.indexOf(approach)&&i>order.indexOf(context)&&i>order.indexOf(marks));
 assert.ok(network.every(n=>order.indexOf(n)<i));
});
test('focus-only still remains excluded from the automatic queue',()=>{
 const order=worldStreamOrder(Object.values(d),d,places,places[4]);
 assert.ok(!order.includes(focusOnly));assert.equal(order.length,4);
});

test('portal, rocky shore and school entry fetch their exact host sets early',()=>{
 const park=layer('daereungwon-exterior',8),lamp=layer('songdaemal-lighthouse-exterior',8),grade=layer('geunhwa-continuous-grade',8);
 const north=layer('road-network-northeast',8),earth=layer('geunhwa-earth-field',8);
 const cases=[
   ['cheonmachong-portal',-50,708,[city,park]],['songdaemal-rock-shore',27124,-2809,[gampo,lamp]],['geunhwa-girls-middle',1450,4420,[grade,north,earth]]
 ] as const;
 for(const [id,x,y,needed] of cases){
  const target=layer(id,5),focus=p(id,x,y),unrelated=layer('another-zone',0);
  const order=worldStreamOrder([target,...needed,unrelated],{[id]:target},[focus],focus);
  assert.equal(order[0],target);
  assert.equal(order.at(-1),unrelated);
 }
});
