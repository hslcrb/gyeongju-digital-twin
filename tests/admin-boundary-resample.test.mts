import assert from 'node:assert/strict';
import test from 'node:test';
import {makeBoundaryPositions,prepareBoundaryPositions,type BoundarySnapshot} from '../src/admin-boundary-data.ts';

const city=[[[0,0],[240,0],[81,179],[0,0]],[[5,5],[10,5],[10,10],[5,5]]] as const;
const divisions=[[[0,0],[83,-30]],[[83,-30],[5,5]],[[5,5],[5,5]]] as const;
const xy:Pick<BoundarySnapshot,'city'|'divisions'>={city,divisions};

test('a prepared boundary samples current heights independently and preserves every segment coordinate',()=>{
  const rebuild=prepareBoundaryPositions(xy,120);
  const height=(revision:number)=>(x:number,z:number)=>.071+x*.12-z*.042+revision;
  assert.deepEqual(rebuild(height(0)),makeBoundaryPositions(xy,height(0),120));
  const second=rebuild(height(2));
  assert.deepEqual(second,makeBoundaryPositions(xy,height(2),120));
  const third=rebuild(height(3));
  assert.notEqual(third.city,second.city);
  for(let i=0;i<second.city.length;i+=3){
    assert.equal(third.city[i],second.city[i]);
    assert.equal(third.city[i+2],second.city[i+2]);
    assert.ok(Math.abs(third.city[i+1]-second.city[i+1]-1)<1e-12);
  }
});

test('seam vertices use the first exact coordinate for each rounded key and preserve separate overlays',()=>{
  const small={
    city:[[[0,0],[6.0001,0]],[[6.0002,0],[12,0]]],
    divisions:[[[6.0002,0],[12,0]]],
  } as const;
  const seen:[number,number][]=[];
  const output=prepareBoundaryPositions(small)((x,z)=>{seen.push([x,z]);return 0;});
  const citySeam=6.0001/1000,divisionSeam=6.0002/1000;
  assert.deepEqual(seen,[[0,0],[citySeam,0],[.012,0],[divisionSeam,0],[.012,0]]);
  assert.deepEqual(output.city,[0,.010,0,citySeam,.010,0,citySeam,.010,0,.012,.010,0]);
  assert.deepEqual(output.divisions,[divisionSeam,.008,0,.012,.008,0]);
});
