import {MeshStandardMaterial,type Material,type Mesh,type Object3D} from 'three';

const knownArchitecture=/(?:-exterior(?:-city)?|(?:-hanok)?-frontage|-storefront|hwangridan-streetfronts|hwangnamgwan|hwangridan-center|bulguksa|woljeonggyo|donggung-wolji|cheomseongdae|premium-dance-building|gyeongju-world-park|(?:^|-)toll|gampo-office|seokguram|(?:station|royal-tomb|pavilion|pagoda|mosque|(?:sea-)?lighthouse)(?:-city)?|old-station|silla-great-bell)\.glb$/i;
const built=/(?:^shop_|^mapped-walls|wall|roof|building|facade|(?:ex|in)terior|house|door|sash|window(?:Frame|_Frame)|pavilion|gate|pagoda|tower|bridge|deck|rafter|eav[es]|canopy|column|plinth|masonry|beam|brick|mullion|parapet|벽체|벽면|지붕|외벽|건물|석축|기단|교량|누각|등대|등명기|석탑|첨성대|종각|승강장|역사|요금소|처마|서까래|담장|방파제)/i;
const natural=/Copernicus|^terrain|_DSM|Terrain|^mapped-(?:green|trees|tomb-relief)|^(?:도로|street|road|rail|동해|수역|sea_|water|garden|grass|forest|ground|coastline|Boundary)|(?:^|[_ /])(?:sand|grass|water|terrain|dsm|gravel|asphalt|lawn|foliage|leaf|vegetation)(?:[_ /]|$)|tuft|lighting|Billboard|Lens|beam[-_]light|sunset|skyview|shadow|\b(?:ground|parking|paving|road|path)[ _-]/i;
const protectedSurface=/(?:clear.?glass|glaz|glass|tintPane|traffic|marquee|bulb|fixture|lantern|lamp|light[ _.-]?(?:lens|source)?(?:$|[_ .-])|fixture|window[ _-]?(?:pane|glass)|조명|전구|광원|등명기|라이트)/i;

/** Use the solar altitude that already drives the Gyeongju scene. No weather
 * changes the activation time, and factual moon position is not inferred. */
export function exteriorNightStrength(solarAltitude:number,cloud:number){
  if(!Number.isFinite(solarAltitude)||solarAltitude>=-3.5)return 0;
  const t=Math.max(0,Math.min(1,(-3.5-solarAltitude)/9.5));
  const overcast=Number.isFinite(cloud)?Math.max(0,Math.min(1,cloud)):0;
  return t*t*(3-2*t)*(1-.34*overcast);
}
function namedArchitecture(node:Object3D,asset:string){
  if(natural.test(node.name)||protectedSurface.test(node.name))return false;
  if(built.test(node.name))return true;
  let matched=knownArchitecture.test(asset);
  for(let parent=node.parent,depth=0;parent?.parent&&depth<4;parent=parent.parent,depth++){
    if(natural.test(parent.name)||protectedSurface.test(parent.name))return false;
    if(built.test(parent.name))matched=true;
  }
  return matched;
}
function skin(mat:Material):mat is MeshStandardMaterial{
  if(!(mat instanceof MeshStandardMaterial)||mat.transparent||mat.opacity!==1||
      !mat.depthWrite||mat.alphaTest>0||natural.test(mat.name)||protectedSurface.test(mat.name))return false;
  // Existing authored sources (market under-canopy fixtures, storefront
  // lettering etc.) retain their own color, intensity and alpha exactly.
  return !mat.emissiveMap&&(Math.max(mat.emissive.r,mat.emissive.g,mat.emissive.b)<1e-7||mat.emissiveIntensity===0);
}

export function createNightExteriors(){
  const weight={value:0};
  const builtFrom=new WeakMap<MeshStandardMaterial,MeshStandardMaterial>();
  type MaterialInput=Material|Material[];
  type Entry={base:MaterialInput;dark?:MaterialInput};
  const attached=new Map<Mesh,Entry>();
  function variant(source:Material){
    if(!skin(source))return source;
    const previous=builtFrom.get(source);if(previous)return previous;
    const altered=source.clone();
    // Render composition and collision intentionally share the live exact
    // proxy clipping metadata, even after a material change.
    altered.userData=source.userData;
    const compile=source.onBeforeCompile;
    const key=source.customProgramCacheKey.bind(source);
    altered.onBeforeCompile=(shader,renderer)=>{
      compile.call(altered,shader,renderer);
      shader.uniforms.exteriorNightWeight=weight;
      shader.fragmentShader=shader.fragmentShader
        .replace('#include <common>','#include <common>\nuniform float exteriorNightWeight;')
        .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
if(exteriorNightWeight>0.){
  vec3 exteriorN=inverseTransformDirection(normal,viewMatrix);
  float skyView=smoothstep(-.23,.88,exteriorN.y);
  float cityKey=max(0.,dot(exteriorN,vec3(.512,.652,.560)));
  vec3 horizonFill=vec3(.385,.510,.727)*(.115+.12*skyView);
  vec3 skyKey=vec3(.486,.610,.835)*(.26*cityKey);
  reflectedLight.indirectDiffuse += diffuseColor.rgb*(horizonFill+skyKey)*exteriorNightWeight;
}`);
    };
    altered.customProgramCacheKey=()=>key()+'|gyeongju-exterior-night-v1';
    builtFrom.set(source,altered);
    return altered;
  }
  function illuminate(entry:Entry){
    return entry.dark??=(Array.isArray(entry.base)?entry.base.map(variant):variant(entry.base));
  }
  function install(asset:string,root:Object3D){
    let count=0;
    root.traverse(node=>{
      const mesh=node as Mesh;
      if(!mesh.isMesh||!namedArchitecture(mesh,asset))return;
      const base=mesh.material,existing=attached.get(mesh);
      if(existing&&(base===existing.base||base===existing.dark))return;
      const slots=(Array.isArray(base)?base:[base]).filter(skin).length;
      if(!slots){attached.delete(mesh);return;}
      count+=slots;
      const entry={base};
      attached.set(mesh,entry);
      if(weight.value>0)mesh.material=illuminate(entry);
    });
    return count;
  }
  return {
    install,
    update(altitude:number,cloud:number){
      const before=weight.value>0;
      weight.value=exteriorNightStrength(altitude,cloud);
      const after=weight.value>0;
      // Only cross this pass at the daylight threshold. Daytime uses the
      // exact original material, cache/program and authored numeric values.
      if(before!==after)for(const [mesh,entry] of attached){
        if(after&&mesh.material===entry.base)mesh.material=illuminate(entry);
        else if(!after&&mesh.material===entry.dark)mesh.material=entry.base;
      }
      return weight.value;
    },
  };
}
