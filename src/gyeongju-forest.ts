import {Box3,Color,DoubleSide,DataTexture,Group,LinearFilter,Matrix4,Mesh,MeshLambertMaterial,RedFormat,
  Object3D,Vector3,Vector4,type BufferGeometry,type Material,type MeshStandardMaterial,type Texture,type PerspectiveCamera,type WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import woodland from '../data/gyerim-woodland.odbl.json';
import {readForest,seed,treeSpecies,understoryCell,standAnchor,crownKey,crownProfile,type Species,type TreeSample} from './gyeongju-forest-data';
import {regionalForestRanges} from './vegetation-distance';
import {createForestInstanceBatches} from './forest-instance-batches';
import {createForestClearance} from './forest-clearance';
import {freshwaterAtRoot} from './forest-freshwater';
type Loader=(file:string)=>Promise<ArrayBuffer>;
type Slice={geo:BufferGeometry;mat:Material|Material[];local:Matrix4};
type Stock=Record<Species,Slice[]>;
type Input={root:Group;renderer:WebGLRenderer;load:Loader;draw:()=>void;initialWorld?:Iterable<Group>;groundHeight?:(x:number,z:number)=>number;report?:(status:string)=>void};

const refreshMetres=64;
const guardMetres=96;
const assetName=(s:Species)=>'forest-'+s+'.glb';
const leafTiers=['far','mid','under','shrub'] as const;
type LeafTier=typeof leafTiers[number];
type LeafStock=Record<LeafTier,Record<Species,BufferGeometry>>;
async function readLeafStock(load:Loader):Promise<{mesh:LeafStock;atlas:Texture;closeOak:BufferGeometry}>{
  const loader=new GLTFLoader();
  const stock=await loader.parseAsync(await load('forest-leaf-lod.glb'),document.baseURI);
  const mesh={} as LeafStock;
  let atlas:Texture|undefined;
  for(const tier of leafTiers){
    mesh[tier]={} as Record<Species,BufferGeometry>;
    for(const species of treeSpecies){
      const node=stock.scene.getObjectByName(`leaf_${species}_${tier}`) as Mesh|null;
      if(!node?.isMesh)throw Error('Missing Blender leaf geometry: '+species+'/'+tier);
      atlas??=(node.material as MeshStandardMaterial).map??undefined;
      mesh[tier][species]=node.geometry;
    }
  }
  if(!atlas)throw Error('Missing embedded leaf atlas');
  const oak=stock.scene.getObjectByName('leaf_oak_close') as Mesh|null;
  if(!oak?.isMesh)throw Error('Missing leafy oak close crown');
  return {mesh,atlas,closeOak:oak.geometry};
}

function uncoveredFoliage(source:Group,species:Species):Slice[]{
  source.updateMatrixWorld(true);
  const slices:Slice[]=[];
  const bounds=new Box3();
  const nodeBounds=new Box3();
  source.traverse(node=>{
    const mesh=node as Mesh;
    if(!mesh.isMesh)return;
    const mats=Array.isArray(mesh.material)?mesh.material:[mesh.material];
    // The licensed Ginkgo asset is authored as a street tree. Leave the iron grate
    // and packaged soil in the asset, but don't add them to the actual woodland.
    if(species==='ginkgo'&&mats.every(m=>/grate/.test(m.name)))return;
    // Low mip coverage otherwise drops the small needles at forest viewing distances.
    for(const m of mats){
      if(m.alphaTest>0)m.alphaTest=Math.min(m.alphaTest,.20);
      if(m.name==='leafMid'&&'color' in m&&m.color instanceof Color)m.color.setRGB(.075,.158,.055);
    }
    mesh.geometry.computeBoundingBox();
    if(mesh.geometry.boundingBox)bounds.union(nodeBounds.copy(mesh.geometry.boundingBox).applyMatrix4(mesh.matrixWorld));
    if(species==='oak'&&mats.every(m=>m.name==='leafMid'))return;
    slices.push({geo:mesh.geometry,mat:mesh.material,local:mesh.matrixWorld.clone()});
  });
  if(!slices.length)throw Error('Empty tree model: '+species);
  const height=bounds.max.y-bounds.min.y;
  if(!Number.isFinite(height)||height<.3)throw Error('Invalid tree height: '+species);
  const center=bounds.getCenter(new Vector3());
  const normalizer=new Matrix4().makeScale(1/height,1/height,1/height)
    .multiply(new Matrix4().makeTranslation(-center.x,-bounds.min.y,-center.z));
  for(const slice of slices)slice.local.premultiply(normalizer);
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

const pose=new Object3D(), local=new Matrix4(), color=new Color();
function put(tree:TreeSample,sampleScale:number,widthScale:number,baseH=tree.h,yaw=seed(tree.i,tree.j,4)*Math.PI*2){
  pose.position.set(tree.x*.001,baseH*.001,-tree.y*.001);
  pose.rotation.set(0,yaw,0);
  pose.scale.set(sampleScale*widthScale,sampleScale,sampleScale*widthScale);
  pose.updateMatrix();
  return pose.matrix;
}

/** Keep the authored depth/alpha test; screen-door fade only the added detail.
 * The permanent crown never discards when a higher tier appears. */
function fadeDetail(mat:Material,range:readonly [number,number]){
  const original=mat.onBeforeCompile,key=mat.customProgramCacheKey.bind(mat);
  mat.onBeforeCompile=(shader,renderer)=>{
    original.call(mat,shader,renderer);
    shader.uniforms.treeBlendRange={value:new Float32Array(range.map(x=>x*.001))};
    shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vegetationWorld;')
      .replace('#include <project_vertex>',`#include <project_vertex>
        vegetationWorld=(modelMatrix * instanceMatrix * vec4(transformed,1.0)).xyz;`);
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
      '#include <common>\nvarying vec3 vegetationWorld;\nuniform vec2 treeBlendRange;')
      .replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
        float detailAlpha=1.0-smoothstep(treeBlendRange.x,treeBlendRange.y,
          length(vegetationWorld-cameraPosition));
        float stipple=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))));
        if(detailAlpha<=stipple) discard;`);
  };
  mat.customProgramCacheKey=()=>key()+'|regional-detail:'+range.join('/');
}

export async function createGyeongjuForest({root,renderer,load,draw,initialWorld,groundHeight,report}:Input){
  const [coverage,stock]=await Promise.all([load('gyeongju-forest.bin'),readLeafStock(load)]);
  const field=readForest(coverage);
  const proxyStock=stock.mesh;
  const group=new Group(),low=new Group(),mid=new Group(),understory=new Group(),near=new Group();
  group.name='Gyeongju · ESA 2021 tree cover';
  group.add(low,mid,understory,near);
  root.add(group);
  const batches=createForestInstanceBatches(),clearance=createForestClearance();
  for(const layer of initialWorld??[])clearance.add(layer);
  const localGround=new Map<string,{rect:readonly [number,number,number,number];height:(x:number,z:number)=>number}>();
  type Placement={h:number;height:number;width:number;yaw:number};
  const placement=new Map<number,{x:number;z:number;value:Placement|null}>();
  const widthBound={} as Record<Species,number>;
  stock.closeOak.computeBoundingBox();
  for(const kind of treeSpecies){
    // Enclose each permanent Blender crown in all horizontal rotations,
    // with additional allowance for the full-detail crown and its branches.
    widthBound[kind]=kind==='cherry'?.96:kind==='oak'?.76:.58;
    if(kind==='oak'){
      const {min,max}=stock.closeOak.boundingBox!;
      widthBound[kind]=Math.max(widthBound[kind],Math.hypot(Math.max(-min.x,max.x),Math.max(-min.z,max.z)));
    }
    for(const tier of leafTiers){
      const geo=proxyStock[tier][kind];
      geo.computeBoundingBox();
      const {min,max}=geo.boundingBox!;
      widthBound[kind]=Math.max(widthBound[kind],Math.hypot(Math.max(-min.x,max.x),Math.max(-min.z,max.z)));
    }
  }
  function stablePlacement(t:TreeSample){
    // Forest data is bounded to 5,000 cells; j is 11*j+salt.
    const key=t.i*65536+t.j;
    const prior=placement.get(key);
    if(prior!==undefined)return prior.value;
    const {height,width}=crownProfile(t),x=t.x*.001,z=-t.y*.001;
    let sample=groundHeight;
    for(const {rect:[minX,minZ,maxX,maxZ],height} of localGround.values()){
      if(x>minX&&x<maxX&&z>minZ&&z<maxZ){sample=height;break;}
    }
    // Anchor the trunk base on the highest actual contact sample under its
    // immediate support. Discard an unstable rim rather than float above it.
    const d=Math.min(.00029,height*.000023);
    const center=sample?.(x,z);
    const valid=center!==undefined&&Number.isFinite(center)&&(t.h<=3||center>0);
    const ground=valid?center:t.h*.001;
    const contacts=valid&&sample?[ground,sample(x-d,z),sample(x+d,z),sample(x,z-d),sample(x,z+d)].filter(Number.isFinite):[ground];
    const top=Math.max(...contacts);
    // Avoid perching an entire trunk on the uphill corner of a steep
    // root pad. The center remains on/above the surface; a modest uphill
    // root contact can naturally be partly embedded.
    const anchor=Math.min(top,ground+.00012);
    const blocked=top-ground>.00042||clearance.blocked(x,z,anchor,height*.001,height*.001*width*widthBound[t.species]+.00008);
    const level=blocked?null:{h:anchor*1000,height,width,yaw:seed(t.i,t.j,4)*Math.PI*2};
    // Preserve fixed identity across tiers and cap exploration memory.
    if(placement.size>=100000)placement.clear();
    placement.set(key,{x,z,value:level});
    return level;
  }
  function transformCrown(t:TreeSample){
    const placed=stablePlacement(t);
    if(placed)return put(t,placed.height*.001,placed.width,placed.h,placed.yaw);
    const {height,width}=crownProfile(t);return put(t,height*.001,width);
  }
  const silhouette=()=>new MeshLambertMaterial({map:stock.atlas,side:DoubleSide,alphaTest:.24});
  const lowMat=silhouette(),midMat=silhouette(),underMat=silhouette(),oakLeafMat=silhouette();
  fadeDetail(midMat,regionalForestRanges.mid);
  fadeDetail(underMat,regionalForestRanges.under);
  fadeDetail(oakLeafMat,regionalForestRanges.near);
  const fadedParts=new WeakSet<Material>();
  const ranges=regionalForestRanges;

  function silhouettes(group:Group,trees:TreeSample[],material:MeshLambertMaterial,tier:LeafTier){
    for(const kind of treeSpecies){
      const batch=trees.filter(t=>t.species===kind);
      if(!batch.length)continue;
      const mesh=batches.get(tier+':'+kind,group,proxyStock[tier][kind],material,batch.length);
      for(let k=0;k<batch.length;k++){
        const t=batch[k],n=seed(t.i,t.j,12);
        mesh.setMatrixAt(k,transformCrown(t));
        mesh.setColorAt(k,color.setScalar(.79+.32*n));
      }
      batches.commit(mesh);
    }
  }

  // A few real-geometry canopies per macroblock mark large stands from regional altitude.
  let gyerimReady=false;
  const localPlanting=new Map<string,readonly [number,number,number,number]>();
  type LocalWoodPolygon={outer:readonly (readonly number[])[];holes:readonly (readonly (readonly number[])[])[]};
  const localWoodPolygons=new Map<string,readonly (LocalWoodPolygon&{bounds:readonly [number,number,number,number]})[]>();
  const inRing=(x:number,y:number,ring:LocalWoodPolygon['outer'])=>{
    let found=false;
    for(let i=1;i<ring.length;i++){
      const [ax,ay]=ring[i-1],[bx,by]=ring[i];
      if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)found=!found;
    }
    return found;
  };
  const outline=woodland.boundary;
  let roadInterior:((x:number,y:number)=>boolean)|undefined;
  const keep=(tree:TreeSample)=>{
    const {x,y}=tree;
    if(freshwaterAtRoot(x,y)||roadInterior?.(x,y))return false;
    for(const [west,south,east,north] of localPlanting.values())
      if(x>=west&&x<=east&&y>=south&&y<=north)return false;
    for(const polygons of localWoodPolygons.values())for(const {outer,holes,bounds:[minX,minY,maxX,maxY]} of polygons)
      if(x>=minX&&x<=maxX&&y>=minY&&y<=maxY&&inRing(x,y,outer)&&!holes.some(hole=>inRing(x,y,hole)))return false;
    if(!gyerimReady||x<487||x>771||y< -103||y>140)return stablePlacement(tree)!==null;
    let inside=false;
    for(let i=1;i<outline.length;i++){
      const [ax,ay]=outline[i-1],[bx,by]=outline[i];
      if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)inside=!inside;
    }
    return !inside&&stablePlacement(tree)!==null;
  };
  const allFarTrees:TreeSample[]=[];
  for(let j=0;j<field.rows;j+=7)for(let i=0;i<field.cols;i+=7){
    const sample=standAnchor(field,i,j,7);if(sample)allFarTrees.push(sample);
  }
  const primaryKeys=new Set(allFarTrees.map(crownKey));
  let farTrees=allFarTrees.filter(keep);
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
      if(!obj.isMesh||!/Copernicus|DSM|^terrain/i.test(obj.name))return;
      for(const mat of (Array.isArray(obj.material)?obj.material:[obj.material])){
        if(decorated.has(mat))continue;
        decorated.add(mat);
        const original=mat.onBeforeCompile, key=mat.customProgramCacheKey.bind(mat);
        mat.onBeforeCompile=function(shader,engine){
          original.call(this,shader,engine);
          shader.uniforms.forestStandMask={value:coverTexture};
          shader.uniforms.forestStandBounds={value:bounds};
          shader.vertexShader=shader.vertexShader.replace('#include <common>',
            '#include <common>\nvarying vec2 forestGroundXZ;').replace('#include <project_vertex>',
            '#include <project_vertex>\nforestGroundXZ=(modelMatrix*vec4(transformed,1.0)).xz;');
          shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
            '#include <common>\nvarying vec2 forestGroundXZ;\nuniform sampler2D forestStandMask;\nuniform vec4 forestStandBounds;\nfloat woodlandHash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }\nfloat woodlandNoise(vec2 p){ vec2 a=floor(p); vec2 f=fract(p); f=f*f*(3.-2.*f); return mix(mix(woodlandHash(a),woodlandHash(a+vec2(1,0)),f.x),mix(woodlandHash(a+vec2(0,1)),woodlandHash(a+vec2(1,1)),f.x),f.y); }')
            .replace('#include <color_fragment>',`#include <color_fragment>
              vec2 forestUV=(vec2(forestGroundXZ.x,-forestGroundXZ.y)-forestStandBounds.xy)/forestStandBounds.zw;
              if(all(greaterThan(forestUV,vec2(0.0))) && all(lessThan(forestUV,vec2(1.0)))){
                float cover=texture2D(forestStandMask,forestUV).r;
                // Organic, filtered crown mottling at several physical scales.
                // This remains visible when single tree crowns become subpixel.
                vec2 a=forestGroundXZ*1000.0;
                vec2 b=vec2(a.x*.89+a.y*.46,a.y*.89-a.x*.46);
                float footprint=max(length(dFdx(a)),length(dFdy(a)));
                float fine=1.0-smoothstep(3.0,24.0,footprint);
                float middle=1.0-smoothstep(15.0,100.0,footprint);
                float crowns=2.*woodlandNoise(b*.31+vec2(10.9,19.2))-1.;
                float belts=2.*woodlandNoise(a*.082+vec2(4.8,11.3))-1.;
                float basin=2.*woodlandNoise(b*.0067+vec2(3.9,27.7))-1.;
                float grain=.72+.09*basin+.15*belts*middle+.19*crowns*fine;
                vec3 canopy=mix(diffuseColor.rgb*.57,vec3(.067,.139,.062)*grain,.76);
                diffuseColor.rgb=mix(diffuseColor.rgb,canopy,smoothstep(.08,.82,cover));
              }`);
        };
        mat.customProgramCacheKey=()=>key()+'|gyeongju-esa2021-canopy-v3';
        mat.needsUpdate=true;
      }
    });
  }
  report?.('mapped');
  const stats={far:farTrees.length,mid:0,near:0,under:0};
  let nearModels:Stock|undefined;
  let detailAttempted=false;
  let lastX=Infinity,lastY=Infinity,lastH=Infinity;
  let camera:PerspectiveCamera|undefined;

  function localSamples(x:number,y:number,step:number,radius:number,enumerate:(i:number,j:number)=>TreeSample[]){
    const low=(v:number,origin:number)=>Math.max(0,Math.floor((v-radius-origin)/field.cell/step)*step);
    const high=(v:number,origin:number,count:number)=>Math.min(count,Math.ceil((v+radius-origin)/field.cell));
    const result:{t:TreeSample;d:number}[]=[];
    for(let j=low(y,field.y0);j<high(y,field.y0,field.rows);j+=step)
      for(let i=low(x,field.x0);i<high(x,field.x0,field.cols);i+=step)
        for(const t of enumerate(i,j)){
          const d=(t.x-x)**2+(t.y-y)**2;
          if(d<radius**2&&keep(t))result.push({t,d});
        }
    return result.sort((a,b)=>a.d-b.d||a.t.i-b.t.i||a.t.j-b.t.j).map(x=>x.t);
  }
  const medPick=(i:number,j:number)=>{
    const t=standAnchor(field,i,j,2);
    return t&&!primaryKeys.has(crownKey(t))?[t]:[];
  };
  // A root has a fixed proxy tier. Overlapping deterministic grids are
  // resolved by world identity, never by look direction, altitude or order.
  function isMediumRoot(tree:TreeSample){
    if(primaryKeys.has(crownKey(tree)))return false;
    const i=2*Math.floor((tree.x-field.x0)/field.cell/2);
    const j=2*Math.floor((tree.y-field.y0)/field.cell/2);
    const t=standAnchor(field,i,j,2);
    return !!t&&crownKey(t)===crownKey(tree);
  }
  function refresh(next:PerspectiveCamera,force=false){
    camera=next;
    const x=next.position.x*1000,y=-next.position.z*1000,h=next.position.y*1000;
    const altitude=h-field.height(x,y);
    if(!force&&Math.hypot(lastX-x,lastY-y)<refreshMetres&&Math.abs(lastH-h)<refreshMetres)return;
    lastX=x;lastY=y;lastH=h;
    if(altitude<475&&!detailAttempted){
      detailAttempted=true;
      void nearStock(renderer,load).then(models=>{
        // Published stock fits the reserved envelope. A future asset may
        // be wider; reconcile its exclusion before drawing that detail.
        const bounds=new Box3();
        let changed=false;
        for(const species of treeSpecies)for(const {geo,local} of models[species]){
          if(!geo.boundingBox)geo.computeBoundingBox();
          bounds.copy(geo.boundingBox!).applyMatrix4(local);
          const radius=Math.hypot(Math.max(-bounds.min.x,bounds.max.x),Math.max(-bounds.min.z,bounds.max.z));
          if(radius>widthBound[species]){widthBound[species]=radius;changed=true;}
        }
        nearModels=models;
        if(changed){placement.clear();refreshLocalPlanting();}
        else if(camera)refresh(camera,true);
        draw();
      }).catch(()=>report?.('mapped'));
    }
    batches.hide(mid);batches.hide(near);batches.hide(understory);
    stats.mid=stats.near=stats.under=0;
    if(altitude<ranges.mid[1]+guardMetres){
      const medium=localSamples(x,y,2,ranges.mid[1]+guardMetres,medPick);
      silhouettes(mid,medium,midMat,'mid');
      stats.mid=medium.length;
    }
    if(altitude<ranges.under[1]+guardMetres){
      const active=localSamples(x,y,1,ranges.under[1]+guardMetres, (i,j)=>understoryCell(field,i,j));
      const ground=active.filter(t=>!primaryKeys.has(crownKey(t))&&!isMediumRoot(t));
      silhouettes(understory,ground.filter(t=>crownProfile(t).layer==='shrub'),underMat,'shrub');
      silhouettes(understory,ground.filter(t=>crownProfile(t).layer!=='shrub'),underMat,'under');
      stats.under=ground.length;
      if(nearModels&&altitude<ranges.near[1]+guardMetres){
        const picks=active.filter(t=>(t.x-x)**2+(t.y-y)**2<(ranges.near[1]+96)**2&&
          crownProfile(t).layer==='canopy');
        for(const species of treeSpecies){
          const selected=picks.filter(t=>t.species===species);
          if(!selected.length)continue;
          const parts=species==='oak'?[...nearModels.oak,{geo:stock.closeOak,mat:oakLeafMat,local:new Matrix4()}]:nearModels[species];
          for(const [index,{geo,mat,local:geometryLocal}] of parts.entries()){
            for(const m of Array.isArray(mat)?mat:[mat])if(m!==oakLeafMat&&!fadedParts.has(m)){
              fadeDetail(m,ranges.near);fadedParts.add(m);
            }
            const batch=batches.get('near:'+species+':'+index,near,geo,mat,selected.length);
            for(let i=0;i<selected.length;i++){
              const t=selected[i];
              batch.setMatrixAt(i,local.multiplyMatrices(transformCrown(t),geometryLocal));
            }
            batches.commit(batch);
          }
        }
        stats.near=picks.length;
      }
    }
    report?.(stats.near?'detailed':'mapped');
  }
  function setLocalWoodland(isReady:boolean){
    if(gyerimReady===isReady)return;
    gyerimReady=isReady;
    refreshLocalPlanting();
  }
  function setLocalPlanting(rect:readonly [number,number,number,number]){
    const k=rect.join(',');
    if(localPlanting.has(k))return;
    localPlanting.set(k,[rect[0]*1000,-rect[3]*1000,rect[2]*1000,-rect[1]*1000]);
    refreshLocalPlanting();
  }
  function setLocalPlantingPolygons(key:string,polygons:readonly LocalWoodPolygon[]){
    if(localWoodPolygons.has(key))return;
    localWoodPolygons.set(key,polygons.map(p=>{
      const xx=p.outer.map(q=>q[0]),yy=p.outer.map(q=>q[1]);
      return {...p,bounds:[Math.min(...xx),Math.min(...yy),Math.max(...xx),Math.max(...yy)] as const};
    }));
    refreshLocalPlanting();
  }
  function clearLocalPlantingPolygons(key:string){
    if(localWoodPolygons.delete(key))refreshLocalPlanting();
  }
  function setLocalGround(key:string,source?:{rect:readonly [number,number,number,number];height:(x:number,z:number)=>number}){
    if(source){
      if(localGround.has(key))return;
      localGround.set(key,source);
    }else if(!localGround.delete(key))return;
    invalidatePlacement();
  }
  function refreshLocalPlanting(){
    farTrees=allFarTrees.filter(keep);
    batches.hide(low);silhouettes(low,farTrees,lowMat,'far');stats.far=farTrees.length;
    if(camera)refresh(camera,true);
  }
  function setRoadPlantingMask(mask:(x:number,y:number)=>boolean){
    if(roadInterior===mask)return;
    roadInterior=mask;refreshLocalPlanting();
  }
  let scheduled=0;
  function invalidatePlacement(dirty?:Box3){
    // Only roots close enough for that layer to reach them need resampling.
    // 0.12 km exceeds the validated crown envelope and root contact radius.
    if(dirty)for(const [id,{x,z}] of placement){
      if(x>=dirty.min.x-.12&&x<=dirty.max.x+.12&&z>=dirty.min.z-.12&&z<=dirty.max.z+.12)placement.delete(id);
    }else placement.clear();
    if(scheduled)return;
    scheduled=requestAnimationFrame(()=>{
      scheduled=0;refreshLocalPlanting();draw();
    });
  }
  function protectWorld(layer:Group,groundChanged=false){
    const dirty=new Box3();
    const architectureChanged=clearance.add(layer,dirty);
    if(groundChanged)dirty.union(new Box3().setFromObject(layer));
    if(architectureChanged||groundChanged)invalidatePlacement(dirty.isEmpty()?undefined:dirty);
  }
  return {update:refresh,decorate,protectWorld,batchStats:batches.stats,setRoadPlantingMask,setLocalWoodland,setLocalPlanting,setLocalPlantingPolygons,clearLocalPlantingPolygons,setLocalGround,coverage:field.coverage,stats};
}
