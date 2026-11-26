import {Mesh,Vector3,type Group,type Camera} from 'three';
type Tile={near?:Mesh;far?:Mesh;at:Vector3;distance:number;detailed:boolean};
const farMax2=.81**2;
/** Preserves position/season/crown while lowering leaf detail. Footprint terrain is never toggled. */
export function createOreungPineLod(){
  let tiles:Tile[]=[];
  const last=new Vector3(Infinity,Infinity,Infinity);
  return {
    install(root:Group){
      const keyed=new Map<string,Tile>();
      root.traverse(mesh=>{
        if(!(mesh instanceof Mesh))return;
        const match=mesh.name.match(/^OreungPine(Near|Far)_(.*)$/);if(!match)return;
        const [,level,key]=match;
        let tile=keyed.get(key);
        if(!tile){
          let h=11;for(let i=0;i<key.length;i++)h=Math.imul(31,h)+key.charCodeAt(i)|0;
          tile={at:mesh.getWorldPosition(new Vector3()),distance:.061+(h>>>0)%36*.001,detailed:false};
          keyed.set(key,tile);
        }
        if(level==='Near')tile.near=mesh;else tile.far=mesh;
      });
      tiles=[...keyed.values()];
      last.set(Infinity,Infinity,Infinity);
      // The first camera-driven frame chooses one representation, never both.
      for(const t of tiles){if(t.near)t.near.visible=false;if(t.far)t.far.visible=false;}
    },
    update(camera:Camera){
      if(!tiles.length||last.equals(camera.position))return;
      last.copy(camera.position);
      let near=0,far=0;
      for(const t of tiles){
        const d2=t.at.distanceToSquared(camera.position);
        const switchAt=t.distance+(t.detailed ? .006 : -.006);
        t.detailed=d2<switchAt*switchAt;
        if(t.near){t.near.visible=t.detailed;near+=Number(t.near.visible);}
        if(t.far){t.far.visible=!t.detailed&&d2<farMax2;far+=Number(t.far.visible);}
      }
      return [near,far] as const;
    }
  };
}
