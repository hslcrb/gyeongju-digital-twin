import {Box3,DoubleSide,Frustum,Matrix4,Mesh,ShaderMaterial,UniformsLib,UniformsUtils,Vector3,
  type Camera,type Object3D} from 'three';

export const BOMUN_WATER_ASSET='bomun-water.glb';
export const BOMUN_WATER_LEGACY='수역_28419792';
export const BOMUN_WATER_NAME='BomunLakeWaterSurface28419792';
export const BOMUN_HEIGHT_METRES=195.49560546875;
const expectedBounds=[[5.0029296875,-2.426025390625],[6.6962890625,-.410400390625]];
const maxFloat=.00050;
export const bomunDisplacementGLSL=`
float lakeShape(vec2 p,float softness){
  // Wind-gathered packets with modest lift, rather than incoming sea swell.
  vec2 q=p+vec2(sin(dot(p,vec2(.042,.035))),sin(dot(p,vec2(-.031,.044))+.89))*4.;
  float ripples=.121*sin(dot(q,vec2(.096,.071))-lakeClock*.82)
               +.077*sin(dot(q,vec2(.055,-.098))-lakeClock*.94+1.4)
               +.038*sin(dot(q,vec2(-.139,.02))-lakeClock*1.32+2.5);
  return ripples*(.48+.52*pow(.5+.5*sin(dot(p,vec2(.032,-.028))+sin(p.y*.027)),2.))*softness;
}
`;
const vertex=`
uniform float lakeClock;
varying vec2 vLake;
varying float vLittoral;
varying vec3 vWorld;
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
${bomunDisplacementGLSL}
void main(){
  vec4 world=modelMatrix*vec4(position,1.);
  vLake=world.xz*1000.-vec2(5800.,-1400.);
  vLittoral=uv.x;
  float amplitude=smoothstep(.0,.15,vLittoral);
  // The DSM often contains the apparent WATER surface itself. Keep the
  // small ripple displacement above the original level instead of alternating
  // which coincident surface wins the depth test across half the reservoir.
  world.y+=(lakeShape(vLake,amplitude)+.237*amplitude)*.001;
  vWorld=world.xyz;
  vec4 mvPosition=viewMatrix*world;
  gl_Position=projectionMatrix*mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}
`;
const fragment=`
uniform float lakeClock;
uniform float lakeDay;
uniform float lakeWarm;
uniform float lakeCloud;
uniform vec3 lakeSun;
varying vec2 vLake;
varying float vLittoral;
varying vec3 vWorld;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
${bomunDisplacementGLSL}
float lakeHash(vec2 p){
  vec3 v=fract(vec3(p.xyx)*.1031);
  v+=dot(v,v.yzx+33.33);
  return fract((v.x+v.y)*v.z);
}
float lakeNoise(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(lakeHash(i),lakeHash(i+vec2(1.,0.)),f.x),
             mix(lakeHash(i+vec2(0.,1.)),lakeHash(i+1.),f.x),f.y);
}
vec2 windlet(vec2 p,vec2 k,float rate,float seed) {
  float phase=dot(p,k)-lakeClock*rate+seed;
  // Let subpixel capillaries disappear continuously, not alias into visual strips.
  return cos(phase)*normalize(k)*(1.-smoothstep(.48,2.8,fwidth(phase)));
}
void main(){
  #include <logdepthbuf_fragment>
  vec2 p=vLake;
  float edge=clamp(vLittoral,0.,1.);
  float soft=smoothstep(.0,.15,edge);
  float surface=lakeShape(p,soft);
  vec2 slope=vec2(lakeShape(p+vec2(1.,0.),soft),lakeShape(p+vec2(0.,1.),soft))-surface;
  vec2 drift=p*.080+vec2(lakeClock*.026,-lakeClock*.013);
  float energy=lakeNoise(drift*.65+30.);
  float gust=mix(.19,.94,smoothstep(.16,.78,energy));
  vec2 warp=5.8*(vec2(lakeNoise(drift),lakeNoise(drift+vec2(19.,-8.)))-.5);
  vec2 q=p+warp;
  vec2 shear=vec2(sin(dot(p,vec2(.29,.14))),sin(dot(p,vec2(-.22,.28))+1.8))*.92;
  slope+=gust*(
      .143*windlet(q+shear,vec2(1.48,.73),3.1,0.)
     +.107*windlet(p-.63*warp+shear,vec2(-1.02,1.93),3.7,1.6)
     +.057*windlet(q-.72*shear,vec2(3.80,-1.24),5.3,2.1)
     +.041*windlet(q+shear,vec2(-2.1,-5.7),6.9,4.2));
  vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
  vec3 look=normalize(cameraPosition-vWorld);
  if(!gl_FrontFacing)n=-n;
  float facing=clamp(dot(n,look),0.,1.);
  vec3 r=reflect(-look,n);
  float shallow=smoothstep(.024,.51,edge);
  // Optical transition derived from distance to the mapped shoreline, NOT a depth survey.
  vec3 tint=mix(vec3(.061,.109,.084),vec3(.024,.102,.114),shallow);
  tint*=.24+.76*lakeDay;
  float fresnel=.0204+.9796*pow(1.-facing,5.);
  vec3 horizon=mix(vec3(.21,.32,.40),vec3(.48,.31,.19),lakeWarm*.76);
  vec3 zenith=vec3(.095,.21,.33);
  vec3 sky=mix(horizon,zenith,smoothstep(.0,.77,max(0.,r.y)));
  sky=mix(sky,vec3(.288,.325,.365),lakeCloud*.58)*(.12+.88*lakeDay);
  float sunHeight=smoothstep(-.075,.16,lakeSun.y);
  float sun=pow(max(0.,dot(r,lakeSun)),mix(47.,15.,lakeCloud))*.21*sunHeight*(1.-lakeCloud*.82)*lakeDay;
  float absorption=mix(.23,.93,shallow);
  float alpha=1.-(1.-absorption)*(1.-fresnel*.83);
  vec3 rgb=mix(tint,sky,fresnel*.88)+sun*vec3(1.,.85-lakeWarm*.27,.70-lakeWarm*.29);
  // No floor or underside sky is invented: the thin two-sided interface shows
  // the actual scene with a cooler tint. Terrain occlusion remains authoritative.
  if(!gl_FrontFacing){
    float window=smoothstep(.59,.71,facing);
    rgb=mix(vec3(.012,.055,.057),sky*.58,window)*(.65+.35*lakeDay);
    alpha=mix(.88,.37,window);
  }
  gl_FragColor=vec4(rgb,alpha);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
`;

function onlyNamed(root:Object3D|undefined,name:string){
  const matches:Mesh[]=[];
  root?.traverse(n=>{if(n instanceof Mesh&&n.name===name)matches.push(n);});
  return matches.length===1?matches[0]:undefined;
}
function approximately(n:number,b:number){return Math.abs(n-b)<.000002;}
export function verifiedBomunWater(regional:Object3D|undefined,replacement:Object3D|undefined){
  const host=onlyNamed(regional,BOMUN_WATER_LEGACY),mesh=onlyNamed(replacement,BOMUN_WATER_NAME);
  if(!host||!mesh)return;
  let count=0;replacement!.traverse(n=>{if(n instanceof Mesh)count++;});
  const p=mesh.geometry.getAttribute('position'),uv=mesh.geometry.getAttribute('uv');
  if(count!==1||host.geometry.getAttribute('position')?.count!==279||
     !p||p.count<=1000||p.count>=18000||!uv||uv.count!==p.count)return;
  host.updateWorldMatrix(true,false);mesh.updateWorldMatrix(true,false);
  const oldBounds=new Box3().setFromObject(host,true),bounds=new Box3().setFromObject(mesh,true);
  for(const [i,b] of [bounds.min,bounds.max].entries()){
    const a=[oldBounds.min,oldBounds.max][i];
    if(!approximately(b.x,expectedBounds[i][0])||!approximately(b.z,expectedBounds[i][1])||
       !approximately(b.x,a.x)||!approximately(b.y,a.y)||!approximately(b.z,a.z)||
       !approximately(b.y,BOMUN_HEIGHT_METRES/1000))return;
  }
  return {host,mesh,bounds};
}
export function createBomunWater(){
  let surface:Mesh|undefined;
  const bounds=new Box3(),frustum=new Frustum(),vp=new Matrix4(),nearest=new Vector3();
  const shared=UniformsUtils.merge([UniformsLib.fog,{
    lakeClock:{value:0},lakeDay:{value:1},lakeWarm:{value:0},lakeCloud:{value:.2},lakeSun:{value:new Vector3(.34,.75,.56).normalize()},
  }]);
  return {
    mount(regional:Object3D|undefined,layer:Object3D|undefined){
      const ready=verifiedBomunWater(regional,layer);
      if(!ready){if(layer)layer.visible=false;return false;}
      const mat=new ShaderMaterial({uniforms:shared,vertexShader:vertex,fragmentShader:fragment,fog:true,
        transparent:true,side:DoubleSide,depthWrite:false,forceSinglePass:true});
      mat.name='Bomun freshwater interface';
      ready.mesh.material=mat; ready.mesh.castShadow=ready.mesh.receiveShadow=false;
      const geometry=ready.mesh.geometry;
      geometry.computeBoundingBox();geometry.boundingBox?.expandByScalar(maxFloat);
      geometry.computeBoundingSphere();if(geometry.boundingSphere)geometry.boundingSphere.radius+=maxFloat;
      bounds.copy(ready.bounds).expandByScalar(maxFloat);
      surface=ready.mesh;ready.host.visible=false;
      return true;
    },
    light(day:number,warm:number,cloud:number,direction:readonly [number,number,number]){
      shared.lakeDay.value=day;shared.lakeWarm.value=warm;shared.lakeCloud.value=cloud;
      shared.lakeSun.value.set(...direction).normalize();
    },
    frame(now:number,camera:Camera,hidden:boolean,reduced:boolean){
      if(reduced){shared.lakeClock.value=0;return false;}
      if(hidden||!surface||!surface.visible||!surface.parent?.visible)return false;
      frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
      if(!frustum.intersectsBox(bounds)||bounds.clampPoint(camera.position,nearest).distanceToSquared(camera.position)>3.0**2)
        return false;
      shared.lakeClock.value=now*.001;
      return true;
    },
  };
}
