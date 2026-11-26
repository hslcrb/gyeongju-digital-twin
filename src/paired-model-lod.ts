import {Mesh,Vector3,type Group,type Camera,type Material} from 'three';
type Profile={near:number;variation:number;band:number;far:number};
type Part={mesh:Mesh;uniform:{value:number};fade:{value:number}};
type Tile={near?:Part;far?:Part;at:Vector3;distance:number;band:number;farMax:number};

function part(mesh:Mesh,mode:'near'|'far'):Part{
  const uniform={value:0},fade={value:1};
  function prepare(source:Material){
    const material=source.clone();
    const compile=source.onBeforeCompile;
    const key=source.customProgramCacheKey();
    material.onBeforeCompile=(shader,renderer)=>{
      compile.call(material,shader,renderer);
      shader.uniforms.pairedNear=uniform;
      shader.uniforms.pairedRetained=fade;
      shader.fragmentShader=shader.fragmentShader
        .replace('#include <common>','#include <common>\nuniform float pairedNear;\nuniform float pairedRetained;')
        .replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
          float pixelRank=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
          if (${mode==='near'?'pixelRank>=pairedNear':'pixelRank<pairedNear'}) discard;
          float farRank=fract(pixelRank+.382);
          if (farRank>=pairedRetained) discard;`);
    };
    material.customProgramCacheKey=()=>key+'|paired-screen-door:'+mode;
    return material;
  }
  mesh.material=Array.isArray(mesh.material)?mesh.material.map(prepare):prepare(mesh.material);
  return {mesh,uniform,fade};
}
const smooth=(a:number,b:number,x:number)=>{
  const t=Math.min(1,Math.max(0,(x-a)/Math.max(.0001,b-a)));
  return t*t*(3-2*t);
};

/** Preserve authored root transforms; transition only coverage, with complementary masks. */
export function createPairedModelLod(
  pattern:RegExp|((s:string)=>['Near'|'Far',string]|undefined),
  profile:(key:string)=>Profile,
){
  let tiles:Tile[]=[];
  const last=new Vector3(Infinity,Infinity,Infinity);
  return {
    install(root:Group){
      const keyed=new Map<string,Tile>();
      root.updateMatrixWorld(true);
      root.traverse(mesh=>{
        if(!(mesh instanceof Mesh))return;
        const match=typeof pattern==='function'?pattern(mesh.name):mesh.name.match(pattern)?.slice(1);
        if(!match)return;
        const [level,key]=match;
        let tile=keyed.get(key);
        if(!tile){
          let h=11;
          for(let i=0;i<key.length;i++)h=Math.imul(31,h)+key.charCodeAt(i)|0;
          const p=profile(key);
          tile={at:mesh.getWorldPosition(new Vector3()),distance:p.near+((h>>>0)%Math.max(1,p.variation))*.001,
            band:p.band,farMax:p.far};
          keyed.set(key,tile);
        }
        if(level==='Near')tile.near=part(mesh,'near');
        else tile.far=part(mesh,'far');
        mesh.visible=false;
      });
      tiles=[...keyed.values()];
      last.set(Infinity,Infinity,Infinity);
    },
    update(camera:Camera){
      if(!tiles.length||last.equals(camera.position))return;
      last.copy(camera.position);
      let near=0,far=0;
      for(const t of tiles){
        const d=t.at.distanceTo(camera.position);
        const amount=t.near&&t.far?1-smooth(t.distance-t.band,t.distance+t.band,d):t.near?1:0;
        const fade=1-smooth(t.farMax*.82,t.farMax,d);
        if(t.near){
          t.near.uniform.value=amount;t.near.fade.value=fade;
          t.near.mesh.visible=amount>0&&fade>0;near+=Number(t.near.mesh.visible);
        }
        if(t.far){
          t.far.uniform.value=amount;t.far.fade.value=fade;
          t.far.mesh.visible=amount<1&&fade>0;far+=Number(t.far.mesh.visible);
        }
      }
      return [near,far] as const;
    },
  };
}
