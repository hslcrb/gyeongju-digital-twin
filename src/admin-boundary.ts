import {Group} from 'three';
import {LineSegments2} from 'three/addons/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/addons/lines/LineMaterial.js';
import raw from './gyeongju-admin-boundaries.json';
import {prepareBoundaryPositions,type BoundarySnapshot} from './admin-boundary-data';

const snapshot=raw as unknown as BoundarySnapshot;
export function createAdminBoundary(ground:(x:number,z:number)=>number){
  const root=new Group();
  root.name='Administrative reference (map overlay only)';
  root.visible=false;
  const make=(name:string,color:number,width:number,dashed:boolean,depth:number)=>{
    const mat=new LineMaterial({color,linewidth:width,transparent:true,opacity:1,
      dashed,dashScale:1,dashSize:.34,gapSize:.22,depthWrite:false,fog:false});
    const line=new LineSegments2(new LineSegmentsGeometry(),mat);
    line.name=name;line.renderOrder=depth;
    root.add(line);
    return line;
  };
  const inner=islandLine(false),outer=islandLine(true);
  // Terrain changes during streaming; the horizontal outline never does.
  const samplePositions=prepareBoundaryPositions(snapshot);
  function islandLine(city:boolean){
    return city?make('경주시 외곽 및 섬',0xe6e6ff,2.35,true,19):
      make('읍·면·동 사이 경계',0x8cddf4,1.45,false,18);
  }
  function rebuild(){
    const positions=samplePositions(ground);
    for(const [object,vertices] of [[outer,positions.city],[inner,positions.divisions]] as const){
      const geometry=new LineSegmentsGeometry();
      geometry.setPositions(vertices);geometry.computeBoundingSphere();
      object.geometry.dispose();object.geometry=geometry;
      if(object.material.dashed)object.computeLineDistances();
    }
  }
  rebuild();
  return {root,rebuild,cityCount:snapshot.city.length,unitCount:snapshot.units.length};
}
