import {fetchRelease, releaseLinks, shouldCheck, RELEASE_API, STATUS_MESSAGE} from './release-check.js';

const ALARM_DRIFT = 30_000; // Startup can record a first attempt slightly after arming.
const ALARM = 'observer-hourly-release-check';
const STATE_CACHE = 'observer-release-state-v1';
// CacheStorage keys must use HTTP(S); this synthetic entry never requests a URL.
const STATE_URL = RELEASE_API;
const current = chrome.runtime.getManifest().version;
let memory = {}, polling, arming;

async function readState() {
  try {
    const cache = await caches.open(STATE_CACHE);
    const result = await cache.match(STATE_URL);
    if (!result) return memory;
    const saved = await result.json();
    // In-memory writes still throttle a failed CacheStorage write.
    if ((saved?.attempt ?? -1) > (memory.attempt ?? -1)) memory = saved;
  } catch { /* CacheStorage failure does not block measurement or the hourly alarm */ }
  return memory;
}

async function saveState(state) {
  memory = state;
  try {
    const cache = await caches.open(STATE_CACHE);
    await cache.put(STATE_URL, new Response(JSON.stringify(state)));
  } catch { /* retain this worker's attempt timestamp if disk is unavailable */ }
}

async function reflectBadge(state) {
  try {
    const available = releaseLinks(state.version, current);
    await chrome.action.setBadgeText({text: available ? 'NEW' : ''});
  } catch { /* badge is optional; the popup can still show the cached result */ }
}

function poll(fromAlarm = false) {
  if (polling) return polling;
  polling = (async () => {
    const previous = await readState();
    const now = Date.now();
    const due = shouldCheck(previous.attempt, now) ||
      (fromAlarm && shouldCheck(previous.attempt, now + ALARM_DRIFT));
    if (!due) return reflectBadge(previous);
    // Persist before requesting: startup, suspension and network/rate errors
    // do not trigger a burst of anonymous requests while the hour is recent.
    const attempt = {...previous, attempt: now};
    await saveState(attempt);
    try {
      const found = await fetchRelease(current);
      await saveState({attempt: now, version: found?.version ?? null});
    } catch { /* keep the last verified candidate; retry only on a future alarm */ }
    return reflectBadge(memory);
  })().finally(() => { polling = undefined; });
  return polling;
}

function ensureAlarm() {
  if (arming) return arming;
  arming = (async () => {
    if ((await chrome.alarms.get(ALARM))?.periodInMinutes !== 60) {
      await chrome.alarms.create(ALARM, {periodInMinutes: 60});
    }
  })().finally(() => { arming = undefined; });
  return arming;
}

function start() { void ensureAlarm().catch(() => {}).then(() => poll()); }
chrome.runtime.onInstalled.addListener(start);
chrome.runtime.onStartup.addListener(start);
chrome.alarms.onAlarm.addListener(alarm => { if (alarm.name === ALARM) void poll(true); });
chrome.runtime.onMessage.addListener((message, sender, respond) => {
  if (sender.id !== chrome.runtime.id || sender.url !== chrome.runtime.getURL('popup.html') ||
      message?.type !== STATUS_MESSAGE) return false;
  void readState().then(state => respond(releaseLinks(state.version, current)), () => respond(null));
  return true;
});
// Chrome alarms are not guaranteed to survive every browser/worker restart.
// Merely reopening the popup repairs the timer, not the network request.
void ensureAlarm().catch(() => {});
