import {Box3,Vector3,type Object3D,type BufferGeometry,type Material,type Mesh} from 'three';

// Geometry fingerprint of the three owned direct children in the inspected storefront pack.
// Match as local positions, not broad world boxes, scene positions or every name containing "Sign".
const targetName='shop_hwangnam-jjondeugi';
const replacementName='hwangnam-jjondeugi-sign-v2';
const pos=[-.112579122,.0790786594,-.57848376], rot=[0,-.72435689,0,.68942523];
type Signature=readonly [string,number,string,readonly number[],readonly number[]];
const exact:Signature[]=[
 ['StoreSign',1859,'Ivory',[.325145469,2.606430039,.140009863],[3.342622500,2.825843827,.150010123]],
 ['SignBacking_Steel',24,'Steel',[.142129421,2.550048828,.017509460],[3.479043484,2.909912109,.122505188]],
 ['Icon_Chili',4,'Chili',[.310037136,2.620117188,.130012512],[.720010281,2.830078125,.130012512]]
];
type Mounted={layer:Object3D;baseline:[Object3D,boolean][]};
const activeByBase=new WeakMap<Object3D,Mounted>();
const close=(a:readonly number[],b:readonly number[],e:number)=>a.every((x,i)=>Number.isFinite(x)&&Math.abs(x-b[i])<=e);
function unique(scene:Object3D|null|undefined,name:string){
 const hits:Object3D[]=[];scene?.traverse(o=>{if(o.name===name)hits.push(o);});return hits.length===1?hits[0]:undefined;
}
function anchors(o:Object3D|undefined):o is Object3D{
 if(!o||!close(o.position.toArray(),pos,.000008)||!close(o.scale.toArray(),[.001,.001,.001],2e-7))return false;
 return Math.abs(o.quaternion.toArray().reduce((sum,n,i)=>sum+n*rot[i],0))>1-8e-7;
}
function derive(old:Object3D|undefined){
 if(!anchors(old))return;
 const result:Mesh<BufferGeometry,Material>[]=[];
 for(const [name,num,mat,min,max] of exact){
  const matches=old?.children.filter(x=>x.name===name)??[];
  if(matches.length!==1)return;
  const obj=matches[0] as Mesh<BufferGeometry,Material>,a=obj.geometry?.attributes?.position;
  if(!obj.isMesh||a?.count!==num||obj.material?.name!==mat)return;
  const box=new Box3(),v=new Vector3();
  obj.updateMatrix();
  for(let k=0;k<a.count;k++)box.expandByPoint(v.fromBufferAttribute(a,k).applyMatrix4(obj.matrix));
  if(!close(box.min.toArray(),min,.021)||!close(box.max.toArray(),max,.021))return;
  result.push(obj);
 }
 return result;
}
function ourGeometry(patchNode:Object3D|undefined){
 if(!anchors(patchNode)||patchNode.userData.paired_original!==targetName||
    patchNode.userData.public_address!=='포석로 1078 (황남동 283-2)'||
    patchNode.userData.osm_way!=='1480931697'||patchNode.userData.no_logo_or_interiors!==true)return false;
 const chars=[...'황남쫀드기'];
 for(let n=0;n<chars.length;n++)for(const [suffix,kind] of [['Outer_Channel','housing'],['White_Face','face']]){
  const name='JjondeugiSign_0'+(n+1)+'_'+suffix;
  const hits=patchNode.children.filter(o=>o.name===name&&(o as Mesh).isMesh&&o.userData.part===kind&&o.userData.plain_surface_text===chars[n]);
  if(hits.length!==1)return false;
 }
 return patchNode.children.filter(o=>o.name==='JjondeugiSign_Low_Charcoal_Mounting_Channel'&&o.userData.not_whole_signboard).length===1;
}
/** Hide only the verified original while both actual layers are mounted and compatible. */
export function updateJjondeugiSignOwnership(base:Object3D|null|undefined,layer:Object3D|null|undefined,enabled:boolean):boolean{
 const st=base?activeByBase.get(base):undefined;
 const old=unique(base,targetName),fresh=unique(layer,replacementName);
 if(st){
  for(const [o,visible] of st.baseline)o.visible=visible;
  st.layer.visible=false;if(base)activeByBase.delete(base);
 }
 if(layer)layer.visible=false;
 if(!base||!layer||!enabled||!ourGeometry(fresh))return false;
 const parts=derive(old);
 if(!parts)return false;
 activeByBase.set(base,{layer,baseline:parts.map(o=>[o,o.visible])});
 for(const o of parts)o.visible=false;
 layer.visible=true;
 return true;
}
