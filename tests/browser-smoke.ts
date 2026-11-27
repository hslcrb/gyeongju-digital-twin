import {connectDevTools} from './browser-support.ts';
import {tcpPort} from './browser-support.ts';
/* Real GLB rendering check using local Chromium's DevTools test protocol. */
import {createServer} from 'node:http';
import {spawn} from 'node:child_process';
import {existsSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const dir=mkdtempSync(resolve(tmpdir(),'gyeongju-browser-'));
const root=resolve('dist');
const req:string[]=[];
let denyGampo=false;
const server=createServer((request,res)=>{
  try{
    const uv=new URL(request.url??'/','http://localhost');
    if(uv.pathname==='/api/weather'){
      req.push(uv.pathname);
      const days=[...new Set(['2026-11-26','2026-11-27',new Date(Date.now()+32400000).toISOString().slice(0,10)])];
      const time=days.flatMap(d=>Array.from({length:24},(_,i)=>d+'T'+String(i).padStart(2,'0')+':00'));
      res.writeHead(200,{'Content-Type':'application/json'}).end(JSON.stringify({timezone:'Asia/Seoul',hourly:{
        time,weather_code:time.map(()=>0),cloud_cover:time.map(()=>5),
        visibility:time.map(()=>23000),precipitation:time.map(()=>0)}}));return;
    }
    const f=resolve(root,'.'+(uv.pathname==='/'?'/index.html':uv.pathname));
    if(!f.startsWith(root+sep)){res.writeHead(404).end();return;}
    const bytes=readFileSync(f); req.push(uv.pathname);
    if(denyGampo && uv.pathname==='/gampo.glb'){
      denyGampo=false;
      res.writeHead(403,{'Content-Type':'text/html'}).end('Access expired');
      return;
    }
    res.writeHead(200,{'Content-Type':({'js':'text/javascript','css':'text/css','json':'application/json','jpg':'image/jpeg','html':'text/html','glb':'model/gltf-binary'})[extname(f).slice(1)]??'application/octet-stream'}).end(bytes);
  }catch{res.writeHead(404).end();}
});
await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
const port=tcpPort(server);
const bin=process.env.CHROMIUM??'chromium';
const p=spawn(bin,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:['ignore','ignore','pipe']});
// SwiftShader can emit a lot of driver diagnostics while layers stream.
let recentBrowserError='';
p.stderr.setEncoding('utf8').on('data',s=>{recentBrowserError=(recentBrowserError+s).slice(-4500);});
const nap=(ms:number)=>new Promise(r=>setTimeout(r,ms));
let ws:WebSocket|undefined;

const graphicsErrors:string[]=[];
try {
  let dev;
  for(let i=0;i<50&&!dev;i++){
    try{dev=Number(readFileSync(resolve(dir,'DevToolsActivePort'),'utf8').split('\n')[0]);}catch{await nap(150);}
  }
  assert.ok(dev,'Chromium debug port available');
  const cdp=await connectDevTools(dev,{errors:graphicsErrors,recordExceptions:false,consoleError:/WebGLProgram|VALIDATE_STATUS|shader error|Couldn.t load texture|INVALID_OPERATION/i,timeoutMs:23_000,timeoutContext:()=>recentBrowserError});
  ws=cdp.socket;
  const call=cdp.call;
  await call('Runtime.enable');
  if(process.env.GYEONGJU_NATURE_ONLY==='1'||process.env.GYEONGJU_EXPRESS_ONLY==='1'||process.env.GYEONGJU_FACILITIES_ONLY==='1'||process.env.GYEONGJU_HERITAGE_ONLY==='1'||process.env.GYEONGJU_COAST_HERITAGE_ONLY==='1'||process.env.GYEONGJU_NIGHT_CIVIC_ONLY==='1'||process.env.GYEONGJU_NIGHT_LANDMARKS_ONLY==='1'||process.env.GYEONGJU_NIGHT_BOMUN_ONLY==='1'||process.env.GYEONGJU_QUIET_VIEW_ONLY==='1'||process.env.GYEONGJU_NIGHT_SOUTH_CIVIC_ONLY==='1'||process.env.GYEONGJU_NIGHT_RETAINED_FRONTAGES_ONLY==='1'||process.env.GYEONGJU_NIGHT_JINRI_AND_STONE_ONLY==='1'||process.env.GYEONGJU_NIGHT_OUTER_HARBOR_ONLY==='1'||process.env.GYEONGJU_NIGHT_NORTH_AND_CAMPUS_ONLY==='1'||process.env.GYEONGJU_NIGHT_STOREFRONT_AND_WATER_ONLY==='1'||process.env.GYEONGJU_NIGHT_WONSEONG_AND_CHEOKSA_ONLY==='1'||process.env.GYEONGJU_NIGHT_SOUTHWEST_MARKET_ONLY==='1'||process.env.GYEONGJU_SEA_STILL_PROOF==='1'||process.env.GYEONGJU_NIGHT_ANGANG_AND_RIDGE_ONLY==='1'||process.env.GYEONGJU_NIGHT_GAMPO_AND_BUKCHEON_ONLY==='1'||process.env.GYEONGJU_NIGHT_DETAIL_AND_MARKINGS_ONLY==='1'||process.env.GYEONGJU_NIGHT_FRONTAGES_AND_RIDGE_ONLY==='1')
    await call('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
  const evalJs=async<T=unknown>(expression:string)=>(await call<T>('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  const click=(spot:string)=>evalJs(`[...document.querySelectorAll('#places button')].find(b=>b.textContent===${JSON.stringify(spot)})?.click()`);
  const hasModel=(file:string)=>existsSync(resolve(root,file));
  async function waitForDetail(which:string) {
    for(let i=0;i<120;i++){
      if(await evalJs(`document.querySelector('#map')?.dataset.detail===${JSON.stringify(which)}`))return;
      await nap(125);
    }
    assert.fail('Detail state not reached: '+which);
  }
  const sizeFilter=Number(process.env.GYEONGJU_SMOKE_WIDTH)||0;
  const scenarios=[[1280,850],[390,844]].filter(([w])=>!sizeFilter||sizeFilter===w);
  assert.ok(scenarios.length,'requested size is a real smoke configuration');
  for(const [width,height] of scenarios){
    const first=req.length;
    denyGampo=hasModel('gampo.glb')&&process.env.GYEONGJU_COAST_HERITAGE_ONLY!=='1'&&process.env.GYEONGJU_NIGHT_CIVIC_ONLY!=='1'&&process.env.GYEONGJU_NIGHT_LANDMARKS_ONLY!=='1'&&process.env.GYEONGJU_NIGHT_BOMUN_ONLY!=='1'&&process.env.GYEONGJU_NIGHT_WONSEONG_AND_CHEOKSA_ONLY!=='1'&&process.env.GYEONGJU_NIGHT_SOUTHWEST_MARKET_ONLY!=='1'&&process.env.GYEONGJU_SEA_STILL_PROOF!=='1'&&process.env.GYEONGJU_NIGHT_ANGANG_AND_RIDGE_ONLY!=='1'&&process.env.GYEONGJU_NIGHT_GAMPO_AND_BUKCHEON_ONLY!=='1';
    const before=req.filter(x=>x==='/gyeongju.glb').length;
    await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<500});
    await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&size='+width});
    let ok=false;
    for(let k=0;k<120&&!ok;k++){
      ok=await evalJs("document.querySelector('#status')?.textContent === '경주시 전역 · 한 장면'");
      if(!ok)await nap(250);
    }
    assert.ok(ok,'real GLB did not render at '+width);
    assert.equal(req.filter(x=>x==='/gyeongju.glb').length-before,1);
    assert.equal(req.slice(first).find(x=>x.endsWith('.glb')),'/gyeongju.glb');
    const modelList=()=>evalJs<string[]>("document.querySelector('#map').dataset.worldLayers.split(' ')");
    let streamed=false;
    for(let i=0;i<120&&!streamed;i++){
      streamed=await evalJs("document.querySelector('#map').dataset.worldStream==='settled'");
      if(!streamed)await nap(125);
    }
    assert.ok(streamed,'passive loading must finish without clicks');
    const mountedBefore=await modelList();
    assert.ok(!mountedBefore.includes('road-below-grade.glb'));
    assert.ok(!req.slice(first).includes('/road-below-grade.glb'),'street view never downloads the inspection-only roadbeds');
    for(const m of ['gyeongju.glb','city-detail.glb','geunhwa-middle-exterior.glb','cheomseongdae.glb','woljeonggyo.glb','hwangnamgwan.glb','hwangridan-center.glb','education-exteriors.glb','gampo-corridor.glb','bulguksa.glb']){
      if(hasModel(m))assert.ok(mountedBefore.includes(m),m+' must be present before place click');
    }
    for(const name of ['road-network-central.glb','road-network-northwest.glb','road-network-northeast.glb','road-network-southwest.glb','road-network-southeast.glb','road-detail.glb','hwangridan-streetfronts.glb']){
      if(hasModel(name)){
        assert.ok(mountedBefore.includes(name),name+' should populate the shared scene with no menu interaction');
        assert.equal(req.slice(first).filter(x=>x==='/'+name).length,1);
      }
    }
    const originalCanvas=await evalJs("(window.originalCanvas=document.querySelector('canvas'),window.originalCanvas.isConnected)");
    assert.equal(originalCanvas,true);
    const cameraCanv=await evalJs<number>("document.querySelector('canvas').getBoundingClientRect().width");
    assert.ok(cameraCanv>250&&cameraCanv<=width);
    if(process.env.GYEONGJU_SEA_STILL_PROOF==='1'){
      assert.ok(process.env.SHOT_DIR,'provide a directory for exact comparison PNGs');
      await call('Page.bringToFront');
      const capture=async(label:string)=>{
        await nap(1000);
        assert.equal(await evalJs<string>("document.querySelector('#map').dataset.seaWaves"),'still');
        const image=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
        writeFileSync(resolve(process.env.SHOT_DIR!,width+'-'+label+'.png'),Buffer.from(image.data,'base64'));
        assert.deepEqual(graphicsErrors,[]);
      };
      await capture('regional');
      await click('문무대왕릉');await waitForDetail('munmu-daewangam.glb');
      await capture('coast');
      console.log(width+'px: fixed regional and close coast PNGs captured');
      continue;
    }
    if(process.env.GYEONGJU_FACILITIES_ONLY==='1'){
      const views=[
        ['황성초등학교','hwangseong-elementary-exterior.glb','hwangseong'],
        ['불국유치원','bulguk-kindergarten-exterior.glb','bulguk'],
        ['프리미엄댄스학원 · 중앙로29번길 4','premium-dance-building.glb','premium'],
        ['국립경주박물관','gyeongju-museum-exterior.glb','museum'],
        ['신라역사관 · 국립경주박물관','gyeongju-museum-exterior.glb','historic'],
        ['월지관 · 국립경주박물관','gyeongju-museum-exterior.glb','wolji'],
        ['신라대종 종각','silla-great-bell-city.glb','bell'],
        ['오류고아라해변','gampo-nature-coast.glb','oryu'],
      ];
      for(const [spot,asset,id] of views){
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        if(process.env.SHOT_DIR){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-facility-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const asset of new Set(views.map(v=>v[1])))assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: independent facilities and coast in one canvas, each GLB fetched once; OK');
      continue;
    }
    if(process.env.GYEONGJU_HERITAGE_ONLY==='1'){
      const views=[
        ['경주역','gyeongju-station-exterior.glb','station'],
        ['동궁과 월지','donggung-wolji.glb','donggung'],
        ['분황사','bunhwangsa.glb','bunhwangsa'],
        ['경주 중앙시장','gyeongju-central-market-city.glb','central-market'],
        ['계림 숲길','gyerim-woodland.glb','woodland'],
      ];
      for(const [spot,asset,id] of views){
        assert.ok(mountedBefore.includes(asset),asset+' should already be in the foreground world');
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(process.env.SHOT_DIR){
          await nap(670);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-heritage-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five heritage, woodland and civic locations in one canvas; each GLB fetched once; OK');
      continue;
    }
    if(process.env.GYEONGJU_COAST_HERITAGE_ONLY==='1'){
      const views=[
        ['대릉원','daereungwon-exterior.glb','mounds'],
        ['석굴암','seokguram-exterior.glb','seokguram'],
        ['양동마을 · 관가정 외관','yangdong-gwangajeong.glb','gwangajeong'],
        ['감포항 남방파제등대','gampo-south-breakwater-lighthouse-city.glb','lighthouse'],
        ['문무대왕릉','munmu-daewangam.glb','daewangam'],
      ];
      assert.ok(mountedBefore.includes('gampo.glb'),'lighthouse requires its actual breakwater');
      for(const [spot,asset,id] of views){
        assert.ok(mountedBefore.includes(asset));
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(process.env.SHOT_DIR){
          await nap(650);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-coast-heritage-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      // The last view is Daewangam. Verify animated water is visible and that
      // respect for reduced motion stops the same shoreline without a scene swap.
      const seaWaves=()=>evalJs<string>("document.querySelector('#map')?.dataset.seaWaves");
      assert.equal(await seaWaves(),'still');
      await call('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
      // Wait for OS preference propagation plus a newly drawn frame. A paused
      // SwiftShader frame may take longer than 4s under a busy test host.
      assert.equal(await evalJs("document.hidden"),false);
      for(let k=0;k<96&&await seaWaves()!=='moving';k++)await nap(125);
      assert.equal(await evalJs("matchMedia('(prefers-reduced-motion: reduce)').matches"),false);
      assert.equal(await seaWaves(),'moving');
      const shot1=await call('Page.captureScreenshot',{format:'png'});
      await nap(900);
      const shot2=await call('Page.captureScreenshot',{format:'png'});
      assert.notEqual(shot1.data,shot2.data,'visible waves change the rendered frame');
      if(process.env.SHOT_DIR){
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-rock-wash-a.png'),Buffer.from(shot1.data,'base64'));
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-rock-wash-b.png'),Buffer.from(shot2.data,'base64'));
      }
      await call('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
      for(let k=0;k<32&&await seaWaves()!=='still';k++)await nap(125);
      assert.equal(await seaWaves(),'still');
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five coast/heritage models and Daewangam motion toggle in one canvas; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_CIVIC_ONLY==='1'){
      const visits=[
        ['경주예술의전당','gyeongju-arts-center-exterior.glb','arts'],
        ['경주시청','gyeongju-cityhall-exterior.glb','cityhall'],
        ['감은사지','gameunsa-pagodas.glb','pagodas'],
        ['화랑마을 · 화랑전시관 외관','hwarang-village-hall.glb','hwarang'],
        ['전촌 용굴 해안','gampo-yonggul-exterior-city.glb','yonggul'],
        ['전촌 단용굴 · 바다 쪽','gampo-yonggul-exterior-city.glb','danyong'],
      ];
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset));
        await click(spot); await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(process.env.SHOT_DIR){
          await nap(550);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night-civic-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: civic exteriors, paired pagodas and both grotto heads share a verified canvas; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_LANDMARKS_ONLY==='1'){
      const visits=[
        ['경주문화관1918 · 옛 경주역','old-gyeongju-station-exterior.glb'],
        ['경주시민운동장','gyeongju-civic-stadium-exterior.glb'],
        ['봉황대 · 노동리 고분군','bonghwangdae-exterior.glb'],
        ['양남 부채꼴 주상절리','yangnam-columnar-fan-city.glb'],
      ];
      for(const [spot,asset] of visits){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
      }
      assert.ok(mountedBefore.includes('gyeongju-station-exterior.glb'),'old station must not replace current KTX terminal');
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: old station, stadium, Bonghwangdae and Yangnam share the same compiled WebGL viewer; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_BOMUN_ONLY==='1'){
      const scenes=[
        ['보문호 물너울교','bomun-mulneoul.glb'],
        ['경주동궁원 · 식물원 외관','bomun-donggungwon-exterior.glb'],
        ['보문호수상공연장 · 공개 전망','bomun-stage-exterior.glb'],
        ['보문호수상공연장 · 원형 포장광장','bomun-stage-exterior.glb'],
        ['경주엑스포대공원 · 경주타워','gyeongju-tower-city.glb'],
        ['보문정','bomun-pavilion-exterior.glb'],
      ];
      for(const [spot,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot); await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five Bomun/Expo layers and two stage viewpoints share the compiled WebGL scene; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_EAST_BANK_ONLY==='1'){
      const scenes=[
        ['솔거미술관 · 아평지 외관','solgeo-museum-exterior.glb'],
        ['황룡사 역사문화관','hwangnyong-history-center.glb'],
        ['첨성대 동쪽 야생화정원','east-historic-garden.glb'],
        ['월성 해자 방향 봄꽃밭','east-historic-garden.glb'],
        ['월성 석빙고 · 외부','wolseong-seokbinggo-exterior-city.glb'],
      ];
      await evalJs("document.querySelector('#boundary-toggle').click()");
      const boundary=()=>evalJs<string>("document.querySelector('#map').dataset.administrative");
      for(let i=0;i<110&&await boundary()!=='ready';i++)await nap(85);
      assert.equal(await boundary(),'ready');
      assert.equal(await evalJs<string>("document.querySelector('#map').dataset.administrativeUnits"),'22');
      for(const [name,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(asset==='east-historic-garden.glb'){
          const readBatches=()=>evalJs<number>("Number(document.querySelector('#map').dataset.flowerBatches||0)");
          for(let i=0;i<35&&await readBatches()===0;i++)await nap(100);
          assert.ok(await readBatches()>0,'close view renders the nearby genuine flower geometry');
          assert.ok(await evalJs<number>("Number(document.querySelector('#map').dataset.flowerSilhouettes||0)")>0,'same view keeps farther silhouettes');
        }
      }
      assert.equal(await boundary(),'ready');
      await evalJs("document.querySelector('#reset').click()");
      const details=()=>evalJs<number>("Number(document.querySelector('#map').dataset.flowerBatches||0)+Number(document.querySelector('#map').dataset.flowerSilhouettes||0)");
      for(let i=0;i<35&&await details()!==0;i++)await nap(100);
      assert.equal(await details(),0,'whole city does not draw offscreen plant instances');
      await evalJs("document.querySelector('#boundary-toggle').click()");
      assert.equal(await boundary(),'off');
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five eastern/Expo viewpoints, one WebGL canvas and the same administrative layer; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_ORIENTED_SITES_ONLY==='1'){
      const scenes=[
        ['송대말 · 구등대와 신등대','songdaemal-lighthouse-exterior.glb'],
        ['오류고아라해변 · 해송 두 숲','oryu-pine-strips-city.glb'],
        ['경주 최부자댁','gyochon-choi-exterior.glb'],
        ['경주 오릉 · 다섯 봉분','oreung-exterior.glb'],
        ['경주 오릉 · 송림 산책로','oreung-exterior.glb'],
      ];
      for(const [name,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(asset==='gyochon-choi-exterior.glb')
          assert.equal(await evalJs<string>("document.querySelector('#map').dataset.gyochonProxy"),'82');
      }
      const lod=()=>evalJs<string>("document.querySelector('#map').dataset.oreungPines");
      for(let i=0;i<35&&!Number((await lod())?.split('/')[0]);i++)await nap(100);
      assert.ok(Number((await lod()).split('/')[0])>0,'the pine trail brings some branches and needles into detail');
      await evalJs("document.querySelector('#reset').click()");
      for(let i=0;i<35&&await lod()!=='0/0';i++)await nap(100);
      assert.equal(await lod(),'0/0');
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five real coastal/heritage viewpoints, precise owner replacement, same city and stable pine detail; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_TERMINAL_WOODLAND_ONLY==='1'){
      const scenes=[
        ['황룡사지 · 현존 초석','hwangnyong-ruins-exterior.glb'],
        ['나정고운모래해변 · 모래와 잔풀 경계','najeong-sand-fringe-city.glb'],
        ['황성공원 · 오래된 솔숲','hwangseong-park-woodland.glb'],
        ['황성공원 · 숲길 갈림','hwangseong-park-woodland.glb'],
        ['경주고속버스터미널','gyeongju-bus-terminals-exterior.glb'],
        ['경주시외버스터미널','gyeongju-bus-terminals-exterior.glb'],
      ];
      for(const [name,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(asset==='gyeongju-bus-terminals-exterior.glb'){
          assert.equal(await evalJs<string>("document.querySelector('#map').dataset.busTerminalProxy"),'47');
          assert.equal(await evalJs<string>("document.querySelector('#map').dataset.gyochonProxy"),'82');
        }
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six heritage/coast/woodland/transit views; exact concurrent owner masks in one canvas; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_TERRACE_RIVER_ONLY==='1'){
      const scenes=[
        ['경주 통일전 · 본전 외관','tongiljeon-exterior.glb'],
        ['경주화백컨벤션센터','gyeongju-hico-exterior.glb'],
        ['감포공설시장 · 공개 외관','gampo-public-market-exterior-city.glb'],
        ['경주 서천 · 흥무공원 앞 둔치','seocheon-left-bank.glb'],
        ['경주 서천 · 가을 억새 둔치','seocheon-left-bank.glb'],
      ];
      for(const [name,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
      }
      const plants=()=>evalJs<string>("document.querySelector('#map').dataset.seocheonPlants");
      for(let i=0;i<40&&(!await plants()||await plants()==='0/0');i++)await nap(85);
      assert.ok((await plants())?.split('/').some(k=>Number(k)>0));
      await evalJs("document.querySelector('#reset').click()");
      for(let i=0;i<40&&await plants()!=='0/0';i++)await nap(85);
      assert.equal(await plants(),'0/0');
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five real terrace, venue, market and river views; one city with matched vegetation detail; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_WALL_PINE_ONLY==='1'){
      const scenes=[
        ['경주읍성 · 향일문과 동성벽','gyeongju-eupseong-exterior.glb'],
        ['경주시립도서관 본관','gyeongju-city-library-exterior.glb'],
        ['전촌솔밭해변 · 접지한 해송 두 숲','jeonchon-pine-grove-city.glb'],
        ['경주 서천 · 흥무공원 앞 둔치','seocheon-left-bank.glb'],
        ['경주 서천 · 가을 억새 둔치','seocheon-left-bank.glb'],
      ];
      for(const [name,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(asset==='gyeongju-eupseong-exterior.glb'){
          assert.deepEqual(await evalJs("(()=>{const m=document.querySelector('#map').dataset;return [m.gyochonProxy,m.busTerminalProxy,m.eupseongProxy]})()"),['82','47','22']);
        }
        if(asset==='jeonchon-pine-grove-city.glb')
          assert.equal(await evalJs<string>("document.querySelector('#map').dataset.jeonchonGrove"),'ready');
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five real linked river/gate/library/pine views and three owners in one canvas; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_FRONTAGES_AND_RIDGE_ONLY==='1'){
      const visits=[
        ['불국유치원','bulguk-kindergarten-exterior.glb','kindergarten'],
        ['우양미술관 · 보문 공개 정면','wooyang-museum-exterior.glb','wooyang'],
        ['토함산 수목경관숲 · 조항산 위쪽 식재대','toham-woody-slope.glb','ridge'],
        ['토함산 수목경관숲 · 관목과 어린 수관','toham-woody-slope.glb','leaves']
      ];
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot);
        await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='ridge'||id==='leaves'){
          let batchCount=0;
          for(let q=0;q<90&&batchCount<49;q++){
            const state=await evalJs<string>("document.querySelector('#map').dataset.tohamWoodyLayers");
            batchCount=(state??'').split('/').map(Number).reduce((a:number,b:number)=>a+b,0);
            if(batchCount<49)await nap(140);
          }
          assert.ok(batchCount>=49&&batchCount<=98,'49 rooted identities; a transitional pair may submit both representations');
        }
      }
      if(process.env.GYEONGJU_CHEONBUK_REFERENCE_ONLY==='1'){
        assert.equal(req.slice(first).includes('/cheonbuk-community-exterior-city.glb'),false);
        assert.equal(await evalJs("Array.from(document.querySelectorAll('button')).some(b=>b.textContent.includes('천북커뮤니티센터'))"),false);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: three sourced new exterior/forest frames plus close view in one canvas');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_DETAIL_AND_MARKINGS_ONLY==='1'){
      const visits=[
        ['근화여자중학교','geunhwa-middle-exterior.glb','campus'],
        ['불국사','bulguksa.glb','temple'],
        ['황남쫀드기 · 포석로 1078','hwangridan-streetfronts.glb','sign'],
        ['시외터미널 남쪽 · 강변로 횡단 도색','terminal-crossing-paint.glb','crossing'],
        ['강변로 · 노면 페인트 접지','terminal-crossing-paint.glb','close']
      ];
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='sign'){
          assert.equal(await evalJs<string>("document.querySelector('#map').dataset.jjondeugiSign"),'verified');
          assert.equal(req.slice(first).filter(x=>x==='/hwangnam-jjondeugi-sign.glb').length,1);
        }
        if(id==='crossing'){
          const host=await evalJs<string>("document.querySelector('#map').dataset.terminalCrossingHost");
          assert.ok(['city','network'].includes(host),host);
        }
        if(process.env.SHOT_DIR&&id!=='close'){
          await nap(650);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night24-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five detail viewpoints in one city, exact sign and road host states');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_GAMPO_AND_BUKCHEON_ONLY==='1'){
      const visits=[
        ['감포읍 · 감포읍행정복지센터','gampo-office.glb','office'],
        ['바라다 · 감포로 항구 앞 백색 외관','gampo-barada-frontage.glb','barada'],
        ['북천 알천북로 · 초여름 큰금계국 비탈','bukcheon-flower-verge.glb','verge'],
        ['북천 · 큰금계국 꽃잎 가까이','bukcheon-flower-verge.glb','petals']
      ];
      let previousCount=0;
      async function focusFlowerMore(min:number){
        for(let i=0;i<100;i++){
          const v=await evalJs<string>("document.querySelector('#map').dataset.bukcheonFlowers");
          const [near,far]=(v??'').split('/').map(Number);
          if(near>min&&near+far>=107&&near+far<=214)return near;
          await nap(140);
        }
        assert.fail('did not render same 107 flower batches');
      }
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='office')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.gampoOfficeProxy"),'10');
        if(id==='barada')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.gampoBaradaGround"),'ready');
        if(id==='verge')previousCount=await focusFlowerMore(0);
        if(id==='petals')await focusFlowerMore(previousCount);
        if(process.env.SHOT_DIR&&id!=='camp-corner'){
          await nap(650);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night23-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const n of ['gampo.glb','gampo-nature-coast.glb'])assert.ok(mountedBefore.includes(n),n);
      assert.deepEqual(graphicsErrors,[]);
      if(process.env.GYEONGJU_NAJEONG_CERTIFIED==='1'){
        assert.ok(mountedBefore.includes('najeong-camp-info-exterior-city.glb'));
        assert.ok(req.slice(first).includes('/najeong-camp-info-exterior-city.glb'));
        assert.equal(await evalJs<string>("document.querySelector('#map').dataset.najeongInfoGround"),'ready');
      }else{
        assert.equal(mountedBefore.includes('najeong-camp-info-exterior-city.glb'),false);
        assert.equal(req.slice(first).includes('/najeong-camp-info-exterior-city.glb'),false);
      }
      console.log(width+'px: four public Gampo and Bukcheon views, held reference does not register or download');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_ANGANG_AND_RIDGE_ONLY==='1'){
      const visits=[
        ['안강읍 · 북경주행정복지센터','angang-office.glb','angang'],
        ['양남면주민회관 · 공개 정면','yangnam-residents-hall-exterior-city.glb','hall'],
        ['양남면주민회관 · 현판과 세로 외장','yangnam-residents-hall-exterior-city.glb','hall-detail'],
        ['문화문구 · 대릉원 옆 골목','munhwa-stationery-frontage.glb','munhwa'],
        ['화랑의 언덕 · 단석산 남쪽 초지 수관','danseok-hill-wood-edge.glb','ridge'],
        ['화랑의 언덕 · 솔잎과 나무껍질','danseok-hill-wood-edge.glb','ridge-detail']
      ];
      const treeCounts=()=>evalJs<string>("document.querySelector('#map')?.dataset.danseokHillTrees");
      const treeWait=async (predicate:(value:number[])=>boolean)=>{
        for(let i=0;i<90;i++){
          const t=await treeCounts();
          if(t&&predicate(t.split('/').map(Number)))return t;
          await nap(130);
        }
        assert.fail('expected the 22 unchanged tree anchors, actual '+await treeCounts());
      };
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='ridge')await treeWait(([near,far])=>near===0&&far===22);
        if(id==='ridge-detail'){
          await treeWait(([near,far])=>near>0&&near+far===22);
          if(hasModel('gyeongju-forest.bin'))
            assert.equal(await evalJs<string>("document.querySelector('#map').dataset.danseokHillForest"),'ready');
        }
        if(process.env.SHOT_DIR&&!id.endsWith('-detail')){
          await nap(650);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night22-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      await click('단석산');
      assert.ok((await evalJs<string>("document.querySelector('#active').textContent")).startsWith('단석산'));
      assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six civic, storefront and woodland views; 22 stable roots and separate mountain summit');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_SOUTHWEST_MARKET_ONLY==='1'){
      const visits=[
        ['산내면 · 행정복지센터','sannae-office.glb','sannae'],
        ['외동공설시장 · 공개 장옥','oedong-market-exterior-city.glb','market'],
        ['외동공설시장 · 막지붕과 원형 덮개','oedong-market-exterior-city.glb','market-detail'],
        ['미실카페 · 사정로57번길 한옥','misil-cafe-frontage.glb','misil'],
        ['감포항 용오름광장 · 물결색 포장','gampo-yongoreum-plaza.glb','plaza'],
        ['용오름광장 · 바닷가 색 띠','gampo-yongoreum-plaza.glb','plaza-detail']
      ];
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='plaza')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.yongoreumGround"),'ready');
        if(process.env.SHOT_DIR&&!id.endsWith('-detail')){
          await nap(650);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night21-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six B21 views, each mesh downloaded once, same original city; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_WONSEONG_AND_CHEOKSA_ONLY==='1'){
      const visits=[
        ['외동 · 원성왕릉(괘릉)','wonseong-tomb.glb','wonseong'],
        ['송화도서관 · 충효동 공개 정면','songhwa-library-exterior-city.glb','songhwa'],
        ['송화도서관 · 충효동 곡면 외장','songhwa-library-exterior-city.glb','songhwa-curve'],
        ['료미 · 포석로 한옥 정면','ryomi-hanok-front.glb','ryomi'],
        ['척사마을 북쪽 · 노출 층리 암반','cheoksa-north-rock.glb','cheoksa'],
        ['척사마을 북쪽 · 암반 결','cheoksa-north-rock.glb','cheoksa-detail']
      ];
      for(const [spot,asset,id] of visits){
        assert.ok(mountedBefore.includes(asset));
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='wonseong'&&hasModel('gyeongju-forest.bin'))
          assert.equal(await evalJs<string>("document.querySelector('#map').dataset.wonseongMoundForest"),'ready');
        if(id==='cheoksa')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.cheoksaGround"),'ready');
        if(process.env.SHOT_DIR&&!id.endsWith('-detail')&&!id.endsWith('-curve')){
          await nap(660);
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night20-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.ok(mountedBefore.includes('city-detail.glb')&&mountedBefore.includes('gampo.glb'));
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six public viewpoints, once per GLB, same canvas and original city/Gampo; OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_STOREFRONT_AND_WATER_ONLY==='1'){
      const scenes=[
        ['양동마을 · 향단 바깥대문 외관','hyangdan-gate.glb','hyangdan'],
        ['황남샌드 · 포석로 정면','hwangnam-sand-storefront.glb','sand'],
        ['경주국민체육센터 · 공개 정면','gyeongju-sports-center-exterior-city.glb','sports'],
        ['경주국민체육센터 · 골판과 현판','gyeongju-sports-center-exterior-city.glb','metal'],
        ['보문호 북안 · 수면과 지형 접합','bomun-north-shore.glb','water'],
      ];
      assert.equal(req.slice(first).filter(path=>path.startsWith('/assets/viewer-three-core-')).length,1);
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='sports'&&hasModel('gyeongju-forest.bin'))assert.equal(await evalJs<string>("document.querySelector('#map').dataset.sportsRoofForest"),'ready');
        if(process.env.SHOT_DIR&&['sand','sports','water'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night19-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const [name,asset] of [['보문호 북쪽 · 호안 수관','bomun-north-verge.glb'],['보문호 물너울교','bomun-mulneoul.glb'],['보문호수상공연장 · 공개 전망','bomun-stage-exterior.glb']]){
        if(!hasModel(asset))continue;
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: five new shoreline, gate, storefront and sports views, earlier lake context and shared renderer verified');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_NORTH_AND_CAMPUS_ONLY==='1'){
      const scenes=[
        ['용장사곡 · 삼층석탑','yongjang-pagoda.glb','namsan'],
        ['황남빵 본점 · 태종로 정면','hwangnam-bread-main-exterior.glb','bread'],
        ['황남빵 본점 · 동·서 외피','hwangnam-bread-main-exterior.glb','sides'],
        ['동국대 WISE 100주년기념관 · 공개 정면','wise-centennial-exterior-city.glb','campus'],
        ['동국대 WISE 100주년기념관 · 석재와 유리 외피','wise-centennial-exterior-city.glb','stone'],
        ['보문호 북쪽 · 호안 수관','bomun-north-verge.glb','lakeside'],
        ['보문호 북쪽 · 산책로 옆 잔풀','bomun-north-verge.glb','verge'],
      ];
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='bread')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.hwangnamBreadProxy"),'20');
        if(id==='lakeside'&&hasModel('gyeongju-forest.bin'))assert.equal(await evalJs<string>("document.querySelector('#map').dataset.bomunNorthForest"),'ready');
        if(process.env.SHOT_DIR&&['bread','campus'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night18-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const [name,asset] of [['보문호 서쪽 · 호반길','bomun-woodland.glb'],['경주시평생학습가족관 · 북성로 본관','gyeongju-lifelong-family-exterior-city.glb']]){
        if(!hasModel(asset))continue;
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: seven Namsan, bakery, campus and Bomun views, prior detailed views remain');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_OUTER_HARBOR_ONLY==='1'){
      const scenes=[
        ['천군동 · 동·서 삼층석탑','cheongun-pagodas.glb','pagodas'],
        ['경주 성동시장 · 서편 아치','seongdong-market-entrance.glb','market'],
        ['경주 버드파크 · 공개 외관','gyeongju-birdpark-exterior-city.glb','birdpark'],
        ['경주 버드파크 · 흰 깃펜 조형','gyeongju-birdpark-exterior-city.glb','quill'],
        ['전촌항 바깥 · 노출 암반','jeonchon-outer-rock-exposure.glb','rock'],
        ['전촌항 바깥 · 암반 결 가까이','jeonchon-outer-rock-exposure.glb','seams'],
      ];
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(process.env.SHOT_DIR&&['pagodas','market','birdpark'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night17-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const [name,asset] of [['경주동궁원 · 식물원 외관','bomun-donggungwon-exterior.glb'],['전촌 용굴 해안','gampo-yonggul-exterior-city.glb'],['전촌솔밭해변 · 접지한 해송 두 숲','jeonchon-pine-grove-city.glb']]){
        if(!hasModel(asset))continue;
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six Cheongun, Market, Bird Park and coastal-rock views, greenhouse and existing Gampo detail retained');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_JINRI_AND_STONE_ONLY==='1'){
      const scenes=[
        ['하서 진리해변 · 모래와 몽돌 띠','haseo-jinri-shingle.glb','sand'],
        ['하서 진리해변 · 마른 몽돌 가까이','haseo-jinri-shingle.glb','pebbles'],
        ['경주시평생학습가족관 · 북성로 본관','gyeongju-lifelong-family-exterior-city.glb','civic'],
        ['경주시평생학습가족관 · 차양과 현판','gyeongju-lifelong-family-exterior-city.glb','lettering'],
        ['장항리사지 · 서 오층석탑','janghang-west-pagoda.glb','pagoda'],
        ['김유신묘 · 외부 봉분과 호석','kim-yusin-tomb-exterior.glb','yusin'],
      ];
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='civic')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.lifelongProxy"),'22');
        if(process.env.SHOT_DIR&&['civic','pagoda','yusin'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night16-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const [name,asset] of [['경주향교 대성전 · 정면','hyanggyo-daeseongjeon-exterior.glb'],['관성솔밭해변 · 해송과 모래 경계','gwanseong-pine-edge.glb']]){
        if(!hasModel(asset))continue;
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six Jinri, mound, pagoda and Family Center views, original coastal and historic visits remain');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_RETAINED_FRONTAGES_ONLY==='1'){
      const scenes=[
        ['경주향교 대성전 · 정면','hyanggyo-daeseongjeon-exterior.glb','school'],
        ['경주향교 대성전 · 맞배지붕','hyanggyo-daeseongjeon-exterior.glb','gable'],
        ['관성솔밭해변 · 해송과 모래 경계','gwanseong-pine-edge.glb','shore'],
        ['관성솔밭해변 · 해송 숲 가장자리','gwanseong-pine-edge.glb','forest'],
        ['옥산서원 · 역락문','gyeongju-oksan-seowon-exterior.glb','gate'],
        ['옥산서원 · 무변루','gyeongju-oksan-seowon-exterior.glb','pavilion'],
        ['황남동행정복지센터 · 공개 정면','hwangnam-civic-exterior-city.glb','civic'],
        ['황남동행정복지센터 · 지붕과 앞뜰','hwangnam-civic-exterior-city.glb','civic-roof'],
      ];
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='school')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.hyanggyoProxy"),'16');
        if(id==='forest'&&hasModel('gyeongju-forest.bin'))assert.equal(await evalJs<string>("document.querySelector('#map').dataset.gwanseongForest"),'ready');
        if(process.env.SHOT_DIR&&['school','civic','forest'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night15-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const [name,asset,owner,count] of [['서라벌문화회관 · 금성로 외관','sorabol-cultural-hall-exterior.glb','sorabolProxy','22'],['경주읍성 · 향일문과 동성벽','gyeongju-eupseong-exterior.glb','eupseongProxy','22']]){
        if(!hasModel(asset))continue;
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('#map').dataset["+JSON.stringify(owner)+"]"),count);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: eight new public exteriors and Gwanseong views share one scene, preceding city masks retained');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_SOUTH_CIVIC_ONLY==='1'){
      const scenes=[
        ['봉길대왕암해변 · 육지 쪽 모래','bonggil-landward-sandscape.glb','sand'],
        ['봉길대왕암해변 · 모래와 잔풀','bonggil-landward-sandscape.glb','herbs'],
        ['경주 오릉 · 숭덕전 본전','gyeongju-sungdeokjeon-exterior.glb','hall'],
        ['신라역사과학관 · 공개 정면','silla-science-museum-exterior-city.glb','science'],
        ['신라역사과학관 · 석조 아치','silla-science-museum-exterior-city.glb','arch'],
        ['서라벌문화회관 · 금성로 외관','sorabol-cultural-hall-exterior.glb','culture'],
      ];
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='culture')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.sorabolProxy"),'22');
        if(process.env.SHOT_DIR&&['sand','science','culture'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night14-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const [name,asset] of [['경주 오릉 · 다섯 봉분','oreung-exterior.glb'],['이견대 · 대왕암 조망','igyeondae-pavilion-exterior-city.glb']]){
        if(!hasModel(asset))continue;
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six new civic/coastal views, shared city mask and original Oreung/Iggyeondae preserved');
      continue;
    }
    if(process.env.GYEONGJU_QUIET_VIEW_ONLY==='1'){
      assert.equal(await evalJs<string>("document.querySelector('#quiet-view')?.getAttribute('aria-pressed')"),'false','quiet view initially off');
      const before=await evalJs<number>("document.querySelector('#map').clientWidth*document.querySelector('#map').clientHeight");
      await evalJs("document.querySelector('#quiet-view').click()");
      assert.deepEqual(await evalJs("[document.querySelector('#quiet-view').getAttribute('aria-pressed'), getComputedStyle(document.querySelector('#panel')).display, document.querySelector('canvas')===window.originalCanvas]"),['true','none',true]);
      assert.ok(await evalJs<number>("document.querySelector('#map').clientWidth*document.querySelector('#map').clientHeight")>before);
      await evalJs("document.querySelector('#scene').focus();document.querySelector('#scene').dispatchEvent(new KeyboardEvent('keydown',{key:'i',bubbles:true,cancelable:true}))");
      assert.deepEqual(await evalJs("[document.querySelector('#quiet-view').getAttribute('aria-pressed'),document.activeElement.id,document.querySelector('canvas')===window.originalCanvas]"),['false','scene',true]);
      await evalJs("(()=>{const d=document.querySelector('#street-date');d.dispatchEvent(new KeyboardEvent('keydown',{key:'i',bubbles:true,cancelable:true}));})()");
      assert.equal(await evalJs<string>("document.querySelector('#quiet-view').getAttribute('aria-pressed')"),'false');
      assert.deepEqual(graphicsErrors,[]);
      await call('Page.navigate',{url:'http://127.0.0.1:'+port+'/?date=2026-11-26&light=day&quiet=1'});
      let quietLoaded=false;
      for(let k=0;k<120&&!quietLoaded;k++){
        quietLoaded=await evalJs("document.querySelector('#status')?.textContent==='경주시 전역 · 한 장면'&&document.querySelector('#quiet-view')?.getAttribute('aria-pressed')==='true'");
        if(!quietLoaded)await nap(120);
      }
      assert.ok(quietLoaded,'direct quiet link opens an actually ready canvas without the side panel');
      assert.equal(await evalJs("getComputedStyle(document.querySelector('#panel')).display"),'none');
      assert.equal(await evalJs("(window.directCanvas=document.querySelector('#scene'),document.querySelector('#quiet-view').click(),document.querySelector('#scene')===window.directCanvas)"),true);
      assert.equal(await evalJs<string>("document.querySelector('#quiet-view').getAttribute('aria-pressed')"),'false');
      console.log(width+'px: direct quiet link and keyboard-safe return keep the original canvas');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_ROYAL_RIVER_ONLY==='1'){
      const scenes=[
        ['경주 태종무열왕릉 · 봉분','muyeol-royal-tomb-exterior.glb','mound'],
        ['태종무열왕릉비 · 비각 외관','muyeol-royal-tomb-exterior.glb','stele'],
        ['보문호 서쪽 · 호반길','bomun-woodland.glb','path'],
        ['보문호 서쪽 · 호반 숲','bomun-woodland.glb','woods'],
        ['황룡원 · 중도타워','gyeongju-jungdo-tower-exterior.glb','tower'],
        ['금장대 · 형산강 방향 조망','geumjangdae-pavilion-exterior-city.glb','vista'],
        ['금장대 · 복원 누각 외관','geumjangdae-pavilion-exterior-city.glb','pavilion'],
      ];
      for(const [name,asset,id] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
        if(id==='woods'&&hasModel('gyeongju-forest.bin'))assert.equal(await evalJs<string>("document.querySelector('#map').dataset.bomunLakesideForest"),'ready');
        if(id==='vista')assert.equal(await evalJs<string>("document.querySelector('#map').dataset.cameraNearMetres"),'0.22');
        if(id==='pavilion')assert.ok(Number(await evalJs<string>("document.querySelector('#map').dataset.cameraNearMetres"))>.22);
        if(process.env.SHOT_DIR&&['tower','vista','woods'].includes(id)){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-night13-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: seven royal tomb, trail, tower and pavilion views; four once-only GLBs and vista near plane reset OK');
      continue;
    }
    if(process.env.GYEONGJU_NIGHT_PAGODA_VISTA_ONLY==='1'){
      const scenes=[
        ['경주 나원리 오층석탑','nawon-five-story-pagoda.glb'],
        ["경주우체국 · 황오동 청사",'gyeongju-post-office-exterior.glb'],
        ['경주 배동 삼릉 · 외부 봉분','samneung-exterior.glb'],
        ['경주 배동 삼릉 · 솔숲','samneung-exterior.glb'],
        ['이견대 · 이견정 외관','igyeondae-pavilion-exterior-city.glb'],
        ['이견대 · 대왕암 조망','igyeondae-pavilion-exterior-city.glb'],
      ];
      for(const [name,asset] of scenes){
        assert.ok(mountedBefore.includes(asset),asset);
        await click(name);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
      }
      assert.equal(await evalJs<string>("document.querySelector('#map').dataset.cameraNearMetres"),'0.22');
      await click("경주우체국 · 황오동 청사");await waitForDetail('gyeongju-post-office-exterior.glb');
      assert.ok(Number(await evalJs<string>("document.querySelector('#map').dataset.cameraNearMetres"))>.22);
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: six real temple, public building, forest and ocean views; colonnade near plane and reset OK');
      continue;
    }
    if(process.env.GYEONGJU_EXPRESS_ONLY==='1'){
      const views=[
        ['경주 요금소','gyeongju-toll.glb','toll'],
        ['서경주 요금소','gyeongju-seo-toll.glb','seo'],
        ['동경주 요금소','gyeongju-dong-toll.glb','dong'],
        ['남경주 요금소','gyeongju-nam-toll.glb','nam'],
        ['경주 나들목 · 경부고속도로','gyeongju-expressways.glb','one'],
        ['동경주 나들목 · 동해고속도로','gyeongju-expressways.glb','sixty-five'],
        ['경주 북부 · 대구포항고속도로','gyeongju-expressways.glb','twenty'],
      ];
      for(const [spot,asset,id] of views){
        await click(spot);await waitForDetail(asset);
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        if(process.env.SHOT_DIR){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-express-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      for(const asset of new Set(views.map(v=>v[1])))assert.equal(req.slice(first).filter(x=>x==='/'+asset).length,1);
      assert.deepEqual(graphicsErrors,[]);
      console.log(width+'px: 4 toll plazas and all 3 expressway routes in one persistent WebGL world; GLBs single-loaded; OK');
      continue;
    }
    for(const [spot,file] of [['황리단길','district'],['경주 요금소','toll']]){
      const result=await evalJs<{active:string;selected:string|null}>(`(()=>{const b=[...document.querySelectorAll('#places button')].find(b=>b.textContent===${JSON.stringify(spot)});b?.click();return {active:document.querySelector('#active').textContent,selected:b?.getAttribute('aria-current')};})()`);
      assert.equal(result.selected,'true');
      assert.ok(result.active.startsWith(spot));
      if(spot==='황리단길'&&hasModel('city-detail.glb'))await waitForDetail('city-detail.glb');
      await nap(250);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:86});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-'+file+'.jpg'),Buffer.from(shot.data,'base64'));
      }
    }
    await evalJs("document.querySelector('#reset').click()");
    const pressBoundary=()=>evalJs("document.querySelector('#boundary-toggle').click()");
    const boundaryState=()=>evalJs<string>("document.querySelector('#map').dataset.administrative");
    assert.equal(await boundaryState(),'off');
    assert.equal(await evalJs<string>("document.querySelector('#boundary-toggle').getAttribute('aria-pressed')"),'false');
    await pressBoundary();
    for(let i=0;i<110&&await boundaryState()!=='ready';i++)await nap(85);
    assert.equal(await boundaryState(),'ready');
    assert.equal(await evalJs<string>("document.querySelector('#map').dataset.administrativeUnits"),'22');
    assert.equal(await evalJs<string>("document.querySelector('#map').dataset.administrativeRings"),'2');
    assert.equal(await evalJs<string>("document.querySelector('#boundary-toggle').getAttribute('aria-pressed')"),'true');
    await nap(320);
    if(process.env.SHOT_DIR){
      const image=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
      writeFileSync(resolve(process.env.SHOT_DIR,width+'-admin-boundaries.jpg'),Buffer.from(image.data,'base64'));
    }
    await pressBoundary();
    assert.equal(await boundaryState(),'off');
    assert.equal(await evalJs("document.querySelector('#boundary-legend').hidden"),true);
    if(hasModel('gampo-nature-coast.glb')){
      for(const [spot,id] of [['오류고아라해변','oryu'],['전촌솔밭해변','jeonchon'],['나정고운모래해변','najeong'],['전촌 용굴 해안','yonggul'],['송대말 갯바위','songdaemal']]){
        await click(spot);await waitForDetail('gampo-nature-coast.glb');
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        await nap(180);
        if(process.env.SHOT_DIR){
          const image=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-gampo-'+id+'.jpg'),Buffer.from(image.data,'base64'));
        }
      }
      assert.equal(req.slice(first).filter(x=>x==='/gampo-nature-coast.glb').length,1);
    }
    if(hasModel('bulguksa.glb')){
      for(const [spot,file] of [['불국사','bulguksa-overview'],['불국사 · 전면 석축과 석계','bulguksa-gates'],
        ['불국사 · 대웅전과 두 석탑','bulguksa-court'],['불국사 · 무설전과 상단 전각','bulguksa-upper']]){
        await click(spot);await waitForDetail('bulguksa.glb');
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),spot);
        assert.equal(await evalJs("document.querySelector('canvas')===window.originalCanvas"),true);
        await nap(260);
        if(process.env.SHOT_DIR){
          const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:88});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-'+file+'.jpg'),Buffer.from(shot.data,'base64'));
        }
      }
      assert.equal(req.slice(first).filter(x=>x==='/bulguksa.glb').length,1);
    }
    if(process.env.GYEONGJU_NATURE_ONLY==='1'){
      assert.deepEqual(graphicsErrors,[],'boundary/coast/temple WebGL programs');
      console.log(width+'px: boundary on/off, five Gampo views, four Bulguksa views, one loaded asset per scene; OK');
      continue;
    }
    if(hasModel('city-detail.glb')){
      await click('성동시장·황오동');await waitForDetail('city-detail.glb');
      assert.equal(req.slice(first).filter(x=>x==='/city-detail.glb').length,1);
    }
    if(hasModel('gampo.glb')){
      assert.match(await evalJs<string>("document.querySelector('#map').dataset.worldFailures"),/gampo[.]glb/);
      assert.deepEqual(await modelList(),mountedBefore,'a failed layer cannot remove another layer');
      await click('감포항');await waitForDetail('gampo.glb');
      assert.equal(req.slice(first).filter(x=>x==='/gampo.glb').length,2);
      if(process.env.SHOT_DIR){
        await nap(220);
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-gampo-waves.jpg'),Buffer.from(shot.data,'base64'));
      }
    }
    if(hasModel('education-exteriors.glb')){
      await click('황성초등학교');await waitForDetail('education-exteriors.glb');
      if(!hasModel('geunhwa-middle-exterior.glb')){
        await click('근화여자중학교');await waitForDetail('education-exteriors.glb');
      }
      assert.equal(req.slice(first).filter(x=>x==='/education-exteriors.glb').length,1);
    }
    if(hasModel('geunhwa-middle-exterior.glb')){
      const facade='geunhwa-middle-exterior.glb';
      assert.equal(req.slice(first).filter(x=>x==='/'+facade).length,1);
      await click('근화여자중학교');await waitForDetail(facade);
      assert.match(await evalJs<string>("document.querySelector('#status').textContent"),/실사진|공개 사진/);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-geunhwa-middle-exterior.jpg'),Buffer.from(shot.data,'base64'));
      }
      await click('황성초등학교');
      await click('근화여자중학교');await waitForDetail(facade);
      assert.equal(req.slice(first).filter(x=>x==='/'+facade).length,1);
    }
    if(hasModel('gampo-corridor.glb')){
      await click('경주 도심–감포항 연결축');await waitForDetail('gampo-corridor.glb');
      assert.match(await evalJs<string>("document.querySelector('#status').textContent"),/통행 안내 아님/);
      assert.equal(req.slice(first).filter(x=>x==='/gampo-corridor.glb').length,1);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:86});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-corridor.jpg'),Buffer.from(shot.data,'base64'));
      }
    }
    if(hasModel('hwangnamgwan.glb')){
      await click('황남관 · 포석로 정면');await waitForDetail('hwangnamgwan.glb');
      assert.match(await evalJs<string>("document.querySelector('#status').textContent"),/실사진으로 재구성/);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-hwangnamgwan.jpg'),Buffer.from(shot.data,'base64'));
      }
      await click('황리단길');
      await click('황남관 · 포석로 정면');await waitForDetail('hwangnamgwan.glb');
      assert.equal(req.slice(first).filter(x=>x==='/hwangnamgwan.glb').length,1);
    }
    for(const [name,file,note] of [
      ['황리단길 생활문화센터','hwangridan-center.glb','경사로'],
      ['첨성대','cheomseongdae.glb','국가유산'],
      ['월정교','woljeonggyo.glb','복원 자료'],
    ]){
      if(!hasModel(file))continue;
      await click(name);await waitForDetail(file);
      assert.ok((await evalJs<string>("document.querySelector('#status').textContent")).includes(note));
      assert.equal(req.slice(first).filter(x=>x==='/'+file).length,1);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-'+file.replace('.glb','.jpg')),Buffer.from(shot.data,'base64'));
      }
    }
    if(hasModel('hwangridan-streetfronts.glb')){
      const shops=['황남쫀드기 · 포석로 1078','경주 황금십원빵 · 포석로 1083','가배향주 · 포석로 1063','올리브 · 사정로57번길 7-6','노워즈 · 태종로 744','황남주택 · 포석로1050번길 45-8','황남 두꺼비식당 · 포석로1050번길 16','프리미엄댄스학원 · 중앙로29번길 4'];
      for(const [i,name] of shops.entries()){
        await click(name);await waitForDetail(name.startsWith('프리미엄댄스학원')&&hasModel('premium-dance-building.glb')
          ?'premium-dance-building.glb':name.includes('황금십원빵')&&hasModel('gyeongju-sipwonppang-frontage.glb')
            ?'gyeongju-sipwonppang-frontage.glb':'hwangridan-streetfronts.glb');
        assert.equal(await evalJs<string>("document.querySelector('#active').textContent"),name);
        if(process.env.SHOT_DIR){
          const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
          writeFileSync(resolve(process.env.SHOT_DIR,width+'-store-'+i+'.jpg'),Buffer.from(shot.data,'base64'));
        }
      }
      assert.equal(req.slice(first).filter(x=>x==='/hwangridan-streetfronts.glb').length,1);
      await click('황남 두꺼비식당 · 포석로1050번길 16');
      assert.equal(await evalJs<string>("document.querySelector('#scene').dataset.light"),'day');
      assert.match(await evalJs<string>("document.querySelector('#scene').dataset.skyPreset"),/^clear-/);
      assert.equal(await evalJs("document.querySelector('.natural-preview').hasAttribute('open')"),false);
      await evalJs("document.querySelector('#street-light').click()");
      assert.equal(await evalJs<string>("document.querySelector('#scene').dataset.light"),'night');
      assert.equal(await evalJs<string>("document.querySelector('#street-light').getAttribute('aria-pressed')"),'true');
      assert.match(await evalJs<string>("document.querySelector('#street-light-status').textContent"),/22:00 KST/);
      for(let i=0;i<70&&!req.slice(first).includes('/sky/hwangridan-night.jpg');i++)await nap(100);
      assert.ok(req.slice(first).includes('/sky/hwangridan-day.jpg'));
      assert.ok(req.slice(first).includes('/sky/hwangridan-night.jpg'));
      await nap(400);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-hwangridan-night.jpg'),Buffer.from(shot.data,'base64'));
      }
      assert.equal(await evalJs("document.querySelector('#street-look-up').hidden"),false);
      await evalJs("document.querySelector('#street-look-up').click()");
      await nap(130);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-gyeongju-sky.jpg'),Buffer.from(shot.data,'base64'));
      }
      await evalJs("document.querySelector('#street-light').click()");
      assert.equal(await evalJs<string>("document.querySelector('#scene').dataset.light"),'day');
      assert.equal(await evalJs("document.querySelector('#street-look-up').hidden"),true);
      await evalJs("document.querySelector('#street-magic').click()");
      assert.match(await evalJs<string>("document.querySelector('#scene').dataset.skyPreset"),/^golden-/);
      const current=await evalJs<string>("document.querySelector('#scene').dataset.skyPreset");
      await evalJs("document.querySelector('#street-date').value='2026-11-27'; document.querySelector('#street-date').dispatchEvent(new Event('change'))");
      const tomorrow=await evalJs<string>("document.querySelector('#scene').dataset.skyPreset");
      assert.match(tomorrow,/^golden-/); assert.notEqual(tomorrow,current);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-magic-hour.jpg'),Buffer.from(shot.data,'base64'));
      }
    }
    if(hasModel('road-streetscape.glb')){
      await click('포석로·첨성로 교차로');await waitForDetail('road-streetscape.glb');
      assert.equal(req.slice(first).filter(x=>x==='/road-streetscape.glb').length,1);
      assert.match(await evalJs<string>("document.querySelector('#status').textContent"),/도로명판·신호등/);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-poseok-junction.jpg'),Buffer.from(shot.data,'base64'));
      }
      await click('포석로1050번길 · 포장 골목');await waitForDetail('road-streetscape.glb');
      assert.equal(req.slice(first).filter(x=>x==='/road-streetscape.glb').length,1);
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:89});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-poseok-paving.jpg'),Buffer.from(shot.data,'base64'));
      }
    }
    if(hasModel('gyeongju-world-park.glb')&&hasModel('draken-mugunghwaho.glb')){
      assert.ok(mountedBefore.includes('gyeongju-world-park.glb'));
      assert.equal(req.slice(first).filter(x=>x==='/draken-mugunghwaho.glb'||x==='/draken-track.json').length,0);
      await click('경주월드 정문');await waitForDetail('gyeongju-world-park.glb');
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-gyeongju-world-gate.jpg'),Buffer.from(shot.data,'base64'));
      }
      await click(hasModel('ktx-sancheon-power.glb')&&hasModel('ktx-sancheon-coach.glb')?'드라켄 · 가상 탑승':'드라켄 · 무궁화호');
      const panelState=(key:string)=>evalJs<string>("document.querySelector('#draken-ride').dataset."+key);
      const action=(a:string)=>evalJs("document.querySelector('#draken-ride [data-action="+a+"]').click()");
      const until=async(phase:string,tries=100)=>{
        for(let i=0;i<tries;i++){if(await panelState('phase')===phase)return;await nap(150);}
        assert.fail('Draken phase not reached: '+phase);
      };
      await until('docked');
      const withKtx=hasModel('ktx-sancheon-power.glb')&&hasModel('ktx-sancheon-coach.glb');
      const stockRequests=()=>req.slice(first).filter(x=>x==='/ktx-sancheon-power.glb'||x==='/ktx-sancheon-coach.glb');
      const choose=(id:string)=>evalJs(`(()=>{const s=document.querySelector('[data-draken-stock]');s.value=${JSON.stringify(id)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);
      const chooserDisabled=()=>evalJs("document.querySelector('[data-draken-stock]').disabled");
      if(withKtx){
        assert.equal(stockRequests().length,0);
        await choose('ktx-sancheon');await until('docked');assert.equal(await panelState('stock'),'ktx-sancheon');
        await choose('mugunghwa');await until('docked');assert.equal(await panelState('stock'),'mugunghwa');
      }
      await action(width<500?'release':'board');await until('countdown');
      assert.equal(await panelState('view'),width<500?'chase':'cab');
      await until('running');
      if(withKtx)assert.equal(await chooserDisabled(),true);
      await action('chase');
      assert.equal(await panelState('view'),'chase');
      if(process.env.SHOT_DIR){
        const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(resolve(process.env.SHOT_DIR,width+'-draken-train.jpg'),Buffer.from(shot.data,'base64'));
      }
      await action('cab');assert.equal(await panelState('view'),'cab');
      await action('leave');assert.equal(await panelState('view'),'map');
      if(width>500&&process.env.FULL_RIDE==='1'){
        await until('arrived',900);
        if(withKtx){
          await choose('ktx-sancheon');await until('docked');
          assert.equal(await panelState('stock'),'ktx-sancheon');
          await action('release');await until('running');
          if(process.env.SHOT_DIR){
            const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:90});
            writeFileSync(resolve(process.env.SHOT_DIR,width+'-ktx-draken-chase.jpg'),Buffer.from(shot.data,'base64'));
          }
          await until('arrived',900);
          assert.equal(await chooserDisabled(),false);
        }
        await action('board');await until('countdown');
      }
      if(withKtx)assert.deepEqual(stockRequests().sort(),['/ktx-sancheon-coach.glb','/ktx-sancheon-power.glb']);
      assert.equal(req.slice(first).filter(x=>x==='/draken-mugunghwaho.glb').length,1);
      assert.equal(req.slice(first).filter(x=>x==='/draken-track.json').length,1);
      assert.equal(req.slice(first).filter(x=>x==='/gyeongju-world-park.glb').length,1);
    }
    assert.equal(await evalJs("document.querySelectorAll('canvas').length"),1);
    await evalJs("document.querySelector('#reset').click()");
    assert.equal(await evalJs("document.querySelector('#active').hidden"),true);
    await waitForDetail('regional');
    const after=await modelList();
    assert.deepEqual(after.filter((x:string)=>x!=='gampo.glb'),mountedBefore);
    if(hasModel('gampo.glb'))assert.ok(after.includes('gampo.glb'));
    assert.equal(await evalJs("window.originalCanvas===document.querySelector('canvas')"),true);
    assert.deepEqual(graphicsErrors,[],'no shader compilation errors');
    console.log(width+'px: one canvas, passive world assembly, persistent detail layers and Access retry; OK');
  }
}finally{
  const stopped=new Promise(r=>p.once('exit',r));
  ws?.close();
  p.kill('SIGTERM');
  server.close();
  server.closeAllConnections?.();
  p.stderr.destroy();
  await Promise.race([stopped,nap(650)]);
  if(p.exitCode===null&&p.signalCode===null)p.kill('SIGKILL');
  p.unref();
  rmSync(dir,{force:true,recursive:true,maxRetries:3});
}

