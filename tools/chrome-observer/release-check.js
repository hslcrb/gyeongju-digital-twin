export const RELEASE_API = 'https://api.github.com/repos/hslcrb/gyeongju-digital-twin/releases?per_page=100';
export const ARCHIVE = 'gyeongju-chrome-observer.zip';
const DOWNLOAD = 'https://github.com/hslcrb/gyeongju-digital-twin/releases/download/';
const VERSION = /^(?:0|[1-9]\d{0,4})\.(?:0|[1-9]\d{0,4})\.(?:0|[1-9]\d{0,4})$/;
export const RELEASE_INTERVAL = 3_600_000;
export const STATUS_MESSAGE = 'observer-release-status';
const BODY_LIMIT = 4 * 1024 * 1024;

function parseVersion(value) {
  if (typeof value !== 'string' || !VERSION.test(value)) return null;
  const numbers = value.split('.').map(Number);
  return numbers.some(n => n > 65535) || !numbers.some(Boolean) ? null : numbers;
}

export function newerThan(candidate, current) {
  const a = parseVersion(candidate), b = parseVersion(current);
  if (!a || !b) return false;
  for (let i = 0; i < 3; i++) if (a[i] !== b[i]) return a[i] > b[i];
  return false;
}

export function releaseLinks(version, current) {
  if (!newerThan(version, current)) return null;
  const zip = DOWNLOAD + 'chrome-observer-v' + version + '/' + ARCHIVE;
  return {version, zip, sha256: zip + '.sha256'};
}

export function selectRelease(data, current) {
  if (!Array.isArray(data)) throw new Error('Invalid GitHub release list');
  let best = null;
  for (const record of data) {
    if (!record || record.draft !== false || record.prerelease !== false ||
        typeof record.tag_name !== 'string' || !record.tag_name.startsWith('chrome-observer-v')) continue;
    const links = releaseLinks(record.tag_name.slice('chrome-observer-v'.length), best?.version ?? current);
    if (!links || !Array.isArray(record.assets)) continue;
    const has = (name, url, limit) => {
      const matches = record.assets.filter(a => a?.name === name);
      return matches.length === 1 && matches[0].browser_download_url === url &&
        Number.isSafeInteger(matches[0].size) && matches[0].size > 0 && matches[0].size <= limit;
    };
    if (has(ARCHIVE, links.zip, 2 * 1024 * 1024) && has(ARCHIVE + '.sha256', links.sha256, 1024)) best = links;
  }
  return best;
}

export async function fetchRelease(current, request = fetch) {
  const controller = new AbortController(), timer = setTimeout(() => controller.abort(), 15_000);
  try {
    const response = await request(RELEASE_API, {
      method: 'GET', credentials: 'omit', mode: 'cors', redirect: 'error',
      cache: 'no-store', referrerPolicy: 'no-referrer', signal: controller.signal,
    });
    if (!response.ok || response.url !== RELEASE_API || !response.body) throw new Error('GitHub availability check failed');
    const stream = response.body.getReader(), decoder = new TextDecoder('utf-8', {fatal: true});
    let size = 0, json = '';
    try {
      for (;;) {
        const {done, value} = await stream.read();
        if (done) break;
        size += value.byteLength;
        if (size > BODY_LIMIT) throw new Error('GitHub release list too large');
        json += decoder.decode(value, {stream: true});
      }
    } finally {
      try { await stream.cancel(); } catch { /* transport may already be closed */ }
    }
    return selectRelease(JSON.parse(json + decoder.decode()), current);
  } finally {
    clearTimeout(timer);
  }
}

export function shouldCheck(lastAttempt, now) {
  return !Number.isSafeInteger(lastAttempt) || lastAttempt < 0 || lastAttempt > now ||
    now - lastAttempt >= RELEASE_INTERVAL;
}
