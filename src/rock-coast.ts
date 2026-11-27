import {Mesh,MeshStandardMaterial,type Object3D} from 'three';
export const SONGDAEMAL_ROCK_ASSET='songdaemal-rock-shore.glb';
export const ROCK_COAST_PREFIX='RockCoast_Intertidal_';
export const ROCK_COAST_WATER='Sea_RockCoast_Shore';

// No site-specific map coordinates here; use the same sculpted rock and wash
// kit on another surveyed site without creating an unrelated ocean clock.
export function isRockCoastReady(o:Object3D|undefined){
  let rocks=0,water=0,other=0;
  o?.traverse(n=>{
    if(!(n instanceof Mesh))return;
    if(n.name.startsWith(ROCK_COAST_PREFIX)&&n.geometry.hasAttribute('color'))rocks++;
    else if(n.name.startsWith('동해_수평면_자연해안_')&&n.geometry.hasAttribute('color')&&
        n.material instanceof MeshStandardMaterial&&n.material.name.startsWith(ROCK_COAST_WATER))water++;
    else other++;
  });
  return rocks===4&&water===1&&!other;
}
export function isLegacySongdaemalPlatform(name:string){
  return /^shore-rocks(?:[ _·]|$)/.test(name);
}
export function decorateRockCoast(n:Mesh,clock:{value:number},day:{value:number},seen:WeakSet<MeshStandardMaterial>){
  if(!n.name.startsWith(ROCK_COAST_PREFIX)||!(n.material instanceof MeshStandardMaterial)||seen.has(n.material))return;
  const m=n.material;seen.add(m);
  const compile=m.onBeforeCompile.bind(m),key=m.customProgramCacheKey.bind(m);
  m.onBeforeCompile=(shader,renderer)=>{
    compile(shader,renderer);
    shader.uniforms.rockClock=clock;shader.uniforms.rockDay=day;
    shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vRockWorld;')
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvRockWorld=(modelMatrix*vec4(transformed,1.)).xyz;');
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
uniform float rockClock;
uniform float rockDay;
varying vec3 vRockWorld;
float rockHash(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float rockNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(rockHash(i),rockHash(i+vec2(1.,0.)),f.x),mix(rockHash(i+vec2(0.,1.)),rockHash(i+1.),f.x),f.y);}
`).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
vec2 rocker=fract(vRockWorld.xz*25.)*40.;
float seam=rockNoise(rocker*.81),grainRock=rockNoise(rocker*5.8);
float phaseRock=dot(vRockWorld.xz*1000.,vec2(.087,.033));
float pulsePhase=phaseRock-rockClock*.91+.38*sin(phaseRock*.38+1.7);
float packetRock=pow(max(0.,sin(pulsePhase)),3.)*(.24+.56*seam);
float heightRock=vRockWorld.y*1000.;
float wetRock=1.-smoothstep(.04+packetRock*.52,.45+packetRock*.70,heightRock);
diffuseColor.rgb*=mix(vec3(1.),vec3(.57,.65,.63),wetRock)*(.84+.17*seam+.15*grainRock);
roughnessFactor=mix(roughnessFactor,max(.44,roughnessFactor*.70),wetRock);
float frothRock=smoothstep(.64,.90,packetRock+grainRock*.17)*wetRock
  *smoothstep(.05,.21,heightRock)*(1.-smoothstep(.37,.78,heightRock));
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.57,.64,.61),frothRock*.28*rockDay);
`);
  };
  m.customProgramCacheKey=()=>key()+'|intertidal-wet-rock-v1';
  m.needsUpdate=true;
}
