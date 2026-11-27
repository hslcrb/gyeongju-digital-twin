import type {ProxyFaceSpec} from '../src/proxy-triangles.ts';
/** Prepare embedded GLBs for Blender, preserving textures and instance scenes. */
import {readdir,readFile,mkdir,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {applyEditableFaceExclusion,decodeEditableGlb,uniteEditableFaceSpecs} from './world-editable-glb.mts';
import {inspectCampRoads} from './najeong-camp-road-projection.ts';
import {proveBirdparkRoadOwnership} from './birdpark-road-ownership.ts';
import {nativeBirdparkNetworkComplete,applyEditableBirdparkRoadOwnership} from './birdpark-road-blender-bridge.mts';
import {deriveHwangnamBreadCurrentProxy} from './derive-hwangnam-bread-current-proxy.ts';
import {deriveLifelongCurrentProxy} from './derive-lifelong-current-proxy.ts';
import {deriveHyanggyoCurrentProxy} from './derive-hyanggyo-current-proxy.ts';
import {deriveSorabolCurrentProxy} from './derive-sorabol-current-proxy.ts';
import {deriveBusCurrentProxy,deriveEupseongCurrentProxy,deriveGyochonCurrentProxy} from './derive-gyochon-proxy-triangles.ts';

const source=fileURLToPath(new URL('../assets/',import.meta.url));
const [output='out/world-editable',...only]=process.argv.slice(2);
const dest=resolve(output),safe=(n:string)=>/^[a-z0-9-]+\.glb$/.test(n)&&!n.startsWith('forest-');
const files=(only.length?[...new Set(only)]:await readdir(source)).filter(safe).sort();
if(!only.length&&!files.includes('gyeongju.glb'))throw Error('Missing regional model');
if(only.some(n=>!safe(n)))throw Error('Use embedded city-layer .glb basenames only');
const ownerDerivations=([
 ['gyochon-choi-exterior',deriveGyochonCurrentProxy],
 ['gyeongju-bus-terminals-exterior',deriveBusCurrentProxy],
 ['gyeongju-eupseong-exterior',deriveEupseongCurrentProxy],
] as const).filter(([name])=>files.includes(name+'.glb'));
const includeSorabol=files.includes('sorabol-cultural-hall-exterior.glb');
const includeHyanggyo=files.includes('hyanggyo-daeseongjeon-exterior.glb');
const includeLifelong=files.includes('gyeongju-lifelong-family-exterior-city.glb');
const includeHwangnamBread=files.includes('hwangnam-bread-main-exterior.glb');
const wantedGampoOwners=([
  ['gampo-office',new URL('../src/gampo-office-proxy.json',import.meta.url)]
] as const).filter(([name])=>files.includes(name+'.glb'));
const birdparkRoadProof=files.includes('gampo-corridor.glb')&&nativeBirdparkNetworkComplete(files)
  ?await proveBirdparkRoadOwnership(new URL('../',import.meta.url)):null;
await mkdir(dest,{recursive:true});
if(files.includes('najeong-camp-info-exterior-city.glb')){
  const hasRoads=nativeBirdparkNetworkComplete(files)&&['gyeongju.glb','gampo-corridor.glb','road-detail.glb'].every(n=>files.includes(n));
  let mark:{certified:boolean;triangles?:number;overlap?:number}={certified:false};
  if(hasRoads){
    const plan=JSON.parse(await readFile(new URL('../data/najeong-camp-info-placement.json',import.meta.url),'utf8')) as Parameters<typeof inspectCampRoads>[1];
    const proof=await inspectCampRoads(source,plan);
    mark={certified:proof.certified,triangles:proof.tested,overlap:proof.overlaps};
  }
  await writeFile(resolve(dest,'najeong-camp-road-proof.json'),JSON.stringify(mark));
}

for(const file of files){
  const binary=await readFile(resolve(source,file));
  let decoded:Uint8Array;
  if(birdparkRoadProof&&file===birdparkRoadProof.route){
    decoded=await applyEditableBirdparkRoadOwnership(binary,birdparkRoadProof);
  }else if(file==='gampo.glb'&&wantedGampoOwners.length){
    try{
      const lookup=Object.fromEntries(await Promise.all(wantedGampoOwners.map(async([name,path])=>[name,JSON.parse(await readFile(path,'utf8'))])));
      const {spec,counts}=uniteEditableFaceSpecs(lookup);
      decoded=await applyEditableFaceExclusion(binary,spec,counts);
    }catch(error){
      // A different base keeps its original faces. The Blender assembler will
      // then retain the detailed owners as hidden, editable collections.
      console.warn('Gampo exact geometry did not match; keeping base:',error instanceof Error?error.message:String(error));
      decoded=await decodeEditableGlb(binary);
    }
  }else if(file==='city-detail.glb'&&(ownerDerivations.length||includeSorabol||includeHyanggyo||includeLifelong||includeHwangnamBread)){
    const owners:Record<string,ProxyFaceSpec>=Object.fromEntries(await Promise.all(ownerDerivations.map(async([name,derive])=>[name,await derive(binary)])));
    if(includeSorabol){
      const matched=await deriveSorabolCurrentProxy(binary,Object.values(owners),console.warn);
      if(matched)owners['sorabol-cultural-hall-exterior']=matched;
    }
    if(includeHyanggyo){
      const matched=await deriveHyanggyoCurrentProxy(binary,Object.values(owners),console.warn);
      if(matched)owners['hyanggyo-daeseongjeon-exterior']=matched;
    }
    if(includeLifelong){
      const matched=await deriveLifelongCurrentProxy(binary,Object.values(owners),console.warn);
      if(matched)owners['gyeongju-lifelong-family-exterior-city']=matched;
    }
    if(includeHwangnamBread){
      const matched=await deriveHwangnamBreadCurrentProxy(binary,Object.values(owners),console.warn);
      if(matched)owners['hwangnam-bread-main-exterior']=matched;
    }
    if(Object.keys(owners).length){
      const {spec,counts}=uniteEditableFaceSpecs(owners);
      decoded=await applyEditableFaceExclusion(binary,spec,counts);
    }else decoded=await decodeEditableGlb(binary);
  }else decoded=await decodeEditableGlb(binary);
  await writeFile(resolve(dest,file),decoded);
  console.log(file,binary.length,'→',decoded.byteLength);
}
