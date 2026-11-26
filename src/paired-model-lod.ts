import {Mesh,Vector3,type Group,type Camera} from 'three';
type Profile={near:number;variation:number;band:number;far:number};
type Tile={near?:Mesh;far?:Mesh;at:Vector3;distance:number;band:number;farMax2:number;detailed:boolean};

/** Match whole near/far tile identities, preserving placement rather than replacing the underlying scene. */
export function createPairedModelLod(pattern:RegExp,profile:(key:string)=>Profile){
  let tiles:Tile[]=[];
  const last=new Vector3(Infinity,Infinity,Infinity);
  return {
    install(root:Group){
      const keyed=new Map<string,Tile>();
      root.traverse(mesh=>{
        if(!(mesh instanceof Mesh))return;
        const match=mesh.name.match(pattern);if(!match)return;
        const [,level,key]=match;
        let tile=keyed.get(key);
        if(!tile){
          let h=11;
          for(let i=0;i<key.length;i++)h=Math.imul(31,h)+key.charCodeAt(i)|0;
          const p=profile(key);
          tile={at:mesh.getWorldPosition(new Vector3()),distance:p.near+((h>>>0)%p.variation)*.001,
            band:p.band,farMax2:p.far**2,detailed:false};
          keyed.set(key,tile);
        }
        if(level==='Near')tile.near=mesh;else tile.far=mesh;
      });
      tiles=[...keyed.values()];
      last.set(Infinity,Infinity,Infinity);
      for(const t of tiles){if(t.near)t.near.visible=false;if(t.far)t.far.visible=false;}
    },
    update(camera:Camera){
      if(!tiles.length||last.equals(camera.position))return;
      last.copy(camera.position);
      let near=0,far=0;
      for(const t of tiles){
        const d2=t.at.distanceToSquared(camera.position);
        const switchAt=t.distance+(t.detailed?t.band:-t.band);
        t.detailed=d2<switchAt*switchAt;
        if(t.near){t.near.visible=t.detailed||(!t.far&&d2<t.farMax2);near+=Number(t.near.visible);}
        if(t.far){t.far.visible=(!t.detailed||!t.near)&&d2<t.farMax2;far+=Number(t.far.visible);}
      }
      return [near,far] as const;
    },
  };
}
