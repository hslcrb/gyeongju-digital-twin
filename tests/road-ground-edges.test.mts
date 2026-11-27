import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import test from 'node:test';
import type {Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
type Pt=[number,number,number];
interface Edge {way:number;route:string;source:string;metres:number;checks:number;rows:[Pt,Pt,Pt][]}
const data=JSON.parse(readFileSync(new URL('../data/road-ground-edges.fit.json',import.meta.url),'utf8')) as {
 roadSha256:Record<string,string>; edges:Edge[]; statistics:Record<string,number>;
};
const sha=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
const bin=readFileSync(new URL('../assets/road-ground-edges.glb',import.meta.url));
const scene=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bin).buffer,'')).scene;
const tri=new Map<string,Set<string>>();
const key=(x:number,y:number,z:number)=>[x,y,z].map(n=>Math.round(n*1e1)).join(',');
scene.updateMatrixWorld(true);
scene.traverse(o=>{
 const m=o as Mesh;
 if(!m.isMesh)return;
 const g=m.geometry;
 const pos=g.attributes.position;
 const targets=new Set<string>();tri.set(o.name,targets);
 for(let i=0;i<pos.count;i++){
    const e=m.matrixWorld.elements;
    const x=pos.getX(i), y=pos.getY(i), z=pos.getZ(i);
    const worldX=e[0]*x+e[4]*y+e[8]*z+e[12];
    const worldY=e[1]*x+e[5]*y+e[9]*z+e[13];
    const worldZ=e[2]*x+e[6]*y+e[10]*z+e[14];
    targets.add(key(1000*worldX,-1000*worldZ,1000*worldY));
 }
});
test('exact sources, bounded attachment, routes and no inferred elevated ways',()=>{
 assert.equal(Object.keys(data.roadSha256).length,12);
 assert.ok(data.edges.length>=100);
 const totals=new Map<string,number>();
 for(const e of data.edges){
    assert.match(e.source,/^Surface_Public_Asphalt/);
    assert.equal(e.checks,e.rows.length*4);
    totals.set(e.route,(totals.get(e.route)??0)+e.metres);
    for(const [edge,shoulder,toe] of e.rows){
      assert.ok(Math.abs(Math.hypot(toe[0]-edge[0],toe[1]-edge[1])-1.10)<.006);
      assert.ok(edge[2]>=shoulder[2]&&shoulder[2]>toe[2]);
      assert.ok(edge[2]-toe[2]>=.16&&edge[2]-toe[2]<=.955);
    }
 }
 assert.deepEqual([...totals.keys()].sort(),['14','904','945']);
 assert.ok([...totals.values()].reduce((x,y)=>x+y)>3500);
});
test('actual packed slopes retain shared edge, bevel and toe samples',()=>{
 assert.equal(tri.size,2);
 const points=new Set([...tri.values()].flatMap(t=>[...t]));
 let n=0,hit=0;
 for(const e of data.edges)for(const row of e.rows)for(const p of row){
   n++;if(points.has(key(...p)))hit++;
 }
 // Floating-point coordinate rounding near a bucket limit is permitted. This
 // asserts packed positions are the three surveyed candidate rows, not a quad.
 assert.ok(hit/n>.99,`${hit} / ${n}`);
});
test('all compared assets retain their exact bytes',()=>{
 const root=process.env.GJ_EDGE_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
 for(const [file,want] of Object.entries(data.roadSha256))assert.equal(sha(readFileSync(path.join(root,file))),want,file);
});
