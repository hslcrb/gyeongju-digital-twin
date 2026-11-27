import assert from 'node:assert/strict';
import {test} from 'node:test';
import {ARCHIVE, RELEASE_API, RELEASE_INTERVAL, STATUS_MESSAGE, fetchRelease, releaseLinks, selectRelease, shouldCheck} from '../tools/chrome-observer/release-check.js';

function release(version, props = {}) {
  const links = releaseLinks(version, '1.0.0');
  return {tag_name:'chrome-observer-v'+version, draft:false, prerelease:false,
    assets:[{name:ARCHIVE, browser_download_url:links.zip, size:1000},
      {name:ARCHIVE+'.sha256', browser_download_url:links.sha256, size:99}], ...props};
}
function response(payload, url = RELEASE_API) {
  const r = new Response(JSON.stringify(payload));
  Object.defineProperty(r, 'url', {value:url});
  return r;
}

test('only complete, newer stable observer tags with both exact official asset links surface', () => {
  const wrong = release('5.0.0');
  wrong.assets[0].browser_download_url = 'https://example.org/'+ARCHIVE;
  const duplicate = release('4.0.0');
  duplicate.assets.push(duplicate.assets[1]);
  const incomplete = release('3.1.0');
  incomplete.assets.pop();
  assert.deepEqual(selectRelease([wrong, duplicate, incomplete, release('3.0.0',{draft:true}),
     release('2.0.0',{prerelease:true}), release('1.3.10'), release('1.3.9'), release('1.3.0'),
     {...release('3.0.0'), tag_name:'v3.0.0'}], '1.3.0'),
     releaseLinks('1.3.10','1.3.0'));
  assert.equal(selectRelease([release('1.2.0'),release('1.3.0')], '1.3.0'),null);
  assert.equal(releaseLinks('1.03.1','1.3.0'),null);
  assert.equal(releaseLinks('65536.0.0','1.3.0'),null);
});
test('fixed anonymous CORS check never follows a redirect or downloads anything', async () => {
  const calls = [];
  const r = await fetchRelease('1.3.0',async (url, opts) => {
    calls.push(url);
    assert.equal(opts.credentials,'omit');
    assert.equal(opts.mode,'cors');
    assert.equal(opts.redirect,'error');
    assert.equal(opts.referrerPolicy,'no-referrer');
    assert.equal(opts.method,'GET');
    assert.equal(opts.headers,undefined);
    return response([release('1.4.0')]);
  });
  assert.deepEqual(calls,[RELEASE_API]);
  assert.equal(r.version,'1.4.0');
  await assert.rejects(fetchRelease('1.3.0',async()=>response([],'https://else.invalid')));
  await assert.rejects(fetchRelease('1.3.0',async()=>response('x'.repeat(4*1024*1024))));
  assert.equal(shouldCheck(100,100+RELEASE_INTERVAL-1),false);
  assert.equal(shouldCheck(100,100+RELEASE_INTERVAL),true);
});

test('hourly alarm repairs on worker restart and persists failed/successful attempt throttles', async () => {
  const event = () => ({addListener(fn) {this.fn=fn;}});
  const installed=event(), startup=event(), alarm=event(), message=event();
  const calls=[], badges=[];
  const original={chrome:globalThis.chrome,caches:globalThis.caches,fetch:globalThis.fetch,now:Date.now};
  let clock=100_000_000, configured, raw, fail=false;
  const popup='chrome-extension://observatory/popup.html';
  const flush=async()=>{for(let i=0;i<14;i++) await new Promise(resolve=>setImmediate(resolve));};
  globalThis.chrome={
    runtime:{id:'observatory',getManifest:()=>({version:'1.3.0'}),getURL:()=>popup,
      onInstalled:installed,onStartup:startup,onMessage:message},
    alarms:{onAlarm:alarm,async get(){return configured;},async create(name,args){configured={name,...args};}},
    action:{async setBadgeText({text}){badges.push(text);}},
  };
  globalThis.caches={async open(){return {
    async match(key){assert.equal(key,RELEASE_API);return raw?new Response(raw):undefined;},
    async put(key,value){assert.equal(key,RELEASE_API);raw=await value.text();},
  };}};
  Date.now=()=>clock;
  globalThis.fetch=async url=>{
    calls.push(url);
    if(fail)throw new Error('rate limit');
    return response([release('1.4.0')]);
  };
  try {
    await import('../tools/chrome-observer/release-worker.js?first');
    await flush();
    assert.equal(configured.periodInMinutes,60);
    assert.deepEqual(calls,[]);
    installed.fn();startup.fn();alarm.fn(configured);
    await flush();
    assert.deepEqual(calls,[RELEASE_API]);
    assert.equal(badges.at(-1),'NEW');
    assert.equal(message.fn({type:STATUS_MESSAGE},{id:'observatory',url:'https://else.invalid'},()=>assert.fail()),false);
    const status=await new Promise(resolve=>message.fn({type:STATUS_MESSAGE},{id:'observatory',url:popup},resolve));
    assert.equal(status.version,'1.4.0');
    assert.deepEqual(calls,[RELEASE_API]);

    clock+=RELEASE_INTERVAL-5000;fail=true;alarm.fn(configured);await flush();
    assert.deepEqual(calls,[RELEASE_API,RELEASE_API]);
    assert.equal(badges.at(-1),'NEW');

    configured=undefined; // alarm lost during restart; state survives
    await import('../tools/chrome-observer/release-worker.js?restarted');await flush();
    assert.equal(configured.periodInMinutes,60);
    startup.fn();alarm.fn(configured);await flush();
    assert.deepEqual(calls,[RELEASE_API,RELEASE_API]);
    clock+=RELEASE_INTERVAL;fail=false;alarm.fn(configured);await flush();
    assert.deepEqual(calls,[RELEASE_API,RELEASE_API,RELEASE_API]);
  } finally {
    Object.assign(globalThis,{chrome:original.chrome,caches:original.caches,fetch:original.fetch});
    Date.now=original.now;
  }
});
