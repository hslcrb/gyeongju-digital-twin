import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3} from 'three';

test('premium studio is the 2F viewing layer in the address building, never evidence of an exact facade',async()=>{
 const s=JSON.parse(readFileSync(new URL('../data/premium-dance-building.odbl.json',import.meta.url),'utf8'));
 assert.equal(s.osm,1479834501);
 assert.equal(s.tenant.floor,2);
 assert.equal(s.exteriorPhotoVerified,false);
 assert.deepEqual(s.footprint[0],s.footprint.at(-1));
 const b=readFileSync(new URL('../assets/premium-dance-building.glb',import.meta.url));
 assert.ok(b.length<230000);
 const j=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(!j.images?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 assert.ok(scene.getObjectByName('Premium_Dance_Address'));
 const upper=scene.getObjectByName('Floor_2_verified_occupancy_visual_marker');
 const lower=scene.getObjectByName('Ground_floor_unspecified');
 assert.ok(upper&&lower);
 assert.ok(new Box3().setFromObject(upper).min.y>new Box3().setFromObject(lower).min.y+.002);
 const center=new Box3().setFromObject(scene).getCenter(new Vector3());
 assert.ok(center.x>0&&center.x<.10&&center.z<-1.1&&center.z>-1.25);
});
