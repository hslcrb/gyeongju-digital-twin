import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Mesh,BufferGeometry,Float32BufferAttribute,Group} from 'three';
import ts from 'typescript';
import {readFileSync,rmSync,writeFileSync} from 'node:fs';
const code=ts.transpileModule(readFileSync(new URL('../src/flight-terrain.ts',import.meta.url),'utf8'),{
  compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ES2022}
}).outputText;
const scratch=new URL('../.flight-terrain.test-'+process.pid+'.mjs',import.meta.url);
writeFileSync(scratch,code);
let solver;
try{solver=await import(scratch.href);}finally{rmSync(scratch,{force:true});}
const {createFlightTerrain,sweepFlight,flightClearance}=solver;
const triangle=(name,y)=>{
  const geometry=new BufferGeometry();
  geometry.setAttribute('position',new Float32BufferAttribute([0,y,0,1,y+.5,0,0,y,1],3));
  const m=new Mesh(geometry);m.name=name;return m;
};
test('triangular DSM surfaces honor transformed world coordinates and local ground replacements',()=>{
  const floor=createFlightTerrain();
  const group=new Group();
  const regional=triangle('경주시 전역 · Copernicus DSM',.6);group.position.set(3,1,-2);group.add(regional);
  assert.equal(floor.ready,false);
  floor.add(group);
  assert.equal(floor.ready,true);
  assert.ok(Math.abs(floor.height(3.25,-1.75)-1.725)<1e-6);
  const local=triangle('terrain/land',.05);local.position.set(3,1,-2);floor.add(local);
  assert.ok(Math.abs(floor.height(3.25,-1.75)-1.175)<1e-6,'rendered local surface wins even when lower');
  assert.equal(floor.height(99,99),0,'off-map default sea plane');
});
test('swept flight does not teleport through a raised intermediate ridge',()=>{
  const eye={x:0,y:.018,z:0};
  const island=(x)=>x>=.010&&x<=.022?.15:0;
  const contacted=sweepFlight(eye,.06,-.10,0,island);
  assert.equal(contacted,0);
  assert.ok(eye.y>.07,'a ridge between endpoints altered the trajectory');
  sweepFlight(eye,0,-999,0,island);
  assert.equal(eye.y,flightClearance,'subsequent descend stops above lowland');
});
test('only newly indexed nonvertical terrain invalidates a mounted-world overlay',()=>{
  const floor=createFlightTerrain();
  const onlyArchitecture=new Group();
  onlyArchitecture.add(triangle('ordinary-stone-wall',2),triangle('garden_Chrysanthemum',3));
  assert.equal(floor.add(onlyArchitecture),false);
  const malformed=new Mesh(new BufferGeometry());
  malformed.name='terrain/vertical';
  malformed.geometry.setAttribute('position',new Float32BufferAttribute([0,0,0,0,1,0,0,0,1],3));
  assert.equal(floor.add(malformed),false);
  const terrain=new Group();
  terrain.name='terrain/ceramic-cut';
  const namedChild=triangle('unnamed-multi-material-primitive',.1);
  terrain.add(namedChild);
  assert.equal(floor.add(terrain),true,'a newly indexed inherited terrain mesh invalidates the overlay');
  assert.equal(floor.add(terrain),false,'a remounted immutable layer changes no indexed faces');
  assert.equal(floor.ready,false,'an ordinary local layer never unlocks flight on its own');
  assert.equal(floor.add(triangle('Copernicus DSM',.3)),true);
  assert.equal(floor.ready,true);
  assert.ok(Math.abs(floor.height(.2,.2)-.2)<1e-6,'local tier still takes precedence');
});
test('the Seokbinggo grass mound is solid ground without marking walls as terrain',()=>{
  const floor=createFlightTerrain();
  assert.equal(floor.add(triangle('석빙고_잔디_봉토',.3)),true);
  assert.ok(Math.abs(floor.height(.2,.2)-.4)<1e-6);
  assert.equal(floor.add(triangle('석빙고_남측_석축',2)),false);
  assert.ok(Math.abs(floor.height(.2,.2)-.4)<1e-6);
});

test('new Oreung exterior mounds prevent the flight camera from parking underground',()=>{
 const floor=createFlightTerrain();
 floor.add(triangle('Copernicus DSM',.15));
 const mound=triangle('Oreung_Mound_south-twin',.7);
 floor.add(mound);
 assert.ok(floor.height(.05,.05)>.72);
 const eye={x:.05,y:.8,z:.05};sweepFlight(eye,0,-1,0,floor.height);
 assert.ok(eye.y>floor.height(.05,.05));
});

test('Seocheon flight height matches the new river surface rather than the former uneven regional floor',()=>{
 const floor=createFlightTerrain();
 floor.add(triangle('Copernicus DSM',.10));
 assert.ok(floor.height(.2,.2)>.19);
 floor.add(triangle('Seocheon_Local_Water_Visible_Only',.02));
 assert.ok(floor.height(.2,.2)<.121);
});

test('Samneung registers the exterior mound height without modifying the forest floor',()=>{
 const ground=createFlightTerrain();
 ground.add(triangle('Copernicus DSM',.44));
 assert.ok(ground.height(.15,.15)<.52);
 ground.add(triangle('Samneung_Mound_West',.58));
 assert.ok(ground.height(.15,.15)>.65);
 assert.equal(ground.add(triangle('Samneung_Pine_Trunk',.9)),false);
});

test('the Kim Yusin local precinct and grass mound outrank the corresponding Copernicus samples',()=>{
 const floor=createFlightTerrain();
 floor.add(triangle('경주시 전역 · Copernicus DSM',.4));
 const local=triangle('Yusin_DSM_PhysicalInset',.38);floor.add(local);
 assert.ok(Math.abs(floor.height(.2,.2)-.48)<1e-6);
 const mound=triangle('Yusin_GrassMound_Exterior',.405);floor.add(mound);
 assert.ok(Math.abs(floor.height(.2,.2)-.505)<1e-6);
});

test('the WISE viewport uses the successfully loaded sloping campus terrain instead of the old DSM',()=>{
 const floor=createFlightTerrain();
 floor.add(triangle('경주시 전역 · Copernicus DSM',.4));
 const campus=triangle('WiseCentennial_ConditionalRegionalDSMInset',.38);floor.add(campus);
 assert.ok(Math.abs(floor.height(.2,.2)-.48)<1e-6);
});

test('the Bomun shoreline replaces only its active terrain floor and maintains elevation clearance',()=>{
 const floor=createFlightTerrain();
 floor.add(triangle('경주시 전역 · Copernicus DSM',.4));
 const reconciled=triangle('Terrain_BomunNorthShore_Reconciled',.38);floor.add(reconciled);
 assert.ok(Math.abs(floor.height(.2,.2)-.48)<1e-6);
 assert.equal(sweepFlight({x:.2,y:.50,z:.2},0,-.1,0,floor.height),floor.height(.2,.2));
});
