import {Color,CylinderGeometry,DataTexture,Group,IcosahedronGeometry,InstancedMesh,LinearFilter,Matrix4,Mesh,MeshLambertMaterial,RedFormat,
  Object3D,Vector2,Vector3,Vector4,type BufferGeometry,type Material,type PerspectiveCamera,type WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {readForest,seed,speciesAt,treeBlock,treeSpecies,type Canopy,type Species,type TreeSample} from './gyeongju-forest-data';
type Loader=(file:string)=>Promise<ArrayBuffer>;
type Slice={geo:BufferGeometry;mat:Material|Material[];local:Matrix4};
type Stock=Record<Species,Slice[]>;
type Input={root:Group;renderer:WebGLRenderer;load:Loader;draw:()=>void;report?:(status:string)=>void};

const nearRadius=660;
const midRadius=2600;
const maxNearTrees=510;
const maxMediumTrees=2600;
const assetName=(s:Species)=>'forest-'+s+'.glb';
const speciesVisual:Record<Species,{tint:number;metres:number}> = {
  pine:{tint:0x354d32,metres:13},oak:{tint:0x53663a,metres:11},
  cherry:{tint:0xae8c83,metres:8.5},ginkgo:{tint:0x9b8b44,metres:10},
};

function uncoveredFoliage(source:Group,species:Species):Slice[]{
  source.updateMatrixWorld(true);
  const slices:Slice[]=[];
  source.traverse(node=>{
    const mesh=node as Mesh;
    if(!mesh.isMesh)return;
    const mats=Array.isArray(mesh.material)?mesh.material:[mesh.material];
    // The licensed Ginkgo asset is authored as a street tree. Leave the iron grate
    // and packaged soil in the asset, but don't add them to the actual woodland.
    if(species==='ginkgo'&&mats.every(m=>/grate/.test(m.name)))return;
    // Low mip coverage otherwise drops the small needles at forest viewing distances.
    for(const m of mats)if(m.alphaTest>0)m.alphaTest=Math.min(m.alphaTest,.20);
    slices.push({geo:mesh.geometry,mat:mesh.material,local:mesh.matrixWorld.clone()});
  });
  if(!slices.length)throw Error('Empty tree model: '+species);
  return slices;
}

function nearStock(renderer:WebGLRenderer,load:Loader):Promise<Stock>{
  const worker=new KTX2Loader().setTranscoderPath(new URL('forest-basis/',document.baseURI).href)
    .setWorkerLimit(2).detectSupport(renderer);
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(worker);
  return Promise.all(treeSpecies.map(async s=>{
    const data=await load(assetName(s));
    const {scene}=await loader.parseAsync(data,document.baseURI);
    return [s,uncoveredFoliage(scene,s)] as const;
  })).then(entries=>Object.fromEntries(entries) as Stock).finally(()=>worker.dispose());
}

function pointsAround(field:Canopy,x:number,y:number,r:number,step:number,limit:number){
  const earliest=(n:number,origin:number)=>Math.max(0,Math.floor((n-r-origin)/field.cell/step)*step);
  const last=(n:number,origin:number,len:number)=>Math.min(len,Math.ceil((n+r-origin)/field.cell));
  const samples:{tree:TreeSample;distance:number}[]=[];
  for(let j=earliest(y,field.y0);j<last(y,field.y0,field.rows);j+=step)
    for(let i=earliest(x,field.x0);i<last(x,field.x0,field.cols);i+=step){
      const tree=treeBlock(field,i,j,step);
      if(!tree)continue;
      if(step!==1){
        const distance=(tree.x-x)**2+(tree.y-y)**2;
        if(distance<r*r)samples.push({tree,distance});
        continue;
      }
      // Three deterministic, jittered crowns inside this measured canopy cell.
      // These are display positions, not individual trees observed by Sentinel.
      for(let n=0;n<3;n++){
        const u=tree.i*3+n,v=tree.j*3+(n+1)%3;
        const tx=field.x0+(tree.i+(.10+.32*n+.23*seed(u,v,3)))*field.cell;
        const ty=field.y0+(tree.j+(.10+.32*((n+1)%3)+.23*seed(u,v,8)))*field.cell;
        if((tx-x)**2+(ty-y)**2<r*r){
          const h=field.height(tx,ty),species=speciesAt(u,v,h/2);
          samples.push({tree:{x:tx,y:ty,h,i:u,j:v,species},distance:(tx-x)**2+(ty-y)**2});
        }
      }
    }
  return samples.sort((a,b)=>a.distance-b.distance).slice(0,limit).map(a=>a.tree);
}

const pose=new Object3D(), local=new Matrix4(), color=new Color();
function put(tree:TreeSample,sampleScale:number,widthScale:number){
  pose.position.set(tree.x*.001,tree.h*.001,-tree.y*.001);
  pose.rotation.set(0,seed(tree.i,tree.j,4)*Math.PI*2,0);
  pose.scale.set(sampleScale*widthScale,sampleScale,sampleScale*widthScale);
  pose.updateMatrix();
  return pose.matrix;
}

function clearInstances(group:Group) {
  for(const child of [...group.children]){(child as InstancedMesh).dispose();group.remove(child);}
}
function tintCull(material:MeshLambertMaterial,centre:Vector2,hole:{value:number}){
  material.onBeforeCompile=shader=>{
    shader.uniforms.forestFocus={value:centre};
    shader.uniforms.forestHole=hole;
    shader.vertexShader=shader.vertexShader.replace('#include <common>',
      '#include <common>\nvarying vec2 forestCellPosition;').replace('#include <begin_vertex>',
      '#include <begin_vertex>\nforestCellPosition=instanceMatrix[3].xz;');
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
      '#include <common>\nvarying vec2 forestCellPosition;\nuniform vec2 forestFocus;\nuniform float forestHole;')
      .replace('#include <clipping_planes_fragment>',
        '#include <clipping_planes_fragment>\nif (forestHole>0.0 && distance(forestCellPosition,forestFocus)<forestHole) discard;');
  };
  material.customProgramCacheKey=()=> 'gyeongju-forest-vertex-centroid-culling';
}

export async function createGyeongjuForest({root,renderer,load,draw,report}:Input){
  const field=readForest(await load('gyeongju-forest.bin'));
  const group=new Group(),low=new Group(),mid=new Group(),near=new Group();
  group.name='Gyeongju · ESA 2021 tree cover';
  group.add(low,mid,near);
  root.add(group);
  const crest=new IcosahedronGeometry(.58,0).scale(1,.74,1).translate(0,.47,0);
  const pineCrest=new IcosahedronGeometry(.48,0).scale(.79,.81,.79).translate(0,.69,0);
  function crownCluster(conifer:boolean){
    // Low-cost stand silhouettes, with trunk and several offset canopy masses.
    // Unlike the genuine near stock these are distance-only approximations.
    const masses=conifer?
      [[-.21,.60,.12,.37,.58], [.15,.79,-.29,.32,.51], [.22,.51,.22,.30,.48],[-.04,.84,.04,.40,.56]]:
      [[-.37,.43,.06,.40,.77],[.16,.57,-.25,.39,.78],[.28,.35,.17,.33,.75],[-.07,.63,.15,.38,.82]];
    const stem=new CylinderGeometry(.017,.036,.57,5,1).toNonIndexed().translate(0,.285,0);
    return mergeGeometries([stem,...masses.map(([x,y,z,w,h])=>
      new IcosahedronGeometry(1,1).scale(w,w*h,w).translate(x,y,z))]);
  }
  const pinePatch=crownCluster(true),oakPatch=crownCluster(false);
  const focus=new Vector2(), detailFocus=new Vector2(), direction=new Vector3();
  const lowHole={value:0}, midHole={value:0};
  const lowMat=new MeshLambertMaterial(),midMat=new MeshLambertMaterial();
  tintCull(lowMat,focus,lowHole);tintCull(midMat,detailFocus,midHole);

  function silhouettes(group:Group,trees:TreeSample[],material:MeshLambertMaterial,tier:'far'|'mid'){
    for(const conifer of [true,false]){
      const batch=trees.filter(t=>(t.species==='pine')===conifer);
      if(!batch.length)continue;
      const geometry=tier==='far'?(conifer?pineCrest:crest):(conifer?pinePatch:oakPatch);
      const mesh=new InstancedMesh(geometry,material,batch.length);
      for(let k=0;k<batch.length;k++){
        const t=batch[k],n=seed(t.i,t.j,12);
        const h=tier==='far'?(.022+.018*n):(.013+.009*n);
        mesh.setMatrixAt(k,put(t,h,tier==='far'?1.35:1.40));
        mesh.setColorAt(k,color.setHex(speciesVisual[t.species].tint).multiplyScalar(.76+.47*n));
      }
      mesh.computeBoundingSphere();
      group.add(mesh);
    }
  }

  // A few real-geometry canopies per macroblock mark large stands from regional altitude.
  const farTrees:TreeSample[]=[];
  for(let j=0;j<field.rows;j+=7)for(let i=0;i<field.cols;i+=7){
    const sample=treeBlock(field,i,j,7);if(sample)farTrees.push(sample);
  }
  silhouettes(low,farTrees,lowMat,'far');
  const texW=Math.ceil(field.cols/2),texH=Math.ceil(field.rows/2);
  const raster=new Uint8Array(texW*texH);
  for(let j=0;j<texH;j++)for(let i=0;i<texW;i++){
    const n=+field.covered(2*i,2*j)+ +field.covered(2*i+1,2*j)
      + +field.covered(2*i,2*j+1)+ +field.covered(2*i+1,2*j+1);
    raster[j*texW+i]=Math.round(n/4*255);
  }
  const coverTexture=new DataTexture(raster,texW,texH,RedFormat);
  coverTexture.minFilter=coverTexture.magFilter=LinearFilter;
  coverTexture.needsUpdate=true;
  const bounds=new Vector4(field.x0*.001,field.y0*.001,2*texW*field.cell*.001,2*texH*field.cell*.001);
  const decorated=new WeakSet<Material>();
  function decorate(terrain:Group){
    terrain.traverse(node=>{
      const obj=node as Mesh;
      if(!obj.isMesh||!/Copernicus|DSM|^terrain\//i.test(obj.name))return;
      for(const mat of (Array.isArray(obj.material)?obj.material:[obj.material])){
        if(decorated.has(mat))continue;
        decorated.add(mat);
        const original=mat.onBeforeCompile, key=mat.customProgramCacheKey();
        mat.onBeforeCompile=function(shader,engine){
          original.call(this,shader,engine);
          shader.uniforms.forestStandMask={value:coverTexture};
          shader.uniforms.forestStandBounds={value:bounds};
          shader.vertexShader=shader.vertexShader.replace('#include <common>',
            '#include <common>\nvarying vec2 forestGroundXZ;').replace('#include <project_vertex>',
            '#include <project_vertex>\nforestGroundXZ=(modelMatrix*vec4(transformed,1.0)).xz;');
          shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
            '#include <common>\nvarying vec2 forestGroundXZ;\nuniform sampler2D forestStandMask;\nuniform vec4 forestStandBounds;')
            .replace('#include <color_fragment>',`#include <color_fragment>
              vec2 forestUV=(vec2(forestGroundXZ.x,-forestGroundXZ.y)-forestStandBounds.xy)/forestStandBounds.zw;
              if(all(greaterThan(forestUV,vec2(0.0))) && all(lessThan(forestUV,vec2(1.0)))){
                float cover=texture2D(forestStandMask,forestUV).r;
                vec2 a=forestGroundXZ*43.0+vec2(1.3,1.9);
                float mainWaves=sin(a.x*.79+a.y*1.49)+sin(a.x*1.97-a.y*.47);
                float smallWaves=sin(a.x*2.79+a.y*3.33)*sin(a.y*4.14-a.x*1.38);
                float detail=.93+.038*mainWaves+.032*smallWaves;
                diffuseColor.rgb*=mix(vec3(1.0),vec3(.79,.92,.77)*detail,cover);
              }`);
        };
        mat.customProgramCacheKey=()=>key+'|gyeongju-esa2021-mask';
        mat.needsUpdate=true;
      }
    });
  }
  report?.('mapped');
  const stats={far:farTrees.length,mid:0,near:0};
  let nearModels:Stock|undefined, request:Promise<Stock>|undefined;
  let detailAttempted=false;
  let lastX=Infinity,lastY=Infinity,lastH=Infinity,lastLookX=Infinity,lastLookY=Infinity;
  let camera:PerspectiveCamera|undefined;
  function refresh(next:PerspectiveCamera,force=false){
    camera=next;
    const x=next.position.x*1000,y=-next.position.z*1000;
    const altitude=next.position.y*1000-field.height(x,y);
    next.getWorldDirection(direction);
    // Keep most high-detail trees within the view; don't waste the nearest 510
    // instances on stands directly behind an oblique mountain camera.
    const advance=Math.min(465,155+Math.max(0,altitude)*.58);
    const lookX=x+direction.x*advance,lookY=y-direction.z*advance;
    if(!force&&Math.hypot(lastX-x,lastY-y)<42&&Math.abs(lastH-altitude)<38&&
      Math.hypot(lastLookX-lookX,lastLookY-lookY)<49)return;
    lastX=x;lastY=y;lastH=altitude;lastLookX=lookX;lastLookY=lookY;
    if(altitude<930&&!detailAttempted){
      detailAttempted=true;
      request=nearStock(renderer,load);
      void request.then(models=>{
        nearModels=models;
        if(camera)refresh(camera,true);
        draw();
      }).catch(()=>report?.('mapped'));
    }
    focus.set(x*.001,-y*.001);
    detailFocus.set(lookX*.001,-lookY*.001);
    const wantsMid=altitude<2300;
    const wantsNear=!!nearModels&&altitude<590;
    const coverageRadius=(picks:TreeSample[],cap:number,limit:number,pad:number,cx=x,cy=y)=>{
      if(picks.length===0)return 0;
      if(picks.length<limit)return cap;
      const end=picks[picks.length-1];
      return Math.min(cap,Math.hypot(end.x-cx,end.y-cy)+pad);
    };
    lowHole.value=midHole.value=0;
    clearInstances(mid);clearInstances(near);
    stats.mid=stats.near=0;
    if(wantsMid){
      const picks=pointsAround(field,x,y,midRadius,3,maxMediumTrees);
      silhouettes(mid,picks,midMat,'mid');
      stats.mid=picks.length;
      lowHole.value=coverageRadius(picks,midRadius,maxMediumTrees,38)*.001;
    }
    if(wantsNear&&nearModels){
      const picks=pointsAround(field,lookX,lookY,nearRadius,1,maxNearTrees);
      for(const species of treeSpecies){
        const selected=picks.filter(t=>t.species===species);
        if(!selected.length)continue;
        for(const {geo,mat,local:geometryLocal} of nearModels[species]){
          const batch=new InstancedMesh(geo,mat,selected.length);
          for(let i=0;i<selected.length;i++){
            const t=selected[i],v=.72+.39*seed(t.i,t.j,62);
            const baseScale=species==='pine'?.00068:species==='oak'?.00065:species==='cherry'?.00092:.00078;
            batch.setMatrixAt(i,local.multiplyMatrices(put(t,baseScale*v,1),geometryLocal));
          }
          batch.computeBoundingSphere();
          near.add(batch);
        }
      }
      stats.near=picks.length;
      midHole.value=coverageRadius(picks,nearRadius,maxNearTrees,14,lookX,lookY)*.001;
    }
    report?.(wantsNear?'detailed':'mapped');
  }
  return {update:refresh,decorate,coverage:field.coverage,stats};
}
