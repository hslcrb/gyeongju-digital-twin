import {test} from 'node:test';
import assert from 'node:assert/strict';
import {BoxGeometry,Group,Mesh,MeshStandardMaterial,Vector3} from 'three';
import {loadSource} from './load-source.mts';
const {createTerrainWindow, windowPlanes}=await loadSource<typeof import("../src/terrain-window.ts")>("../src/terrain-window.ts");

const window:[number,number,number,number]=[-.85,-2.39,1.12,.33];
test('cutout clips only points inside the downtown footprint at any height',()=>{
  const planes=windowPlanes(window);
  const clipped=(x: number|undefined,y: number|undefined,z: number|undefined)=>planes.every(p=>p.distanceToPoint(new Vector3(x,y,z))<0);
  assert.ok(clipped(.5,.01,-1));
  assert.ok(clipped(-.5,.5,-1));
  for(const [x,y,z] of [[-.9,.1,-1],[1.2,.1,-1],[0,0,-2.4],[0,0,.4]] as const)assert.ok(!clipped(x,y,z));
  assert.throws(()=>windowPlanes([0,0,0,5]),/Invalid/);
});

test('original regional material clipping is restored after switching back',()=>{
  const group=new Group();
  const mat=new MeshStandardMaterial();
  group.add(new Mesh(new BoxGeometry(.5,.5,.5),mat),new Mesh(new BoxGeometry(),mat));
  const edge=createTerrainWindow(group);
  edge.select(window);
  assert.equal(mat.clippingPlanes?.length,4);
  assert.equal(mat.clipIntersection,true);
  edge.select();
  assert.equal(mat.clippingPlanes,null);
  assert.equal(mat.clipIntersection,false);
});
