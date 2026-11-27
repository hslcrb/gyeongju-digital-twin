import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Group,PlaneGeometry,Mesh,MeshBasicMaterial} from 'three';
import {createWalkSurfaces} from '../src/walk-surfaces.ts';
const plane=(name:string,height=0)=>{
 const m=new Mesh(new PlaneGeometry(.018,.018),new MeshBasicMaterial());m.name=name;
 m.rotation.x=-Math.PI/2;m.position.y=height;return m;
};
test('lookup prefers visible roads over planted grass and obeys current material cuts',()=>{
 const tree=new Group(),grass=plane('mapped-greenlawn',.10002),road=plane('Surface_Public_Asphalt_-1_0',.10016);
 tree.add(grass,road);
 const sample=createWalkSurfaces(()=>.1);sample.add(tree);
 assert.equal(sample.sample(0,0)?.grass,false);
 assert.ok((sample.sample(0,0)?.height??0)>.1);
 road.material=road.material.clone();road.material.userData.cityCutWindows=[[-.001,-.001,.001,.001]];
 assert.equal(sample.sample(0,0)?.grass,true);
 assert.equal(sample.sample(-.015,0)?.grass,false);
});
test('visible water is blocked, while genuine overhead walkable pavement is usable from its own level',()=>{
 const tree=new Group(),water=plane('BomunLakeWaterSurface28419792',.11),bridge=plane('Surface_Public_Asphalt_bridge',.116);
 tree.add(water,bridge);
 const sample=createWalkSurfaces(()=>.105);sample.add(tree);
 assert.equal(sample.sample(0,0,.107)?.blocked,'water');
 assert.ok((sample.sample(0,0,.117)?.height??0)>.11);
 water.visible=false;assert.equal(sample.sample(0,0,.107)?.blocked,undefined);
});
test('no modeled surface and protected earth are not silently allowed',()=>{
 const a=createWalkSurfaces(()=>undefined);
 assert.equal(a.sample(0,0),undefined);
 const group=new Group();group.add(plane('Muyeol_Royal_Mound_GrassExterior',.104));
 const b=createWalkSurfaces(()=>.104);b.add(group);
 assert.equal(b.sample(0,0)?.blocked,'protected');assert.equal(b.sample(.03,0)?.blocked,undefined);
});
