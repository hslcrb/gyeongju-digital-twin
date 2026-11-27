import {Mesh,MeshStandardMaterial,type Material,type Object3D} from 'three';
const treated = new WeakSet<Material>();
/** Subtle aggregate on already verified closed asphalt and shoulders. */
export function installExpresswayAsphalt(model:Object3D){
  model.traverse(node=>{
    if(!(node instanceof Mesh))return;
    for(const material of Array.isArray(node.material)?node.material:[node.material]){
      if(!(material instanceof MeshStandardMaterial)||treated.has(material)||
         !/^Expressway (?:rough asphalt|bridge asphalt|asphalt shoulders)$/.test(material.name))continue;
      treated.add(material);
      const before=material.onBeforeCompile.bind(material);
      const previousKey=material.customProgramCacheKey();
      material.onBeforeCompile=(shader,renderer)=>{
        before(shader,renderer);
        shader.vertexShader=shader.vertexShader
          .replace('#include <common>','#include <common>\nvarying vec2 gxExpresswayMeters;')
          .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\ngxExpresswayMeters=(modelMatrix*vec4(transformed, 1.0)).xz * 1000.0;');
        shader.fragmentShader=shader.fragmentShader
          .replace('#include <common>',`#include <common>
          varying vec2 gxExpresswayMeters;
          float gxAggregate(vec2 p){
            vec2 i=floor(p), f=fract(p);
            vec4 k=fract(sin(vec4(dot(i,vec2(31.37,83.17)),dot(i+vec2(1.,0.),vec2(31.37,83.17)),dot(i+vec2(0.,1.),vec2(31.37,83.17)),dot(i+vec2(1.),vec2(31.37,83.17))))*31793.7323);
            f=f*f*(3.0-2.0*f);
            return mix(mix(k.x,k.y,f.x),mix(k.z,k.w,f.x),f.y);
          }`)
          .replace('#include <color_fragment>',`#include <color_fragment>
          float gxPxf=max(length(dFdx(gxExpresswayMeters)),length(dFdy(gxExpresswayMeters)));
          float gxBase=gxAggregate(gxExpresswayMeters*0.61)-0.5;
          float gxFine=gxAggregate(gxExpresswayMeters*14.0)-0.5;
          float gxFres=1.0-smoothstep(0.02,0.13,gxPxf);
          float gxFade=1.0-smoothstep(0.72,5.7,gxPxf);
          diffuseColor.rgb *= 1.0 + gxFade*gxBase*.10 + gxFres*gxFine*.17;`)
          .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor + gxFres*gxFine*.06,0.0,1.0);');
      };
      material.customProgramCacheKey=()=>previousKey+'|expressway-aggregate-v1';
      material.needsUpdate=true;
    }
  });
}
