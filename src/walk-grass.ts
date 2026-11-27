import {BufferGeometry,DoubleSide,DynamicDrawUsage,Float32BufferAttribute,Group,
  InstancedBufferAttribute,InstancedMesh,MeshLambertMaterial,Object3D} from 'three';
import stock from './walk-grass-stock.json';
import {createGrassTrail,walkGrassCapacity,walkGrassLife,type WalkGrassSurface} from './walk-grass-motion';

export function createWalkGrass(root:Group,draw:()=>void){
  const trail=createGrassTrail(),pose=new Object3D();
  const geo=new BufferGeometry();
  geo.setAttribute('position',new Float32BufferAttribute(stock.p,3));
  geo.setAttribute('color',new Float32BufferAttribute(stock.c,3));
  geo.setIndex(stock.i);geo.computeVertexNormals();
  const motions=new InstancedBufferAttribute(new Float32Array(walkGrassCapacity*3),3).setUsage(DynamicDrawUsage);
  geo.setAttribute('grassTouch',motions);
  const material=new MeshLambertMaterial({vertexColors:true,side:DoubleSide,color:0xffffff});
  const uniform={value:0};
  material.onBeforeCompile=(s)=>{
    s.uniforms.grassTime=uniform;
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
      attribute vec3 grassTouch;
      uniform float grassTime;
      varying float grassAge;
    `).replace('#include <begin_vertex>',`#include <begin_vertex>
      grassAge=max(0.0,grassTime-grassTouch.x);
      float u=clamp(grassAge / ${(walkGrassLife*.001).toFixed(3)},0.0,1.0);
      float pressure=(1.0-u)*(1.0-u);
      float tip=clamp(transformed.y*5.50,0.0,1.0);
      tip*=tip;
      float spring=sin(grassAge*22.0+grassTouch.z*4.5)
        * (1.0-exp(-grassAge*36.0)) * exp(-grassAge*5.1);
      transformed.x+=tip*(grassTouch.y*0.117*pressure + .048*spring);
      transformed.z+=tip*(.138*pressure + grassTouch.y*.027*spring);
      transformed.y*=1.0-tip*(.37*pressure-.09*spring);
    `);
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float grassAge;').replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
      // Tiny footprint coverage, no transparent-sort geometry or alpha halo.
      float grassAlpha=(0.36 + .64*smoothstep(0.0,.075,grassAge))
        * (1.0-smoothstep(.49,${(walkGrassLife*.001).toFixed(3)},grassAge));
      float sampleThreshold=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
      if(grassAlpha<=sampleThreshold)discard;
    `);
  };
  material.customProgramCacheKey=()=> 'walk-grass-blade-bend-v1';
  const batch=new InstancedMesh(geo,material,walkGrassCapacity);
  batch.name='WalkGrass GPU · local visual pulse';
  batch.instanceMatrix.setUsage(DynamicDrawUsage);batch.visible=false;batch.count=0;
  // A tiny transient patch. Exclude it from picking, flight solids and shadows.
  batch.frustumCulled=false;batch.raycast=()=>{};root.add(batch);
  let surface:WalkGrassSurface|undefined;
  // Age within this session; an epoch resets whenever all footsteps expire.
  let origin=0;
  function sync(){
    batch.count=trail.active.length;batch.visible=batch.count>0;
    if(!batch.visible)return;
    trail.active.forEach(({x,y,z,yaw,size,drive,phase,start},i)=>{
      pose.position.set(x,y,z);pose.rotation.y=yaw;pose.scale.setScalar(size*.001);pose.updateMatrix();
      batch.setMatrixAt(i,pose.matrix);motions.setXYZ(i,(start-origin)*.001,drive,phase);
    });
    batch.instanceMatrix.clearUpdateRanges();batch.instanceMatrix.addUpdateRange(0,batch.count*16);batch.instanceMatrix.needsUpdate=true;
    motions.clearUpdateRanges();motions.addUpdateRange(0,batch.count*3);motions.needsUpdate=true;
  }
  function clear(){
    const changed=trail.active.length>0;
    trail.clear();sync();if(changed)draw();
  }
  function step(x:number,y:number,z:number,dx:number,dz:number){
    const now=performance.now();
    if(!trail.active.length)origin=now;
    if(trail.add(x,y,z,dx,dz,now,surface)){uniform.value=(now-origin)*.001;sync();draw();}
  }
  function frame(now:number){
    if(!batch.visible)return false;
    uniform.value=Math.max(0,(now-origin)*.001);
    if(trail.expire(now))sync();
    return batch.visible;
  }
  function setSurface(source?:WalkGrassSurface){if(surface!==source){surface=source;clear();}}
  return {setSurface,step,frame,clear};
}
