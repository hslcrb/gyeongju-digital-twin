import {DynamicDrawUsage,Frustum,InstancedBufferAttribute,InstancedMesh,Material,Matrix4,Mesh,MeshStandardMaterial,Vector3,type Group,type Camera} from 'three';
type Profile={near:number;variation:number;band:number;far:number};
type Part={mesh:Mesh;uniform:{value:number};fade:{value:number};source:Material|Material[];mode:'near'|'far';active:boolean};
type Member={part:Part;pose:Matrix4};
type Batch={mesh:InstancedMesh;members:Member[];params:InstancedBufferAttribute;slots:Member[]};
const cell=.08; // 80 m; retain locality and avoid city-scale aggregate bounds.

function attachMask(material:Material,source:Material,mode:Part['mode'],parameters?:{near:Part['uniform'];fade:Part['fade']}){
  const compile=source.onBeforeCompile,key=source.customProgramCacheKey();
  material.onBeforeCompile=(shader,renderer)=>{
    compile.call(material,shader,renderer);
    if(parameters){
      shader.uniforms.pairedNear=parameters.near;
      shader.uniforms.pairedRetained=parameters.fade;
      shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
        '#include <common>\nuniform float pairedNear;\nuniform float pairedRetained;');
    }else{
      shader.vertexShader=shader.vertexShader
        .replace('#include <common>','#include <common>\nattribute vec2 pairedParameters;\nvarying vec2 pairedCoverage;')
        .replace('#include <begin_vertex>','#include <begin_vertex>\npairedCoverage=pairedParameters;');
      shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
        '#include <common>\nvarying vec2 pairedCoverage;');
    }
    const near=parameters?'pairedNear':'pairedCoverage.x',retained=parameters?'pairedRetained':'pairedCoverage.y';
    shader.fragmentShader=shader.fragmentShader.replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
      float pixelRank=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
      if (${mode==='near'?'pixelRank>=':'pixelRank<'}${near}) discard;
      float farRank=fract(pixelRank+.382);
      if (farRank>=${retained}) discard;`);
  };
  material.customProgramCacheKey=()=>key+'|paired-screen-door:'+mode+(parameters?'':'|instance');
}

function collectBatches(root:Group,parts:Part[]):Batch[]{
  root.updateWorldMatrix(true,true);
  if(!root.matrixWorld.determinant())return [];
  const inverse=root.matrixWorld.clone().invert();
  const groups=new Map<string,Member[]>();
  const x=new Vector3(),y=new Vector3(),z=new Vector3();
  for(const part of parts){
    const {mesh,source,mode}=part;
    // Authored single-tree fallbacks, not whole tiles, existing instances or prototypes.
    if(!mesh.name.includes('_single_')||Object.getPrototypeOf(mesh)!==Mesh.prototype||mesh.children.length||
       mesh.castShadow||mesh.customDepthMaterial||mesh.customDistanceMaterial||mesh.morphTargetInfluences?.length||mesh.geometry.groups.length||
       mesh.raycast!==Mesh.prototype.raycast||mesh.onBeforeRender!==Mesh.prototype.onBeforeRender||
       mesh.onAfterRender!==Mesh.prototype.onAfterRender||mesh.onBeforeShadow!==Mesh.prototype.onBeforeShadow||
       mesh.onAfterShadow!==Mesh.prototype.onAfterShadow||!mesh.frustumCulled||
       !(source instanceof MeshStandardMaterial)||source.transparent||source.opacity!==1||source.alphaHash||
       source.alphaToCoverage||!source.depthWrite||!source.depthTest||source.stencilWrite||source.polygonOffset||
       source.clippingPlanes?.length||source.onBeforeCompile!==Material.prototype.onBeforeCompile||
       source.customProgramCacheKey!==Material.prototype.customProgramCacheKey)continue;
    let activeParent=true;
    for(let p=mesh.parent;p&&p!==root;p=p.parent)if(!p.visible||p.renderOrder!==0)activeParent=false;
    if(!activeParent)continue;
    const pose=new Matrix4().multiplyMatrices(inverse,mesh.matrixWorld);
    if(!pose.elements.every(Number.isFinite)||pose.determinant()<=0)continue;
    x.setFromMatrixColumn(pose,0).normalize();y.setFromMatrixColumn(pose,1).normalize();z.setFromMatrixColumn(pose,2).normalize();
    if(Math.max(Math.abs(x.dot(y)),Math.abs(x.dot(z)),Math.abs(y.dot(z)))>1e-6)continue;
    const key=[mode,mesh.geometry.uuid,source.uuid,mesh.layers.mask,mesh.renderOrder,
      +mesh.castShadow,+mesh.receiveShadow,Math.floor(pose.elements[12]/cell),Math.floor(pose.elements[14]/cell)].join(':');
    const list=groups.get(key)??[];
    list.push({part,pose});groups.set(key,list);
  }
  const out:Batch[]=[];
  for(const members of groups.values()){
    if(members.length<2)continue;
    const first=members[0], original=first.part.mesh, source=first.part.source as Material;
    const geo=original.geometry.clone(),material=source.clone();
    const params=new InstancedBufferAttribute(new Float32Array(members.length*2),2).setUsage(DynamicDrawUsage);
    geo.setAttribute('pairedParameters',params);
    attachMask(material,source,first.part.mode);
    const mesh=new InstancedMesh(geo,material,members.length);
    mesh.instanceMatrix.setUsage(DynamicDrawUsage);
    mesh.name='PairedDrawBatch:'+(first.part.mode==='near'?'Near':'Far')+':'+out.length;
    mesh.position.setFromMatrixPosition(first.pose);
    mesh.updateMatrix();mesh.matrixAutoUpdate=false;
    mesh.castShadow=original.castShadow;mesh.receiveShadow=original.receiveShadow;
    mesh.renderOrder=original.renderOrder;mesh.layers.mask=original.layers.mask;
    mesh.raycast=()=>{};
    for(const {pose} of members){
      pose.elements[12]-=mesh.position.x;pose.elements[13]-=mesh.position.y;pose.elements[14]-=mesh.position.z;
    }
    // Compute once for the full cell, avoiding repeated bounds scans as coverage changes.
    members.forEach(({pose},i)=>mesh.setMatrixAt(i,pose));
    mesh.computeBoundingSphere();
    mesh.count=0;mesh.visible=false;
    root.add(mesh);mesh.updateWorldMatrix(true,false);
    out.push({mesh,members,params,slots:[]});
  }
  return out;
}

function updateBatches(batches:Batch[],frustum:Frustum){
  for(const {mesh,members,params,slots} of batches){
    let size=0,matrices=false,values=false;
    for(const member of members){
      const {part,pose}=member;
      if(!part.active||!frustum.intersectsObject(part.mesh))continue;
      if(slots[size]!==member){mesh.setMatrixAt(size,pose);slots[size]=member;matrices=true;}
      const a=Math.fround(part.uniform.value),f=Math.fround(part.fade.value);
      if(params.getX(size)!==a||params.getY(size)!==f){params.setXY(size,a,f);values=true;}
      size++;
    }
    if(matrices)mesh.instanceMatrix.needsUpdate=true;
    if(values)params.needsUpdate=true;
    const batched=size>=2,count=batched?size:0;
    if(mesh.count!==count)mesh.count=count;
    if(mesh.visible!==batched)mesh.visible=batched;
    // A frustum-only update can move a group back to one visible fallback.
    for(const {part} of members){
      const visible=!batched&&part.active;
      if(part.mesh.visible!==visible)part.mesh.visible=visible;
    }
  }
}
type Range={a:number;b:number;low2:number;high2:number};
type Tile={near?:Part;far?:Part;at:Vector3;transition:Range;fadeRange:Range};

function part(mesh:Mesh,mode:'near'|'far'):Part{
  const uniform={value:0},fade={value:1};
  const original=mesh.material;
  function prepare(source:Material){
    const material=source.clone();
    attachMask(material,source,mode,{near:uniform,fade});
    return material;
  }
  mesh.material=Array.isArray(original)?original.map(prepare):prepare(original);
  return {mesh,uniform,fade,source:original,mode,active:false};
}
const smooth=(a:number,b:number,x:number)=>{
  const t=Math.min(1,Math.max(0,(x-a)/Math.max(.0001,b-a)));
  return t*t*(3-2*t);
};

function makeRange(a:number,b:number):Range{
  const upper=a+Math.max(.0001,b-a);
  return {a,b,
    low2:Number.isFinite(a)&&a>=0?a*a:-Infinity,
    high2:Number.isFinite(upper)&&upper>=0?upper*upper:Infinity};
}

function rangeNeedsDistance(d2:number,r:Range){
  return !(d2<=r.low2||d2>=r.high2);
}
function sampleRange(d2:number,d:number,r:Range){
  return d2<=r.low2?0:d2>=r.high2?1:smooth(r.a,r.b,d);
}

/** Preserve authored root transforms; transition only coverage, with complementary masks. */
export function createPairedModelLod(
  pattern:RegExp|((s:string)=>['Near'|'Far',string]|undefined),
  profile:(key:string)=>Profile,
  {instances=true}={},
){
  let tiles:Tile[]=[], root:Group|undefined, batches:Batch[]|undefined;
  const last=new Vector3(Infinity,Infinity,Infinity);
  const lastView=new Matrix4(), view=new Matrix4(), frustum=new Frustum();
  let nearCount=0,farCount=0;
  return {
    install(model:Group){
      for(const {mesh} of batches??[]){
        mesh.removeFromParent();mesh.dispose();mesh.geometry.dispose();(mesh.material as Material).dispose();
      }
      batches=undefined;root=model;
      const keyed=new Map<string,Tile>();
      model.updateMatrixWorld(true);
      model.traverse(mesh=>{
        if(!(mesh instanceof Mesh))return;
        const match=typeof pattern==='function'?pattern(mesh.name):mesh.name.match(pattern)?.slice(1);
        if(!match)return;
        const [level,key]=match;
        let tile=keyed.get(key);
        if(!tile){
          let h=11;
          for(let i=0;i<key.length;i++)h=Math.imul(31,h)+key.charCodeAt(i)|0;
          const p=profile(key);
          const distance=p.near+((h>>>0)%Math.max(1,p.variation))*.001;
          tile={at:mesh.getWorldPosition(new Vector3()),
            transition:makeRange(distance-p.band,distance+p.band),fadeRange:makeRange(p.far*.82,p.far)};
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
      if(!tiles.length)return;
      if(!batches&&root)batches=instances?collectBatches(root,tiles.flatMap(({near,far})=>[near,far].filter((p):p is Part=>!!p))):[];
      if(batches?.length){
        camera.updateWorldMatrix(true,false);
        view.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
      }
      const moved=!last.equals(camera.position);
      const viewChanged=!!batches?.length&&!lastView.equals(view);
      if(!moved&&!viewChanged)return;
      if(moved){
        last.copy(camera.position);
        nearCount=farCount=0;
        for(const t of tiles){
          const d2=t.at.distanceToSquared(camera.position);
          const paired=!!(t.near&&t.far);
          const d=(paired&&rangeNeedsDistance(d2,t.transition))||rangeNeedsDistance(d2,t.fadeRange)?Math.sqrt(d2):0;
          const amount=paired?1-sampleRange(d2,d,t.transition):t.near?1:0;
          const fade=1-sampleRange(d2,d,t.fadeRange);
          if(t.near){
            t.near.uniform.value=amount;t.near.fade.value=fade;
            t.near.active=amount>0&&fade>0;t.near.mesh.visible=t.near.active;nearCount+=Number(t.near.active);
          }
          if(t.far){
            t.far.uniform.value=amount;t.far.fade.value=fade;
            t.far.active=amount<1&&fade>0;t.far.mesh.visible=t.far.active;farCount+=Number(t.far.active);
          }
        }
      }
      lastView.copy(view);
      if(batches?.length){
        frustum.setFromProjectionMatrix(view,camera.coordinateSystem,camera.reversedDepth);
        updateBatches(batches,frustum);
      }
      return [nearCount,farCount] as const;
    },
  };
}
