import assert from 'node:assert/strict';
import test from 'node:test';
import {captureViewer, screenshotName} from '../tools/chrome-observer/capture.js';

const url = 'https://twin.gyeongju.rhee.life/?token=not-to-share';
function fixture(change = 'none') {
  const listeners = {activated: new Set(), updated: new Set()};
  const event = name => ({
    addListener: fn => listeners[name].add(fn),
    removeListener: fn => listeners[name].delete(fn),
  });
  let calls = 0;
  const api = {
    onActivated:event('activated'),
    onUpdated:event('updated'),
    query:async params => {
      assert.deepEqual(params, {active:true,windowId:7});
      return [{id:change==='wrong-tab'?5:4,url: change==='wrong-origin'?'https://elsewhere.test/':url}];
    },
    captureVisibleTab:async (windowId, options) => {
      calls++;
      assert.equal(windowId,7);
      assert.deepEqual(options,{format:'png'});
      if(change==='swapped') for(const fn of listeners.activated)fn({windowId:7,tabId:5});
      if(change==='navigated') for(const fn of listeners.updated)fn(4,{url:'https://twin.gyeongju.rhee.life/?place=station'});
      return change==='wrong-format'?'data:image/jpeg;base64,YQ==':'data:image/png;base64,YQ==';
    },
  };
  return {api,listeners,calls:()=>calls};
}

test('saves only the intended viewer PNG and removes temporary listeners', async () => {
  const f=fixture();
  assert.equal(await captureViewer(f.api,7,4),'data:image/png;base64,YQ==');
  assert.equal(f.calls(),1);
  assert.ok(Object.values(f.listeners).every(set=>set.size===0));
  assert.equal(screenshotName(new Date('2026-11-27T09:35:42.828Z')),'gyeongju-twin-20261127T093542Z.png');
});

test('does not capture other active tabs or origins', async () => {
  for(const key of ['wrong-tab','wrong-origin']){
    const f=fixture(key);
    await assert.rejects(captureViewer(f.api,7,4));
    assert.equal(f.calls(),0);
    assert.ok(Object.values(f.listeners).every(set=>set.size===0));
  }
});

test('discards changed tab, navigation, and invalid data without exposing it', async () => {
  for(const key of ['swapped','navigated','wrong-format']){
    const f=fixture(key);
    await assert.rejects(captureViewer(f.api,7,4));
    assert.equal(f.calls(),1);
    assert.ok(Object.values(f.listeners).every(set=>set.size===0));
  }
});
