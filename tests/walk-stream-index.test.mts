import {test} from 'node:test';
import assert from 'node:assert/strict';
import {BufferGeometry,Float32BufferAttribute,Group,Mesh,MeshBasicMaterial} from 'three';
import {createWalkSurfaces} from '../src/walk-surfaces.ts';

function square(name:string,y:number,left:number,size=.045){
 const geo=new BufferGeometry();
 geo.setAttribute('position',new Float32BufferAttribute([
  left,y,0,left,y,size,left+size,y,0,
  left+size,y,0,left,y,size,left+size,y,size,
 ],3));
 const mesh=new Mesh(geo,new MeshBasicMaterial());mesh.name=name;return mesh;
}

test('landmark arrivals retain walk surfaces and lazy geometry while updating live visibility',()=>{
 const walk=createWalkSurfaces(()=>0);
 const road=new Group();const deck=square('Surface_Public_Deck',.002,-.01);
 road.add(deck);walk.add(road);
 const dry=walk.sample(.005,.015);
 assert.ok(dry&&dry.height>.0019&&!dry.blocked);
 const pond=new Group();const water=square('LakeWaterSurface',.003,-.01);
 pond.add(water);walk.add(pond);walk.add(road);
 assert.deepEqual(walk.sample(.005,.015),{height:dry.height,blocked:'water'});
 pond.visible=false;assert.deepEqual(walk.sample(.005,.015),dry);
 deck.material.visible=false;assert.deepEqual(walk.sample(.005,.015),{height:0,grass:false});
 pond.visible=true;assert.deepEqual(walk.sample(.005,.015),{height:0,blocked:'water'});
});

test('queued narrow and wide surfaces are both kept across separate flushes',()=>{
 const walk=createWalkSurfaces(()=>0);
 walk.add(square('Ground_Grass',0,-.01));
 const distant=square('Ground_Grass',0,22);
 walk.add(distant);
 assert.deepEqual(walk.sample(.005,.015),{height:0,grass:true});
 const wide=square('LakeWaterSurface',0,-.01,12);
 walk.add(wide);
 assert.deepEqual(walk.sample(.005,.015),{height:0,blocked:'water'});
 assert.deepEqual(walk.sample(22.015,.015),{height:0,grass:true});
 wide.visible=false;
 assert.deepEqual(walk.sample(.005,.015),{height:0,grass:true});
});
