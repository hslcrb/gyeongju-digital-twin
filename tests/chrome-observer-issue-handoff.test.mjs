import assert from 'node:assert/strict';
import test from 'node:test';
import {rememberIssue, restoreIssue, forgetIssue, DRAFT_TTL_MS} from '../tools/chrome-observer/issue-draft.js';

function memory() {
  const state = new Map();
  return {state, setItem: (k,v)=>state.set(k,v), getItem:k=>state.get(k)??null, removeItem:k=>state.delete(k)};
}
const start=1_000_000_000;

test('native GitHub issue URL carries only the expected form fields and restores after the popup closes', () => {
  const port=memory();
  const expected=rememberIssue(port,{ttfb:230,lcp:1234,dpr:1.5,width:1280,height:800,nav:'reload',url:'https://bad/?token=secret',scene:{fps:32,p95:36,raw:'secret'}},'rotate',start);
  const link=new URL(expected);
  assert.equal(link.origin+link.pathname,'https://github.com/hslcrb/gyeongju-digital-twin/issues/new');
  assert.deepEqual([...link.searchParams.keys()], ['template','title','measurement','reproduce']);
  assert.equal(link.searchParams.get('template'),'03-performance.yml');
  assert.match(link.searchParams.get('measurement'),/TTFB: 230 ms/);
  assert.match(link.searchParams.get('reproduce'),/회전/);
  assert.doesNotMatch(JSON.stringify([...port.state]),/secret|https:\/\//);
  assert.equal(restoreIssue(port,start+99),expected);
});

test('expiry, backwards clocks and explicit clearing never reopen an old draft', () => {
  const port=memory();
  rememberIssue(port,{lcp:1234},'bad-value',start);
  assert.equal(new URL(restoreIssue(port,start)).searchParams.has('reproduce'),false);
  assert.equal(restoreIssue(port,start+DRAFT_TTL_MS),null);
  assert.equal(port.state.size,0);
  rememberIssue(port,{lcp:1234},'open',start);
  assert.equal(restoreIssue(port,start-1),null);
  rememberIssue(port,{lcp:1234},'walk',start);
  forgetIssue(port);
  assert.equal(restoreIssue(port,start),null);
});

test('storage failure cannot stop official GitHub navigation; corrupt or foreign records are rejected', () => {
  const port=memory();
  port.setItem=()=>{throw new Error('private profile')};
  assert.match(rememberIssue(port,{lcp:1},'walk',start),/^https:\/\/github\.com\//);
  port.state.set('gdt.issue-draft.v1','{"savedAt":1000000000,"url":"https://elsewhere.test"}');
  assert.equal(restoreIssue(port,start),null);
});
