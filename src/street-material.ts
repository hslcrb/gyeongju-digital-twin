import {MeshStandardMaterial,Mesh,type Object3D} from 'three';

// Texture in metres, not typed per polygon. Fine grain fades before aliasing.
const recipes:Record<string,[number,number,number,number]> = {
  Oak:[19,.10,.13,1],WoodLight:[20,.115,.12,1],Beam:[18,.107,.11,1],Walnut:[20,.097,.11,1],
  Tile:[34,.078,.13,2],TileLight:[34,.078,.13,2],TileDark:[35,.087,.14,2],
  Plaster:[42,.10,.18,0],ButterWash:[48,.097,.20,0],Stucco:[42,.11,.21,0],
  Paper:[53,.06,.12,0],IvoryTile:[55,.044,.07,2],Concrete:[54,.105,.18,0],
  BlueTin:[47,.079,.14,2],RedBrick:[40,.13,.18,0],GreyBrick:[42,.13,.16,0],
  Gold:[38,.06,.105,2],Mustard:[40,.067,.12,2],Chili:[44,.07,.11,2],Gravel:[50,.145,.21,0],Cinnabar:[44,.034,.078,2],GreenPaint:[45,.038,.083,2],
};

const dampness={value:0};
export function setStreetDampness(value:number){dampness.value=Math.max(0,Math.min(1,value));}

export function dressStreetfront(model:Object3D) {
  const seen=new WeakSet<MeshStandardMaterial>();
  model.traverse(obj=>{
    if(!(obj instanceof Mesh))return;
    obj.castShadow=true;
    obj.receiveShadow=true;
    for(const m of Array.isArray(obj.material)?obj.material:[obj.material]){
      if(!(m instanceof MeshStandardMaterial)||seen.has(m))continue;
      seen.add(m);
      const recipe=recipes[m.name.split('.')[0]];
      if(!recipe)continue;
      const [frequency,color,rough,kind]=recipe;
      m.onBeforeCompile=shader=>{
        shader.uniforms.streetDampness=dampness;
        shader.vertexShader=shader.vertexShader
          .replace('#include <common>','#include <common>\nvarying vec3 vStreetMetres;')
          .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvStreetMetres=(modelMatrix * vec4(transformed,1.)).xyz*1000.;');
        shader.fragmentShader=shader.fragmentShader
          .replace('#include <common>',`#include <common>
            varying vec3 vStreetMetres; uniform float streetDampness;
            float streetHash(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
            float streetNoise(vec3 p){
              vec3 f=fract(p),i=floor(p); f=f*f*(3.-2.*f);
              return mix(
                mix(mix(streetHash(i),streetHash(i+vec3(1,0,0)),f.x),
                    mix(streetHash(i+vec3(0,1,0)),streetHash(i+vec3(1,1,0)),f.x),f.y),
                mix(mix(streetHash(i+vec3(0,0,1)),streetHash(i+vec3(1,0,1)),f.x),
                    mix(streetHash(i+vec3(0,1,1)),streetHash(i+vec3(1,1,1)),f.x),f.y),f.z);
            }`)
          .replace('#include <color_fragment>',`#include <color_fragment>
            vec3 stGrid=vStreetMetres*vec3(${kind===1?'2.6,1.1,19.0':kind===2?`5.0,4.0,${frequency.toFixed(1)}`:`${frequency.toFixed(1)}`});
            float stReach=1.-smoothstep(.26,1.5,max(length(dFdx(stGrid)),length(dFdy(stGrid))));
            float stFine=(streetNoise(stGrid)-.5)*2.*stReach;
            float stMacro=(streetNoise(vStreetMetres*2.65)-.5);
            diffuseColor.rgb *= 1.+${color.toFixed(3)}*(stFine+.62*stMacro);
          `)
          .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
            roughnessFactor=clamp(roughnessFactor+stFine*${rough.toFixed(3)}-streetDampness*.23,.10,1.);
          `);
      };
      m.customProgramCacheKey=()=>`hwangridan-surface-v1-${m.name}`;
      m.needsUpdate=true;
    }
  });
}
