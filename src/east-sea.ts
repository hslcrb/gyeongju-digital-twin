import {decorateRockCoast,ROCK_COAST_WATER} from './rock-coast.ts';
import {Box3,BufferGeometry,Float32BufferAttribute,Frustum,Matrix4,Mesh,MeshStandardMaterial,Vector3,type Camera,type Group} from 'three';

// direction, wavelength (m), period (s), amplitude (m), phase
export const EAST_SEA_SWELLS=[
  [-.94,.34,64,6.4,.64,.6],[-.63,-.78,43,5.2,.39,2.1],
  [-.98,-.20,26,4.1,.23,4.4],[-.38,.925,17,3.3,.12,1.6],
  [-.78,-.625,8.6,2.35,.068,5.3],[-.09,.996,4.1,1.62,.026,2.8],
] as const;
const num=(n:number)=>n.toFixed(6);
const phaseCode=EAST_SEA_SWELLS.map(([x,z,len,period,amp,phase],i)=>
  `swell(vec2(${num(x)},${num(z)}),${num(len)},${num(6.2831853/period)},${num(amp)},${num(phase)},${i}.0,p,grain,field,crest);`).join('\n');
// Bounded, coast-specific: refine the original triangles, not a rectangular overlay.
export const MAX_HARBOR_AMP_METRES=1.05;
export function refineHarborWater(original:BufferGeometry,step=.023,maxVertices=64000){
  const p=original.getAttribute('position');
  if(!p||p.count<3||original.groups.length>1||Object.keys(original.attributes).some(k=>!['position','normal','color'].includes(k)))return;
  const n=original.getAttribute('normal'),c=original.getAttribute('color'),idx=original.index;
  if((idx?.count??p.count)%3!==0)return;
  const xyz:number[]=[],norms:number[]=[],colors:number[]=[],triangles:number[]=[];
  for(let i=0;i<p.count;i++){
    xyz.push(p.getX(i),p.getY(i),p.getZ(i));if(n)norms.push(n.getX(i),n.getY(i),n.getZ(i));
    if(c){colors.push(c.getX(i),c.getY(i),c.getZ(i));if(c.itemSize===4)colors.push(c.getW(i));}
  }
  const iAt=(i:number)=>idx?idx.getX(i):i;
  const pair=(i:number,j:number)=>Math.min(i,j)*maxVertices+Math.max(i,j);
  const edgeCount=new Map<number,{a:number;b:number;n:number}>();
  const pointKeys=new Map<string,number>();
  const canonical=(i:number)=>{
    const at=i*3,k=xyz.slice(at,at+3).map(x=>Math.round(x*1e7)).join('/');
    const prev=pointKeys.get(k);if(prev!==undefined)return prev;
    pointKeys.set(k,i);return i;
  };
  if(p.count>=maxVertices)return;
  for(let i=0;i<(idx?.count??p.count);i+=3){
    const a=canonical(iAt(i)),b=canonical(iAt(i+1)),c=canonical(iAt(i+2));
    for(const [u,v] of [[a,b],[b,c],[c,a]]){
      const k=pair(u,v),old=edgeCount.get(k);if(old)old.n++;else edgeCount.set(k,{a:u,b:v,n:1});
    }
  }
  const boundary=[...edgeCount.values()].filter(x=>x.n===1);
  if(!boundary.length)return;
  const mids=new Map<number,number>(),stack:number[][]=[];
  const len2=(a:number,b:number)=>(xyz[a*3]-xyz[b*3])**2+(xyz[a*3+2]-xyz[b*3+2])**2;
  const midpoint=(a:number,b:number)=>{
    const k=pair(a,b),old=mids.get(k);if(old!==undefined)return old;
    const m=xyz.length/3;
    for(let j=0;j<3;j++)xyz.push(.5*(xyz[3*a+j]+xyz[3*b+j]));
    if(n)for(let j=0;j<3;j++)norms.push(.5*(norms[3*a+j]+norms[3*b+j]));
    if(c)for(let j=0;j<c.itemSize;j++)colors.push(.5*(colors[c.itemSize*a+j]+colors[c.itemSize*b+j]));
    mids.set(k,m);return m;
  };
  for(let i=0;i<(idx?.count??p.count);i+=3)stack.push([iAt(i),iAt(i+1),iAt(i+2)]);
  while(stack.length){
    const [a,b,c]=stack.pop()!;
    const ab=len2(a,b),bc=len2(b,c),ca=len2(c,a);
    if(Math.max(ab,bc,ca)<=step*step){triangles.push(a,b,c);continue;}
    // Discard the private derivative altogether rather than publish partial refinement.
    if(xyz.length/3>=maxVertices-1||triangles.length+stack.length*3>maxVertices*18)return;
    if(ab>=bc&&ab>=ca){const m=midpoint(a,b);stack.push([a,m,c],[m,b,c]);}
    else if(bc>=ca){const m=midpoint(b,c);stack.push([b,m,a],[m,c,a]);}
    else {const m=midpoint(c,a);stack.push([c,m,b],[m,a,b]);}
  }
  if(xyz.length===p.count*3)return;
  // The capped border distance uses the same bounds and squared projection
  // for every generated vertex; prepare each fixed shoreline segment once.
  const shore=boundary.flatMap(({a,b})=>{
    const ax=xyz[3*a],az=xyz[3*a+2],dx=xyz[3*b]-ax,dz=xyz[3*b+2]-az;
    const length=dx*dx+dz*dz;
    if(length<=1e-18)return [];
    return [{ax,az,dx,dz,length,minX:Math.min(ax,ax+dx)-.056,maxX:Math.max(ax,ax+dx)+.056,
      minZ:Math.min(az,az+dz)-.056,maxZ:Math.max(az,az+dz)+.056}];
  });
  // A one-axis bucket returns a superset of the same padded bounding box
  // checks below. Keep a small per-build memory bound for nonsite geometry.
  const binSize=.112,bucket=(x:number)=>Math.floor(x/binSize);
  let entries=0;
  const useIndex=shore.every(({minX,maxX})=>{
    const lo=bucket(minX),hi=bucket(maxX);
    return Number.isSafeInteger(lo)&&Number.isSafeInteger(hi)&&hi-lo<128&&(entries+=hi-lo+1)<=262144;
  });
  const byX=new Map<number,typeof shore>(),empty:typeof shore=[];
  if(useIndex)for(const segment of shore){
    const hi=bucket(segment.maxX);
    for(let i=bucket(segment.minX);i<=hi;i++){
      const items=byX.get(i);
      if(items)items.push(segment);else byX.set(i,[segment]);
    }
  }
  const edgeDist=new Float32Array(xyz.length/3);
  for(let i=0;i<edgeDist.length;i++){
    const x=xyz[3*i],z=xyz[3*i+2];let min=.056**2;
    const candidates=useIndex&&Number.isFinite(x)?byX.get(bucket(x))??empty:shore;
    for(const {ax,az,dx,dz,length,minX,maxX,minZ,maxZ} of candidates){
      if(x<minX||x>maxX||z<minZ||z>maxZ)continue;
      const t=Math.max(0,Math.min(1,((x-ax)*dx+(z-az)*dz)/length));
      min=Math.min(min,(x-ax-t*dx)**2+(z-az-t*dz)**2);
    }
    edgeDist[i]=Math.sqrt(min)*1000;
  }
  const g=new BufferGeometry();
  g.setAttribute('position',new Float32BufferAttribute(xyz,3));
  g.setIndex(triangles);
  if(n)g.setAttribute('normal',new Float32BufferAttribute(norms,3));else g.computeVertexNormals();
  if(c)g.setAttribute('color',new Float32BufferAttribute(colors,c.itemSize));
  g.setAttribute('harborWaterBorder',new Float32BufferAttribute(edgeDist,1));
  g.computeBoundingBox();g.computeBoundingSphere();
  g.boundingBox!.expandByScalar(MAX_HARBOR_AMP_METRES*.001);
  g.boundingSphere!.radius+=MAX_HARBOR_AMP_METRES*.001;
  return g;
}
const harborVertices=`
uniform float seaClock;
uniform float seaFineDetail;
float seaDisplacement(vec2 p) {
  float packet=.74+.22*sin(dot(p,vec2(.011,.018))+1.3)+.12*sin(dot(p,vec2(-.023,.010)));
  vec2 warp=vec2(sin(dot(p,vec2(.028,.015))),sin(dot(p,vec2(-.017,.023))+2.))*4.2;
  vec2 q=p+warp;
  float u=dot(q,vec2(-.82,.57))*.0628-seaClock*.73+.65;
  float v=dot(q,vec2(-.52,-.854))*.0865-seaClock*.94+2.4;
  return (.47*(sin(u)+.21*cos(2.*u))+.28*sin(v)+.16*sin(dot(q,vec2(.27,.96))*.1013-seaClock*1.17))*packet;
}
`;

// A finite geometric front uses the same event family as the local whitewater.
const coastalVertices=`
float breakerSeed(float x){return fract(sin(x*11.9831+8.2957)*4371.2751);}
float liftedBreaker(float event,float shore,vec2 p){
  float seed=breakerSeed(event+19.7);
  float arm=.5+.26*sin(dot(p,vec2(.044,-.027)))+.15*sin(dot(p,vec2(-.015,.068))+2.);
  float onset=event*7.4+(.27+seed*.41)*7.4+(arm-.5)*2.1;
  float age=(seaClock-onset)/(3.4+breakerSeed(event+55.1)*2.45);
  float envelope=smoothstep(-.05,.20,age)*(1.-smoothstep(.68,.98,age));
  float head=mix(.16,.92,1.-pow(1.-clamp(age,0.,1.),1.62))+(arm-.5)*.23;
  float distanceToFront=(shore-head)/(.047+seed*.021);
  return .23*envelope*exp(-distanceToFront*distanceToFront)*smoothstep(.29,.71,arm);
}
`;

const source=`
uniform float seaClock;
uniform float seaDay;
uniform float seaFineDetail;
varying vec3 vSeaWorld;
varying float vSeaGeometry;
varying float vSeaBorder;
void swell(vec2 d,float len,float rate,float amp,float seed,float family,vec2 p,float grain,inout vec3 f,inout float crest){
  float k=6.2831853/len;
  vec2 flow=vec2(sin(dot(p,vec2(.028,.015))+family*.82),sin(dot(p,vec2(-.017,.023))+family*1.39+2.));
  float phase=k*dot(d,p+flow*(2.35+.27*family))-seaClock*rate+seed+
    .57*sin(dot(p,vec2(.017,-.021))+family*1.7)+.54*grain;
  float fade=1.-smoothstep(.55,2.4,fwidth(phase));
  float a=amp*fade*(.50+.55*grain);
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
  const harborNames=/^동해[ _]*·[ _]*수심[ _]+없는[ _]+시각용[ _]+평면$/u;
  const harborMeshes=new WeakSet<Mesh>();
  const rockMaterials=new WeakSet<MeshStandardMaterial>();
  const frustum=new Frustum(),matrix=new Matrix4(),nearest=new Vector3();
  function install(root:Group){
    root.updateWorldMatrix(true,true);
    root.traverse(node=>{
      if(!(node instanceof Mesh))return;
      decorateRockCoast(node,clock,day,rockMaterials);
      if(!isEastSeaSurface(node.name))return;
      if(harborNames.test(node.name)&&!harborMeshes.has(node)){
        harborMeshes.add(node);
        const refined=refineHarborWater(node.geometry);
        if(refined)node.geometry=refined;
      }
      if(!bounds.has(node))bounds.set(node,new Box3().setFromObject(node));
      for(const material of Array.isArray(node.material)?node.material:[node.material]){
        if(!(material instanceof MeshStandardMaterial)||decorated.has(material))continue;
        decorated.add(material);
        const compile=material.onBeforeCompile.bind(material);
        const key=material.customProgramCacheKey.bind(material);
        const intertidalWash=material.name.startsWith(ROCK_COAST_WATER);
        const detachedRockWash=material.name.startsWith('Sea_Munmu_Shore')||intertidalWash;
        const geometric=node.geometry.hasAttribute('harborWaterBorder');
        const coastal=/^동해_수평면_자연해안_/u.test(node.name);
        const shoreDepth=detachedRockWash||material.name.startsWith('Sea_GampoNature_ShoreDepth');
        // The regional DEM has a zero-height sea surface above its global sea
        // plane. Blend an overlay above that datum, never a coloured rectangle.
        if(detachedRockWash){material.transparent=true;material.depthWrite=false;}
        material.onBeforeCompile=(shader,renderer)=>{
          compile(shader,renderer);
          shader.uniforms.seaClock=clock; shader.uniforms.seaDay=day; shader.uniforms.seaFineDetail=fineDetail;
          shader.vertexShader=shader.vertexShader
            .replace('#include <common>','#include <common>\nvarying vec3 vSeaWorld;\nvarying float vSeaGeometry;\nvarying float vSeaBorder;\n'+(geometric?'attribute float harborWaterBorder;\n':'')+(geometric||coastal?harborVertices:'')+(coastal?coastalVertices:''))
            .replace('#include <begin_vertex>',`#include <begin_vertex>
vSeaGeometry=0.;
vSeaBorder=${geometric?'harborWaterBorder':'56.'};
${geometric||coastal?`
vec3 meanSea=(modelMatrix*vec4(position,1.)).xyz;
if(seaFineDetail>.5){
  vec2 swellPos=(meanSea.xz-vec2(26.5,2.7))*1000.;
  ${geometric?`float offshore=smoothstep(5.,51.,harborWaterBorder);`:`
  float optical=0.;
  #if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
    optical=clamp((vColor.g-.116)/.081,0.,1.);
  #endif
  float offshore=.42*smoothstep(.08,.22,optical)*(1.-smoothstep(.79,.99,optical));
  ${intertidalWash?`#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
    offshore=smoothstep(5.,51.,vColor.r*56.);
  #endif`:''}
  `}
  float closeEnough=1.-smoothstep(1.9,4.35,distance(cameraPosition,meanSea));
  vSeaGeometry=seaDisplacement(swellPos)*offshore*closeEnough;
  ${coastal?`
  float breakerEvent=floor(seaClock/7.4);
  float raised=liftedBreaker(breakerEvent,optical,swellPos)+liftedBreaker(breakerEvent-1.,optical,swellPos);
  vSeaGeometry+=raised*closeEnough*smoothstep(.12,.26,optical)*(1.-smoothstep(.91,.99,optical));
  `:''}
  ${intertidalWash?'vSeaGeometry=max(-.09,vSeaGeometry);':''}
  transformed.y+=vSeaGeometry*.001/max(.000001,abs(modelMatrix[1].y));
}
`:''}
vSeaWorld=(modelMatrix*vec4(transformed,1.)).xyz;`);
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
${geometric?`
float sheltered=1.-smoothstep(.29,.67,length((vSeaWorld.xz-vec2(26.43,2.77))*vec2(1.,.75)));
float quay=(1.-smoothstep(3.,40.,vSeaBorder))*.20;
shoal=max(shoal,quay);
`:''}
float viewDistance=length(cameraPosition-vSeaWorld);
float visibleDetail=1.-smoothstep(.52,5.8,viewDistance);
field*=visibleDetail;
crest*=visibleDetail;
vec2 geoSlope=vec2(0.);
${geometric||coastal?`
vec3 geomN=normalize(cross(dFdx(vSeaWorld),dFdy(vSeaWorld)));
geomN*=sign(geomN.y);
geoSlope=geomN.xz/max(.35,geomN.y)*.64;
`:''}
vec2 microSlope=-field.yz*(1.-shoal*.46)*(.52+.40*grain);
vec3 oceanN=normalize(vec3(geoSlope.x+microSlope.x,1.,geoSlope.y+microSlope.y));
normal=normalize(mat3(viewMatrix)*oceanN);
vec3 sight=normalize(cameraPosition-vSeaWorld);
float fresnel=.17+.55*pow(1.-max(dot(oceanN,sight),0.),4.3);
float bright=clamp(.9*seaDay+.10,.10,1.);
vec3 deep=mix(vec3(.006,.025,.044),vec3(.012,.117,.175),bright);
vec3 fres=mix(vec3(.018,.039,.071),vec3(.099,.201,.267),bright);
float streak=seaNoise(p*.36+vec2(-seaClock*.47,seaClock*.18));
float foam=smoothstep(.43,.82,crest+max(0.,vSeaGeometry-.24)*.62)*(1.-smoothstep(.055,.17,max(fwidth(p.x),fwidth(p.y))*.01));
foam*=smoothstep(.56,.81,grain*.56+streak*.44)*seaDay;
${geometric?'foam*=mix(.73,.22,sheltered);':''}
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
roughnessFactor=clamp(.52+visibleDetail*grain*.24+foam*.29,.46,.94);
// Optical bulk scattering and sky color provide the highlights elsewhere; cap
// the default direct-light plastic lobe without removing diffuse sun or foam.
metalnessFactor=0.;

${detachedRockWash?'diffuseColor.a*=smoothstep(.015,.22,shore);':''}
`);
          shader.fragmentShader=shader.fragmentShader.replace('#include <lights_fragment_end>',
            '#include <lights_fragment_end>\nreflectedLight.directSpecular *= .24;\nreflectedLight.indirectSpecular *= .57;');
        };
        material.customProgramCacheKey=()=>key()+(intertidalWash?'|east-sea-intertidal-v1':detachedRockWash?'|east-sea-rock-wash-v3':shoreDepth?'|east-sea-shoal-v5':geometric?'|east-sea-harbor-mesh-v1':'|east-sea-waves-v4');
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
