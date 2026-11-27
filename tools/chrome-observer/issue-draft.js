// @ts-check
import {formatReport, issueURL} from './report.js';

/** @typedef {Parameters<typeof formatReport>[0]} Metrics */
/** @typedef {Pick<Storage,'getItem'|'setItem'|'removeItem'>} DraftStorage */
const KEY = 'gdt.issue-draft.v1';
export const DRAFT_TTL_MS = 30 * 60 * 1000;
const MAX_RECORD_SIZE = 1_024;

/** @param {unknown} value @param {string} key */
function field(value, key) {
  return value && typeof value === 'object' && Object.hasOwn(value,key)
    ? /** @type {Record<string,unknown>} */ (value)[key] : undefined;
}

/** @param {unknown} raw */
function sanitized(raw) {
  /** @param {unknown} value */
  const number = value => typeof value === 'number' && Number.isFinite(value) && value >= 0 && value <= 1e7 ? value : undefined;
  /** @param {unknown} value */
  const cadence = value => {
    const fps = number(field(value,'fps'));
    return fps === undefined ? undefined : {fps,p95:number(field(value,'p95'))};
  };
  const nav = field(raw,'nav');
  /** @type {Metrics} */
  const result = { lcp:number(field(raw,'lcp')), ttfb:number(field(raw,'ttfb')),
    load:number(field(raw,'load')), firstScene:number(field(raw,'firstScene')),
    width:number(field(raw,'width')), height:number(field(raw,'height')), dpr:number(field(raw,'dpr')),
    browser:cadence(field(raw,'browser')), scene:cadence(field(raw,'scene')),
    nav:nav === 'navigate' || nav === 'reload' || nav === 'back_forward' ? nav : undefined };
  return result;
}

/** @param {unknown} value */
function activity(value) {
  return value === 'open' || value === 'rotate' || value === 'walk' || value === 'fly' ? value : '';
}

/** @param {DraftStorage} storage */
export function forgetIssue(storage) {
  try { storage.removeItem(KEY); } catch { /* restricted browser storage */ }
}

/** @param {DraftStorage} storage @param {unknown} metrics @param {unknown} context @param {number} now */
export function rememberIssue(storage, metrics, context, now = Date.now()) {
  const data = sanitized(metrics), selected = activity(context);
  if (formatReport(data) !== '미측정') {
    try { storage.setItem(KEY,JSON.stringify({savedAt:now,metrics:data,context:selected})); }
    catch { /* GitHub navigation still works */ }
  }
  return issueURL(data,selected);
}

/** @param {DraftStorage} storage @param {number} now */
export function restoreIssue(storage, now = Date.now()) {
  try {
    const saved = storage.getItem(KEY);
    if (saved === null) return null;
    if (saved.length > MAX_RECORD_SIZE) throw Error('Oversize draft');
    const source = JSON.parse(saved);
    const at = field(source,'savedAt');
    const metrics = sanitized(field(source,'metrics'));
    if (typeof at === 'number' && Number.isSafeInteger(at) && now >= at && now-at < DRAFT_TTL_MS && formatReport(metrics) !== '미측정')
      return issueURL(metrics,activity(field(source,'context')));
  } catch { /* expire an invalid record without blocking navigation */ }
  forgetIssue(storage);
  return null;
}
