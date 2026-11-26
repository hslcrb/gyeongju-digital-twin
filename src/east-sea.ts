import {Box3,Frustum,Matrix4,Mesh,MeshStandardMaterial,Vector3,type Camera,type Group} from 'three';

// direction, wavelength (m), period (s), amplitude (m), phase
export const EAST_SEA_SWELLS=[
  [-.94,.34,64,6.4,.64,.6],[-.63,-.78,43,5.2,.39,2.1],
  [-.98,-.20,26,4.1,.23,4.4],[-.38,.925,17,3.3,.12,1.6],
  [-.78,-.625,8.6,2.35,.068,5.3],[-.09,.996,4.1,1.62,.026,2.8],
] as const;
const num=(n:number)=>n.toFixed(6);
const phaseCode=EAST_SEA_SWELLS.map(([x,z,len,period,amp,phase],i)=>
  `swell(vec2(${num(x)},${num(z)}),${num(len)},${num(6.2831853/period)},${num(amp)},${num(phase)},${i}.0,p,grain,field,crest);`).join('\n');
const source=`
uniform float seaClock;
uniform float seaDay;
uniform float seaFineDetail;
varying vec3 vSeaWorld;
void swell(vec2 d,float len,float rate,float amp,float seed,float family,vec2 p,float grain,inout vec3 f,inout float crest){
  float k=6.2831853/len;
  float phase=k*dot(d,p)-seaClock*rate+seed+.75*sin(dot(p,vec2(.017,-.021))+family*1.7)+.34*grain;
  float fade=1.-smoothstep(.55,2.4,fwidth(phase));
  float a=amp*fade;
  vec2 phases=k*d+.75*cos(dot(p,vec2(.017,-.021))+family*1.7)*vec2(.017,-.021);
  f+=a*vec3(sin(phase),cos(phase)*phases);
  if(family<4.0) crest+=a*pow(max(sin(phase),0.),5.);
}
float seaNoise(vec2 p){
  vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  vec4 a=fract(sin(vec4(dot(i,vec2(127.1,311.7)))+vec4(0.,127.1,311.7,438.8))*43758.5453);
  return mix(mix(a.x,a.y,f.x),mix(a.z,a.w,f.x),f.y);
}
`;
// Distances are encoded optically by the Blender coastal mesh; they are not bathymetry.
const shoreSource=`
float pulseHash(float x) { return fract(sin(x*11.9831+8.2957)*4371.2751); }
float coastPacket(float event, float shore, float group, float strands, float motionLod) {
  const float slot=7.4;
  float seed=pulseHash(event+19.7);
  float onset=event*slot+(.27+seed*.41)*slot+(group-.5)*2.1;
  float span=3.4+pulseHash(event+55.1)*2.45;
  float age=(seaClock-onset)/span;
  float present=smoothstep(-.05,.20,age)*(1.-smoothstep(.73,1.17,age));
  float travel=clamp(age,0.,1.);
  // One front that slows as it nears land; its crest and residual foam are finite.
  float head=mix(.16,.92,1.-pow(1.-travel,1.62));
  head+=(group-.5)*.23+strands*.038;
  float relative=shore-head;
  float sigma=(relative+.006)/(.018+seed*.014);
  float crest=exp(-sigma*sigma);
  float wake=exp(-abs(relative+.045)*16.)*(1.-smoothstep(-.020,.023,relative));
  float deposit=(1.-smoothstep(.85,1.08,age))*smoothstep(.43,.75,age);
  float breakup=smoothstep(.30,.66,group*.48+strands*.46+seed*.12);
  float waterPixels=1.-smoothstep(.024,.14,fwidth(shore));
  return motionLod*waterPixels*present*breakup*(crest*.78+wake*(.15+deposit*.30));
}
`;

export function isEastSeaSurface(name:string){
  return /^동해(?:[ _]+수평면|[ _]*·[ _]*수심|_수심)/u.test(name);
}
export function shouldAnimateEastSea(visible:boolean,intersects:boolean,distanceKm:number,hidden:boolean,reducedMotion:boolean) {
  return visible&&intersects&&distanceKm<5.8&&!hidden&&!reducedMotion;
}
export function createEastSea(){
  const clock={value:0},day={value:1},fineDetail={value:0};
  const decorated=new WeakSet<MeshStandardMaterial>(),bounds=new Map<Mesh,Box3>();
  const frustum=new Frustum(),matrix=new Matrix4(),nearest=new Vector3();
  function install(root:Group){
    root.updateWorldMatrix(true,true);
    root.traverse(node=>{
      if(!(node instanceof Mesh)||!isEastSeaSurface(node.name))return;
      if(!bounds.has(node))bounds.set(node,new Box3().setFromObject(node));
      for(const material of Array.isArray(node.material)?node.material:[node.material]){
        if(!(material instanceof MeshStandardMaterial)||decorated.has(material))continue;
        decorated.add(material);
        const compile=material.onBeforeCompile.bind(material);
        const key=material.customProgramCacheKey.bind(material);
        const detachedRockWash=material.name.startsWith('Sea_Munmu_Shore');
        const shoreDepth=detachedRockWash||material.name.startsWith('Sea_GampoNature_ShoreDepth');
        // The regional DEM has a zero-height sea surface above its global sea
        // plane. Blend an overlay above that datum, never a coloured rectangle.
        if(detachedRockWash){material.transparent=true;material.depthWrite=false;}
        material.onBeforeCompile=(shader,renderer)=>{
          compile(shader,renderer);
          shader.uniforms.seaClock=clock; shader.uniforms.seaDay=day; shader.uniforms.seaFineDetail=fineDetail;
          shader.vertexShader=shader.vertexShader
            .replace('#include <common>','#include <common>\nvarying vec3 vSeaWorld;')
            .replace('#include <begin_vertex>','#include <begin_vertex>\nvSeaWorld=(modelMatrix*vec4(position,1.)).xyz;');
          shader.fragmentShader=shader.fragmentShader
            .replace('#include <common>','#include <common>\n'+source+(shoreDepth?shoreSource:''))
            .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
vec2 p=(vSeaWorld.xz-vec2(25.,2.))*1000.;
float grain=seaNoise(p*.019+vec2(seaClock*.03,-seaClock*.045));
vec3 field=vec3(0.); float crest=0.;
// A frame-wide uniform keeps screen-space derivatives well-defined.
if(seaFineDetail>0.5){
${phaseCode}
}
float shore=0.;
${shoreDepth?`#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
  shore=clamp((vColor.g-.116)/.081,0.,1.);
#endif`:''}
float shoal=smoothstep(.04,.98,shore);
float visibleDetail=1.-smoothstep(.35,5.8,length(cameraPosition-vSeaWorld));
field*=visibleDetail;
crest*=visibleDetail;
vec3 oceanN=normalize(vec3(-field.y*(1.-shoal*.4),1.,-field.z*(1.-shoal*.4)));
normal=normalize(mat3(viewMatrix)*oceanN);
vec3 sight=normalize(cameraPosition-vSeaWorld);
float fresnel=.025+.975*pow(1.-max(dot(oceanN,sight),0.),5.);
float bright=clamp(.9*seaDay+.10,.10,1.);
vec3 deep=mix(vec3(.006,.025,.044),vec3(.012,.117,.175),bright);
vec3 fres=mix(vec3(.025,.046,.083),vec3(.173,.325,.411),bright);
float streak=seaNoise(p*.36+vec2(-seaClock*.47,seaClock*.18));
float foam=smoothstep(.79,1.14,crest)*(1.-smoothstep(.055,.17,max(fwidth(p.x),fwidth(p.y))*.01));
foam*=smoothstep(.39,.73,grain*.73+streak*.27)*seaDay;
// Preserve the mapped coastal hue without claiming metre-depth values.
deep=mix(deep,mix(vec3(.009,.039,.040),vec3(.048,.207,.166),bright),shoal*.79);
${shoreDepth?`
float roughGroup=seaNoise(p*.039+vec2(9.2,-4.7));
float group=mix(roughGroup,.5,smoothstep(.17,.75,max(fwidth(p.x),fwidth(p.y))*.039));
float strandFine=seaNoise(p*.19+vec2(seaClock*.093,-seaClock*.071));
float strands=mix(strandFine,.5,smoothstep(.26,1.15,max(fwidth(p.x),fwidth(p.y))*.19));
float event=floor(seaClock/7.4);
float packets=coastPacket(event,shore,group,strands,visibleDetail)+coastPacket(event-1.,shore,group,strands,visibleDetail);
// Low fading wash at the immediate edge with intermittent gaps, not a bright outline.
float film=smoothstep(.855,.975,shore)*smoothstep(.39,.74,group*.53+strands*.41+.08*grain);
foam=max(foam,(packets*.57+film*.13)*smoothstep(.045,.19,shoal)*seaDay);
`:''}
diffuseColor.rgb=mix(mix(deep*(.99+visibleDetail*grain*.069+field.x*.072),fres,fresnel),vec3(.72,.82,.81),foam*.82);
roughnessFactor=clamp(.26+visibleDetail*grain*.22+foam*.4,.2,.82);
${detachedRockWash?'diffuseColor.a*=smoothstep(.015,.22,shore);':''}
`);
        };
        material.customProgramCacheKey=()=>key()+(detachedRockWash?'|east-sea-rock-wash-v2':shoreDepth?'|east-sea-shoal-v4':'|east-sea-waves-v3');
        material.needsUpdate=true;
      }
    });
  }
  let phase=0,last:number|undefined;
  return {install,light(value:number){day.value=Math.max(0,Math.min(1,value));},
    frame(now:number,camera:Camera,background:boolean,reduced:boolean){
      matrix.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
      frustum.setFromProjectionMatrix(matrix);
      let nearby=false;
      for(const [mesh,b] of bounds){
        let visible=true;
        for(let node=mesh as import('three').Object3D|null;node;node=node.parent)if(!node.visible){visible=false;break;}
        if(visible&&frustum.intersectsBox(b)&&b.clampPoint(camera.position,nearest).distanceTo(camera.position)<5.8){
          nearby=true; break;
        }
      }
      // If the minimum distance to every rendered ocean mesh exceeds the
      // optical LOD radius, all wave derivatives would be multiplied by 0.
      // Preserve the shore wash and low-frequency static color in that case.
      fineDetail.value=nearby?1:0;
      const animate=shouldAnimateEastSea(nearby,true,0,background,reduced);
      // Do not jump by elapsed wall time when the scene was idle or the tab resumes.
      if(animate&&last!==undefined)phase+=Math.min(.18,(now-last)/1000);
      last=animate?now:undefined;
      clock.value=phase;
      return animate;
    },
  };
}
