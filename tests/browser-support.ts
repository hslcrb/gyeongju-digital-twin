import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
import type {AddressInfo} from 'node:net';
import type {BrowserType} from 'playwright-core';
import assert from 'node:assert/strict';

export function tcpPort(server:{address(): AddressInfo|string|null}|null): number {
  const address=server?.address();
  assert(address && typeof address==='object','HTTP test server is not listening on TCP');
  return address.port;
}

export function loadPlaywright(override?:string): {chromium:BrowserType} {
  const mod:unknown=require(override??'playwright-core');
  assert(typeof mod==='object'&&mod!==null&&'chromium' in mod&&mod.chromium &&
    typeof mod.chromium==='object'&&'launch' in mod.chromium&&typeof mod.chromium.launch==='function','Playwright Chromium module');
  // The optional implementation is the Playwright package supplied by the caller;
  // the exported TypeScript contract is defined by playwright-core.
  return {chromium:mod.chromium as BrowserType};
}

type Dictionary = Record<string, unknown>;
function record(v:unknown): v is Dictionary {
  return v!==null&&typeof v==='object'&&!Array.isArray(v);
}

export type RuntimeEvaluation<T> = {result:{value:T};exceptionDetails?:{text:string;exception?:{description?:string}}};
type CDPBlob={data:string};

type CDPCall = {
  <T=unknown>(method:'Runtime.evaluate',params:{expression:string;returnByValue?:boolean;awaitPromise?:boolean}):Promise<RuntimeEvaluation<T>>;
  (method:'Page.captureScreenshot',params:Dictionary):Promise<CDPBlob>;
  (method:string,params?:Dictionary):Promise<unknown>;
};
type Job={resolve:(result:unknown)=>void;reject:(reason:Error)=>void;timer:ReturnType<typeof setTimeout>};

/** Typed local Chromium transport. Serialized fixture results are typed explicitly by consumers. */
export async function connectDevTools(port:number, {
  errors,
  recordExceptions=true,
  consoleError=/WebGLProgram|VALIDATE_STATUS|shader error/i,
  timeoutMs=30_000,
  timeoutContext=()=> '',
}:{errors?:string[];recordExceptions?:boolean;consoleError?:RegExp;timeoutMs?:number;timeoutContext?:()=>string}={}) {
  const list:unknown=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  assert(Array.isArray(list),'DevTools JSON page list');
  const page:listPage|undefined=list.filter(isListPage).find(p=>p.type==='page')??list.find(isListPage);
  assert(page,'DevTools page websocket');
  const socket=new WebSocket(page.webSocketDebuggerUrl);
  await new Promise<void>((resolve,reject)=>{
    socket.addEventListener('open',()=>resolve(),{once:true});
    socket.addEventListener('error',()=>reject(Error('Chromium DevTools WebSocket open failed')),{once:true});
  });
  let seq=0;
  const pending=new Map<number,Job>();
  socket.addEventListener('message',event=>{
    if(typeof event.data!=='string')return;
    let m:unknown;try{m=JSON.parse(event.data);}catch{return;}
    if(!record(m))return;
    if(typeof m.id==='number'){
      const item=pending.get(m.id);
      if(!item)return;
      pending.delete(m.id);clearTimeout(item.timer);
      if(record(m.error))item.reject(Error(String(m.error.message??'CDP command failed')));
      else item.resolve(m.result);
      return;
    }
    if(!errors||!record(m.params))return;
    const p=m.params;
    if(recordExceptions&&m.method==='Runtime.exceptionThrown'&&record(p.exceptionDetails)){
      const d=p.exceptionDetails;
      const text=record(d.exception)?d.exception.description??d.text:d.text;
      if(text!==undefined)errors.push(String(text));
    }
    if(m.method==='Runtime.consoleAPICalled'&&p.type==='error'&&Array.isArray(p.args)){
      const message=p.args.filter(record).map(a=>String(a.value??a.description??'')).join(' ');
      if(consoleError.test(message))errors.push(message);
    }
  });
  socket.addEventListener('close',()=>{
    for(const item of pending.values()){clearTimeout(item.timer);item.reject(Error('Chromium DevTools WebSocket closed'));}
    pending.clear();
  });
  const send=async(method:string,params:Dictionary={}):Promise<unknown>=>{
    const res=await new Promise<unknown>((resolve,reject)=>{
      const id=++seq,timer=setTimeout(()=>{
        pending.delete(id);reject(Error('Chromium CDP timeout: '+method+' '+timeoutContext()));
      },timeoutMs);
      pending.set(id,{resolve,reject,timer});
      socket.send(JSON.stringify({method,params,id}));
    });
    if(method==='Runtime.evaluate')assert(record(res)&&record(res.result),'DevTools evaluation result envelope');
    if(method==='Page.captureScreenshot')assert(record(res)&&typeof res.data==='string','DevTools screenshot payload');
    return res;
  };
  return {socket,call:send as CDPCall};
}
type listPage={type?:unknown;webSocketDebuggerUrl:string};
function isListPage(entry:unknown):entry is listPage{
  return record(entry)&&typeof entry.webSocketDebuggerUrl==='string';
}
