// @ts-check
import {isViewer} from './report.js';

/** @template {unknown[]} T @typedef {{addListener(fn:(...args:T)=>void):void,removeListener(fn:(...args:T)=>void):void}} EventPort */
/** @typedef {{query(options:{active:true,windowId:number}):Promise<Array<{id?:number,url?:string}>>,captureVisibleTab(windowId:number,options:{format:'png'}):Promise<string>,onActivated:EventPort<[info:{tabId:number,windowId:number}]>,onUpdated:EventPort<[id:number,change:{url?:string,status?:string}]>}} CapturePort */

/** @param {CapturePort} tabs @param {number} windowId @param {number} tabId */
export async function captureViewer(tabs,windowId,tabId) {
  let changed = false;
  /** @param {{tabId:number,windowId:number}} info */
  const activated = info => {
    if (info.windowId === windowId && info.tabId !== tabId) changed = true;
  };
  /** @param {number} id @param {{url?:string,status?:string}} update */
  const navigated = (id,update) => {
    if (id === tabId && (update.url !== undefined || update.status === 'loading')) changed = true;
  };
  tabs.onActivated.addListener(activated);
  tabs.onUpdated.addListener(navigated);
  try {
    const [before] = await tabs.query({active:true,windowId});
    if (changed || before?.id !== tabId || !isViewer(before.url)) throw new Error('No active viewer');
    const png = await tabs.captureVisibleTab(windowId,{format:'png'});
    const [after] = await tabs.query({active:true,windowId});
    if (changed || after?.id !== tabId || after.url !== before.url ||
        !png?.startsWith('data:image/png;base64,')) throw new Error('Capture discarded');
    return png;
  } finally {
    tabs.onActivated.removeListener(activated);
    tabs.onUpdated.removeListener(navigated);
  }
}

/** @param {Date} now */
export function screenshotName(now = new Date()) {
  const stamp = now.toISOString().replace(/[-:]/g,'').replace(/\.\d{3}Z$/,'Z');
  return `gyeongju-twin-${stamp}.png`;
}
