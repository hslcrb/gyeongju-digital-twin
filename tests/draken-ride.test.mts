import {test} from 'node:test';
import assert from 'node:assert/strict';
import {loadSource} from './load-source.mts';
const {createCircuit,createRideClock,COUNTDOWN_MS}=await loadSource<typeof import("../src/draken-ride.ts")>("../src/draken-ride.ts");
const circuit={version:1,closed:true,stationIndex:1,points:[[0,0,0],[.03,0,0],[.03,.003,.04],[0,0,.04]]};
test('closed track starts at the named station and samples the seam in both directions',()=>{
  const route=createCircuit(circuit);
  assert.deepEqual(route.sample(0),circuit.points[1]);
  assert.deepEqual(route.sample(route.length),route.sample(0));
  assert.ok(Math.abs(route.sample(-.015)[0]-.015)<1e-10);
  assert.ok(route.length>.14);
  assert.throws(()=>createCircuit({...circuit,closed:false}));
  assert.throws(()=>createCircuit({...circuit,points:[...circuit.points,circuit.points[0]]}));
});
test('ride waits four seconds, rejects repeated release and returns to the same station',()=>{
  const route=createCircuit(circuit);
  const ride=createRideClock(route.length);
  assert.equal(ride.snapshot(0).phase,'docked');
  assert.equal(ride.start(100),true);
  assert.equal(ride.start(200),false);
  assert.deepEqual(ride.snapshot(100),{phase:'countdown',distance:0,remaining:4});
  assert.equal(ride.snapshot(100+COUNTDOWN_MS-1).remaining,1);
  assert.equal(ride.snapshot(100+COUNTDOWN_MS).phase,'running');
  let prev=-1;
  for(let i=100+COUNTDOWN_MS;i<100+COUNTDOWN_MS+50000;i+=20){
    const s=ride.snapshot(i);
    assert.ok(s.distance>=prev);
    prev=s.distance;
    if(s.phase==='arrived')break;
  }
  assert.equal(ride.snapshot(60_000).phase,'arrived');
  assert.deepEqual(route.sample(ride.snapshot(60_000).distance),route.sample(0));
  assert.equal(ride.start(61_000),true);
});

test('authored rail cross-section frame points rotate with the track',()=>{
  const route=createCircuit({...circuit,ups:[[0,1,0],[0,0,1],[0,-1,0],[1,0,0]]});
  assert.deepEqual(route.sampleUp(0,[0,0,0]),[0,0,1]);
  assert.deepEqual(route.sampleUp(route.length,[0,0,0]),[0,0,1]);
  assert.throws(()=>createCircuit({...circuit,ups:[[0,0,0]]}));
});
