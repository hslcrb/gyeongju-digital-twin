import {Box3,Color,DoubleSide,InstancedBufferAttribute,DataTexture,Group,InstancedMesh,LinearFilter,Matrix4,Mesh,MeshLambertMaterial,RedFormat,
  Object3D,Vector2,Vector3,Vector4,type BufferGeometry,type Material,type MeshStandardMaterial,type Texture,type PerspectiveCamera,type WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import woodland from '../data/gyerim-woodland.odbl.json';
import {readForest,seed,treeSpecies,understoryCell,standAnchor,crownKey,crownProfile,type Canopy,type Species,type TreeSample} from './gyeongju-forest-data';
type Loader=(file:string)=>Promise<ArrayBuffer>;
type Slice={geo:BufferGeometry;mat:Material|Material[];local:Matrix4};
type Stock=Record<Species,Slice[]>;
type Input={root:Group;renderer:WebGLRenderer;load:Loader;draw:()=>void;report?:(status:string)=>void};

const nearRadius=660;
const midRadius=2600;
const maxNearTrees=510;
const maxMediumTrees=3600;
const maxUnderstory=5600;
const assetName=(s:Species)=>'forest-'+s+'.glb';
const leafTiers=['far','mid','under','shrub'] as const;
type LeafTier=typeof leafTiers[number];
type LeafStock=Record<LeafTier,Record<Species,BufferGeometry>>;
function leafSlide(tree:TreeSample){return seed(tree.i,tree.j,182);}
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

function pointsAround(field:Canopy,x:number,y:number,r:number,step:number,limit:number,keep:(t:TreeSample)=>boolean){
  const earliest=(n:number,origin:number)=>Math.max(0,Math.floor((n-r-origin)/field.cell/step)*step);
  const last=(n:number,origin:number,len:number)=>Math.min(len,Math.ceil((n+r-origin)/field.cell));
  const samples:{tree:TreeSample;distance:number;priority:number}[]=[];
  for(let j=earliest(y,field.y0);j<last(y,field.y0,field.rows);j+=step)
    for(let i=earliest(x,field.x0);i<last(x,field.x0,field.cols);i+=step){
      const tree=standAnchor(field,i,j,step);
      if(!tree)continue;
      if(step!==1){
        const distance=(tree.x-x)**2+(tree.y-y)**2;
        if(distance<r*r&&keep(tree))samples.push({tree,distance,priority:distance});
        continue;
      }
      // Large foreground trunks come from the same irregular stands as the
      // low-cost understory rather than a separate regular three-per-cell grid.
      const crowns=understoryCell(field,i,j);
      for(const t of crowns){
        const distance=(t.x-x)**2+(t.y-y)**2;
        if(distance>=r*r||!keep(t))continue;
        const profile=crownProfile(t);
        if(profile.layer==='shrub')continue; // low-cost, separately shaped brush
        const offset=profile.layer==='canopy'?95:0;
        samples.push({tree:t,distance,priority:Math.max(0,Math.sqrt(distance)-offset)**2});
      }
    }
  return samples.sort((a,b)=>a.priority-b.priority||a.distance-b.distance).slice(0,limit).map(a=>a.tree);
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
  for(const child of [...group.children]){
    const mesh=child as InstancedMesh;
    if(mesh.geometry.userData.transientLeafView)mesh.geometry.dispose();
    mesh.dispose();group.remove(child);
  }
}
function tintCull(material:MeshLambertMaterial,centre:Vector2,hole:{value:number},feather:number){
  material.onBeforeCompile=shader=>{
    shader.uniforms.forestFocus={value:centre};
    shader.uniforms.forestHole=hole;
    shader.uniforms.forestFeather={value:feather};
    shader.vertexShader=shader.vertexShader.replace('#include <common>',
      '#include <common>\nvarying vec2 forestCellPosition;\nattribute float forestStep;\nvarying float forestLag;').replace('#include <begin_vertex>',
      '#include <begin_vertex>\nforestCellPosition=instanceMatrix[3].xz;\nforestLag=forestStep;');
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',
      '#include <common>\nvarying vec2 forestCellPosition;\nuniform vec2 forestFocus;\nuniform float forestHole;\nuniform float forestFeather;\nvarying float forestLag;')
      .replace('#include <clipping_planes_fragment>',
        '#include <clipping_planes_fragment>\nif (forestHole>0.0 && distance(forestCellPosition,forestFocus)<forestHole-forestLag*forestFeather) discard;');
  };
  material.customProgramCacheKey=()=> 'gyeongju-forest-vertex-centroid-culling';
}

export async function createGyeongjuForest({root,renderer,load,draw,report}:Input){
  const [coverage,stock]=await Promise.all([load('gyeongju-forest.bin'),readLeafStock(load)]);
  const field=readForest(coverage);
  const proxyStock=stock.mesh;
  const group=new Group(),low=new Group(),mid=new Group(),understory=new Group(),near=new Group();
  group.name='Gyeongju · ESA 2021 tree cover';
  group.add(low,mid,understory,near);
  root.add(group);
  function transformCrown(t:TreeSample){
    const {height,width}=crownProfile(t);
    return put(t,height*.001,width);
  }
  const focus=new Vector2(), detailFocus=new Vector2(), direction=new Vector3();
  const lowHole={value:0}, midHole={value:0};
  const silhouette=()=>new MeshLambertMaterial({map:stock.atlas,side:DoubleSide,alphaTest:.24});
  const lowMat=silhouette(),midMat=silhouette(),underMat=silhouette(),oakLeafMat=silhouette();
  const firstBand=220, secondBand=82;
  tintCull(lowMat,focus,lowHole,firstBand*.001);
  tintCull(midMat,detailFocus,midHole,secondBand*.001);

  function silhouettes(group:Group,trees:TreeSample[],material:MeshLambertMaterial,tier:LeafTier){
    for(const kind of treeSpecies){
      const batch=trees.filter(t=>t.species===kind);
      if(!batch.length)continue;
      const geometry=proxyStock[tier][kind].clone();
      geometry.userData.transientLeafView=true;
      geometry.setAttribute('forestStep',new InstancedBufferAttribute(Float32Array.from(batch,leafSlide),1));
      const mesh=new InstancedMesh(geometry,material,batch.length);
      for(let k=0;k<batch.length;k++){
        const t=batch[k],n=seed(t.i,t.j,12);
        mesh.setMatrixAt(k,transformCrown(t));
        mesh.setColorAt(k,color.setScalar(.79+.32*n));
      }
      mesh.computeBoundingSphere();
      group.add(mesh);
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
  const keep=(tree:TreeSample)=>{
    const {x,y}=tree;
    for(const [west,south,east,north] of localPlanting.values())
      if(x>=west&&x<=east&&y>=south&&y<=north)return false;
    for(const polygons of localWoodPolygons.values())for(const {outer,holes,bounds:[minX,minY,maxX,maxY]} of polygons)
      if(x>=minX&&x<=maxX&&y>=minY&&y<=maxY&&inRing(x,y,outer)&&!holes.some(hole=>inRing(x,y,hole)))return false;
    if(!gyerimReady||x<487||x>771||y< -103||y>140)return true;
    let inside=false;
    for(let i=1;i<outline.length;i++){
      const [ax,ay]=outline[i-1],[bx,by]=outline[i];
      if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)inside=!inside;
    }
    return !inside;
  };
  const allFarTrees:TreeSample[]=[];
  for(let j=0;j<field.rows;j+=7)for(let i=0;i<field.cols;i+=7){
    const sample=standAnchor(field,i,j,7);if(sample)allFarTrees.push(sample);
  }
  let farTrees=allFarTrees;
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
    const ramp=(lo:number,hi:number)=>{
      const t=Math.max(0,Math.min(1,(hi-altitude)/(hi-lo)));
      return t*t*(3-2*t);
    };
    const midBlend=ramp(2025,2580), nearBlend=ramp(465,670);
    const wantsMid=midBlend>.01;
    const wantsNear=!!nearModels&&nearBlend>.01;
    const inside=(tree:TreeSample,cx:number,cy:number,cut:number,band:number)=>
      Math.hypot(tree.x-cx,tree.y-cy)<cut-band*leafSlide(tree);
    const coverageRadius=(picks:TreeSample[],cap:number,limit:number,pad:number,cx=x,cy=y)=>{
      if(picks.length===0)return 0;
      if(picks.length<limit)return cap;
      const end=picks[picks.length-1];
      return Math.min(cap,Math.hypot(end.x-cx,end.y-cy)+pad);
    };
    lowHole.value=midHole.value=0;
    clearInstances(mid);clearInstances(near);clearInstances(understory);
    stats.under=0;
    stats.mid=stats.near=0;
    let midPicks:TreeSample[]=[];
    if(wantsMid){
      const area=midRadius*midBlend;
      const picks=pointsAround(field,x,y,area,2,maxMediumTrees,keep);
      const cut=coverageRadius(picks,area,maxMediumTrees,0);
      const keyed=new Map(picks.filter(t=>inside(t,x,y,cut,firstBand)).map(t=>[crownKey(t),t]));
      for(const anchor of farTrees)
        if(inside(anchor,x,y,cut,firstBand))keyed.set(crownKey(anchor),anchor);
      midPicks=[...keyed.values()];
      silhouettes(mid,midPicks,midMat,'mid');
      stats.mid=midPicks.length;
      lowHole.value=cut*.001;
    }
    if(wantsNear&&nearModels){
      const area=Math.min(740,Math.max(430,altitude*1.25))*nearBlend;
      const under:TreeSample[]=[];
      const loX=Math.max(0,Math.floor((lookX-area-field.x0)/field.cell));
      const loY=Math.max(0,Math.floor((lookY-area-field.y0)/field.cell));
      const hiX=Math.min(field.cols,Math.ceil((lookX+area-field.x0)/field.cell));
      const hiY=Math.min(field.rows,Math.ceil((lookY+area-field.y0)/field.cell));
      for(let j=loY;j<hiY;j++)for(let i=loX;i<hiX;i++)
        for(const t of understoryCell(field,i,j))
          if((t.x-lookX)**2+(t.y-lookY)**2<area**2&&keep(t))under.push(t);
      under.sort((a,b)=>(a.x-lookX)**2+(a.y-lookY)**2-(b.x-lookX)**2-(b.y-lookY)**2);
      const visible=under.slice(0,maxUnderstory);
      const cut=coverageRadius(visible,area,maxUnderstory,0,lookX,lookY);
      const keyed=new Map(visible.filter(t=>inside(t,lookX,lookY,cut,secondBand)).map(t=>[crownKey(t),t]));
      for(const anchor of midPicks)
        if(inside(anchor,lookX,lookY,cut,secondBand))keyed.set(crownKey(anchor),anchor);
      const picks=pointsAround(field,lookX,lookY,Math.min(nearRadius*nearBlend,cut),1,maxNearTrees,keep)
        .filter(t=>inside(t,lookX,lookY,cut,secondBand));
      const promoted=new Set(picks.map(crownKey));
      const groundCrowns=[...keyed.values()].filter(t=>!promoted.has(crownKey(t)));
      const scrub=groundCrowns.filter(t=>crownProfile(t).layer==='shrub');
      silhouettes(understory,scrub,underMat,'shrub');
      silhouettes(understory,groundCrowns.filter(t=>crownProfile(t).layer!=='shrub'),underMat,'under');
      stats.under=groundCrowns.length;
      for(const species of treeSpecies){
        const selected=picks.filter(t=>t.species===species);
        if(!selected.length)continue;
        const parts=species==='oak'?[...nearModels.oak,{geo:stock.closeOak,mat:oakLeafMat,local:new Matrix4()}]:nearModels[species];
        for(const {geo,mat,local:geometryLocal} of parts){
          const batch=new InstancedMesh(geo,mat,selected.length);
          for(let i=0;i<selected.length;i++){
            const t=selected[i];
            batch.setMatrixAt(i,local.multiplyMatrices(transformCrown(t),geometryLocal));
          }
          batch.computeBoundingSphere();
          near.add(batch);
        }
      }
      stats.near=picks.length;
      midHole.value=cut*.001;
    }
    report?.(wantsNear?'detailed':'mapped');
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
  function refreshLocalPlanting(){
    farTrees=gyerimReady||localPlanting.size||localWoodPolygons.size?allFarTrees.filter(keep):allFarTrees;
    clearInstances(low);silhouettes(low,farTrees,lowMat,'far');stats.far=farTrees.length;
    if(camera)refresh(camera,true);
  }
  return {update:refresh,decorate,setLocalWoodland,setLocalPlanting,setLocalPlantingPolygons,clearLocalPlantingPolygons,coverage:field.coverage,stats};
}
